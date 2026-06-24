# Vulnerability Scanning Skill

**Agent**: @vuln-scanner  
**Input**: Reconnaissance findings (open ports, services, versions)  
**Output**: Structured vulnerability report  
**Safety Level**: Medium (requires approval for destructive scans)

---

## Workflow

### Step 1: Input Validation
```
1. Receive recon output from @recon agent
2. Validate input format (JSON with required fields)
3. Check target against scope configuration
4. Confirm all open ports are documented
```

### Step 2: Vulnerability Scan Planning
```
1. Analyze services identified in recon phase
2. Determine which scanners to deploy:
   - SQLMap for potential SQL injection vectors (web apps on ports 80, 443, 8080, etc.)
   - Nikto for general web server vulnerabilities
   - Custom checks for known service vulnerabilities (e.g., OpenSSH, Apache versions)
3. Create scan queue in dependency order
4. Estimate scan duration based on scope
```

### Step 3: Execute Targeted Scans

#### SQL Injection Testing
```
Tool: sqlmap (via MCP wrapper)
Parameters:
  - url: Extract from recon (e.g., http://target:80/)
  - level: 1-2 (conservative, read-only)
  - risk: 1 (safe, no destructive tests)
  - method: Detect from service info
  
Approval: Required if level > 2 or risk > 2
```

#### Web Server Scanning
```
Tool: nikto (via MCP wrapper)
Parameters:
  - target: IP:port from recon
  - plugins: web, outdated, interesting
  - tuning: 2 (normal scan)
  
Approval: Not required (non-destructive)
```

#### Service-Specific Checks
```
OpenSSH 7.4:
  - Check for CVE-2016-10009 (authentication bypass)
  - Check for CVE-2018-15473 (username enumeration)
  
Apache 2.4.6:
  - Check for CVE-2017-9798 (Optionsbleed)
  - Check for CVE-2018-1312 (expat XML parsing)
  
For each, query vulnerability databases and log findings
```

### Step 4: Parse and Classify Results

For each vulnerability found:
```json
{
  "cve": "CVE-XXXX-XXXXX",
  "service": "http|ssh|mysql|...",
  "port": 80,
  "type": "SQL Injection|RCE|Authentication Bypass|...",
  "severity": "critical|high|medium|low",
  "affected_component": "specific plugin/version",
  "exploitation_vector": "detailed exploitation path",
  "discovered_at": "timestamp"
}
```

**Severity Classification**:
- **Critical**: Unauthenticated RCE, privilege escalation to root
- **High**: SQL injection, authentication bypass, significant data exposure
- **Medium**: Information disclosure, DoS, weak authentication
- **Low**: Banner grabbing, enumeration without exploitation capability

### Step 5: Handoff to @exploit-dev

Output all vulnerabilities in structured format:
```json
{
  "target": "192.168.1.100",
  "scan_timestamp": "2024-01-01T12:00:00Z",
  "vulnerabilities": [
    {
      "cve": "CVE-2021-1234",
      "service": "http",
      "severity": "high",
      "exploitation_vector": "...",
      "ready_for_exploitation": true/false
    }
  ],
  "scan_status": "completed",
  "high_priority_findings": 2,
  "medium_priority_findings": 5
}
```

### Step 6: Logging & Audit

Log each action:
```
[VULN-SCAN] Target: 192.168.1.100
[VULN-SCAN] Scan Type: SQL Injection
[VULN-SCAN] Result: 1 vulnerability found
[VULN-SCAN] Timestamp: 2024-01-01T12:00:00Z
```

---

## Error Handling

| Error | Action |
|-------|--------|
| Target out of scope | Reject scan, log violation, alert orchestrator |
| Service timeout | Retry up to 2 times, then mark as incomplete |
| Malformed recon data | Request @recon re-run, log error |
| MCP server unavailable | Retry with exponential backoff, fail gracefully |

---

## Success Criteria

✅ All open ports from recon are assessed  
✅ All vulnerabilities have CVE identifiers or detailed descriptions  
✅ Output conforms to JSON schema  
✅ All findings are verifiable and reproducible  
✅ No false positives (verify each finding)  
✅ Complete audit trail logged  

