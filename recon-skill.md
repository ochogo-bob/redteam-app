# Red Team Security Assessment Skills

This directory contains skill definitions for the autonomous red team system. Each skill file outlines the step-by-step methodology, tools, and protocols for specific security assessment tasks.

## Available Skills

- **recon-skill.md** - Reconnaissance methodology and active/passive information gathering
- **vuln-scan-skill.md** - Vulnerability scanning and assessment procedures  
- **exploit-generation-skill.md** - Safe exploit development and proof-of-concept generation
- **reporting-skill.md** - Artifact generation and final report compilation

---

## Skill Execution Rules

1. **Scope Check First**: Every skill must validate targets against scope configuration before executing
2. **No Surprises**: Skills must be deterministic and output consistent, structured results
3. **Audit Everything**: Every tool invocation and result must be logged
4. **Approve Destructive**: Any action modifying target system requires human approval
5. **Isolation**: Tool execution must occur in Docker containers to prevent system damage
6. **Handoff Protocol**: Output must conform to standardized formats for agent-to-agent communication

---

## Skill Chain

```
Recon Skill
    ↓ (structured output)
Vuln-Scan Skill  
    ↓ (vulnerability list)
Exploit-Generation Skill
    ↓ (PoC exploits + remediation)
Reporting Skill
    ↓ (final artifact)
Final Red Team Report
```
