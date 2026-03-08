# AI Employee - Bronze Tier

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

This is the **Bronze Tier** (Foundation) implementation of the Personal AI Employee Hackathon 0. It provides the basic infrastructure for an AI agent that proactively manages personal and business affairs using **Claude Code** as the reasoning engine and **Obsidian** as the management dashboard.

## 📋 Bronze Tier Deliverables

- [x] Obsidian vault with `Dashboard.md` and `Company_Handbook.md`
- [x] One working Watcher script (File System monitoring)
- [x] Claude Code integration for reading/writing to vault
- [x] Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`
- [x] Orchestrator for workflow management

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    PERSONAL AI EMPLOYEE                         │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SOURCES                           │
│         Files (dropped in Inbox folder)                         │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Filesystem Watcher (Python)                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Local)                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ /Needs_Action/  │ /Plans/  │ /Done/  │ /Logs/            │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ Dashboard.md    │ Company_Handbook.md │ Business_Goals.md│  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REASONING LAYER                              │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                      CLAUDE CODE                          │ │
│  │   Read → Think → Plan → Write → Request Approval          │ │
│  └───────────────────────────────────────────────────────────┘ │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Orchestrator.py (Master Process)             │ │
│  │   Folder Watching │ Process Management │ Dashboard Update │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
AI_Employee_Vault/              # Obsidian vault (open this in Obsidian)
├── Dashboard.md                # Real-time status dashboard
├── Company_Handbook.md         # Rules of engagement
├── Business_Goals.md           # Q1 2026 objectives
├── Inbox/                      # Drop folder for files
├── Needs_Action/               # Items requiring attention
├── Done/                       # Completed items
├── Plans/                      # Action plans
├── Pending_Approval/           # Awaiting human approval
├── Approved/                   # Approved actions
├── Rejected/                   # Rejected actions
├── Logs/                       # Audit logs
├── Accounting/                 # Financial records
├── Briefings/                  # CEO briefings
└── Files/                      # Processed files
└── scripts/                    # Python scripts and setup files
    ├── README.md               # This file
    ├── requirements.txt        # Python dependencies
    ├── .env.example            # Environment variables template
    ├── base_watcher.py         # Base class for all watchers
    ├── filesystem_watcher.py   # File system monitoring
    └── orchestrator.py         # Master orchestration process
```

