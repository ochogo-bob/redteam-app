#!/usr/bin/env python3
"""
MCP Wrapper for sqlmap - Safe SQL injection testing
Enhanced with scope validation, rate limiting, and audit logging
"""

import yaml
from typing import Optional, List, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging
import time
import tempfile
import os
from mcp_utils import ScopeValidator, ToolExecutor, OutputParser, AuditLog, RateLimiter

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

scope_config = config['scope']
scope_validator = ScopeValidator(
    allowed=scope_config.get('allowed_targets', []),
    disallowed=scope_config.get('disallowed_targets', [])
)
audit_log = AuditLog("logs/sqlmap_audit.log")
rate_limiter = RateLimiter(config['safety']['rate_limit_requests_per_second'])

app = FastAPI(title="SQLMap MCP Wrapper", version="1.1.0")
logger = logging.getLogger(__name__)

class SQLMapRequest(BaseModel):
    url: str
    method: Optional[str] = "GET"
    data: Optional[str] = None
    cookie: Optional[str] = None
    level: Optional[int] = 1
    risk: Optional[int] = 1
    timeout: Optional[int] = 300

class SQLMapResult(BaseModel):
    url: str
    vulnerable: bool
    vulnerabilities: List[dict]
    dbms: Optional[str] = None
    status: str
    timestamp: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "sqlmap-mcp", "version": "1.1.0"}

@app.post("/scan")
async def scan_sql_injection(request: SQLMapRequest):
    """
    Execute sqlmap scan for SQL injection vulnerabilities
    Read-only mode by default (no --os-shell, --os-cmd, or data modification)
    """
    rate_limiter.acquire()
    
    # Extract domain from URL for scope validation
    from urllib.parse import urlparse
    parsed = urlparse(request.url)
    domain = parsed.netloc or parsed.path
    
    if not scope_validator.is_domain_allowed(domain):
        audit_log.log_scope_violation("sqlmap", request.url)
        raise HTTPException(
            status_code=403,
            detail=f"URL domain {domain} not in authorized scope"
        )
    
    start_time = time.time()
    
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            # Build sqlmap command - SAFE MODE (no destructive options)
            cmd = [
                "sqlmap",
                "-u", request.url,
                f"--level={request.level}",
                f"--risk={request.risk}",
                "--batch",  # Non-interactive
                "--output-dir", tmpdir,
                "--flush-session",
                "--disable-precon"  # Skip preconnect
            ]
            
            # Add method if POST
            if request.method == "POST" and request.data:
                cmd.extend(["--data", request.data])
            
            # Add cookie if provided
            if request.cookie:
                cmd.extend(["--cookie", request.cookie])
            
            # NEVER add destructive options
            # NO --os-shell, --os-cmd, --file-read, etc.
            
            return_code, stdout, stderr = ToolExecutor.run_tool(cmd, timeout=request.timeout)
            
            # Parse results
            parsed_results = OutputParser.parse_sqlmap_output(stdout)
            
            scan_duration = time.time() - start_time
            result = {
                "url": request.url,
                "vulnerable": parsed_results['vulnerable'],
                "vulnerabilities": parsed_results['vulnerabilities'],
                "status": "completed",
                "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                "scan_duration": scan_duration
            }
            
            audit_log.log_execution(
                "sqlmap",
                request.url,
                "success",
                {
                    "vulnerable": parsed_results['vulnerable'],
                    "count": len(parsed_results['vulnerabilities']),
                    "duration": scan_duration
                }
            )
            
            return result
            
        except Exception as e:
            audit_log.log_execution("sqlmap", request.url, "error", {"error": str(e)})
            raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info")
