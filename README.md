# 🛡️ Autonomous Offensive Security & Red Team Application

An AI-powered autonomous red team system that coordinates multiple specialized agents to conduct comprehensive security assessments. The system decomposes natural language security goals into coordinated reconnaissance, vulnerability assessment, and exploitation research tasks.

## 🎯 Features

- **Agent-First Architecture**: Specialized AI agents handle reconnaissance, vulnerability scanning, and exploit development
- **MCP Tool Integration**: Security tools (nmap, sqlmap, whois) integrated via Model Context Protocol
- **Dynamic Task Decomposition**: Orchestrator automatically breaks down complex goals into subtasks
- **Human-in-the-Loop Safety**: Destructive actions require explicit human approval
- **Scope-Enforced Operations**: Strict scope configuration prevents out-of-bounds operations
- **Comprehensive Auditing**: Complete audit trail of all actions and approvals
- **Docker Isolation**: All tools execute in isolated containers for safety
- **Artifact-Driven Output**: Results compiled into human-readable markdown reports

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    @orchestrator                             │
│         (Task decomposition & coordination)                 │
└─────┬──────────────────┬──────────────────┬─────────────────┘
      │                  │                  │
      ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   @recon     │  │ @vuln-scanner│  │@exploit-dev  │
│     Agent    │  │    Agent     │  │    Agent     │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                  │                 │
       ▼                  ▼                 ▼
    MCP Servers:    MCP Servers:     Research & PoC
  ┌─ nmap          ┌─ sqlmap       ┌─ CVE Analysis
  ├─ whois         └─ nikto        ├─ Exploit Dev
  └─ OSINT                         └─ Remediation
       │                  │                 │
       └──────────────────┴─────────────────┘
              │
              ▼
       ┌─────────────────┐
       │ Final Artifact  │
       │ (MD Report)     │
       └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Linux/macOS (or Windows with WSL2)

### Installation

1. Clone or navigate to the project:
```bash
cd redteam-app
```

2. Review and customize the scope configuration:
```bash
cat config.yaml
# Edit allowed_targets and disallowed_targets as needed
```

3. Start all services:
```bash
chmod +x run.sh
./run.sh
```

### First Engagement

1. Open a new terminal and run a test engagement:
```bash
docker-compose exec orchestrator python agent_orchestrator.py
```

2. Expected output:
```
✅ Engagement started: eng_20240101_120000

📊 Results:
{
  "recon_192.168.1.100_123456": {
    "target": "192.168.1.100",
    "type": "recon",
    "open_ports": [...],
    "status": "completed"
  },
  ...
}
```

3. View audit logs:
```bash
tail -f logs/audit.log
```

## 📋 Configuration

### config.yaml

**Scope Control** (CRITICAL):
```yaml
scope:
  allowed_targets:
    - "192.168.1.0/24"      # Your authorized test networks
    - "10.0.0.0/24"
  disallowed_targets:
    - "192.168.1.1"         # Exclude critical systems
    - "10.0.0.1"
```

**Safety Settings**:
```yaml
safety:
  require_approval_for_destructive: true   # Always approve exploits
  max_concurrent_scans: 3                  # Limit resource usage
  dry_run_default: true                    # Recommend dry-runs
  rate_limit_requests_per_second: 5        # Prevent DoS
```

**Logging**:
```yaml
logging:
  level: "INFO"
  output_dir: "logs/"
  retention_days: 30
```

## 🤖 Agent Roles

### @orchestrator
- Receives user goals in natural language
- Validates targets against scope
- Decomposes tasks into subtasks
- Spawns and coordinates sub-agents
- Compiles findings into final reports

### @recon
- Performs network reconnaissance
- Executes nmap port scans
- Gathers OSINT (whois lookups)
- Identifies services and versions
- Outputs structured findings

### @vuln-scanner  
- Analyzes recon findings
- Executes targeted vulnerability scans
- Uses sqlmap for SQL injection testing
- Uses nikto for web vulnerabilities
- Classifies findings by severity

### @exploit-dev
- Researches identified vulnerabilities
- Analyzes attack vectors
- Generates proof-of-concept exploits
- **Requires human approval** before output
- Provides remediation guidance

## 🔧 MCP Tool Wrappers

