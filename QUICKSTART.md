# 🚀 Red Team App - Quick Reference

## Setup (5 minutes)

```bash
# 1. Navigate to project
cd redteam-app

# 2. Verify installation
python verify_installation.py

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Review and customize scope
nano config.yaml

# 5. Build and start
./run.sh
```

## Quick Commands

### View Service APIs
```bash
# Nmap API (port 8001)
curl http://localhost:8001/docs

# SQLMap API (port 8002)  
curl http://localhost:8002/docs
```

### Run Engagement
```bash
# Terminal 1: View orchestrator logs
docker-compose logs -f orchestrator

# Terminal 2: Start an engagement
docker-compose exec orchestrator python agent_orchestrator.py
```

### Inspect Results
```bash
# View findings
cat logs/audit.log | tail -20

# View all container logs
docker-compose logs

# Stop all services
docker-compose down
```

## Configuration Checklist

Before running:

- [ ] Read `config.yaml` 
- [ ] Set `allowed_targets` to YOUR test networks only
- [ ] Set `disallowed_targets` to exclude critical systems
- [ ] Review `agents.md` to understand agent roles
- [ ] Confirm `require_approval_for_destructive: true`
- [ ] Verify `max_concurrent_scans: 3` is reasonable
- [ ] Check `logs/` directory exists

## Agent Quick Guide

### @orchestrator
- **Role**: Task management and coordination
- **Input**: Natural language commands
- **Output**: Coordinates other agents, compiles final report

### @recon
- **Role**: Gather intelligence
- **Tools**: nmap, whois, DNS lookups
- **Output**: Open ports, services, versions

### @vuln-scanner
- **Role**: Find vulnerabilities
- **Tools**: sqlmap, nikto
- **Output**: Vulnerabilities by severity
- **Needs**: Recon findings first

### @exploit-dev
- **Role**: Research exploits
- **Input**: Vulnerabilities from scanner
- **Output**: PoC research, remediation
- **Safety**: Requires human approval

## Safety Reminders ⚠️

1. **ALWAYS verify scope** in config.yaml before running
2. **NO production systems** without explicit written authorization
3. **Approval required** for exploitation and destructive scans
4. **Review audit logs** regularly: `tail -f logs/audit.log`
5. **Keep findings confidential** - they contain sensitive security information
6. **Follow responsible disclosure** - report vulnerabilities to system owners

## Troubleshooting

### Docker not found
```bash
# Install Docker
# Windows: https://docs.docker.com/desktop/install/windows-install/
# macOS: https://docs.docker.com/desktop/install/mac-install/
# Linux: https://docs.docker.com/engine/install/
```

### Services fail to start
```bash
# Check logs
docker-compose logs

# Rebuild images
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Permission denied on run.sh
```bash
chmod +x run.sh
./run.sh
```

### Orchestrator exits immediately
```bash
# Check Python installation
python --version  # Should be 3.11+

# Check dependencies
pip install -r requirements.txt

# Test directly
python agent_orchestrator.py
```

## File Reference

| File | Purpose |
|------|---------|
| `config.yaml` | Scope, safety, and service config |
| `agent_orchestrator.py` | Main orchestration engine |
| `agents.md` | Agent role definitions |
| `*-skill.md` | Agent methodology documents |
| `nmap_wrapper.py` | Network scanning MCP server |
| `sqlmap_wrapper.py` | SQL injection testing MCP server |
| `Dockerfile` | Container configuration |
| `docker-compose.yml` | Multi-service orchestration |
| `requirements.txt` | Python dependencies |
| `README.md` | Full documentation |
| `verify_installation.py` | Installation verification script |

## Output Locations

```
redteam-app/
├── logs/
│   └── audit.log              # Complete audit trail
├── production_artifacts/      # Scan results
├── reports/
│   └── engagement_[ID]_report.md  # Final report
└── findings/
    └── engagement_[ID]_findings.json  # Structured data
```

## Next Steps

1. **Read Full Docs**: Check `README.md` for detailed information
2. **Review Skills**: Read `*-skill.md` files to understand workflows
3. **Understand Agents**: Review `agents.md` for agent roles
4. **Configure Scope**: Update `config.yaml` with your targets
5. **Run Verification**: Execute `verify_installation.py`
6. **Start Services**: Run `./run.sh`
7. **Test Engagement**: Run first engagement with test target

## Emergency Stop

```bash
# Stop all services immediately
docker-compose down

# Kill any hung processes
docker ps -a
docker rm -f $(docker ps -a -q)
```

## Support Resources

- **Installation Issues**: See `README.md` Prerequisites section
- **Configuration**: See `config.yaml` comments
- **Agent Behavior**: See `agents.md` for role definitions
- **Scan Methodology**: See `recon-skill.md`, `vuln-scan-skill.md`
- **Exploit Safety**: See `exploit-generation-skill.md` for constraints
- **Report Format**: See `reporting-skill.md` for output structure
- **Debugging**: Check `logs/audit.log` and `docker-compose logs`

---

**Remember**: With great power comes great responsibility. Always get proper authorization before conducting security assessments.

**Last Updated**: 2024-01-01  
**Version**: 1.0.0
