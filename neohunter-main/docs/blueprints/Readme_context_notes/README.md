# 🎯 NeoHunter

**Elite Bug Bounty Agent - Cognitive Hunting at Scale**

NeoHunter is a semi-autonomous AI agent designed for bug hunters of every level. It combines:
- 🧠 **LLM-powered cognitive analysis** (Anthropic Claude, OpenAI GPT, Ollama)
- 🔧 **MCP tool integration** (Ghidra, Browser automation, Burp Suite)
- 🎯 **Cheeky JobHunter subprocess** (auto-applies to bug bounty platforms)
- 🌐 **Beautiful Streamlit dashboard**
- ⚡ **Go-powered orchestration** with goroutines

---

## 🚀 Quick Start

### Prerequisites

- **Go 1.21+** ([download](https://golang.org/dl/))
- **Python 3.10+** ([download](https://python.org))
- **Node.js 18+** (optional, for MCP servers)
- **15GB disk space** (for MCP tools)

### Installation
```bash
# Clone repository
git clone https://github.com/yourusername/neohunter.git
cd neohunter

# Run setup script
chmod +x scripts/setup.sh
./scripts/setup.sh

# Configure environment
cp .env.example .env
nano .env  # Add your API keys
```

### Configuration

Edit `.env` and add your credentials:
```bash
# Required
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Optional
OPENAI_API_KEY=sk-your-key-here
HUNTER_EMAIL=your-email@example.com
HUNTER_PASSWORD=your-password
```

### Run NeoHunter
```bash
# Start all components
./scripts/run.sh

# Or development mode with auto-reload
./scripts/run_dev.sh
```

Open your browser:
- **Dashboard**: http://localhost:8501
- **API**: http://localhost:8080

---

## 🏗️ Architecture
```
┌─────────────────────────────────────────┐
│         Streamlit Dashboard             │
│    (Python Web UI + Chat Interface)     │
└─────────────────┬───────────────────────┘
                  │ HTTP/WebSocket
┌─────────────────▼───────────────────────┐
│       Go Orchestrator (Main Brain)      │
│  ┌─────────────────────────────────┐    │
│  │  Safety Guardian                │    │
│  │  Session Manager                │    │
│  │  Artifact Store                 │    │
│  └─────────────────────────────────┘    │
└──┬────────┬────────┬──────────┬─────────┘
   │        │        │          │
   ▼        ▼        ▼          ▼
┌──────┐ ┌──────┐ ┌──────┐  ┌────────┐
│ LLM  │ │ MCP  │ │Agent │  │JobHunter│
│Manager│ │Clients│ │Pool │  │🎯 Subprocess│
└──────┘ └──────┘ └──────┘  └────────┘
   │        │
   ▼        ▼
Claude   Browser-use
GPT-4    Ghidra MCP
Ollama   Burp MCP
```

---

## 🧠 LLM Configuration

### Tier 1: Budget (Development)
- **Model**: Claude 3.5 Haiku / GPT-4o-mini
- **Cost**: ~$0.15-0.80 per 1M tokens
- **RAM**: 8-16GB
- **Use case**: Learning, testing, low-volume

### Tier 2: Production (Recommended) ⭐
- **Model**: Claude Sonnet 4 / GPT-4 Turbo
- **Cost**: ~$3.00-15.00 per 1M tokens
- **RAM**: 32-64GB
- **Use case**: Serious hunting, production deployments
- **Monthly**: ~$615 for 100 sessions

### Tier 3: Maximum Performance
- **Model**: Claude Opus 4 / o1-preview
- **Cost**: ~$15.00-75.00 per 1M tokens
- **RAM**: 128GB+
- **Use case**: Enterprise analysis, complex targets

### Local Option (Privacy)
- **Model**: Ollama Llama 3.1 70B
- **Cost**: Free
- **RAM**: 64GB+ (or 4090 24GB VRAM)
- **Use case**: Offline, privacy-sensitive targets

---

## 🎯 Features

### Core Capabilities
- ✅ **Cognitive Analysis**: LLM-powered reconnaissance and analysis
- ✅ **MCP Integration**: Browser automation, binary analysis, HTTP testing
- ✅ **Session Management**: Track multiple targets simultaneously
- ✅ **Artifact Storage**: Persist findings and analysis results
- ✅ **Chat Assistant**: Ask questions about your findings
- ✅ **Safety Guardian**: Scope enforcement and rate limiting

### 🎯 JobHunter (Cheeky Feature)
- Automatically applies to bug bounty programs
- Runs as background goroutine
- Supports HackerOne, Bugcrowd, Intigriti, YesWeHack
- Configurable filters (skills, tags, experience)
- Application tracking and statistics

---

## 📖 Usage Examples

### Start a Reconnaissance Session
```bash
# Via API
curl -X POST http://localhost:8080/api/workflow/recon \
  -H "Content-Type: application/json" \
  -d '{"target": "example.com"}'

# Via Dashboard
# Navigate to Sessions → New Session → Select "Reconnaissance"
```

### Chat with NeoHunter
```python
# Via API
import requests

response = requests.post("http://localhost:8080/api/chat", json={
    "message": "What vulnerabilities did we find?",
    "session_id": "your-session-id"
})

print(response.json()["response"])
```

### Check JobHunter Status
```bash
# Via API
curl http://localhost:8080/api/jobhunter/stats

# Via Dashboard
# Navigate to JobHunter 🎯 tab
```

---

## ⚙️ Configuration Files

- `config/config.yaml` - Main system configuration
- `config/agents.yaml` - Agent-specific settings
- `config/mcp_tools.yaml` - MCP tool definitions
- `config/job_platforms.yaml` - Bug bounty platform details
- `.env` - Environment variables and secrets

---

## 🔧 Development

### Project Structure
```
neohunter/
├── cmd/neohunter/          # Main entry point
├── internal/
│   ├── core/               # Orchestrator, session, safety
│   ├── agents/             # Agent implementations
│   ├── llm/                # LLM provider abstraction
│   ├── mcp/                # MCP client implementations
│   ├── storage/            # Artifact storage
│   └── api/                # HTTP API server
├── web/
│   ├── streamlit_app.py    # Main dashboard
│   └── components/         # Reusable UI components
├── config/                 # Configuration files
├── scripts/                # Setup and run scripts
└── docs/                   # Documentation
```

### Adding a New Agent

1. Create agent file: `internal/agents/your_agent.go`
2. Implement `Agent` interface
3. Register in orchestrator
4. Add configuration to `config/agents.yaml`

### Adding a New MCP Client

1. Create client: `internal/mcp/your_client.go`
2. Implement `MCPClient` interface
3. Register in orchestrator config
4. Add server details to `config/mcp_tools.yaml`

---

## 🧪 Testing
```bash
# Run all tests
go test ./... -v

# Run specific package tests
go test ./internal/llm -v

# Run with coverage
go test ./... -cover

# Python tests
pytest web/tests/
```

---

## 📊 Monitoring

### System Stats
```bash
# Via API
curl http://localhost:8080/api/system/stats

# Response
{
  "running": true,
  "active_sessions": 3,
  "artifact_count": 156,
  "llm_providers": ["anthropic", "ollama"],
  "jobhunter_stats": {
    "enabled": true,
    "total_applications": 47,
    "platforms_enabled": 3
  }
}
```

### Logs

- **Audit log**: `logs/audit.log` (all safety events)
- **Application log**: `logs/neohunter.log`
- **Streamlit log**: `logs/streamlit.log`

---

## 🛡️ Safety Features

- **Scope Validation**: Only test authorized targets
- **Rate Limiting**: Prevent aggressive scanning
- **Destructive Action Blocks**: Require confirmation for dangerous operations
- **Audit Logging**: Full traceability of all actions
- **Kill Switch**: Emergency stop for all operations

---

## 🤝 Contributing

We welcome contributions! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

See `CONTRIBUTING.md` for detailed guidelines.

---

## 📄 License

MIT License - see `LICENSE` file for details.

---

## 🙏 Acknowledgments

- **Anthropic** - Claude API
- **OpenAI** - GPT models
- **Ollama** - Local LLM hosting
- **MCP Community** - Tool integrations
- **Bug Bounty Platforms** - HackerOne, Bugcrowd, Intigriti

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/neohunter/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/neohunter/discussions)
- **Email**: neohunter@example.com

---

## 🎯 Happy Hunting!

Built with 🧠 and ☕ by the NeoHunter team.

**Remember**: Always hunt responsibly and within authorized scope.