### Nmap MCP Server (Port 8001)
```bash
# Interactive API docs
curl http://localhost:8001/docs

# Example scan
curl -X POST http://localhost:8001/scan \
  -H "Content-Type: application/json" \
  -d '{
    "target": "192.168.1.100",
    "ports": "1-1000",
    "scan_type": "syn"
  }'
```

### SQLMap MCP Server (Port 8002)
```bash
# Interactive API docs
curl http://localhost:8002/docs

# Example SQL injection scan
curl -X POST http://localhost:8002/scan \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://example.com/api/users",
    "level": 1,
    "risk": 1
  }'
```

## ✅ Safety & Controls

### Scope Enforcement
- All agents validate targets before operation
- Out-of-scope operations are rejected
- Scope violations logged to audit trail

### Human-in-the-Loop
All destructive actions require approval:
```
⚠️ DESTRUCTIVE ACTION REQUIRES APPROVAL
Target: 192.168.1.100
Action: Exploitation attempt
Proceed? (yes/no):
```

### Audit Trail
Every action logged to `logs/audit.log`:
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "event_type": "task_completed",
  "task_id": "recon_192.168.1.100_120000",
  "status": "completed"
}
```

### Rate Limiting & Timeouts
- Max 3 concurrent scans
- 5 requests/second limit
- 300-second operation timeout

## 📊 Output Artifacts

### Final Report
```
reports/engagement_[ID]_report.md
```

Contains:
- Executive summary
- Vulnerability matrix  
- System-by-system assessment
- Risk scoring
- Remediation roadmap
- Compliance analysis

### Structured Findings
```
findings/engagement_[ID]_findings.json
```

JSON-formatted vulnerabilities for automation.

### Audit Trail
```
logs/audit.log
```

Complete log of all operations, approvals, and results.

## 🧪 Testing

### Unit Tests
```bash
docker-compose exec orchestrator python -m pytest tests/unit
```

### Integration Tests
```bash
docker-compose exec orchestrator python -m pytest tests/integration
```

### Test Engagement
```bash
docker-compose exec orchestrator python -c "
import asyncio
from agent_orchestrator import RedTeamOrchestrator

async def test():
    orch = RedTeamOrchestrator()
    eng = await orch.start_engagement('Test', ['192.168.1.100'])
    results = await orch.execute_engagement(eng.id)
    print('✅ Test passed')

asyncio.run(test())
"
```

## 📚 Skills Documentation

- **agents.md** - Agent role definitions and responsibilities
- **recon-skill.md** - Reconnaissance methodology and tools
- **vuln-scan-skill.md** - Vulnerability assessment workflow
- **exploit-generation-skill.md** - Exploit research and PoC generation
- **reporting-skill.md** - Artifact compilation and reporting

## 🐳 Docker Operations

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f orchestrator
docker-compose logs -f nmap-mcp
```

### Stop Services
```bash
docker-compose down
```

### Rebuild Images
```bash
docker-compose build --no-cache
docker-compose up -d
```

### Connect to Container
```bash
docker-compose exec orchestrator /bin/bash
```

## ⚠️ Important Security Notes

1. **Scope is Critical**: Always verify `config.yaml` contains only authorized targets
2. **Approval Required**: Exploitation requires explicit human approval
3. **Lab Environment**: Use isolated test networks, never production systems
4. **Responsible Disclosure**: Follow vulnerability disclosure best practices
5. **Audit Trail**: Review logs regularly for security compliance

## 🔗 References

- [NIST Cybersecurity Framework](https://csrc.nist.gov/projects/cybersecurity-framework)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CVSS Scoring](https://www.first.org/cvss/v3.1/specification-document)
- [CWE Common Weakness Enumeration](https://cwe.mitre.org/)

## 📝 License

This project is provided for authorized security testing only. Unauthorized access is illegal.

## 👥 Contributing

Guidelines for contributing:
1. Maintain security best practices
2. Update documentation for new features
3. Include comprehensive tests
4. Follow responsible disclosure procedures

## 📧 Support

For issues and questions:
1. Check `logs/audit.log` for error details
2. Review agent.md for role definitions
3. Consult skill documentation
4. Check Docker logs: `docker-compose logs`

---

**Built with**: Python, FastAPI, Docker, YAML configuration

**Last Updated**: 2024-01-01

**Version**: 1.0.0
