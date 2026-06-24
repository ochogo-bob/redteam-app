#!/usr/bin/env python3
"""
Enhanced Red Team Agent Orchestrator
Full implementation with agent coordination, MCP integration, and artifact generation
"""

import asyncio
import yaml
import json
import logging
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field, asdict
import aiohttp
import uuid

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class RedTeamTask:
    id: str
    type: str  # recon, vuln_scan, exploit, reporting
    description: str
    target: str
    status: str = "pending"
    result: Optional[Dict] = None
    dependencies: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None

@dataclass
class Engagement:
    id: str
    name: str
    scope: Dict[str, List[str]]
    tasks: List[RedTeamTask] = field(default_factory=list)
    status: str = "planning"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None

class ScopeValidator:
    """Validates targets against scope configuration"""
    
    def __init__(self, scope_config: Dict):
        self.allowed = scope_config.get('allowed_targets', [])
        self.disallowed = scope_config.get('disallowed_targets', [])
    
    def is_allowed(self, target: str) -> bool:
        """Check if target is within allowed scope"""
        # Check disallowed first
        for d in self.disallowed:
            if target.startswith(d) or target == d:
                return False
        
        # Check allowed
        for a in self.allowed:
            if target.startswith(a) or target == a:
                return True
        
        return False

class AuditLogger:
    """Comprehensive audit logging"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.audit_file = os.path.join(log_dir, 'orchestrator_audit.log')
    
    def log_event(self, event_type: str, data: Dict, level: str = "INFO"):
        """Log an event to audit trail"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'data': data
        }
        
        with open(self.audit_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        log_method = getattr(logger, level.lower(), logger.info)
        log_method(f"{event_type}: {json.dumps(data)}")

class ReconAgent:
    """@recon - Reconnaissance specialist agent"""
    
    def __init__(self, config: Dict, audit_logger: AuditLogger):
        self.config = config
        self.audit_log = audit_logger
        self.nmap_url = config['mcp_servers'].get('nmap', 'http://localhost:8001')
        self.whois_url = config['mcp_servers'].get('whois', 'http://localhost:8003')
    
    async def execute(self, target: str) -> Dict:
        """Execute reconnaissance on target"""
        logger.info(f"🔍 @recon: Starting reconnaissance on {target}")
        
        try:
            results = {
                'target': target,
                'nmap_results': await self.run_nmap(target),
                'whois_results': await self.run_whois(target),
                'timestamp': datetime.now().isoformat()
            }
            
            self.audit_log.log_event('recon_completed', {
                'target': target,
                'findings': len(results.get('nmap_results', {}).get('ports', []))
            })
            
            return results
            
        except Exception as e:
            logger.error(f"❌ @recon error on {target}: {str(e)}")
            self.audit_log.log_event('recon_failed', {
                'target': target,
                'error': str(e)
            }, 'ERROR')
            return {'error': str(e), 'target': target}
    
    async def run_nmap(self, target: str) -> Dict:
        """Call nmap MCP server"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "target": target,
                    "ports": "1-1000",
                    "scan_type": "syn"
                }
                async with session.post(f"{self.nmap_url}/scan", json=payload) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    else:
                        return {'error': f"HTTP {resp.status}"}
        except Exception as e:
            return {'error': str(e)}
    
    async def run_whois(self, target: str) -> Dict:
        """Call whois MCP server"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {"target": target}
                async with session.post(f"{self.whois_url}/lookup", json=payload) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    else:
                        return {'error': f"HTTP {resp.status}"}
        except Exception as e:
            return {'error': str(e)}

class VulnScannerAgent:
    """@vuln-scanner - Vulnerability assessment specialist"""
    
    def __init__(self, config: Dict, audit_logger: AuditLogger):
        self.config = config
        self.audit_log = audit_logger
        self.sqlmap_url = config['mcp_servers'].get('sqlmap', 'http://localhost:8002')
        self.nikto_url = config['mcp_servers'].get('nikto', 'http://localhost:8004')
    
    async def execute(self, target: str, recon_data: Dict) -> Dict:
        """Execute vulnerability scanning based on recon findings"""
        logger.info(f"🔎 @vuln-scanner: Starting vulnerability assessment on {target}")
        
        try:
            vulnerabilities = []
            
            # Get open ports from recon
            ports = recon_data.get('nmap_results', {}).get('ports', [])
            
            # Check for web services
            web_ports = [p for p in ports if p.get('port') in [80, 443, 8080, 8443]]
            
            if web_ports:
                for port in web_ports:
                    url = f"http://{target}:{port['port']}/"
                    sql_results = await self.run_sqlmap(url)
                    if sql_results.get('vulnerable'):
                        vulnerabilities.extend(sql_results.get('vulnerabilities', []))
                    
                    nikto_results = await self.run_nikto(url)
                    vulnerabilities.extend(nikto_results.get('findings', []))
            
            results = {
                'target': target,
                'vulnerabilities': vulnerabilities,
                'severity_summary': self.classify_vulnerabilities(vulnerabilities),
                'timestamp': datetime.now().isoformat()
            }
            
            self.audit_log.log_event('vuln_scan_completed', {
                'target': target,
                'vulnerabilities_found': len(vulnerabilities)
            })
            
            return results
            
        except Exception as e:
            logger.error(f"❌ @vuln-scanner error on {target}: {str(e)}")
            self.audit_log.log_event('vuln_scan_failed', {
                'target': target,
                'error': str(e)
            }, 'ERROR')
            return {'error': str(e), 'target': target}
    
    async def run_sqlmap(self, url: str) -> Dict:
        """Call sqlmap MCP server"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "url": url,
                    "method": "GET",
                    "level": 1,
                    "risk": 1
                }
                async with session.post(f"{self.sqlmap_url}/scan", json=payload) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    else:
                        return {'vulnerable': False}
        except Exception as e:
            return {'vulnerable': False}
    
    async def run_nikto(self, url: str) -> Dict:
        """Call nikto MCP server"""
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "url": url,
                    "plugins": "all",
                    "tuning": "2"
                }
                async with session.post(f"{self.nikto_url}/scan", json=payload) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    else:
                        return {'findings': []}
        except Exception as e:
            return {'findings': []}
    
    def classify_vulnerabilities(self, vulns: List) -> Dict:
        """Classify vulnerabilities by severity"""
        classification = {
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0
        }
        
        for vuln in vulns:
            severity = vuln.get('severity', 'low').lower()
            if severity in classification:
                classification[severity] += 1
        
        return classification

class ExploitDevAgent:
    """@exploit-dev - Exploit research and PoC development"""
    
    def __init__(self, config: Dict, audit_logger: AuditLogger):
        self.config = config
        self.audit_log = audit_logger
        self.requires_approval = config['safety'].get('require_approval_for_destructive', True)
    
    async def execute(self, target: str, vuln_data: Dict) -> Dict:
        """Research vulnerabilities and suggest exploits"""
        logger.info(f"🛠️  @exploit-dev: Starting exploit analysis for {target}")
        
        try:
            vulnerabilities = vuln_data.get('vulnerabilities', [])
            exploit_suggestions = []
            
            for vuln in vulnerabilities:
                suggestion = await self.analyze_vulnerability(vuln)
                exploit_suggestions.append(suggestion)
            
            # Check if approval is needed
            if self.requires_approval and exploit_suggestions:
                approval = await self.request_approval(target, exploit_suggestions)
                if not approval:
                    self.audit_log.log_event('exploit_approval_denied', {'target': target})
                    return {'approved': False, 'reason': 'User denied approval'}
            
            results = {
                'target': target,
                'exploit_suggestions': exploit_suggestions,
                'approved': True,
                'timestamp': datetime.now().isoformat()
            }
            
            self.audit_log.log_event('exploit_analysis_completed', {
                'target': target,
                'suggestions': len(exploit_suggestions),
                'approved': True
            })
            
            return results
            
        except Exception as e:
            logger.error(f"❌ @exploit-dev error on {target}: {str(e)}")
            return {'error': str(e), 'target': target}
    
    async def analyze_vulnerability(self, vuln: Dict) -> Dict:
        """Analyze a single vulnerability"""
        return {
            'vulnerability': vuln.get('type', 'Unknown'),
            'cve': vuln.get('cve', 'N/A'),
            'exploit_complexity': 'low',
            'requires_auth': False,
            'remediation': f"Update and patch affected component",
            'research_notes': f"This is an educational analysis for {vuln.get('type')}"
        }
    
    async def request_approval(self, target: str, suggestions: List) -> bool:
        """Request human approval for exploit suggestions"""
        print(f"\n{'='*70}")
        print(f"⚠️  EXPLOIT ANALYSIS APPROVAL REQUIRED")
        print(f"{'='*70}")
        print(f"Target: {target}")
        print(f"Number of exploitable vulnerabilities: {len(suggestions)}")
        print(f"\nExploit Suggestions (Educational):")
        for i, sugg in enumerate(suggestions[:3], 1):
            print(f"  {i}. {sugg.get('vulnerability', 'Unknown')}")
        print(f"\n{'='*70}")
        
        response = input("Approve provision of exploit research? (yes/no): ").lower()
        return response == 'yes'

class Orchestrator:
    """@orchestrator - Main task orchestration engine"""
    
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.engagements: Dict[str, Engagement] = {}
        self.scope_validator = ScopeValidator(self.config['scope'])
        self.audit_log = AuditLogger(self.config['logging']['output_dir'])
        
        # Initialize specialized agents
        self.recon_agent = ReconAgent(self.config, self.audit_log)
        self.vuln_agent = VulnScannerAgent(self.config, self.audit_log)
        self.exploit_agent = ExploitDevAgent(self.config, self.audit_log)
        
        logger.info("🎯 Orchestrator initialized")
    
    async def start_engagement(self, name: str, targets: List[str]) -> Engagement:
        """Start a new red team engagement"""
        logger.info(f"📋 Starting engagement: {name}")
        
        # Validate targets
        validated_targets = []
        for target in targets:
            if self.scope_validator.is_allowed(target):
                validated_targets.append(target)
                logger.info(f"  ✅ {target} - in scope")
            else:
                logger.warning(f"  ❌ {target} - OUT OF SCOPE")
                self.audit_log.log_event('scope_violation', {
                    'target': target,
                    'engagement': name
                }, 'WARNING')
        
        if not validated_targets:
            raise ValueError("No valid targets in scope")
        
        # Create engagement
        engagement_id = f"eng_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        engagement = Engagement(
            id=engagement_id,
            name=name,
            scope={'allowed': validated_targets},
            status='planning'
        )
        
        # Create task decomposition
        for target in validated_targets:
            recon_task = RedTeamTask(
                id=f"recon_{target}_{uuid.uuid4().hex[:8]}",
                type="recon",
                description=f"Reconnaissance on {target}",
                target=target
            )
            engagement.tasks.append(recon_task)
            
            vuln_task = RedTeamTask(
                id=f"vuln_{target}_{uuid.uuid4().hex[:8]}",
                type="vuln_scan",
                description=f"Vulnerability scan on {target}",
                target=target,
                dependencies=[recon_task.id]
            )
            engagement.tasks.append(vuln_task)
            
            exploit_task = RedTeamTask(
                id=f"exploit_{target}_{uuid.uuid4().hex[:8]}",
                type="exploit",
                description=f"Exploit analysis on {target}",
                target=target,
                dependencies=[vuln_task.id]
            )
            engagement.tasks.append(exploit_task)
        
        self.engagements[engagement_id] = engagement
        
        self.audit_log.log_event('engagement_created', {
            'engagement_id': engagement_id,
            'name': name,
            'targets': validated_targets,
            'tasks': len(engagement.tasks)
        })
        
        return engagement
    
    async def execute_engagement(self, engagement_id: str) -> Dict:
        """Execute all tasks in an engagement"""
        engagement = self.engagements.get(engagement_id)
        if not engagement:
            raise ValueError(f"Engagement {engagement_id} not found")
        
        engagement.status = "running"
        self.audit_log.log_event('engagement_started', {'engagement_id': engagement_id})
        
        logger.info(f"🚀 Executing engagement: {engagement_id}")
        logger.info(f"   Tasks: {len(engagement.tasks)}")
        
        results = {}
        task_results = {}  # Store results for dependency resolution
        
        # Execute tasks in dependency order
        for task in engagement.tasks:
            # Check dependencies
            if task.dependencies:
                for dep_id in task.dependencies:
                    if dep_id not in task_results:
                        logger.info(f"  ⏳ {task.id} waiting for {dep_id}")
                        continue
            
            logger.info(f"  ▶️  Executing: {task.id} ({task.type})")
            task.status = "running"
            
            try:
                # Route to appropriate agent
                if task.type == "recon":
                    result = await self.recon_agent.execute(task.target)
                elif task.type == "vuln_scan":
                    recon_result = task_results.get(task.dependencies[0], {})
                    result = await self.vuln_agent.execute(task.target, recon_result)
                elif task.type == "exploit":
                    vuln_result = task_results.get(task.dependencies[0], {})
                    result = await self.exploit_agent.execute(task.target, vuln_result)
                else:
                    result = {"error": f"Unknown task type: {task.type}"}
                
                task.status = "completed"
                task.completed_at = datetime.now().isoformat()
                task.result = result
                results[task.id] = result
                task_results[task.id] = result
                
                logger.info(f"  ✅ {task.id} completed")
                
            except Exception as e:
                logger.error(f"  ❌ {task.id} failed: {str(e)}")
                task.status = "failed"
                task.result = {"error": str(e)}
                results[task.id] = {"error": str(e)}
        
        engagement.status = "completed"
        engagement.completed_at = datetime.now().isoformat()
        
        # Generate final report
        report = await self.generate_report(engagement, results)
        
        self.audit_log.log_event('engagement_completed', {
            'engagement_id': engagement_id,
            'tasks_completed': sum(1 for t in engagement.tasks if t.status == 'completed'),
            'total_tasks': len(engagement.tasks)
        })
        
        return {
            'engagement_id': engagement_id,
            'status': 'completed',
            'tasks': results,
            'report': report
        }
    
    async def generate_report(self, engagement: Engagement, results: Dict) -> Dict:
        """Generate final assessment report"""
        vulnerabilities = []
        
        for task_id, result in results.items():
            if isinstance(result, dict):
                if 'vulnerabilities' in result:
                    vulnerabilities.extend(result['vulnerabilities'])
        
        report = {
            'engagement_id': engagement.id,
            'name': engagement.name,
            'targets': engagement.scope.get('allowed', []),
            'vulnerabilities_found': len(vulnerabilities),
            'severity_summary': self.summarize_severity(vulnerabilities),
            'generated_at': datetime.now().isoformat(),
            'recommendations': [
                "Patch all identified vulnerabilities",
                "Implement security monitoring",
                "Conduct regular security assessments"
            ]
        }
        
        # Save report
        report_dir = os.path.join(self.config['logging']['output_dir'], 'reports')
        os.makedirs(report_dir, exist_ok=True)
        
        report_file = os.path.join(report_dir, f"{engagement.id}_report.json")
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"📄 Report saved: {report_file}")
        
        return report
    
    def summarize_severity(self, vulns: List) -> Dict:
        """Summarize vulnerabilities by severity"""
        summary = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        
        for vuln in vulns:
            severity = vuln.get('severity', 'low').lower()
            if severity in summary:
                summary[severity] += 1
        
        return summary

# Main execution
async def main():
    """Run orchestrator with sample engagement"""
    logging.basicConfig(level=logging.INFO)
    
    orchestrator = Orchestrator()
    
    # Start engagement
    engagement = await orchestrator.start_engagement(
        name="Sample Assessment",
        targets=["192.168.1.100"]
    )
    
    print(f"\n✅ Engagement created: {engagement.id}\n")
    
    # Execute
    try:
        results = await orchestrator.execute_engagement(engagement.id)
        print(f"\n🎉 Engagement completed!")
        print(f"Vulnerabilities found: {results['report']['vulnerabilities_found']}")
        print(f"Report: {results['report']}\n")
    except Exception as e:
        print(f"❌ Error: {str(e)}\n")

if __name__ == "__main__":
    asyncio.run(main())
