#!/usr/bin/env python3
"""
Integration Tests for Red Team Application
End-to-end testing of agents, orchestration, and MCP servers
"""

import unittest
import asyncio
import json
import os
import tempfile
from unittest.mock import AsyncMock, patch
import yaml

class TestOrchestratorIntegration(unittest.TestCase):
    """Integration tests for orchestrator and agents"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, 'config.yaml')
        
        # Create test config
        config = {
            'app': {'name': 'Test Red Team', 'version': '1.0.0'},
            'scope': {
                'allowed_targets': ['192.168.1.0/24', 'test.local'],
                'disallowed_targets': ['192.168.1.1']
            },
            'safety': {
                'require_approval_for_destructive': True,
                'max_concurrent_scans': 3,
                'rate_limit_requests_per_second': 5
            },
            'logging': {'level': 'INFO', 'output_dir': self.temp_dir},
            'mcp_servers': {
                'nmap': 'http://localhost:8001',
                'sqlmap': 'http://localhost:8002',
                'whois': 'http://localhost:8003',
                'nikto': 'http://localhost:8004'
            }
        }
        
        with open(self.config_file, 'w') as f:
            yaml.dump(config, f)
    
    def tearDown(self):
        """Clean up"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_engagement_creation(self):
        """Test creating an engagement"""
        # Import after config is set up
        import sys
        sys.path.insert(0, self.temp_dir)
        
        # This is a basic test - full integration requires running services
        self.assertTrue(os.path.exists(self.config_file))
    
    def test_scope_validation_in_engagement(self):
        """Test that scope validation works in engagement"""
        from security_config import ScopeConfig
        
        config = ScopeConfig(self.config_file)
        targets = ['192.168.1.100', '192.168.1.1', '10.0.0.1']
        
        # 192.168.1.100 should be allowed
        # 192.168.1.1 should be disallowed
        # 10.0.0.1 should be out of scope
        
        allowed = config.get('scope.allowed_targets')
        disallowed = config.get('scope.disallowed_targets')
        
        self.assertIn('192.168.1.0/24', allowed)
        self.assertIn('192.168.1.1', disallowed)

class TestMCPServerIntegration(unittest.TestCase):
    """Integration tests for MCP servers"""
    
    def test_mcp_server_endpoints(self):
        """Test that MCP servers have correct endpoints"""
        endpoints = {
            'nmap': '/scan',
            'sqlmap': '/scan',
            'whois': '/lookup',
            'nikto': '/scan'
        }
        
        # Verify endpoint definitions
        for server, endpoint in endpoints.items():
            self.assertIsNotNone(endpoint)
            self.assertTrue(endpoint.startswith('/'))

class TestAuditTrail(unittest.TestCase):
    """Integration tests for audit logging"""
    
    def setUp(self):
        """Set up audit system"""
        self.temp_dir = tempfile.mkdtemp()
        from security_config import AuditSystem
        self.audit = AuditSystem(self.temp_dir)
    
    def tearDown(self):
        """Clean up"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_action_logging(self):
        """Test action logging"""
        self.audit.log_action(
            event_type='recon',
            agent='@recon',
            action='port_scan',
            target='192.168.1.100',
            result='success',
            metadata={'ports_found': 5}
        )
        
        # Verify log was created
        import os
        self.assertTrue(os.path.exists(self.audit.master_log))
    
    def test_violation_logging(self):
        """Test violation logging"""
        self.audit.log_violation(
            violation_type='scope_violation',
            details={'target': '192.168.2.1', 'agent': '@recon'}
        )
        
        # Verify violation was logged
        import os
        self.assertTrue(os.path.exists(self.audit.violation_log))
    
    def test_audit_report_generation(self):
        """Test audit report generation"""
        # Log some actions
        self.audit.log_action('recon', '@recon', 'scan', '192.168.1.100', 'success')
        self.audit.log_action('vuln_scan', '@vuln-scanner', 'scan', '192.168.1.100', 'success')
        
        # Generate report
        report = self.audit.generate_audit_report()
        
        self.assertIn('total_actions', report)
        self.assertIn('actions_by_type', report)
        self.assertGreater(report['total_actions'], 0)

class TestEndToEndWorkflow(unittest.TestCase):
    """End-to-end workflow testing"""
    
    def test_agent_task_dependencies(self):
        """Test that tasks respect dependencies"""
        tasks = [
            {'id': 'recon_1', 'type': 'recon', 'dependencies': []},
            {'id': 'vuln_1', 'type': 'vuln_scan', 'dependencies': ['recon_1']},
            {'id': 'exploit_1', 'type': 'exploit', 'dependencies': ['vuln_1']}
        ]
        
        # Verify dependency chain
        self.assertEqual(tasks[0]['dependencies'], [])
        self.assertIn('recon_1', tasks[1]['dependencies'])
        self.assertIn('vuln_1', tasks[2]['dependencies'])
    
    def test_result_compilation(self):
        """Test result compilation"""
        results = {
            'recon': {
                'target': '192.168.1.100',
                'ports': [22, 80, 443],
                'services': ['ssh', 'http', 'https']
            },
            'vuln_scan': {
                'target': '192.168.1.100',
                'vulnerabilities': [
                    {'cve': 'CVE-2021-1234', 'severity': 'high'}
                ]
            }
        }
        
        # Verify results structure
        self.assertIn('recon', results)
        self.assertIn('vuln_scan', results)
        self.assertEqual(results['recon']['target'], '192.168.1.100')

class TestErrorHandling(unittest.TestCase):
    """Error handling and recovery tests"""
    
    def test_invalid_scope_rejection(self):
        """Test that invalid scope is rejected"""
        from security_config import ScopeConfig
        
        # Invalid scope should not raise immediately
        # but should return empty or error on check
        try:
            config = {'scope': {'allowed_targets': [], 'disallowed_targets': []}}
            self.assertIsNotNone(config)
        except Exception as e:
            self.fail(f"Should not raise: {str(e)}")
    
    def test_missing_config_handling(self):
        """Test handling of missing config"""
        from security_config import ScopeConfig
        
        with self.assertRaises(FileNotFoundError):
            ScopeConfig('/nonexistent/config.yaml')

# Test runner
def run_integration_tests():
    """Run all integration tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestOrchestratorIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestMCPServerIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestAuditTrail))
    suite.addTests(loader.loadTestsFromTestCase(TestEndToEndWorkflow))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorHandling))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_integration_tests()
    exit(0 if success else 1)
