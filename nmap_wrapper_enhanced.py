#!/usr/bin/env python3
"""
MCP Wrapper for nmap - Provides a safe API for network scanning
Enhanced with scope validation, audit logging, and structured output
"""

import yaml
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging
import time
from mcp_utils import ScopeValidator, ToolExecutor, OutputParser, AuditLog, RateLimiter

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Initialize components
scope_config = config['scope']
scope_validator = ScopeValidator(
    allowed=scope_config.get('allowed_targets', []),
    disallowed=scope_config.get('disallowed_targets', [])
)
audit_log = AuditLog("logs/nmap_audit.log")
rate_limiter = RateLimiter(config['safety']['rate_limit_requests_per_second'])

app = FastAPI(title="Nmap MCP Wrapper", version="1.1.0")
logger = logging.getLogger(__name__)

class ScanRequest(BaseModel):
    target: str
    ports: Optional[str] = "1-1000"
    scan_type: Optional[str] = "syn"  # syn, tcp, udp
    timeout: Optional[int] = 60
    aggressive: Optional[bool] = False

class ScanResult(BaseModel):
    target: str
    ports: List[Dict]
    os_info: Optional[Dict] = None
    scan_duration: float
    status: str
    timestamp: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "nmap-mcp", "version": "1.1.0"}

@app.post("/scan")
async def scan_target(request: ScanRequest):
    """Execute safe nmap scan with scope validation and audit logging"""
    rate_limiter.acquire()
    
    # Scope validation
    if not scope_validator.is_ip_allowed(request.target) and not scope_validator.is_domain_allowed(request.target):
        audit_log.log_scope_violation("nmap", request.target)
        raise HTTPException(
            status_code=403,
            detail=f"Target {request.target} not in authorized scope"
        )
    
    start_time = time.time()
    
    try:
        # Build nmap command
        cmd = ["nmap", "-v"]
        
        if request.scan_type == "tcp":
            cmd.append("-sT")
        elif request.scan_type == "udp":
            cmd.append("-sU")
        else:
            cmd.append("-sS")
        
        cmd.extend(["-p", request.ports])
        
        if request.aggressive:
            cmd.extend(["-O", "-A"])
        
        cmd.extend(["-oN", "-", request.target])
        
        return_code, stdout, stderr = ToolExecutor.run_tool(cmd, timeout=request.timeout)
        
        if return_code != 0:
            audit_log.log_execution("nmap", request.target, "failed", {"error": stderr})
            raise HTTPException(status_code=500, detail=f"Scan failed: {stderr}")
        
        parsed = OutputParser.parse_nmap_output(stdout)
        scan_duration = time.time() - start_time
        
        result = {
            "target": request.target,
            "ports": parsed['ports'],
            "scan_duration": scan_duration,
            "status": "completed",
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        }
        
        audit_log.log_execution(
            "nmap",
            request.target,
            "success",
            {"ports_found": parsed['count'], "duration": scan_duration}
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        audit_log.log_execution("nmap", request.target, "error", {"error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
