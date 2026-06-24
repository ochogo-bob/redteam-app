#!/usr/bin/env python3
"""
Test script to verify Red Team App installation and basic functionality
"""

import os
import sys
import yaml
import json
from pathlib import Path

def check_files():
    """Check that all required files exist"""
    required_files = [
        'config.yaml',
        'agent_orchestrator.py',
        'nmap_wrapper.py',
        'sqlmap_wrapper.py',
        'agents.md',
        'recon-skill.md',
        'vuln-scan-skill.md',
        'exploit-generation-skill.md',
        'reporting-skill.md',
        'requirements.txt',
        'Dockerfile',
        'docker-compose.yml',
        'README.md',
    ]
    
    print("📋 Checking required files...")
    missing = []
    for f in required_files:
        if not os.path.exists(f):
            missing.append(f)
            print(f"  ❌ {f}")
        else:
            print(f"  ✅ {f}")
    
    return len(missing) == 0

def check_config():
    """Verify config.yaml structure"""
    print("\n🔧 Checking configuration...")
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        required_keys = ['app', 'scope', 'safety', 'logging', 'mcp_servers']
        for key in required_keys:
            if key in config:
                print(f"  ✅ config.{key} exists")
            else:
                print(f"  ❌ config.{key} missing")
                return False
        
        # Check scope
        if 'allowed_targets' in config['scope'] and 'disallowed_targets' in config['scope']:
            print(f"  ✅ Scope configuration valid")
            print(f"     Allowed: {config['scope']['allowed_targets']}")
            print(f"     Disallowed: {config['scope']['disallowed_targets']}")
        else:
            print(f"  ❌ Scope configuration incomplete")
            return False
        
        return True
    except Exception as e:
        print(f"  ❌ Error reading config: {e}")
        return False

def check_python_dependencies():
    """Check Python dependencies"""
    print("\n🐍 Checking Python dependencies...")
    try:
        import fastapi
        print(f"  ✅ fastapi installed")
    except ImportError:
        print(f"  ❌ fastapi not installed (pip install -r requirements.txt)")
    
    try:
        import pydantic
        print(f"  ✅ pydantic installed")
    except ImportError:
        print(f"  ❌ pydantic not installed")
    
    try:
        import yaml
        print(f"  ✅ pyyaml installed")
    except ImportError:
        print(f"  ❌ pyyaml not installed")
    
    try:
        import aiohttp
        print(f"  ✅ aiohttp installed")
    except ImportError:
        print(f"  ❌ aiohttp not installed")

def check_directories():
    """Check required directories"""
    print("\n📁 Checking directories...")
    dirs = ['logs', 'production_artifacts']
    
    for d in dirs:
        if os.path.isdir(d):
            print(f"  ✅ {d}/ exists")
        else:
            os.makedirs(d, exist_ok=True)
            print(f"  ✅ {d}/ created")

def test_orchestrator():
    """Test basic orchestrator functionality"""
    print("\n🤖 Testing orchestrator...")
    try:
        from agent_orchestrator import RedTeamOrchestrator, ScopeValidator
        print(f"  ✅ Orchestrator imports successfully")
        
        # Test scope validator
        validator = ScopeValidator({
            'allowed_targets': ['192.168.1.0/24'],
            'disallowed_targets': ['192.168.1.1']
        })
        
        test_cases = [
            ('192.168.1.100', True),
            ('192.168.1.1', False),
            ('10.0.0.1', False),
        ]
        
        for target, expected in test_cases:
            result = validator.is_allowed(target)
            status = "✅" if result == expected else "❌"
            print(f"  {status} Scope check: {target} = {result} (expected {expected})")
        
        return True
    except Exception as e:
        print(f"  ❌ Orchestrator test failed: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("🛡️ Red Team App Installation Verification")
    print("=" * 60)
    print()
    
    # Change to app directory if needed
    if not os.path.exists('config.yaml'):
        print("❌ Not in redteam-app directory")
        print("Please run from the project root: cd redteam-app")
        return False
    
    results = []
    
    # Run all checks
    results.append(("Files", check_files()))
    results.append(("Config", check_config()))
    results.append(("Directories", check_directories()))
    check_python_dependencies()
    results.append(("Orchestrator", test_orchestrator()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Verification Summary")
    print("=" * 60)
    
    all_passed = True
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {check_name}")
        if not result:
            all_passed = False
    
    print()
    if all_passed:
        print("✅ Installation verification passed!")
        print("\nNext steps:")
        print("  1. Install Python dependencies: pip install -r requirements.txt")
        print("  2. Review and customize: cat config.yaml")
        print("  3. Build Docker images: docker-compose build")
        print("  4. Start services: ./run.sh")
        return True
    else:
        print("❌ Some checks failed. Please address the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
