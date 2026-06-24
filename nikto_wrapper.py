#!/usr/bin/env python3
"""
MCP Wrapper for nikto - Web server vulnerability scanning
Enhanced with scope validation and structured output
"""

import yaml
from typing import Optional, List, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging
import time
from mcp_utils import ScopeValidator, ToolExecutor, OutputParser, AuditLog, RateLimiter
from urllib.parse import urlparse

# Load configuration
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

scope_config = config['scope']
scope_validator = ScopeValidator(
    allowed=scope_config.get('allowed_targets', []),
    disallowed=scope_config.get('disallowed_targets', [])
)
audit_log = AuditLog("logs/nikto_audit.log")
rate_limiter = RateLimiter(config['safety']['rate_limit_requests_per_second'])

app = FastAPI(title="Nikto MCP Wrapper", version="1.1.0")
logger = logging.getLogger(__name__)

class NiktoRequest(BaseModel):
    url: str
    plugins: Optional[str] = "all"  # Nikto plugins to use
    tuning: Optional[str] = "2"  # 1-9 scan intensity
    timeout: Optional[int] = 300
    ssl: Optional[bool] = False

class NiktoResult(BaseModel):
    url: str
    findings: List[Dict]
    severity_count: Dict[str, int]
    status: str
    timestamp: str
    scan_duration: float

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "nikto-mcp", "version": "1.1.0"}

@app.post("/scan")
async def scan_web_server(request: NiktoRequest):
    """
    Execute nikto web server vulnerability scan
    Non-destructive web scanning
    """
    rate_limiter.acquire()
    
    # Extract domain from URL for scope validation
    parsed = urlparse(request.url)
    domain = parsed.netloc or parsed.path
    
    if not scope_validator.is_domain_allowed(domain):
        audit_log.log_scope_violation("nikto", request.url)
        raise HTTPException(
            status_code=403,
            detail=f"URL domain {domain} not in authorized scope"
        )
    
    start_time = time.time()
    
    try:
        # Build nikto command
        cmd = [
            "nikto",
            "-host", request.url,
            "-tuning", request.tuning,
            "-Plugins", request.plugins,
            "-output", "-",  # Output to stdout
            "-no_ssl_check"  # Don't validate SSL certs (for lab environments)
        ]
        
        # Add SSL flag if needed
        if request.ssl:
            cmd.append("-ssl")
        
        return_code, stdout, stderr = ToolExecutor.run_tool(cmd, timeout=request.timeout)
        
        # Parse nikto output
        parsed_results = OutputParser.parse_nikto_output(stdout)
        
        # Count findings by severity (if available)
        severity_count = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        scan_duration = time.time() - start_time
        
        result = {
            "url": request.url,
            "findings": parsed_results['findings'],
            "severity_count": severity_count,
            "status": "completed",
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            "scan_duration": scan_duration
        }
        
        audit_log.log_execution(
            "nikto",
            request.url,
            "success",
            {
                "findings": len(parsed_results['findings']),
                "duration": scan_duration
            }
        )
        
        return result
        
    except Exception as e:
        audit_log.log_execution("nikto", request.url, "error", {"error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8004, log_level="info")
