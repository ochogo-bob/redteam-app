#!/usr/bin/env python3
"""
MCP Wrapper for sqlmap - Safe SQL injection testing
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import subprocess
import tempfile
import os
import logging

app = FastAPI(title="SQLMap MCP Wrapper", version="1.0.0")
logger = logging.getLogger(__name__)

class SQLMapRequest(BaseModel):
    url: str
    method: Optional[str] = "GET"
    data: Optional[str] = None
    cookie: Optional[str] = None
    level: Optional[int] = 1
    risk: Optional[int] = 1

class SQLMapResult(BaseModel):
    url: str
    vulnerable: bool
    vulnerabilities: List[dict]
    dbms: Optional[str] = None
    raw_output: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "sqlmap-mcp"}

@app.post("/scan")
async def scan_sql_injection(request: SQLMapRequest):
    """
    Execute sqlmap scan for SQL injection vulnerabilities
    """
    # Validate target URL is in scope
    if not is_url_allowed(request.url):
        raise HTTPException(status_code=403, detail="URL not in scope")
    
    # Create temp file for output
    with tempfile.NamedTemporaryFile(mode='w+', suffix='.txt', delete=False) as tmp:
        output_file = tmp.name
    
    try:
        # Build sqlmap command - safe mode with no destructive options
        cmd = [
            "sqlmap",
            "-u", request.url,
            f"--level={request.level}",
            f"--risk={request.risk}",
            "--batch",
            "--output-dir", os.path.dirname(output_file),
            "--flush-session"
        ]
        
        if request.method == "POST" and request.data:
            cmd.extend(["--data", request.data])
        
        if request.cookie:
            cmd.extend(["--cookie", request.cookie])
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        # Parse results
        vulnerabilities = parse_sqlmap_output(result.stdout)
        
        # Determine if vulnerable
        vulnerable = any(v.get('found', False) for v in vulnerabilities)
        
        return SQLMapResult(
            url=request.url,
            vulnerable=vulnerable,
            vulnerabilities=vulnerabilities,
            dbms=extract_dbms(result.stdout),
            raw_output=result.stdout
        )
        
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Scan timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(output_file):
            os.unlink(output_file)

def is_url_allowed(url: str) -> bool:
    """Validate URL is within scope"""
    allowed_domains = ["example.com", "test.com"]
    return any(domain in url for domain in allowed_domains)

def parse_sqlmap_output(output: str) -> List[dict]:
    """Parse sqlmap output for vulnerabilities"""
    vulnerabilities = []
    if "vulnerable" in output.lower():
        vulnerabilities.append({
            "type": "SQL Injection",
            "found": True,
            "details": "Parameter appears vulnerable"
        })
    return vulnerabilities

def extract_dbms(output: str) -> str:
    """Extract DBMS information from output"""
    if "MySQL" in output:
        return "MySQL"
    elif "PostgreSQL" in output:
        return "PostgreSQL"
    return "Unknown"

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8002)
