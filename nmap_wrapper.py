#!/usr/bin/env python3
"""
MCP Wrapper for nmap - Provides a safe API for network scanning
"""

import subprocess
import json
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging

app = FastAPI(title="Nmap MCP Wrapper", version="1.0.0")
logger = logging.getLogger(__name__)

class ScanRequest(BaseModel):
    target: str
    ports: Optional[str] = "1-1000"
    scan_type: Optional[str] = "syn"  # syn, tcp, udp
    timeout: Optional[int] = 60

class ScanResult(BaseModel):
    target: str
    open_ports: List[Dict]
    scan_duration: float
    raw_output: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "nmap-mcp"}

@app.post("/scan")
async def scan_target(request: ScanRequest):
    """
    Execute a safe nmap scan against the target
    """
    # Safety validation
    if not is_target_allowed(request.target):
        raise HTTPException(status_code=403, detail="Target not in scope")
    
    # Build nmap command
    cmd = ["nmap", "-sS", "-p", request.ports, request.target]
    
    if request.scan_type == "tcp":
        cmd = ["nmap", "-sT", "-p", request.ports, request.target]
    elif request.scan_type == "udp":
        cmd = ["nmap", "-sU", "-p", request.ports, request.target]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=request.timeout
        )
        
        # Parse nmap output
        open_ports = parse_nmap_output(result.stdout)
        
        return ScanResult(
            target=request.target,
            open_ports=open_ports,
            scan_duration=0.0,
            raw_output=result.stdout
        )
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Scan timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def is_target_allowed(target: str) -> bool:
    """Check if target is within allowed scope"""
    allowed = [
        "192.168.1",
        "10.0.0",
        "example.com"
    ]
    return any(target.startswith(prefix) for prefix in allowed)

def parse_nmap_output(output: str) -> List[Dict]:
    """Parse nmap output to extract open ports"""
    ports = []
    for line in output.split('\n'):
        if '/tcp' in line and 'open' in line:
            parts = line.split()
            port = parts[0].split('/')[0]
            service = parts[2] if len(parts) > 2 else "unknown"
            ports.append({"port": int(port), "service": service})
    return ports

if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0", port=8001)
