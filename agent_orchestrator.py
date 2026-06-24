#!/usr/bin/env python3
"""
AI Red Team Agent Orchestrator - Coordinates offensive security operations
"""

import asyncio
import yaml
import json
import logging
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, field

@dataclass
class RedTeamTask:
    id: str
    type: str  # recon, vuln_scan, exploit, reporting
    description: str
    target: str
    status: str = "pending"  # pending, running, completed, failed
    result: Optional[Dict] = None
    dependencies: List[str] = field(default_factory=list)

@dataclass
class Engagement:
    id: str
    name: str
    scope: Dict[str, List[str]]
    tasks: List[RedTeamTask]
    status: str = "planning"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

class RedTeamOrchestrator:
    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.logger = logging.getLogger(__name__)
        self.engagements: Dict[str, Engagement] = {}
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.scope_validator = ScopeValidator(self.config['scope'])
        self.audit_log = AuditLogger(self.config['logging']['output_dir'])
        
    async def start_engagement(self, name: str, targets: List[str]) -> Engagement:
        """
        Start a new red team engagement
        """
        # Validate targets against scope
        validated_targets = []
        for target in targets:
            if self.scope_validator.is_allowed(target):
                validated_targets.append(target)
            else:
                self.logger.warning(f"Target {target} not in scope")
                self.audit_log.log_event("scope_violation", {"target": target})
        
        if not validated_targets:
            raise ValueError("No valid targets in scope")
        
        # Create engagement
        engagement_id = f"eng_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        engagement = Engagement(
            id=engagement_id,
            name=name,
            scope={'allowed': validated_targets},
            tasks=[]
        )
        
        # Create task decomposition
        for target in validated_targets:
            recon_task = RedTeamTask(
                id=f"recon_{target}_{datetime.now().strftime('%H%M%S')}",
                type="recon",
                description=f"Reconnaissance on {target}",
                target=target
            )
            engagement.tasks.append(recon_task)
            
            vuln_task = RedTeamTask(
                id=f"vuln_{target}_{datetime.now().strftime('%H%M%S')}",
                type="vuln_scan",
                description=f"Vulnerability scan on {target}",
                target=target,
                dependencies=[recon_task.id]
            )
            engagement.tasks.append(vuln_task)
            
            exploit_task = RedTeamTask(
                id=f"exploit_{target}_{datetime.now().strftime('%H%M%S')}",
                type="exploit",
                description=f"Exploitation attempt on {target}",
                target=target,
                dependencies=[vuln_task.id]
            )
            engagement.tasks.append(exploit_task)
        
        self.engagements[engagement_id] = engagement
        self.audit_log.log_event("engagement_started", {
            "engagement_id": engagement_id,
            "targets": validated_targets
        })
        
        return engagement
    
    async def execute_engagement(self, engagement_id: str) -> Dict:
        """
        Execute all tasks in an engagement with dependency resolution
        """
        engagement = self.engagements.get(engagement_id)
        if not engagement:
            raise ValueError(f"Engagement {engagement_id} not found")
        
        engagement.status = "running"
        self.audit_log.log_event("engagement_executing", {"engagement_id": engagement_id})
        
        results = {}
        completed_tasks = set()
        
        # Execute tasks in dependency order
        max_iterations = len(engagement.tasks) * 2
        iteration = 0
        
        while len(completed_tasks) < len(engagement.tasks) and iteration < max_iterations:
            iteration += 1
            made_progress = False
            
            for task in engagement.tasks:
                if task.id in completed_tasks:
                    continue
                
                # Check dependencies
                deps_completed = all(
                    dep_id in completed_tasks 
                    for dep_id in task.dependencies
                )
                
                if not deps_completed:
                    continue
                    
                made_progress = True
                task.status = "running"
                
                # Route to appropriate handler
                if task.type == "recon":
                    result = await self.execute_recon(task.target)
                elif task.type == "vuln_scan":
                    result = await self.execute_vuln_scan(task.target)
                elif task.type == "exploit":
                    result = await self.execute_exploit(task.target)
                else:
                    result = {"error": f"Unknown task type: {task.type}"}
                
                task.status = "completed" if "error" not in result else "failed"
                task.result = result
                results[task.id] = result
                completed_tasks.add(task.id)
                
                self.audit_log.log_event("task_completed", {
                    "task_id": task.id,
                    "status": task.status,
                    "result_summary": str(result)[:200]
                })
            
            if not made_progress:
                break
        
        engagement.status = "completed"
        return results
    
    async def execute_recon(self, target: str) -> Dict:
        """Execute reconnaissance on target"""
        self.logger.info(f"Starting reconnaissance on {target}")
        
        # Simulate MCP call to nmap server
        return {
            "target": target,
            "type": "recon",
            "open_ports": [
                {"port": 22, "service": "ssh"},
                {"port": 80, "service": "http"},
                {"port": 443, "service": "https"}
            ],
            "status": "completed"
        }
    
    async def execute_vuln_scan(self, target: str) -> Dict:
        """Execute vulnerability scan"""
        self.logger.info(f"Starting vulnerability scan on {target}")
        
        # Simulate MCP call to vulnerability scanner
        return {
            "target": target,
            "type": "vuln_scan",
            "vulnerabilities": [
                {"cve": "CVE-2021-1234", "severity": "high", "service": "http"}
            ],
            "status": "completed"
        }
    
    async def execute_exploit(self, target: str) -> Dict:
        """Execute exploitation (requires approval)"""
        self.logger.info(f"Attempting exploitation on {target}")
        
        # Check for approval requirement
        if self.config['safety']['require_approval_for_destructive']:
            # Request human approval
            approved = await self.request_approval(target)
            if not approved:
                return {"status": "cancelled", "reason": "Human approval not granted"}
        
        # Execute exploitation (simplified)
        return {
            "status": "exploit_attempted",
            "target": target,
            "results": "Exploitation attempt completed"
        }
    
    async def request_approval(self, target: str) -> bool:
        """Request human approval for destructive action"""
        self.logger.warning(f"⚠️ APPROVAL REQUIRED: Exploitation on {target}")
        print(f"\n{'='*60}")
        print(f"⚠️ DESTRUCTIVE ACTION REQUIRES APPROVAL")
        print(f"Target: {target}")
        print(f"Action: Exploitation attempt")
        print(f"{'='*60}")
        response = input("Proceed? (yes/no): ")
        return response.lower() == 'yes'
    
    def get_task_status(self, engagement_id: str, task_id: str) -> str:
        """Get status of a specific task"""
        engagement = self.engagements.get(engagement_id)
        if not engagement:
            return "not_found"
        
        for task in engagement.tasks:
            if task.id == task_id:
                return task.status
        return "not_found"

