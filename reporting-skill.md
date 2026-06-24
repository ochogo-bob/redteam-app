# Reporting & Artifact Generation Skill

**Agent**: @orchestrator (with reporting module)  
**Input**: Findings from all agents (recon, vuln-scan, exploit-dev)  
**Output**: Comprehensive human-readable markdown artifact report  
**Safety Level**: Low (read-only compilation)

---

## Report Structure

### 1. Executive Summary
```markdown
# Red Team Assessment Report

**Engagement ID**: eng_20240101_120000  
**Target(s)**: 192.168.1.100, 192.168.1.101  
**Assessment Date**: 2024-01-01  
**Engagement Status**: Completed  

## Overview
Brief summary of assessment scope, findings, and key recommendations.
```

### 2. Scope & Methodology
```markdown
## Scope
- **Targets**: List of assessed systems
- **Authorized Duration**: Start and end dates
- **Assessment Type**: Full security assessment, web application, infrastructure, etc.
- **Out of Scope**: Systems and techniques NOT included

## Methodology
- Reconnaissance (nmap, whois, OSINT)
- Vulnerability Assessment (sqlmap, nikto, service scanning)
- Exploitation & Impact Analysis (PoC generation, privilege escalation potential)
- Remediation Guidance (patching, hardening, detection)
```

### 3. Findings Summary

```markdown
## Executive Findings Summary

| Severity | Count | Examples |
|----------|-------|----------|
| Critical | 2 | RCE in Apache, SQL Injection in auth form |
| High | 5 | Weak SSH config, outdated packages |
| Medium | 8 | Unencrypted protocols, missing headers |
| Low | 12 | Banner disclosure, debug modes enabled |

**Total Findings**: 27  
**Risk Score**: 8.5/10 (High Risk)  
**Recommended Action**: Immediate remediation required
```

### 4. Detailed Findings

For each finding:

```markdown
### Finding 1: Remote Code Execution in Apache

**ID**: CVE-2021-1234  
**Severity**: CRITICAL ⚠️  
**Affected System**: 192.168.1.100  
**Service**: Apache HTTP Server 2.4.6 (port 80)  
**CVSS Score**: 9.8  

#### Description
The Apache mod_http2 module contains a vulnerability in HTTP/2 stream reset handling...

#### Affected Versions
- Apache 2.4.0 through 2.4.46
- Current system: 2.4.6 (VULNERABLE)

#### Exploitation Vector
1. Unauthenticated network attacker
2. Send specially crafted HTTP/2 SETTINGS frame
3. Trigger vulnerable code path in stream reset logic
4. Achieve arbitrary code execution as 'apache' user

#### Proof of Concept
- **Status**: Confirmed vulnerable
- **PoC Available**: Yes (educational, non-weaponized)
- **Difficulty**: Low
- **Exploitation Time**: < 1 minute

#### Impact
- Complete compromise of web server
- Potential lateral movement to internal systems
- Data exfiltration capability
- Service disruption

#### Remediation
**Immediate (Priority 1)**:
1. Upgrade Apache to 2.4.47 or later
   ```bash
   yum update httpd
   systemctl restart httpd
   ```
2. Verify patch:
   ```bash
   httpd -v
   # Expected: Apache/2.4.47 or higher
   ```

**Short-term (Priority 2)**:
1. Deploy WAF rules to detect malformed HTTP/2 frames
2. Monitor Apache error logs for suspicious activity
3. Implement request logging and alerting

**Long-term (Priority 3)**:
1. Automated patch management system
2. Security scanning in CI/CD pipeline
3. Regular vulnerability assessments

#### Detection
- IDS Signature: CVE-2021-1234 exploitation attempts
- Log Pattern: HTTP/2 protocol violations in Apache error_log
- Network Detection: Malformed SETTINGS/RESET frames

---
```

### 5. System-by-System Assessment

```markdown
## System Assessment: 192.168.1.100

**Hostname**: target-web-server  
**OS**: CentOS 7 (Linux 3.10.0)  
**Services Identified**: 5

### Service Inventory
| Port | Service | Version | Status |
|------|---------|---------|--------|
| 22 | SSH | OpenSSH 7.4 | Vulnerable |
| 80 | HTTP | Apache 2.4.6 | Critical |
| 443 | HTTPS | Apache 2.4.6 | Critical |
| 3306 | MySQL | 5.7.29 | Vulnerable |
| 5432 | PostgreSQL | 10.14 | Patched |

### Vulnerabilities
- Critical: 2 (RCE in Apache)
- High: 3 (SQL Injection, weak SSH)
- Medium: 4
- Low: 7

### Overall Risk: HIGH ⚠️
```

### 6. Vulnerability Matrix

