# Bronze Tier - Personal AI Employee Hackathon

## Project Overview

This directory contains the **Bronze Tier** (Foundation) level of the "Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026" project. The goal is to build a "Digital FTE" (Full-Time Equivalent) - an AI agent that proactively manages personal and business affairs using **Claude Code** as the reasoning engine and **Obsidian** as the management dashboard.

### Architecture Summary

| Component | Role | Technology |
|-----------|------|------------|
| **The Brain** | Reasoning engine | Claude Code |
| **The Memory/GUI** | Dashboard & long-term memory | Obsidian (local Markdown) |
| **The Senses** | Watchers monitoring Gmail, WhatsApp, filesystems | Python scripts |
| **The Hands** | External actions (email, payments, etc.) | MCP (Model Context Protocol) servers |

### Key Concepts

- **Local-first**: All data stored locally in Obsidian vault for privacy and accessibility
- **Agent Engineering**: Moving beyond prompt engineering to building autonomous agents
- **Watcher Pattern**: Lightweight Python scripts monitor inputs and create `.md` files in `/Needs_Action` folder
- **Ralph Wiggum Loop**: A Stop hook pattern that keeps Claude iterating until tasks are complete
- **Human-in-the-Loop (HITL)**: Sensitive actions require approval before execution

## Directory Structure

```
bronze-tier/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main hackathon blueprint
├── skills-lock.json          # Skill dependencies (browsing-with-playwright)
├── QWEN.md                   # This file - project context
└── .qwen/
    └── skills/
        └── browsing-with-playwright/  # Playwright automation skill
            ├── SKILL.md
            ├── references/
            │   └── playwright-tools.md
            └── scripts/
                ├── mcp-client.py
                ├── start-server.sh
                ├── stop-server.sh
                └── verify.py
```

## Bronze Tier Deliverables (8-12 hours)

Minimum viable deliverables for this tier:

1. **Obsidian Vault Setup**
   - `Dashboard.md` - Real-time summary
   - `Company_Handbook.md` - Rules of engagement

2. **Watcher Script**
   - One working watcher (Gmail OR filesystem monitoring)

3. **Claude Code Integration**
   - Successfully reading from and writing to the vault

4. **Folder Structure**
   - `/Inbox` - Incoming items
   - `/Needs_Action` - Items requiring attention
   - `/Done` - Completed items

5. **Agent Skills**
   - All AI functionality implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

## Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base & dashboard |
| Python | 3.13+ | Sentinel scripts & orchestration |
| Node.js | v24+ LTS | MCP servers & automation |
| GitHub Desktop | Latest | Version control |

## Building and Running

### Initial Setup

```bash
# 1. Create Obsidian vault
mkdir AI_Employee_Vault
cd AI_Employee_Vault

# 2. Create folder structure
mkdir -p Inbox Needs_Action Done Plans Pending_Approved

# 3. Verify Claude Code
claude --version

# 4. Set up Python environment (using uv)
uv init
uv add watchdog google-api-python-client playwright
```

### Running a Watcher Script

```bash
# Example: Filesystem watcher
python scripts/filesystem_watcher.py --vault-path /path/to/vault

# Example: Gmail watcher (requires credentials)
python scripts/gmail_watcher.py --vault-path /path/to/vault --credentials /path/to/creds.json
```

### Starting Claude Code with Ralph Wiggum Loop

```bash
# Start autonomous processing loop
claude --prompt "Process all files in /Needs_Action, move to /Done when complete"
```

## Development Conventions

### Coding Style
- Python scripts follow PEP 8 conventions
- Use type hints for function signatures
- Implement logging for all watcher scripts

### Testing Practices
- Each watcher should have error handling and graceful degradation
- Log all actions for audit purposes
- Test watchers individually before integration

### File Naming Conventions
- Watcher scripts: `*_watcher.py` (e.g., `gmail_watcher.py`)
- Action files: `<TYPE>_<ID>.md` (e.g., `EMAIL_abc123.md`)
- Approval files: `APPROVAL_<Description>_<Date>.md`

### Markdown Schema
All `.md` files in the vault use YAML frontmatter:

```yaml
---
type: email|whatsapp|file_drop|approval_request
from: sender@example.com
subject: Subject line
received: 2026-01-07T10:30:00Z
priority: high|normal|low
status: pending|in_progress|done
---
```

## Higher Tiers (For Reference)

| Tier | Estimated Time | Additional Features |
|------|----------------|---------------------|
| **Silver** | 20-30 hours | Multiple watchers, MCP server, HITL workflow, scheduling |
| **Gold** | 40+ hours | Full integration, Odoo accounting, social media, weekly briefings |
| **Platinum** | 60+ hours | Cloud deployment, 24/7 operation, multi-agent sync |

## Resources

- **Main Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Ralph Wiggum Pattern**: [GitHub Reference](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- **Agent Skills**: [Claude Docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- **MCP Servers**: [Model Context Protocol](https://github.com/AlanOgic/mcp-odoo-adv)

## Community

**Weekly Research Meeting**: Wednesdays at 10:00 PM PKT on Zoom
- First meeting: January 7th, 2026
- [Zoom Link](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
- [YouTube Archive](https://www.youtube.com/@panaversity)
