# Testing Guide - Red Team Application

## Overview

This guide covers unit tests, integration tests, and manual testing procedures for the Red Team application.

## Test Structure

```
redteam-app/
├── test_unit.py              # Unit tests for components
├── test_integration.py       # End-to-end integration tests
├── tests/
│   ├── fixtures/             # Test data and fixtures
│   ├── mocks/                # Mock objects
│   └── scenarios/            # Test scenarios
└── scripts/
    └── run_tests.sh          # Test runner script
```

## Running Tests

### All Tests
```bash
# Run everything
./scripts/run_tests.sh

# Or manually
python -m pytest -v
python test_unit.py -v
python test_integration.py -v
```

### Unit Tests Only
```bash
python test_unit.py -v
```

### Integration Tests Only
```bash
python test_integration.py -v
```

### Specific Test Class
```bash
python test_unit.py TestIPRangeValidator -v
```

### Specific Test Method
```bash
python test_unit.py TestScopeValidator.test_allowed_ip -v
```

### With Coverage Report
```bash
pip install coverage
coverage run -m pytest
coverage report
coverage html  # Opens htmlcov/index.html
```

## Unit Tests

### Test Categories

#### 1. IP Range Validation (TestIPRangeValidator)

Tests the `IPRangeValidator` class for CIDR parsing and IP validation.

**Tests:**
- `test_single_ip()` - Single IP validation
- `test_cidr_notation()` - CIDR block parsing (/24, /16, etc.)
- `test_ip_range()` - IP range validation (start-end)
- `test_ipv6_support()` - IPv6 address validation
- `test_invalid_cidr()` - Rejects malformed CIDR
- `test_invalid_ip()` - Rejects invalid IPs

**Example:**
```python
from security_config import IPRangeValidator

validator = IPRangeValidator()

# Test single IP
assert validator.is_in_range("192.168.1.100", "192.168.1.0/24")

# Test CIDR
assert validator.is_in_range("10.0.0.50", "10.0.0.0/16")

# Test range
assert validator.is_in_range("192.168.1.50", "192.168.1.1-192.168.1.100")

# Invalid IP rejected
assert not validator.is_in_range("999.999.999.999", "192.168.0.0/16")
```

#### 2. Scope Validation (TestScopeValidator)

Tests `ScopeValidator` against allowed/disallowed lists.

**Tests:**
- `test_allowed_ip()` - IP in allowed list
- `test_disallowed_ip()` - IP in disallowed list
- `test_allowed_domain()` - Domain in allowed list
- `test_disallowed_domain()` - Domain in disallowed list
- `test_cidr_scope()` - CIDR block scope validation
- `test_precedence()` - Disallowed takes precedence over allowed

**Example:**
```python
from security_config import ScopeValidator

config = {
    'allowed': ['192.168.1.0/24', 'example.com'],
    'disallowed': ['192.168.1.1', 'admin.example.com']
}
validator = ScopeValidator(config)

# Allowed
assert validator.is_allowed('192.168.1.100')
assert validator.is_allowed('example.com')

# Disallowed (takes precedence)
assert not validator.is_allowed('192.168.1.1')
assert not validator.is_allowed('admin.example.com')
```

#### 3. Audit Logging (TestAuditLog)

Tests `AuditSystem` for proper event logging.

**Tests:**
- `test_action_logging()` - Log regular actions
- `test_violation_logging()` - Log security violations
- `test_log_file_creation()` - Files created correctly
- `test_log_json_format()` - Output is valid JSON
- `test_log_timestamp()` - Timestamps are ISO 8601
- `test_log_retrieval()` - Can read logged events

**Example:**
```python
from security_config import AuditSystem

audit = AuditSystem('logs')

# Log an action
audit.log_action(
    event_type='recon',
    agent='@recon',
    action='port_scan',
    target='192.168.1.100',
    result='success'
)

# Log a violation
audit.log_violation(
    violation_type='scope_violation',
    details={'target': '192.168.2.1'}
)

# Verify logs exist
assert audit.master_log exists
assert audit.violation_log exists
```

#### 4. Rate Limiting (TestRateLimiter)

Tests `RateLimiter` for proper request throttling.

**Tests:**
- `test_rate_limit_enforcement()` - Limits respected
- `test_burst_handling()` - Burst requests allowed
- `test_reset_timer()` - Timer resets correctly
- `test_concurrent_requests()` - Thread-safe limiting

**Example:**
```python
from mcp_utils import RateLimiter
import time

limiter = RateLimiter(requests_per_second=2)

# First two requests OK
start = time.time()
limiter.wait()
limiter.wait()

# Third request should wait ~0.5s
limiter.wait()
elapsed = time.time() - start

assert elapsed >= 0.5
```

