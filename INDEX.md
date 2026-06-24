# 📚 Red Team App - Complete File Index

## Quick Navigation

### 🚀 Start Here
1. **QUICKSTART.md** - 5-minute setup and quick commands
2. **README.md** - Full documentation and features
3. **config.yaml** - Configuration (IMPORTANT: set your scope!)

### 🤖 Understanding the System
1. **agents.md** - Agent roles and responsibilities
2. **BUILD_COMPLETE.md** - Project completion summary

### 🧠 Agent Workflows
1. **recon-skill.md** - How @recon agent works
2. **vuln-scan-skill.md** - How @vuln-scanner agent works  
3. **exploit-generation-skill.md** - How @exploit-dev agent works
4. **reporting-skill.md** - How reports are generated

### 💻 Application Code
1. **agent_orchestrator.py** - Main application engine
2. **nmap_wrapper.py** - Network scanning service (port 8001)
3. **sqlmap_wrapper.py** - SQL injection testing (port 8002)

### 🐳 Deployment & Infrastructure
1. **Dockerfile** - Container definition
2. **docker-compose.yml** - Multi-service orchestration
3. **requirements.txt** - Python dependencies
4. **run.sh** - Startup script (executable)

### ✅ Testing & Setup
1. **verify_installation.py** - Installation checker
2. **.gitignore** - Version control rules

---

## 📂 File Organization by Purpose

### Configuration
```
config.yaml          (778 B)   - Scope, safety, MCP endpoints
```

### Core Application  
```
agent_orchestrator.py     (10.8 KB) - Task orchestration
nmap_wrapper.py           (2.8 KB)  - Network scanning MCP
sqlmap_wrapper.py         (3.7 KB)  - SQL injection MCP
```

### Agent & Skill Definitions
```
agents.md                       (6.6 KB)  - Agent definitions
recon-skill.md                  (1.4 KB)  - Recon methodology
vuln-scan-skill.md              (3.9 KB)  - Vuln scanning
exploit-generation-skill.md     (7.9 KB)  - Exploit research
reporting-skill.md              (8.5 KB)  - Report generation
```

### Docker & Deployment
```
Dockerfile                (549 B)  - Container definition
docker-compose.yml        (810 B)  - Service orchestration
requirements.txt          (83 B)   - Python deps
run.sh                    (1.2 KB) - Startup script
```

### Documentation
```
README.md                      (9.2 KB)  - Full docs
QUICKSTART.md                  (5.3 KB)  - Quick reference
BUILD_COMPLETE.md              (13.6 KB) - Completion summary
INDEX.md                       (THIS FILE)
```

### Utilities
```
verify_installation.py    (5.7 KB) - Installation checker
.gitignore               (604 B)   - Git rules
.placeholder             (38 B)    - Directory marker
```

---

## 📊 Statistics

### Code
- **Python Code**: 17.3 KB (3 main files)
- **Config**: 778 B
- **Total Code**: ~18 KB

### Documentation  
- **Skills**: 28 KB (5 documents)
- **Project Docs**: 28 KB (4 documents)
- **Total Docs**: ~56 KB

### Infrastructure
- **Docker**: 1.3 KB (2 files + requirements)
- **Scripts**: 7 KB (startup + verification)

### Total Project: ~82 KB (19 files)

---

## 🎯 How to Use Each File

### 1. Setup & Configuration
```
Read: QUICKSTART.md (5 min)
       → Follow 5-minute setup
Read: config.yaml 
       → Customize allowed_targets & disallowed_targets
Run: python verify_installation.py
     → Confirms everything is ready
```

### 2. Understanding the System
```
Read: agents.md
     → Learn @orchestrator, @recon, @vuln-scanner, @exploit-dev roles
Read: agents.md communication protocol section
     → See how agents interact
```

### 3. Learning Workflows
```
Read: recon-skill.md (10 min)
     → Understand reconnaissance process
Read: vuln-scan-skill.md (10 min)
     → Understand vulnerability scanning
Read: exploit-generation-skill.md (15 min)
     → Understand safe exploit research
Read: reporting-skill.md (10 min)
     → Understand report compilation
```

### 4. Running the System
```
Run: ./run.sh
    → Builds and starts Docker services
Run: docker-compose exec orchestrator python agent_orchestrator.py
    → Executes a test engagement
View: logs/audit.log
    → See audit trail
```

### 5. Deployment
```
Edit: config.yaml
    → Set your target scope
Build: docker-compose build
Start: docker-compose up -d
Monitor: docker-compose logs -f
```

---

## 🔗 File Dependencies

