# API Reference - Red Team Application MCP Servers

## Overview
This document describes all available API endpoints for the four MCP (Model Context Protocol) servers.

## Base URLs
- **Nmap Server**: `http://localhost:8001`
- **SQLMap Server**: `http://localhost:8002`
- **Whois Server**: `http://localhost:8003`
- **Nikto Server**: `http://localhost:8004`

## Common Response Format

All successful responses return HTTP 200 with JSON:
```json
{
  "status": "success",
  "data": { /* endpoint-specific data */ },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

Error responses:
```json
{
  "status": "error",
  "error": "Error message",
  "code": "ERROR_CODE",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Common HTTP Status Codes
- **200**: Success
- **400**: Bad Request (invalid parameters)
- **403**: Forbidden (target out of scope)
- **408**: Timeout (scan took too long)
- **500**: Internal Server Error
- **503**: Service Unavailable

---

## 1. Nmap Server (Port 8001)

Performs network reconnaissance and port scanning.

### POST /scan

Scan target for open ports and services.

**Request:**
```json
{
  "target": "192.168.1.100",
  "ports": "1-1000",
  "scan_type": "syn",
  "timeout": 60,
  "aggressive": false
}
```

**Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| target | string | Yes | - | Target IP, hostname, or CIDR (e.g., "192.168.1.0/24") |
| ports | string | No | "1-1000" | Port range (e.g., "22,80,443" or "1-65535") |
| scan_type | string | No | "syn" | "syn", "tcp", "udp", or "ping" |
| timeout | integer | No | 60 | Max seconds per port (1-300) |
| aggressive | boolean | No | false | Enable OS detection and service version (slower) |

**Response:**
```json
{
  "target": "192.168.1.100",
  "scan_type": "syn",
  "open_ports": [
    {
      "port": 22,
      "service": "ssh",
      "state": "open"
    },
    {
      "port": 80,
      "service": "http",
      "state": "open"
    }
  ],
  "scan_duration_seconds": 15.3,
  "raw_output": "..."
}
```

**Error Examples:**
```json
// Out of scope
{
  "status": "error",
  "code": "SCOPE_VIOLATION",
  "error": "Target 192.168.2.1 not in allowed scope"
}

// Invalid CIDR
{
  "status": "error",
  "code": "INVALID_TARGET",
  "error": "Invalid CIDR notation: 192.168.1.0/33"
}

// Timeout
{
  "status": "error",
  "code": "TIMEOUT",
  "error": "Scan exceeded 60 second timeout"
}
```

### GET /docs

Interactive API documentation (Swagger UI).

---

## 2. SQLMap Server (Port 8002)

Tests for SQL injection vulnerabilities.

### POST /scan

Scan URL for SQL injection vulnerabilities.

**Request:**
```json
{
  "url": "http://192.168.1.100/search.php",
  "method": "GET",
  "data": null,
  "cookie": null,
  "level": 1,
  "risk": 1,
  "timeout": 300
}
```

**Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| url | string | Yes | - | Target URL to scan |
| method | string | No | "GET" | HTTP method ("GET", "POST", "PUT") |
| data | string | No | null | POST/PUT data (e.g., "username=admin&password=x") |
| cookie | string | No | null | HTTP Cookie header value |
| level | integer | No | 1 | Scan depth (1=quick, 5=thorough) |
| risk | integer | No | 1 | Risk level (1=safe, 3=risky) |
| timeout | integer | No | 300 | Max seconds (1-900) |

**Response:**
```json
{
  "url": "http://192.168.1.100/search.php",
  "vulnerable": true,
  "vulnerabilities": [
    {
      "parameter": "id",
      "type": "UNION query",
      "dbms": "MySQL",
      "payload": "1' UNION SELECT ...",
      "severity": "high"
    }
  ],
  "dbms": "MySQL",
  "tables_found": ["users", "products"],
  "scan_duration_seconds": 120.5,
  "raw_output": "..."
}
```

**Scan Safety:**
- Default level/risk are conservative (1/1)
- Destructive flags explicitly disabled:
  - `--os-shell` ❌ Not allowed
  - `--os-cmd` ❌ Not allowed
  - `--file-read` ❌ Not allowed
  - `--file-write` ❌ Not allowed
- All scans are read-only
- Database data never extracted without approval

**Error Examples:**
```json
// URL out of scope
{
  "status": "error",
  "code": "SCOPE_VIOLATION",
  "error": "Domain 'badsite.com' not in allowed targets"
}

// Invalid parameters
{
  "status": "error",
  "code": "INVALID_PARAMS",
  "error": "level must be between 1 and 5"
}
```

### GET /docs

Interactive API documentation.

---

## 3. Whois Server (Port 8003)

OSINT lookups for IPs and domains.

### POST /lookup

Perform whois lookup on IP or domain.

**Request:**
```json
{
  "target": "192.168.1.100",
  "verbose": false
}
```

**Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| target | string | Yes | - | IP address or domain name |
| verbose | boolean | No | false | Include all metadata |

**Response (IP):**
```json
{
  "target": "192.168.1.100",
  "type": "ip",
  "registrar": "RIPE NCC",
  "country": "NL",
  "isp": "ISP Name",
  "organization": "Org Name",
  "asn": "AS12345",
  "first_seen": "2020-01-15",
  "raw_output": "..."
}
```

**Response (Domain):**
```json
{
  "target": "example.com",
  "type": "domain",
  "registrar": "Namecheap, Inc.",
  "registered": "2010-03-15",
  "expires": "2025-03-15",
  "registrant": "Redacted (Privacy Protection)",
  "nameservers": ["ns1.example.com", "ns2.example.com"],
  "status": "clientTransferProhibited",
  "raw_output": "..."
}
```

### POST /reverse-lookup

Reverse DNS lookup.

**Request:**
```json
{
  "ip": "192.168.1.100"
}
```

**Response:**
```json
{
  "ip": "192.168.1.100",
  "hostnames": ["host1.local", "host2.local"],
  "raw_output": "..."
}
```

### GET /docs

Interactive API documentation.

---

## 4. Nikto Server (Port 8004)

Web server vulnerability scanning.

### POST /scan

Scan web server for vulnerabilities.

**Request:**
```json
{
  "target": "http://192.168.1.100",
  "port": 80,
  "ssl": false,
  "plugins": "all",
  "timeout": 300
}
```

**Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| target | string | Yes | - | Target hostname or IP |
| port | integer | No | 80 | Port number (1-65535) |
| ssl | boolean | No | false | Use HTTPS |
| plugins | string | No | "all" | Plugin set: "all", "default", "safe" |
| timeout | integer | No | 300 | Max seconds (1-900) |

**Response:**
```json
{
  "target": "192.168.1.100:80",
  "vulnerable": true,
  "findings": [
    {
      "description": "Server may leak inodes via ETags",
      "severity": "medium",
      "uri": "/",
      "method": "HEAD"
    },
    {
      "description": "Apache server running (outdated version)",
      "severity": "medium",
      "uri": "/"
    }
  ],
  "server_info": "Apache/2.4.1",
  "x_powered_by": "PHP/5.3.8",
  "scan_duration_seconds": 45.2,
  "raw_output": "..."
}
```

**Finding Severity Levels:**
- **critical**: Immediate exploitation risk
- **high**: Serious vulnerability
- **medium**: Should be addressed
- **low**: Best practice improvement
- **info**: Informational only

### GET /docs

Interactive API documentation.

---

## Orchestrator API

The main orchestrator coordinates agents and tools.

### POST /engagement

Start a new red team engagement.

**Request:**
```json
{
  "name": "Network Recon",
  "targets": ["192.168.1.0/24"],
  "scope": {
    "allowed": ["192.168.1.0/24"],
    "disallowed": ["192.168.1.1"]
  }
}
```

**Response:**
```json
{
  "engagement_id": "eng_20240115_103000",
  "name": "Network Recon",
  "status": "planning",
  "targets": ["192.168.1.0/24"],
  "created_at": "2024-01-15T10:30:00Z"
}
```

### POST /engagement/{id}/execute

Execute an engagement (runs all tasks).

**Request:**
```json
{
  "auto_approve": false
}
```

**Response:**
```json
{
  "engagement_id": "eng_20240115_103000",
  "status": "completed",
  "tasks": [
    {
      "id": "recon_192.168.1.100",
      "type": "recon",
      "status": "completed",
      "result": { /* recon results */ }
    }
  ],
  "report": "# Engagement Report\n..."
}
```

### GET /engagement/{id}

Get engagement details.

**Response:**
```json
{
  "engagement_id": "eng_20240115_103000",
  "name": "Network Recon",
  "status": "running",
  "progress": 0.5,
  "tasks": [ /* task list */ ]
}
```

### GET /audit/events

Get audit trail events.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| since | string | ISO 8601 timestamp (e.g., "2024-01-15T10:00:00Z") |
| type | string | Filter by event type (e.g., "recon", "vuln_scan") |
| agent | string | Filter by agent (e.g., "@recon", "@vuln-scanner") |
| limit | integer | Max results (default: 100) |

**Response:**
```json
{
  "events": [
    {
      "timestamp": "2024-01-15T10:30:05Z",
      "event_type": "recon",
      "agent": "@recon",
      "action": "port_scan",
      "target": "192.168.1.100",
      "result": "success"
    }
  ],
  "total": 42
}
```

### POST /approval/{id}/respond

Respond to approval request.

**Request:**
```json
{
  "approved": true,
  "reason": "Authorized testing"
}
```

**Response:**
```json
{
  "approval_id": "approval_123456",
  "status": "approved",
  "action": "exploitation",
  "target": "192.168.1.100",
  "timestamp": "2024-01-15T10:35:00Z"
}
```

---

## Error Handling

### Common Error Codes

| Code | HTTP | Meaning |
|------|------|---------|
| SCOPE_VIOLATION | 403 | Target not in allowed scope |
| INVALID_TARGET | 400 | Target format invalid |
| TIMEOUT | 408 | Scan exceeded time limit |
| TOOL_NOT_FOUND | 500 | Security tool not installed |
| INVALID_PARAMS | 400 | Request parameters invalid |
| RATE_LIMITED | 429 | Too many requests |
| APPROVAL_DENIED | 403 | Action requires approval (not given) |
| APPROVAL_TIMEOUT | 403 | Approval request timed out |

### Handling Errors in Clients

```python
import requests

try:
    response = requests.post(
        'http://localhost:8001/scan',
        json={'target': '192.168.1.100'},
        timeout=60
    )
    response.raise_for_status()
    data = response.json()
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 403:
        print("Scope violation - target not allowed")
    elif e.response.status_code == 408:
        print("Scan timed out")
except requests.exceptions.Timeout:
    print("Request timeout")
```

---

## Rate Limiting

All servers enforce rate limiting (default: 5 requests/second).

**Rate Limit Headers:**
```
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 4
X-RateLimit-Reset: 1705318203
```

If rate limited (429 Too Many Requests):
```json
{
  "status": "error",
  "code": "RATE_LIMITED",
  "error": "Rate limit exceeded. Retry after 1.2 seconds"
}
```

---

## Examples

### Example 1: Full Reconnaissance Workflow

```python
import requests
import json

BASE = "http://localhost:8001"

# 1. Scan target for open ports
nmap_response = requests.post(f"{BASE}/scan", json={
    "target": "192.168.1.100",
    "ports": "1-1000",
    "scan_type": "syn"
}).json()

open_ports = [p['port'] for p in nmap_response['open_ports']]
print(f"Found open ports: {open_ports}")

# 2. Perform OSINT on IP
whois_response = requests.post("http://localhost:8003/lookup", json={
    "target": "192.168.1.100"
}).json()

print(f"Organization: {whois_response.get('organization')}")
```

### Example 2: SQL Injection Testing (Read-Only)

```python
# Scan web app for SQL injection
sqlmap_response = requests.post("http://localhost:8002/scan", json={
    "url": "http://192.168.1.100/search.php",
    "level": 2,
    "risk": 1
}).json()

if sqlmap_response['vulnerable']:
    for vuln in sqlmap_response['vulnerabilities']:
        print(f"Found {vuln['type']} on {vuln['parameter']}")
else:
    print("No SQL injection found")
```

### Example 3: Web Server Scanning

```python
# Scan web server vulnerabilities
nikto_response = requests.post("http://localhost:8004/scan", json={
    "target": "192.168.1.100",
    "port": 80,
    "ssl": False
}).json()

for finding in nikto_response['findings']:
    print(f"[{finding['severity']}] {finding['description']}")
```

---

## Timeout Guidance

Recommended timeouts by operation:

| Operation | Typical Duration | Recommended Timeout |
|-----------|-----------------|-------------------|
| Port scan (1-1000) | 15-30s | 60s |
| Full port scan (1-65535) | 2-5min | 300s |
| SQLMap quick | 30-60s | 120s |
| SQLMap thorough | 2-5min | 600s |
| Whois lookup | 1-3s | 10s |
| Nikto scan | 30-90s | 180s |

---

## Version Information

- **API Version**: 1.0.0
- **Python Runtime**: 3.11+
- **FastAPI**: 0.104+
- **Last Updated**: 2024-01-15

For additional help, visit:
- Interactive docs: http://localhost:{PORT}/docs
- ReDoc: http://localhost:{PORT}/redoc