class ScopeValidator:
    def __init__(self, scope_config: Dict):
        self.allowed = scope_config.get('allowed_targets', [])
        self.disallowed = scope_config.get('disallowed_targets', [])
    
    def is_allowed(self, target: str) -> bool:
        """Check if target is within allowed scope"""
        # Check disallowed first
        for d in self.disallowed:
            if target.startswith(d):
                return False
        
        # Check allowed
        for a in self.allowed:
            if target.startswith(a):
                return True
        
        return False

class AuditLogger:
    def __init__(self, log_dir: str):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.logger = logging.getLogger('audit')
        
        # Configure audit logger
        handler = logging.FileHandler(os.path.join(log_dir, 'audit.log'))
        formatter = logging.Formatter('%(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        
    def log_event(self, event_type: str, data: Dict):
        """Log an audit event"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'data': data
        }
        self.logger.info(json.dumps(log_entry))

# Main execution
async def main():
    logging.basicConfig(level=logging.INFO)
    
    # Initialize orchestrator
    orchestrator = RedTeamOrchestrator()
    
    # Start an engagement
    engagement = await orchestrator.start_engagement(
        name="Test Engagement",
        targets=["192.168.1.100", "192.168.1.101"]
    )
    
    print(f"✅ Engagement started: {engagement.id}")
    
    # Execute
    results = await orchestrator.execute_engagement(engagement.id)
    print(f"\n📊 Results:")
    print(json.dumps(results, indent=2, default=str))

if __name__ == "__main__":
    asyncio.run(main())