```
config.yaml
    ├─ agent_orchestrator.py (reads config)
    ├─ nmap_wrapper.py (reads scope)
    └─ sqlmap_wrapper.py (reads scope)

agent_orchestrator.py
    ├─ ScopeValidator (from agents.md concepts)
    ├─ RedTeamTask (from agents.md)
    └─ AuditLogger

agents.md (defines)
    ├─ @orchestrator role
    ├─ @recon role
    ├─ @vuln-scanner role
    └─ @exploit-dev role

*-skill.md files (define)
    ├─ Workflows
    ├─ Tool usage
    └─ Output formats

docker-compose.yml (orchestrates)
    ├─ nmap_wrapper.py (port 8001)
    ├─ sqlmap_wrapper.py (port 8002)
    └─ agent_orchestrator.py

requirements.txt (specifies)
    ├─ fastapi
    ├─ uvicorn
    ├─ pydantic
    ├─ aiohttp
    └─ pyyaml
```

---

## 📖 Reading Paths

### For Developers
1. README.md - Architecture overview
2. agents.md - Agent design
3. agent_orchestrator.py - Implementation study
4. *-skill.md - Workflow details

### For Security Teams
1. QUICKSTART.md - Setup
2. agents.md - Agent capabilities
3. *-skill.md - What each agent does
4. config.yaml - Scope control
5. BUILD_COMPLETE.md - Features list

### For DevOps/Infrastructure
1. docker-compose.yml - Services
2. Dockerfile - Container spec
3. requirements.txt - Dependencies
4. run.sh - Startup procedure
5. QUICKSTART.md - Operations

### For New Users
1. QUICKSTART.md - 5-minute start
2. README.md - Features & setup
3. agents.md - Quick agent overview
4. config.yaml - Customize scope
5. verify_installation.py - Check setup

---

## 🆘 Finding What You Need

### "How do I set it up?"
→ QUICKSTART.md (5 min) or README.md (full)

### "What are the agents?"
→ agents.md (roles & communication)

### "How does recon work?"
→ recon-skill.md

### "How does vulnerability scanning work?"
→ vuln-scan-skill.md

### "How are exploits handled?"
→ exploit-generation-skill.md (with safety constraints)

### "What's the output format?"
→ reporting-skill.md

### "How do I start Docker?"
→ run.sh or docker-compose.yml

### "How do I verify everything works?"
→ verify_installation.py

### "What's the current status?"
→ BUILD_COMPLETE.md

### "Is there a quick reference?"
→ QUICKSTART.md

---

## 🔐 Critical Files

These files affect security - review carefully:

1. **config.yaml** - Defines scope (CRITICAL!)
2. **agents.md** - Approval workflow
3. **exploit-generation-skill.md** - Safety constraints
4. **agent_orchestrator.py** - Scope validation
5. ***_wrapper.py files** - Tool safety limits

---

## 📝 Before Running

✅ Read:
- [ ] QUICKSTART.md
- [ ] config.yaml
- [ ] agents.md (approval section)
- [ ] BUILD_COMPLETE.md

✅ Check:
- [ ] Scope is correct in config.yaml
- [ ] No production systems in allowed_targets
- [ ] Approval is required for destructive actions
- [ ] Docker is installed

✅ Run:
- [ ] `python verify_installation.py`
- [ ] Fix any issues
- [ ] Run `./run.sh`

---

## 🎯 Implementation Status

**Phase 1-2: COMPLETE ✅**
- All agent definitions written
- All skill documents created
- Core application code written
- Configuration system working
- Safety framework in place
- Docker infrastructure ready
- Documentation complete

**Phase 3-6: Pending**
- Enhanced MCP tool integration
- Full agent implementation
- Comprehensive testing
- Advanced reporting

---

## 📞 Quick Lookup Table

| I want to... | Read this | Time |
|-------------|-----------|------|
| Set up quickly | QUICKSTART.md | 5 min |
| Understand agents | agents.md | 15 min |
| Learn recon process | recon-skill.md | 10 min |
| Learn scanning | vuln-scan-skill.md | 10 min |
| Learn exploits | exploit-generation-skill.md | 15 min |
| Learn reporting | reporting-skill.md | 10 min |
| Configure scope | config.yaml | 5 min |
| Start services | run.sh | 1 min |
| Verify setup | verify_installation.py | 2 min |
| View full docs | README.md | 20 min |
| Understand status | BUILD_COMPLETE.md | 10 min |

---

## ✨ Key Files to Remember

**Must Read Before Running:**
1. QUICKSTART.md
2. config.yaml
3. agents.md (safety section)

**Core Application:**
1. agent_orchestrator.py
2. agents.md
3. *-skill.md files

**Deployment:**
1. docker-compose.yml
2. Dockerfile
3. run.sh

**Configuration:**
1. config.yaml
2. requirements.txt

---

**Last Updated**: 2024-01-01  
**Total Files**: 19  
**Total Size**: ~82 KB  
**Version**: 1.0.0
