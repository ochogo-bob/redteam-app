#!/usr/bin/env python3
"""
Unit Tests for Red Team Application Components
Tests scope validation, audit logging, agents, and MCP servers
"""

import unittest
import asyncio
import json
import os
import tempfile
from unittest.mock import MagicMock, patch, AsyncMock
from datetime import datetime

# Import components to test
from security_config import ScopeConfig, IPRangeValidator, ApprovalWorkflow, AuditSystem, SecurityPolicy
from mcp_utils import ScopeValidator, AuditLog, RateLimiter

class TestIPRangeValidator(unittest.TestCase):
    """Test IP range validation"""
    
    def test_cidr_notation(self):
        """Test CIDR notation parsing"""
        ranges = IPRangeValidator.parse_range("192.168.1.0/24")
        self.assertIsNotNone(ranges)
        self.assertTrue(IPRangeValidator.is_ip_in_ranges("192.168.1.100", ["192.168.1.0/24"]))
    
    def test_single_ip(self):
        """Test single IP"""
        ranges = IPRangeValidator.parse_range("192.168.1.1")
        self.assertIsNotNone(ranges)
        self.assertTrue(IPRangeValidator.is_ip_in_ranges("192.168.1.1", ["192.168.1.1"]))
    
    def test_invalid_ip(self):
        """Test invalid IP rejection"""
        self.assertFalse(IPRangeValidator.is_ip_in_ranges("999.999.999.999", ["192.168.1.0/24"]))
    
    def test_out_of_range_ip(self):
        """Test out of range IP rejection"""
        self.assertFalse(IPRangeValidator.is_ip_in_ranges("10.0.0.1", ["192.168.1.0/24"]))

class TestScopeValidator(unittest.TestCase):
    """Test scope validation"""
    
    def setUp(self):
        """Set up test validator"""
        self.validator = ScopeValidator(
            allowed=['192.168.1.0/24', '10.0.0.0/24'],
            disallowed=['192.168.1.1', '10.0.0.1']
        )
    
    def test_allowed_ip(self):
        """Test allowed IP"""
        self.assertTrue(self.validator.is_ip_allowed('192.168.1.100'))
    
    def test_disallowed_ip(self):
        """Test disallowed IP"""
        self.assertFalse(self.validator.is_ip_allowed('192.168.1.1'))
    
    def test_out_of_scope_ip(self):
        """Test out of scope IP"""
        self.assertFalse(self.validator.is_ip_allowed('172.16.0.1'))
    
    def test_domain_allowed(self):
        """Test domain validation"""
        self.assertTrue(self.validator.is_domain_allowed('example.com'))
    
    def test_domain_disallowed(self):
        """Test domain disallowed"""
        validator = ScopeValidator(
            allowed=['example.com'],
            disallowed=['admin.example.com']
        )
        self.assertFalse(validator.is_domain_allowed('admin.example.com'))

class TestAuditLog(unittest.TestCase):
    """Test audit logging"""
    
    def setUp(self):
        """Set up test audit log"""
        self.temp_dir = tempfile.mkdtemp()
        self.audit_log = AuditLog(os.path.join(self.temp_dir, 'test.log'))
    
    def tearDown(self):
        """Clean up"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_log_execution(self):
        """Test logging execution"""
        self.audit_log.log_execution('test_tool', '192.168.1.1', 'success', {'ports': 5})
        
        # Verify log file was created
        self.assertTrue(os.path.exists(self.audit_log.log_file))
        
        # Verify log content
        with open(self.audit_log.log_file, 'r') as f:
            content = f.read()
            self.assertIn('test_tool', content)
            self.assertIn('success', content)
    
    def test_log_scope_violation(self):
        """Test logging scope violation"""
        self.audit_log.log_scope_violation('test_tool', '192.168.2.1')
        
        # Verify violation was logged
        with open(self.audit_log.log_file, 'r') as f:
            content = f.read()
            self.assertIn('scope_violation', content)

class TestRateLimiter(unittest.TestCase):
    """Test rate limiting"""
    
    def test_rate_limiting(self):
        """Test rate limiter"""
        import time
        limiter = RateLimiter(max_requests_per_second=2)
        
        start = time.time()
        limiter.acquire()
        limiter.acquire()
        elapsed = time.time() - start
        
        # Second call should be delayed
        self.assertGreater(elapsed, 0.4)

class TestSecurityPolicy(unittest.TestCase):
    """Test security policy"""
    
    def test_destructive_action_detection(self):
        """Test destructive action detection"""
        self.assertTrue(SecurityPolicy.requires_approval('os-shell'))
        self.assertTrue(SecurityPolicy.requires_approval('exploitation'))
    
    def test_read_only_action(self):
        """Test read-only action detection"""
        self.assertTrue(SecurityPolicy.is_read_only('recon'))
        self.assertTrue(SecurityPolicy.is_read_only('scanning'))
        self.assertFalse(SecurityPolicy.is_read_only('exploitation'))

class TestScopeConfig(unittest.TestCase):
    """Test configuration loading"""
    
    def setUp(self):
        """Set up test config"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, 'config.yaml')
        
        # Create test config
        with open(self.config_file, 'w') as f:
            f.write("""
app:
  name: "Test App"
scope:
  allowed_targets:
    - "192.168.1.0/24"
  disallowed_targets:
    - "192.168.1.1"
safety:
  require_approval_for_destructive: true
""")
    
    def tearDown(self):
        """Clean up"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_config_loading(self):
        """Test configuration loading"""
        config = ScopeConfig(self.config_file)
        self.assertEqual(config.get('app.name'), 'Test App')
        self.assertEqual(len(config.get('scope.allowed_targets')), 1)

# Test runner
def run_tests():
    """Run all unit tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestIPRangeValidator))
    suite.addTests(loader.loadTestsFromTestCase(TestScopeValidator))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditLog))
    suite.addTests(loader.loadTestsFromTestCase(TestRateLimiter))
    suite.addTests(loader.loadTestsFromTestCase(TestSecurityPolicy))
    suite.addTests(loader.loadTestsFromTestCase(TestScopeConfig))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