#### 5. Security Policy (TestSecurityPolicy)

Tests `SecurityPolicy` for destructive action detection.

**Tests:**
- `test_destructive_action_detection()` - Identifies destructive actions
- `test_read_only_action()` - Marks read-only actions
- `test_requires_approval()` - Approval required for destructive
- `test_action_classification()` - Correct severity classification

**Example:**
```python
from security_config import SecurityPolicy

policy = SecurityPolicy()

# Destructive actions require approval
assert policy.requires_approval('exploitation')
assert policy.requires_approval('os-shell')
assert policy.requires_approval('file-write')

# Read-only actions don't require approval
assert not policy.requires_approval('port_scan')
assert not policy.requires_approval('whois_lookup')
```

#### 6. Configuration (TestScopeConfig)

Tests `ScopeConfig` for YAML loading and hot-reload.

**Tests:**
- `test_config_loading()` - Loads YAML correctly
- `test_config_validation()` - Validates required fields
- `test_hot_reload()` - Detects file changes
- `test_default_values()` - Provides sensible defaults

**Example:**
```python
from security_config import ScopeConfig

config = ScopeConfig('config.yaml')

# Read values
targets = config.get('scope.allowed_targets')
assert '192.168.1.0/24' in targets

# Hot reload on file change
# (modify config.yaml)
# Next call detects change
targets = config.get('scope.allowed_targets')  # Reloaded
```

## Integration Tests

### Test Categories

#### 1. Orchestrator Integration

Tests the full orchestrator workflow.

**Test Scenarios:**
- Create engagement
- Validate scope in engagement
- Task decomposition
- Dependency resolution
- Result compilation

**Example:**
```python
import asyncio
from agent_orchestrator_enhanced import RedTeamOrchestrator

async def test():
    orch = RedTeamOrchestrator('config.yaml')
    
    # Create engagement
    eng = await orch.start_engagement(
        name='Test',
        targets=['192.168.1.100']
    )
    
    assert eng.id is not None
    assert len(eng.tasks) > 0
```

#### 2. Agent Coordination

Tests inter-agent communication.

**Test Scenarios:**
- Recon agent produces output
- Vuln scanner consumes recon output
- Exploit dev uses vuln results
- Result passing between agents

#### 3. MCP Server Integration

Tests MCP servers in isolation and together.

**Test Scenarios:**
- Nmap scan execution
- SQLMap scan execution
- Whois lookup
- Nikto scan execution
- Scope validation per server
- Rate limiting per server

#### 4. Audit Trail Integration

Tests comprehensive audit logging.

**Test Scenarios:**
- All actions logged
- Violations detected and logged
- Audit report generation
- Event filtering and retrieval

#### 5. Approval Workflow

Tests human-in-the-loop approvals.

**Test Scenarios:**
- Approval request sent
- User approval accepted
- User approval denied
- Approval timeout handling

## Manual Testing

### Pre-Flight Checks

Before running scans:

```bash
# 1. Verify all services running
docker-compose ps
# Expected: All containers running

# 2. Test MCP server connectivity
curl http://localhost:8001/docs   # Should load
curl http://localhost:8002/docs   # Should load
curl http://localhost:8003/docs   # Should load
curl http://localhost:8004/docs   # Should load

# 3. Check configuration
cat config.yaml
# Verify allowed_targets and disallowed_targets
```

### Manual Nmap Testing

```bash
# 1. Test scope validation (should succeed)
curl -X POST http://localhost:8001/scan \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.1.100", "ports": "22,80,443"}'

# 2. Test scope violation (should fail with 403)
curl -X POST http://localhost:8001/scan \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.2.100", "ports": "22,80"}'
# Expected: {"error": "Target not in scope"}

# 3. Test invalid CIDR (should fail with 400)
curl -X POST http://localhost:8001/scan \
  -H "Content-Type: application/json" \
  -d '{"target": "999.999.999.999", "ports": "22"}'
```

### Manual SQLMap Testing

```bash
# 1. Test vulnerable URL (if test server available)
curl -X POST http://localhost:8002/scan \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://192.168.1.100/search.php",
    "level": 1,
    "risk": 1
  }'

# 2. Test safe scan (no destructive flags)
# Scan should only detect, never modify

# 3. Test timeout handling
curl -X POST http://localhost:8002/scan \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://192.168.1.100/search.php",
    "timeout": 1
  }'
# Should timeout gracefully
```

### Manual Whois Testing

```bash
# 1. IP lookup
curl -X POST http://localhost:8003/lookup \
  -H "Content-Type: application/json" \
  -d '{"target": "8.8.8.8"}'

# 2. Domain lookup
curl -X POST http://localhost:8003/lookup \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com"}'

# 3. Out-of-scope target
curl -X POST http://localhost:8003/lookup \
  -H "Content-Type: application/json" \
  -d '{"target": "badsite.com"}'
```

