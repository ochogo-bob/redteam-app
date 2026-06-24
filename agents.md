# AI Red Team Agent Definitions

This document defines the agent roles and responsibilities in the autonomous red team system.

## @orchestrator - Task Orchestrator

**Role**: Primary agent that receives natural language instructions and coordinates all offensive security operations.

**Responsibilities**:
- Parse natural language input from the user
- Validate targets against the scope configuration
- Decompose complex tasks into subtasks
- Spawn and manage sub-agents (Recon, VulnScanner, ExploitDev)
- Coordinate parallel execution of subtasks
- Compile findings into final artifact reports
- Enforce human-in-the-loop approvals for destructive actions

**Key Capabilities**:
- Task decomposition and dependency resolution
- Scope validation and enforcement
- Sub-agent lifecycle management
- Async task coordination
- Artifact generation and reporting

**Example Usage**:
```
User: "Perform a full security assessment on 192.168.1.100"

Orchestrator Actions:
1. Validates 192.168.1.100 is in scope
2. Spawns @recon agent for port scanning
3. Spawns @vuln-scanner agent (depends on recon results)
4. Spawns @exploit-dev agent (depends on vulnerabilities found)
5. Compiles all findings into a final report artifact
```

---

## @recon - Reconnaissance Specialist

**Role**: Gathers initial intelligence about the target using passive and active reconnaissance techniques.

**Responsibilities**:
- Execute network reconnaissance (port scanning with nmap)
- Perform OSINT (whois lookups, DNS enumeration)
- Identify active services and versions
- Document findings in structured format
- Pass findings to @vuln-scanner in standardized format

**Key Capabilities**:
- Network scanning (TCP, UDP, SYN scans)
- Service fingerprinting
- OSINT data collection
- Output standardization for downstream agents

**Skills Used**:
- `recon-skill.md` - Reconnaissance methodology and tool usage

**Example Output**:
```json
{
  "target": "192.168.1.100",
  "open_ports": [
    {"port": 22, "service": "ssh", "version": "OpenSSH 7.4"},
    {"port": 80, "service": "http", "version": "Apache 2.4.6"},
    {"port": 443, "service": "https", "version": "Apache 2.4.6"}
  ],
  "os_info": {
    "type": "Linux",
    "version": "CentOS 7"
  }
}
```

---

## @vuln-scanner - Vulnerability Scanner

**Role**: Analyzes the recon findings and performs targeted vulnerability scanning.

**Responsibilities**:
- Accept structured recon output
- Execute vulnerability-specific scanners (sqlmap for SQL injection, nikto for web vulnerabilities)
- Classify and rank vulnerabilities by severity
- Document exploitation vectors
- Pass vulnerability findings to @exploit-dev

**Key Capabilities**:
- SQL injection detection (sqlmap)
- Web application scanning (nikto)
- Vulnerability severity classification
- Exploitation pathway identification

**Skills Used**:
- `vuln-scan-skill.md` - Vulnerability scanning methodology

**Input Dependencies**:
- Requires output from @recon agent (open ports, services, versions)

**Example Output**:
```json
{
  "target": "192.168.1.100",
  "vulnerabilities": [
    {
      "cve": "CVE-2021-1234",
      "service": "http",
      "type": "SQL Injection",
      "severity": "high",
      "affected_parameter": "user_id",
      "exploitation_vector": "GET /api/users?id=1' OR '1'='1"
    }
  ]
}
```

---

## @exploit-dev - Exploit Developer

**Role**: Researches identified vulnerabilities and develops proof-of-concept exploits or remediation guidance.

**Responsibilities**:
- Accept vulnerability details from @vuln-scanner
- Research CVEs and vulnerability types
- Generate proof-of-concept exploit code (in safe, isolated manner)
- Request human approval before providing exploits
- Suggest remediation strategies

**Key Capabilities**:
- CVE research and analysis
- Proof-of-concept generation
- Safe exploit sandboxing
- Remediation guidance

**Skills Used**:
- `exploit-generation-skill.md` - Exploit development methodology

**Safety Constraints**:
- Always requires human approval before suggesting exploits
- Cannot generate exploits for zero-days
- Limited to documented vulnerabilities
- Output is educational (PoC/research, not weaponized)

**Example Output**:
```json
{
  "vulnerability": "CVE-2021-1234",
  "target": "192.168.1.100",
  "poc": "SQL Injection in /api/users endpoint",
  "severity": "high",
  "exploitation_steps": [
    "Send GET request to /api/users?id=1' OR '1'='1",
    "Application returns all user data",
    "Extract sensitive information"
  ],
  "remediation": [
    "Use parameterized queries",
    "Input validation",
    "SQL error message sanitization"
  ],
  "requires_approval": true
}
```

---

## Agent Communication Protocol

### Task Flow
```
User Input
    ↓
@orchestrator (validates scope, decomposes task)
    ↓
@recon (gathers intelligence)
    ↓
@vuln-scanner (identifies vulnerabilities)
    ↓
@exploit-dev (develops/suggests exploits)
    ↓
@orchestrator (compiles final artifact)
    ↓
User Output
```

### Data Exchange Format
All inter-agent communication uses JSON with the following structure:
```json
{
  "task_id": "unique-task-id",
  "source_agent": "@agent-name",
  "target_agent": "@agent-name",
  "data": { /* agent-specific data */ },
  "timestamp": "2024-01-01T12:00:00Z",
  "status": "pending|running|completed|failed"
}
```

### Approval Workflow
1. Agent identifies action requiring approval
2. Agent creates approval request with:
   - Action description
   - Target information
   - Risk assessment
   - Expected outcome
3. System pauses and requests human confirmation
4. Agent proceeds only if human explicitly approves

---

## Safety & Guardrails

### Scope Enforcement
- All agents check targets against `config.yaml` scope before operation
- Agents refuse to operate on out-of-scope targets
- Scope violations are logged to audit trail

### Destructive Action Approval
- SQL injection testing with data modification: requires approval
- Exploit generation for weaponized use: requires approval
- Exploitation attempts: requires approval
- Read-only reconnaissance: no approval needed

### Rate Limiting
- Maximum concurrent scans: 3 (configurable)
- Request rate limit: 5 requests/second (configurable)
- Timeout for long-running operations: 300 seconds

### Audit & Logging
- Every agent action is logged with timestamp and result
- Approval requests and responses are logged
- All scope violations logged
- Comprehensive audit trail in `logs/audit.log`
