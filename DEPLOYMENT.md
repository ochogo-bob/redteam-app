# Deployment Guide - AI Red Team Application

## Overview
This guide covers deploying the autonomous red team application to various environments (development, staging, production).

## Prerequisites

### Required Software
- Docker & Docker Compose (v20.10+)
- Python 3.11+
- Git
- Linux/macOS or Windows with WSL2

### Required Security Tools (Auto-installed in Docker)
- nmap (network scanning)
- sqlmap (SQL injection testing)
- whois (OSINT)
- nikto (web vulnerability scanning)

### Hardware Requirements
- **Development**: 4GB RAM, 10GB disk
- **Production**: 8GB RAM, 20GB disk, 2+ CPU cores

## Quick Start (Development)

### 1. Clone and Setup
```bash
git clone <repository>
cd redteam-app
cp config.yaml.example config.yaml
```

### 2. Configure Scope
Edit `config.yaml` with your target ranges:
```yaml
scope:
  allowed_targets:
    - "192.168.1.0/24"      # Your test network
    - "10.0.0.0/16"          # Another test network
  disallowed_targets:
    - "192.168.1.1"          # Gateway (exclude)
    - "10.0.0.1"             # Router (exclude)
```

### 3. Start Services
```bash
# Build and start all containers
./run.sh

# Or manually:
docker-compose build
docker-compose up -d

# Verify services
docker-compose ps
curl http://localhost:8001/docs  # Nmap API
curl http://localhost:8002/docs  # SQLMap API
```

### 4. Run Test Engagement
```bash
# Execute integration tests
python test_integration.py

# Execute unit tests
python test_unit.py

# Run a sample engagement (interactive)
python -c "
import asyncio
from agent_orchestrator_enhanced import RedTeamOrchestrator

async def test():
    orch = RedTeamOrchestrator('config.yaml')
    eng = await orch.start_engagement('Test', ['192.168.1.100'])
    print(f'Created engagement: {eng.id}')
    results = await orch.execute_engagement(eng.id)
    print(f'Results: {results}')

asyncio.run(test())
"
```

## Production Deployment

### 1. Environment Setup
Create a `.env` file with production settings:
```bash
# .env
ENVIRONMENT=production
LOG_LEVEL=WARNING
PYTHON_ENV=production
DOCKER_REGISTRY=your-registry.com
APP_VERSION=1.0.0
```

### 2. Use Production Docker Compose
```bash
# Deploy with production settings
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Check logs
docker-compose logs -f orchestrator
```

### 3. Configure Persistent Storage
```bash
# Create volume for audit logs
docker volume create redteam-audit-logs

# Mount in docker-compose.yml
volumes:
  - redteam-audit-logs:/app/logs
```

### 4. Set Up Reverse Proxy (Optional)
For exposing APIs safely, use nginx:
```nginx
server {
    listen 443 ssl;
    server_name api.redteam.local;
    
    ssl_certificate /etc/ssl/certs/cert.pem;
    ssl_certificate_key /etc/ssl/private/key.pem;
    
    location /api/ {
        proxy_pass http://localhost:8001;
        proxy_set_header Authorization $http_authorization;
    }
}
```

### 5. Enable Security Hardening
```yaml
# docker-compose.yml
services:
  orchestrator:
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp
      - /run
    cap_drop:
      - ALL
    cap_add:
      - NET_RAW  # Required for nmap
```

## Container Management

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f orchestrator
docker-compose logs -f nmap-mcp

# Filtered logs
docker-compose logs -f orchestrator | grep "ERROR"
```

### Rebuild Services
```bash
# Rebuild all
docker-compose build --no-cache

# Rebuild specific service
docker-compose build --no-cache nmap-mcp
```

### Stop Services
```bash
# Graceful stop
docker-compose stop

# Force stop
docker-compose kill

# Remove containers
docker-compose down

# Remove volumes (careful!)
docker-compose down -v
```

## Configuration Management

### Hot-Reload Scope Configuration
The application watches for changes to `config.yaml`:
```bash
# Update config
nano config.yaml

# Changes take effect within ~5 seconds
# No container restart needed
```

### Override via Environment
```bash
# Export environment variables
export REDTEAM_ALLOWED_TARGETS="192.168.2.0/24"
export REDTEAM_DISALLOWED_TARGETS="192.168.2.1"

# Start containers
docker-compose up -d
```

## Monitoring & Logging

### Access Audit Logs
```bash
# View all audit events
tail -f logs/master_audit.log

# View violations only
tail -f logs/violations.log

# Filter by agent
grep "@recon" logs/master_audit.log

