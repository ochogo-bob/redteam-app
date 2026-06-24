#!/usr/bin/env python3
"""
MCP Wrapper for whois - OSINT and domain/IP information gathering
Enhanced with scope validation and structured output
"""

import yaml
from typing import Optional, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging
import time
from mcp_utils import ScopeValidator, ToolExecutor, AuditLog, RateLimiter

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

scope_config = config['scope']
scope_validator = ScopeValidator(
    allowed=scope_config.get('allowed_targets', []),
    disallowed=scope_config.get('disallowed_targets', [])
)
audit_log = AuditLog("logs/whois_audit.log")
rate_limiter = RateLimiter(config['safety']['rate_limit_requests_per_second'])

app = FastAPI(title="Whois MCP Wrapper", version="1.1.0")
logger = logging.getLogger(__name__)

class WhoisRequest(BaseModel):
    target: str  # IP or domain
    timeout: Optional[int] = 30

class WhoisResult(BaseModel):
    target: str
    type: str  # "ip" or "domain"
    registrar: Optional[str] = None
    registrant: Optional[str] = None
    created_date: Optional[str] = None
    updated_date: Optional[str] = None
    expiry_date: Optional[str] = None
    nameservers: Optional[list] = None
    status: str
    timestamp: str
    raw_output: Optional[str] = None

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "whois-mcp", "version": "1.1.0"}

@app.post("/lookup")
async def whois_lookup(request: WhoisRequest):
    """
    Perform whois lookup for domain or IP
    OSINT operation - no approval required
    """
    rate_limiter.acquire()
    
    # Scope validation
    if not scope_validator.is_ip_allowed(request.target) and not scope_validator.is_domain_allowed(request.target):
        audit_log.log_scope_violation("whois", request.target)
        raise HTTPException(
            status_code=403,
            detail=f"Target {request.target} not in authorized scope"
        )
    
    start_time = time.time()
    
    try:
        # Determine if target is IP or domain
        target_type = "ip" if is_ip_address(request.target) else "domain"
        
        # Build whois command
        cmd = ["whois", request.target]
        
        return_code, stdout, stderr = ToolExecutor.run_tool(cmd, timeout=request.timeout)
        
        if return_code != 0:
            audit_log.log_execution("whois", request.target, "failed", {"error": stderr})
            # Don't fail - whois might return non-zero but still have output
        
        # Parse whois output
        parsed = parse_whois_output(stdout, target_type)
        
        scan_duration = time.time() - start_time
        
        result = {
            "target": request.target,
            "type": target_type,
            "registrar": parsed.get('registrar'),
            "registrant": parsed.get('registrant'),
            "created_date": parsed.get('created_date'),
            "updated_date": parsed.get('updated_date'),
            "expiry_date": parsed.get('expiry_date'),
            "nameservers": parsed.get('nameservers'),
            "status": "completed",
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            "scan_duration": scan_duration
        }
        
        audit_log.log_execution(
            "whois",
            request.target,
            "success",
            {"type": target_type, "duration": scan_duration}
        )
        
        return result
        
    except Exception as e:
        audit_log.log_execution("whois", request.target, "error", {"error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))

def is_ip_address(target: str) -> bool:
    """Check if target is an IP address"""
    import ipaddress
    try:
        ipaddress.ip_address(target)
        return True
    except ValueError:
        return False

def parse_whois_output(output: str, target_type: str) -> Dict:
    """Parse whois output into structured format"""
    parsed = {}
    
    for line in output.split('\n'):
        line = line.strip()
        if not line or line.startswith('%'):
            continue
        
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()
            
            if 'registrar' in key:
                parsed['registrar'] = value
            elif 'registrant' in key or 'owner' in key:
                parsed['registrant'] = value
            elif 'created' in key:
                parsed['created_date'] = value
            elif 'updated' in key or 'changed' in key:
                parsed['updated_date'] = value
            elif 'expir' in key or 'expire' in key:
                parsed['expiry_date'] = value
            elif 'nameserver' in key or 'name server' in key:
                if 'nameservers' not in parsed:
                    parsed['nameservers'] = []
                parsed['nameservers'].append(value)
    
    return parsed

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8003, log_level="info")
