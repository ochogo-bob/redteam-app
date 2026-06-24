#!/usr/bin/env python3
"""
Shared MCP Server Utilities
Common functions for all MCP tool wrappers
"""

import json
import logging
import os
import ipaddress
from typing import List, Dict, Tuple
from datetime import datetime
import subprocess

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScopeValidator:
    """Validates targets against allowed scope"""
    
    def __init__(self, allowed: List[str], disallowed: List[str]):
        self.allowed = allowed or []
        self.disallowed = disallowed or []
    
    def is_ip_in_range(self, ip: str, cidr: str) -> bool:
        """Check if IP is in CIDR range"""
        try:
            return ipaddress.ip_address(ip) in ipaddress.ip_network(cidr, strict=False)
        except (ValueError, ipaddress.AddressValueError):
            return False
    
    def is_ip_allowed(self, ip: str) -> bool:
        """Check if IP is in allowed scope"""
        # Check disallowed first
        for d in self.disallowed:
            if '/' in d:  # CIDR range
                if self.is_ip_in_range(ip, d):
                    return False
            else:  # Direct match
                if ip.startswith(d):
                    return False
        
        # Check allowed
        for a in self.allowed:
            if '/' in a:  # CIDR range
                if self.is_ip_in_range(ip, a):
                    return True
            else:  # Prefix match
                if ip.startswith(a):
                    return True
        
        return False
    
    def is_domain_allowed(self, domain: str) -> bool:
        """Check if domain is in allowed scope"""
        # Check disallowed
        for d in self.disallowed:
            if d in domain:
                return False
        
        # Check allowed
        for a in self.allowed:
            if a in domain:
                return True
        
        return False

class ToolExecutor:
    """Safely execute security tools with timeout and logging"""
    
    @staticmethod
    def run_tool(command: List[str], timeout: int = 60, capture_output: bool = True) -> Tuple[int, str, str]:
        """
        Execute a tool with timeout
        Returns: (return_code, stdout, stderr)
        """
        try:
            logger.info(f"Executing: {' '.join(command)}")
            result = subprocess.run(
                command,
                capture_output=capture_output,
                text=True,
                timeout=timeout
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            logger.error(f"Tool timeout after {timeout}s: {command[0]}")
            return -1, "", f"Timeout after {timeout} seconds"
        except FileNotFoundError:
            logger.error(f"Tool not found: {command[0]}")
            return -1, "", f"Tool not found: {command[0]}"
        except Exception as e:
            logger.error(f"Tool execution error: {str(e)}")
            return -1, "", str(e)

class OutputParser:
    """Parse tool output into structured format"""
    
    @staticmethod
    def parse_nmap_output(output: str) -> Dict:
        """Parse nmap output to extract ports and services"""
        ports = []
        for line in output.split('\n'):
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('Nmap'):
                continue
            
            # Look for port lines (format: port/protocol\tstate\tservice)
            if '/tcp' in line or '/udp' in line:
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        port_proto = parts[0]  # e.g., "22/tcp"
                        state = parts[1]  # e.g., "open"
                        port_num = int(port_proto.split('/')[0])
                        protocol = port_proto.split('/')[1]
                        service = parts[2] if len(parts) > 2 else "unknown"
                        
                        if state == "open":
                            ports.append({
                                "port": port_num,
                                "protocol": protocol,
                                "state": state,
                                "service": service
                            })
                    except (ValueError, IndexError):
                        continue
        
        return {"ports": ports, "count": len(ports)}
    
    @staticmethod
    def parse_sqlmap_output(output: str) -> Dict:
        """Parse sqlmap output for vulnerabilities"""
        vulnerabilities = []
        
        if "vulnerable" in output.lower() or "injectable" in output.lower():
            # Extract parameter info
            for line in output.split('\n'):
                if 'injectable' in line.lower() or 'vulnerable' in line.lower():
                    vulnerabilities.append({
                        "type": "SQL Injection",
                        "found": True,
                        "detail": line.strip()
                    })
        
        return {
            "vulnerable": len(vulnerabilities) > 0,
            "vulnerabilities": vulnerabilities
        }
    
    @staticmethod
    def parse_nikto_output(output: str) -> Dict:
        """Parse nikto output for web vulnerabilities"""
        vulnerabilities = []
        
        for line in output.split('\n'):
            line = line.strip()
            if line.startswith('+') and not line.startswith('+ Target IP'):
                # Extract vulnerability
                vulns = line.split('|')
                if len(vulns) >= 2:
                    vulnerabilities.append({
                        "finding": vulns[0].replace('+', '').strip(),
                        "detail": vulns[1].strip() if len(vulns) > 1 else ""
                    })
        
        return {
            "findings": vulnerabilities,
            "count": len(vulnerabilities)
        }

class AuditLog:
    """Log all tool executions for audit trail"""
    
    def __init__(self, log_file: str = "logs/mcp_audit.log"):
        self.log_file = log_file
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    def log_execution(self, tool: str, target: str, status: str, result: Dict = None):
        """Log tool execution"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "tool": tool,
            "target": target,
            "status": status,
            "result": result
        }
        
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(entry) + '\n')
        
        logger.info(f"Logged: {tool} on {target} - {status}")
    
    def log_scope_violation(self, tool: str, target: str):
        """Log scope violation attempt"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event": "scope_violation",
            "tool": tool,
            "target": target
        }
        
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(entry) + '\n')
        
        logger.warning(f"SCOPE VIOLATION: {tool} tried to scan {target}")

class RateLimiter:
    """Simple rate limiting for tool execution"""
    
    def __init__(self, max_requests_per_second: float = 5):
        self.max_requests_per_second = max_requests_per_second
        self.last_request_time = 0
    
    def acquire(self):
        """Wait if necessary to respect rate limit"""
        import time
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        min_time_between = 1.0 / self.max_requests_per_second
        
        if time_since_last < min_time_between:
            sleep_time = min_time_between - time_since_last
            logger.debug(f"Rate limiting: sleeping {sleep_time:.3f}s")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