```markdown
## Vulnerability Matrix

### By Service
```
Apache (HTTP)
  ├─ CVE-2021-1234 [CRITICAL]
  │  └─ RCE via HTTP/2 stream reset
  ├─ CVE-2018-1312 [HIGH]
  │  └─ Information Disclosure
  └─ Missing Security Headers [MEDIUM]

OpenSSH
  ├─ CVE-2016-10009 [HIGH]
  │  └─ Authentication Bypass
  └─ Weak Key Exchange Algorithms [MEDIUM]

MySQL
  ├─ CVE-2021-2123 [HIGH]
  │  └─ SQL Injection in schema
  └─ Default Credentials [CRITICAL]
```

### By Attack Path
```
1. Initial Access
   └─ Apache RCE (CVE-2021-1234) → Code Execution as 'apache' user

2. Privilege Escalation
   ├─ OpenSSH Auth Bypass (CVE-2016-10009) → SSH as root
   └─ Local Privilege Escalation → System compromise

3. Data Exfiltration
   └─ MySQL Default Credentials → Full database access
```

### 6. Risk & Impact Analysis

```markdown
## Risk Scoring

### Impact Level: CRITICAL

**Confidentiality**: HIGH - Attacker can read all data  
**Integrity**: HIGH - Attacker can modify data  
**Availability**: HIGH - Attacker can destroy/disrupt systems  

### Exploitability: HIGH

- No authentication required
- No user interaction needed
- Low technical skill required
- Widely known vulnerability
- Public exploits available

### Overall Risk: 8.5/10 (HIGH RISK)
**Recommendation**: Immediate remediation required
```

### 7. Recommendations & Remediation Plan

```markdown
## Remediation Roadmap

### Phase 1: Emergency (0-24 hours)
- [ ] Patch Apache to 2.4.47+
- [ ] Restart web server and verify functionality
- [ ] Review access logs for exploitation attempts
- [ ] Enable emergency monitoring

### Phase 2: Short-term (1-7 days)
- [ ] Deploy WAF rules for HTTP/2 attack detection
- [ ] Patch OpenSSH to latest version
- [ ] Enable SSH key-based authentication only
- [ ] Change MySQL default credentials
- [ ] Implement security headers (HSTS, CSP, X-Frame-Options)

### Phase 3: Medium-term (1-4 weeks)
- [ ] Implement automated patch management
- [ ] Deploy host-based intrusion detection
- [ ] Security code review for custom applications
- [ ] Network segmentation improvements
- [ ] Regular vulnerability scanning

### Phase 4: Long-term (ongoing)
- [ ] Security awareness training
- [ ] Incident response procedures
- [ ] Penetration testing program
- [ ] Security architecture review
```

### 8. Compliance & Standards

```markdown
## Standards Compliance

| Standard | Finding | Impact |
|----------|---------|--------|
| OWASP Top 10 | A01: Injection (SQL) | Non-compliant |
| CIS Benchmark | 2.3.1: SSH Hardening | Non-compliant |
| PCI DSS | 6.5.1: Injection | Non-compliant |
| NIST Cybersecurity Framework | ID.RA-2: Risk Assessment | Insufficient |
| ISO 27001 | 14.2.1: Change Management | Non-compliant |
```

---

## Report Generation Workflow

### Input Collection
```python
# Collect all findings from sub-agents
findings = {
    'recon_results': [...],
    'vulnerabilities': [...],
    'exploit_research': [...],
    'metadata': {
        'engagement_id': '...',
        'duration': '...',
        'timestamp': '...'
    }
}
```

### Report Compilation
```
1. Generate executive summary from vulnerability counts
2. Sort findings by severity (critical → low)
3. Build system-by-system assessment
4. Create vulnerability dependency graph
5. Calculate risk scores
6. Develop remediation timeline
7. Compile references and appendices
```

### Output Format

**Primary Output**: `reports/engagement_[ID]_report.md`
```
engagement_20240101_120000_report.md
```

**Supplementary Artifacts**:
```
├── findings.json          # Structured vulnerability data
├── remediation_plan.md    # Detailed remediation steps
├── audit_trail.log        # Complete audit of all actions
├── scan_results/
│   ├── nmap_output.txt
│   ├── sqlmap_findings.json
│   └── nikto_report.html
```

### Success Criteria

✅ Report is human-readable and actionable  
✅ All findings are verifiable and documented  
✅ Remediation guidance is specific and timely  
✅ Risk scores reflect actual threat  
✅ Compliance gaps are clearly identified  
✅ Report meets industry standards (CVSS, CWE, OWASP)  
✅ Complete audit trail available  
✅ All sensitive data is marked and handled appropriately  