# Count events
jq '.event_type' logs/master_audit.log | sort | uniq -c
```

### Generate Audit Report
```bash
python -c "
from security_config import AuditSystem
audit = AuditSystem('logs')
report = audit.generate_audit_report()
print(report)
" > audit_report.json
```

### View MCP Server Logs
```bash
# Per-server logs
docker-compose logs nmap-mcp | grep "scope"
docker-compose logs sqlmap-mcp | grep "error"
```

## Health Checks

### Test API Endpoints
```bash
# Nmap server
curl -X POST http://localhost:8001/scan \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.1.100", "ports": "22,80,443"}'

# SQLMap server
curl -X POST http://localhost:8002/scan \
  -H "Content-Type: application/json" \
  -d '{"url": "http://192.168.1.100/test", "level": 1, "risk": 1}'

# Whois server
curl -X POST http://localhost:8003/lookup \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.1.100"}'
```

### Check Container Health
```bash
# List health status
docker-compose ps

# Manually test health
docker exec redteam-app-orchestrator-1 python -c "from agent_orchestrator_enhanced import RedTeamOrchestrator; print('OK')"
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8001
lsof -i :8001

# Kill process
kill -9 <PID>

# Or change port in docker-compose.yml
ports:
  - "9001:8001"  # Map to different port
```

### Services Won't Start
```bash
# Check logs
docker-compose logs

# Rebuild without cache
docker-compose build --no-cache

# Check file permissions
chmod 755 *.py
chmod 755 run.sh
```

### Out of Disk Space
```bash
# Clean up Docker
docker system prune -a

# Remove old logs
find logs/ -mtime +30 -delete

# Check disk usage
docker system df
```

### Network Issues
```bash
# Check network connectivity
docker network inspect redteam-net

# Test DNS
docker exec <container> nslookup 192.168.1.100

# Restart network
docker-compose down
docker network prune
docker-compose up -d
```

## Backup & Recovery

### Backup Audit Logs
```bash
# Create backup
tar -czf audit_backup_$(date +%Y%m%d).tar.gz logs/

# Store securely
mv audit_backup_*.tar.gz /secure/location/
```

### Backup Configuration
```bash
# Backup config and state
cp config.yaml config.yaml.backup
cp logs/master_audit.log logs/master_audit.log.backup
```

### Restore from Backup
```bash
# Restore logs
tar -xzf audit_backup_YYYYMMDD.tar.gz -C /app/

# Verify restoration
tail logs/master_audit.log
```

## Performance Tuning

### Increase Concurrent Scans
```yaml
# config.yaml
safety:
  max_concurrent_scans: 5  # Increase from 3
```

### Adjust Rate Limiting
```yaml
safety:
  rate_limit_requests_per_second: 10  # Default 5
```

### Optimize Docker Resources
```yaml
# docker-compose.yml
services:
  orchestrator:
    cpus: "2"
    mem_limit: "4g"
```

## Secure Access Control

### Set Up Authentication (Optional)
```python
# Add to your orchestrator initialization
from security_config import AuthSystem
auth = AuthSystem(config_file='config.yaml')

# Require API key for all requests
@app.middleware("http")
async def verify_api_key(request, call_next):
    if not request.headers.get("X-API-Key"):
        return JSONResponse({"error": "Missing API key"}, status_code=401)
    # ... verify key ...
    return await call_next(request)
```

### Network Isolation
```bash
# Only allow local connections
docker network create --driver bridge --opt "com.docker.network.bridge.name"="br_redteam" redteam-isolated

# Map only to 127.0.0.1
ports:
  - "127.0.0.1:8001:8001"  # Local only
```

## Compliance & Auditing

### Generate Compliance Report
```bash
python scripts/compliance_report.py --output compliance_report.md
```

### Archive Audit Trail
```bash
# Monthly archival
tar -czf audits/audit_$(date +%Y-%m).tar.gz logs/master_audit.log
```

### Meet Regulatory Requirements
- All actions logged to `logs/master_audit.log` (timestamp + details)
- Approval workflow for destructive actions
- Scope violations logged to `logs/violations.log`
- User identification in all audit entries
- 30-day log retention (configurable)

## Maintenance Schedule

- **Daily**: Review violation logs for scope breaches
- **Weekly**: Check disk usage and clean old logs
- **Monthly**: Generate audit report, archive logs
- **Quarterly**: Security review, update tool versions
- **Yearly**: Full security audit, penetration test of the app

## Support & Escalation

For issues:
1. Check logs: `docker-compose logs`
2. Review troubleshooting guide above
3. File issue with: logs, config (sanitized), and reproduction steps
4. Escalate to security team if scope violation detected

## Next Steps

After successful deployment:
1. Configure monitoring and alerting
2. Set up log aggregation (ELK stack, Splunk)
3. Implement API authentication
4. Schedule regular security updates
5. Train team on proper tool usage
