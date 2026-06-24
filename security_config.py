#!/usr/bin/env python3
"""
Enhanced Configuration & Scope Management System
Provides CIDR validation, dynamic scope loading, and hot-reloading
"""

import yaml
import os
import json
import ipaddress
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

class ScopeConfig:
    """Enhanced scope configuration with CIDR support"""
    
    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = config_file
        self.config = self.load_config()
        self.last_modified = os.path.getmtime(config_file)
    
    def load_config(self) -> Dict:
        """Load configuration from YAML file"""
        with open(self.config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        logger.info(f"✅ Configuration loaded from {self.config_file}")
        return config
    
    def reload_if_changed(self) -> bool:
        """Hot-reload config if file has changed"""
        try:
            current_modified = os.path.getmtime(self.config_file)
            if current_modified > self.last_modified:
                logger.info("🔄 Configuration file changed, reloading...")
                self.config = self.load_config()
                self.last_modified = current_modified
                return True
        except Exception as e:
            logger.error(f"Error reloading config: {str(e)}")
        
        return False
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        
        return value if value is not None else default

class IPRangeValidator:
    """CIDR and IP range validation"""
    
    @staticmethod
    def parse_range(range_str: str) -> Optional[List[ipaddress.ip_network]]:
        """Parse IP range string (supports CIDR, hyphen ranges, single IPs)"""
        ranges = []
        
        # Try CIDR notation
        if '/' in range_str:
            try:
                ranges.append(ipaddress.ip_network(range_str, strict=False))
                return ranges
            except ValueError:
                pass
        
        # Try hyphen notation (192.168.1.1-192.168.1.255)
        if '-' in range_str:
            try:
                parts = range_str.split('-')
                start_ip = ipaddress.ip_address(parts[0].strip())
                end_ip = ipaddress.ip_address(parts[1].strip())
                
                if start_ip <= end_ip:
                    # Create network from start and end
                    ranges.append(ipaddress.ip_network(
                        f"{start_ip}/{ipaddress.ip_network((start_ip, end_ip), strict=False).prefixlen}",
                        strict=False
                    ))
                return ranges
            except ValueError:
                pass
        
        # Try single IP
        try:
            ip = ipaddress.ip_address(range_str)
            ranges.append(ipaddress.ip_network(f"{ip}/32"))
            return ranges
        except ValueError:
            pass
        
        return None
    
    @staticmethod
    def is_ip_in_ranges(target_ip: str, ranges: List[str]) -> bool:
        """Check if IP is in any of the allowed ranges"""
        try:
            target = ipaddress.ip_address(target_ip)
            
            for range_str in ranges:
                parsed = IPRangeValidator.parse_range(range_str)
                if parsed:
                    for net in parsed:
                        if target in net:
                            return True
        except ValueError:
            pass
        
        return False

class ApprovalWorkflow:
    """Human-in-the-loop approval system"""
    
    def __init__(self, audit_log_file: str = "logs/approvals.log"):
        self.audit_log_file = audit_log_file
        os.makedirs(os.path.dirname(audit_log_file), exist_ok=True)
    
    async def request_approval(self, 
                               action: str, 
                               target: str, 
                               details: Dict,
                               auto_timeout_seconds: int = 300) -> bool:
        """
        Request user approval with timeout
        
        Args:
            action: Type of action (exploit, destructive_scan, etc.)
            target: Target being operated on
            details: Detailed information about the action
            auto_timeout_seconds: Auto-deny if no response
        """
        
        print(f"\n{'='*70}")
        print(f"⚠️  APPROVAL REQUIRED")
        print(f"{'='*70}")
        print(f"Action: {action}")
        print(f"Target: {target}")
        print(f"\nDetails:")
        for key, value in details.items():
            print(f"  {key}: {value}")
        print(f"\n{'='*70}")
        print(f"⏱️  Auto-deny in {auto_timeout_seconds} seconds if no response")
        print(f"{'='*70}")
        
        # Use asyncio for timeout
        try:
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            response = await asyncio.wait_for(
                loop.run_in_executor(None, input, "APPROVE? (yes/no): "),
                timeout=auto_timeout_seconds
            )
            approved = response.lower() == 'yes'
        except asyncio.TimeoutError:
            approved = False
            print("\n❌ No response - auto-denied")
        
        # Log approval decision
        self.log_approval(action, target, approved, details)
        
        return approved
    
    def log_approval(self, action: str, target: str, approved: bool, details: Dict):
        """Log approval decision to audit trail"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'target': target,
            'approved': approved,
            'details': details
        }
        
        with open(self.audit_log_file, 'a') as f:
            f.write(json.dumps(entry) + '\n')
        
        status = "✅ APPROVED" if approved else "❌ DENIED"
        logger.info(f"{status}: {action} on {target}")

class AuditSystem:
    """Comprehensive audit logging and reporting"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        self.master_log = os.path.join(log_dir, 'master_audit.log')
        self.violation_log = os.path.join(log_dir, 'violations.log')
        
        os.makedirs(log_dir, exist_ok=True)
    
    def log_action(self, 
                   event_type: str, 
                   agent: str,
                   action: str, 
                   target: str,
                   result: str,
                   metadata: Optional[Dict] = None):
        """Log an action to audit trail"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'agent': agent,
            'action': action,
            'target': target,
            'result': result,
            'metadata': metadata or {}
        }
        
        with open(self.master_log, 'a') as f:
            f.write(json.dumps(entry) + '\n')
        
        logger.info(f"[{event_type}] {agent}: {action} on {target} = {result}")
    
    def log_violation(self, violation_type: str, details: Dict):
        """Log a security violation"""
        entry = {
            'timestamp': datetime.now().isoformat(),
            'violation_type': violation_type,
            'details': details
        }
        
        with open(self.violation_log, 'a') as f:
            f.write(json.dumps(entry) + '\n')
        
        logger.warning(f"VIOLATION: {violation_type} - {details}")
    
    def generate_audit_report(self, start_time: Optional[str] = None, 
                             end_time: Optional[str] = None) -> Dict:
        """Generate audit report for time period"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_actions': 0,
            'actions_by_type': {},
            'actions_by_agent': {},
            'violations': [],
            'agents_used': set()
        }
        
        # Parse master audit log
        if os.path.exists(self.master_log):
            with open(self.master_log, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        
                        # Filter by time if provided
                        if start_time and entry['timestamp'] < start_time:
                            continue
                        if end_time and entry['timestamp'] > end_time:
                            continue
                        
                        report['total_actions'] += 1
                        
                        event_type = entry.get('event_type')
                        agent = entry.get('agent')
                        
                        report['actions_by_type'][event_type] = report['actions_by_type'].get(event_type, 0) + 1
                        report['actions_by_agent'][agent] = report['actions_by_agent'].get(agent, 0) + 1
                        report['agents_used'].add(agent)
                    except json.JSONDecodeError:
                        pass
        
        # Parse violations log
        if os.path.exists(self.violation_log):
            with open(self.violation_log, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        if start_time and entry['timestamp'] < start_time:
                            continue
                        if end_time and entry['timestamp'] > end_time:
                            continue
                        report['violations'].append(entry)
                    except json.JSONDecodeError:
                        pass
        
        report['agents_used'] = list(report['agents_used'])
        
        return report

class SecurityPolicy:
    """Security policy enforcement"""
    
    DESTRUCTIVE_ACTIONS = [
        'os-shell',
        'os-cmd',
        'file-read',
        'file-write',
        'exploitation',
        'data-modification'
    ]
    
    READ_ONLY_ACTIONS = [
        'recon',
        'scanning',
        'enumeration',
        'osint'
    ]
    
    @staticmethod
    def requires_approval(action: str) -> bool:
        """Check if action requires approval"""
        return any(dest in action.lower() for dest in SecurityPolicy.DESTRUCTIVE_ACTIONS)
    
    @staticmethod
    def is_read_only(action: str) -> bool:
        """Check if action is read-only"""
        return any(ro in action.lower() for ro in SecurityPolicy.READ_ONLY_ACTIONS)

# Configuration loader
def load_enhanced_config(config_file: str = "config.yaml") -> ScopeConfig:
    """Load enhanced configuration"""
    return ScopeConfig(config_file)