### Manual Orchestrator Testing

```bash
# 1. Interactive Python session
python3 << 'EOF'
import asyncio
from agent_orchestrator_enhanced import RedTeamOrchestrator

async def test():
    orch = RedTeamOrchestrator('config.yaml')
    
    # Start engagement
    eng = await orch.start_engagement(
        'Manual Test',
        ['192.168.1.100']
    )
    print(f"Engagement: {eng.id}")
    
    # Execute
    results = await orch.execute_engagement(eng.id)
    print(f"Results: {results}")

asyncio.run(test())
EOF

# 2. Check generated report
ls -la production_artifacts/
cat production_artifacts/eng_*/*.md
```

### Approval Workflow Testing

```bash
# Test with approval required
python3 << 'EOF'
import asyncio
from agent_orchestrator_enhanced import RedTeamOrchestrator

async def test():
    orch = RedTeamOrchestrator('config.yaml')
    eng = await orch.start_engagement('Approval Test', ['192.168.1.100'])
    
    # This will pause for approval
    results = await orch.execute_engagement(eng.id)

asyncio.run(test())
EOF

# When prompted:
# ⚠️ DESTRUCTIVE ACTION REQUIRES APPROVAL
# Proceed? (yes/no): yes
```

## Performance Testing

### Load Testing

```bash
# Test rate limiting under load
python3 << 'EOF'
import concurrent.futures
import requests
import time

def scan_target(i):
    try:
        response = requests.post(
            'http://localhost:8001/scan',
            json={'target': '192.168.1.100'},
            timeout=10
        )
        return response.status_code
    except Exception as e:
        return str(e)

# Send 50 concurrent requests
with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
    start = time.time()
    results = list(executor.map(scan_target, range(50)))
    elapsed = time.time() - start

print(f"Completed 50 requests in {elapsed:.1f}s")
print(f"Success rate: {sum(1 for r in results if r == 200)} / 50")
EOF
```

### Memory Testing

```bash
# Monitor container memory during scan
watch 'docker stats --no-stream redteam-app-orchestrator-1'

# Or get peak memory
docker stats --no-stream | grep orchestrator
```

## Regression Testing

### Test Checklist

After each code change:

- [ ] All unit tests pass (`python test_unit.py`)
- [ ] All integration tests pass (`python test_integration.py`)
- [ ] Nmap server responds correctly
- [ ] SQLMap server responds correctly
- [ ] Scope validation works (allowed + disallowed)
- [ ] Audit logs created successfully
- [ ] Rate limiting enforced
- [ ] Approval workflow functioning
- [ ] No new security violations

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      redis:
        image: redis
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -r requirements.txt
      - run: python test_unit.py -v
      - run: python test_integration.py -v
```

## Debugging Failed Tests

### Common Issues

#### ImportError: Module not found
```bash
# Install dependencies
pip install -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"
```

#### Docker services not running
```bash
# Start services
docker-compose up -d

# Verify running
docker-compose ps
```

#### Scope validation failing
```bash
# Check config.yaml
cat config.yaml

# Verify IP in allowed range
python3 << 'EOF'
from security_config import IPRangeValidator
validator = IPRangeValidator()
print(validator.is_in_range("192.168.1.100", "192.168.1.0/24"))
EOF
```

#### Rate limiting too strict
```bash
# Check config
grep "rate_limit" config.yaml

# Temporarily increase for testing
rate_limit_requests_per_second: 100
```

## Test Coverage Goals

Target coverage:

- **Overall**: > 85%
- **Security code** (scope, approval): 95%+
- **MCP servers**: 90%+
- **Agent logic**: 80%+
- **Utilities**: 85%+

View current coverage:

```bash
coverage report
coverage html
open htmlcov/index.html
```

## Documentation Testing

### Verify Examples in Docs

All code examples in documentation should be tested:

```bash
# Extract code examples from markdown
grep -A5 "```python" *.md | grep -v "^--$" > examples.py

# Run examples
python examples.py
```

## Troubleshooting Tests

### Test Hangs
```bash
# Kill hanging process
pkill -f "python test_"

# Run with timeout
timeout 300 python test_unit.py
```

### Flaky Tests
- Document in test comments
- Add retry logic for network tests
- Use fixed random seed for reproducibility

### Memory Leaks
```bash
# Monitor during test
python -m tracemalloc test_unit.py
```

## Next Steps

1. Run full test suite: `./scripts/run_tests.sh`
2. Check coverage: `coverage report`
3. Fix any failures before deploying
4. Add tests for new features
5. Maintain > 85% code coverage