## 🚀 Quick Start

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base |
| [Claude Code](https://claude.com/product/claude-code) | Active subscription | Reasoning engine |
| [Node.js](https://nodejs.org/) | v24+ LTS | MCP servers (future) |

### Installation

1. **Open the vault in Obsidian:**
   - Open Obsidian
   - Click "Open folder as vault"
   - Select `D:\hackathon-0\bronze-tier\AI_Employee_Vault`

2. **Set up Python environment:**
   ```bash
   # Navigate to scripts folder
   cd "D:\hackathon-0\bronze-tier\AI_Employee_Vault\scripts"
   
   # Create virtual environment (optional but recommended)
   python -m venv venv
   
   # Activate virtual environment
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   # Copy environment template
   copy .env.example .env
   
   # Edit .env and set VAULT_PATH to your vault location
   ```

### Running the System

1. **Start the Filesystem Watcher:**
   ```bash
   cd "D:\hackathon-0\bronze-tier\AI_Employee_Vault\scripts"
   python scripts/filesystem_watcher.py --vault-path ".."
   ```

2. **Start the Orchestrator (in a new terminal):**
   ```bash
   cd "D:\hackathon-0\bronze-tier\AI_Employee_Vault\scripts"
   python scripts/orchestrator.py --vault-path ".." --auto-process
   ```

3. **Test the system:**
   - Drop a file into `../Inbox/`
   - Watcher creates an action file in `../Needs_Action/`
   - Orchestrator triggers Claude Code to process it
   - Check `../Dashboard.md` for updates

## 📖 Usage Guide

### How It Works

1. **Perception:** The Filesystem Watcher monitors the `/Inbox` folder for new files
2. **Action File Creation:** When a file is dropped, an action file is created in `/Needs_Action`
3. **Reasoning:** Claude Code reads the action file and determines next steps
4. **Execution:** Actions are taken or approval requests are created
5. **Completion:** Items are moved to `/Done` when complete

### Folder Workflow

```
/Inbox → (file dropped) → Watcher creates action file → /Needs_Action
                                                    ↓
/Rejected ← (if rejected) ← /Pending_Approval ← (if approval needed)
    ↓                           ↓
/Done ← (when complete) ← /Approved ← (human approves)
```

### Markdown File Schema

All action files use YAML frontmatter:

```yaml
---
type: file_drop|email|whatsapp|approval_request
original_name: filename.txt
file_path: /path/to/file
file_size: 1024
created: 2026-01-07T10:30:00Z
status: pending|in_progress|done|approved|rejected
---
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# Required
VAULT_PATH=.

# Optional
DEV_MODE=true           # Prevents real external actions
DRY_RUN=true            # Logs actions without executing
LOG_LEVEL=INFO          # Debug, Info, Warning, Error
ORCHESTRATOR_CHECK_INTERVAL=30  # Seconds between checks
```

### Claude Code Integration

To enable automatic Claude Code processing:

1. Install Claude Code:
   ```bash
   npm install -g @anthropic/claude-code
   ```

2. Authenticate:
   ```bash
   claude login
   ```

3. Run orchestrator with `--auto-process` flag

## 🧪 Testing

### Test the Filesystem Watcher

1. Start the watcher:
   ```bash
   cd "D:\hackathon-0\bronze-tier\AI_Employee_Vault\scripts"
   python scripts/filesystem_watcher.py --vault-path ".."
   ```

2. Drop a test file:
   ```bash
   echo "Test content" > "..\Inbox\test.txt"
   ```

3. Check `../Needs_Action/` for a new action file

### Test the Orchestrator

1. Start the orchestrator:
   ```bash
   cd "D:\hackathon-0\bronze-tier\AI_Employee_Vault\scripts"
   python scripts/orchestrator.py --vault-path ".."
   ```

2. Check logs in `../Logs/` folder

3. Verify Dashboard.md is being updated

## 🛡️ Security

### Best Practices

1. **Never commit `.env`** - Contains sensitive credentials
2. **Use `DEV_MODE=true`** during development
3. **Review logs regularly** in `/Logs/`
4. **Start with `DRY_RUN=true`** to test without real actions
5. **Use approval workflow** for sensitive operations

### Credential Management

- Store API keys in environment variables, not code
- Use Windows Credential Manager or similar for sensitive data
- Rotate credentials regularly
- Never share your `.env` file

## 📊 Monitoring

### Dashboard

Open `Dashboard.md` in Obsidian to see:
- Pending actions count
- Pending approvals count
- Tasks completed today
- Recent activity log
- System status

### Logs

Check `Logs/` folder for:
- `orchestrator_YYYY-MM-DD.log` - Orchestrator activity
- `watcher_YYYY-MM-DD.log` - Watcher activity
- `YYYY-MM-DD.jsonl` - Audit log (JSON Lines format)

## 🚧 Troubleshooting

### Common Issues

**Watcher not detecting files:**
- Ensure the watcher process is running
- Check that `Inbox/` folder exists
- Verify file permissions

**Claude Code not found:**
```bash
npm install -g @anthropic/claude-code
claude --version
```

**Orchestrator not processing:**
- Check logs in `Logs/` folder
- Ensure `--auto-process` flag is set
- Verify Claude Code is authenticated

## 📈 Next Steps (Silver Tier)

After completing Bronze Tier, consider adding:

1. **Gmail Watcher** - Monitor email for important messages
2. **WhatsApp Watcher** - Monitor WhatsApp for keywords
3. **MCP Server** - Enable external actions (send emails, etc.)
4. **Approval Workflow** - Human-in-the-loop for sensitive actions
5. **Scheduled Tasks** - Daily briefings via cron/Task Scheduler

## 📚 Resources

- [Main Hackathon Document](../Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Claude Code Documentation](https://claude.com/product/claude-code)
- [Obsidian Help](https://help.obsidian.md/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Agent Skills Documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

## 🤝 Community

**Weekly Research Meeting:** Wednesdays at 10:00 PM PKT
- [Zoom Link](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
- Meeting ID: 871 8870 7642
- Passcode: 744832

## 📝 License

This project is part of the Personal AI Employee Hackathon 0. Share and learn!

---

*Built with ❤️ for the AI Employee Hackathon 0*
*Version: 0.1 (Bronze Tier)*
