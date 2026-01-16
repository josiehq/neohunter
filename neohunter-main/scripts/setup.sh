#!/bin/bash
# NeoHunter Setup Script
# Installs dependencies and configures the environment

set -e

echo "🎯 NeoHunter Setup"
echo "=================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${BLUE}📋 Checking prerequisites...${NC}"

# Check Go
if ! command -v go &> /dev/null; then
    echo -e "${RED}❌ Go is not installed${NC}"
    echo "Please install Go 1.21+ from https://golang.org/dl/"
    exit 1
fi
echo -e "${GREEN}✅ Go $(go version | awk '{print $3}')${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    echo "Please install Python 3.10+ from https://python.org"
    exit 1
fi
echo -e "${GREEN}✅ Python $(python3 --version | awk '{print $2}')${NC}"

# Check Node.js (for MCP servers)
if ! command -v node &> /dev/null; then
    echo -e "${YELLOW}⚠️  Node.js not found (optional for MCP servers)${NC}"
else
    echo -e "${GREEN}✅ Node.js $(node --version)${NC}"
fi

echo ""
echo -e "${BLUE}📦 Installing Go dependencies...${NC}"
cd "$(dirname "$0")/.."
go mod download
go mod tidy
echo -e "${GREEN}✅ Go dependencies installed${NC}"

echo ""
echo -e "${BLUE}🐍 Setting up Python environment...${NC}"

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r web/requirements.txt
echo -e "${GREEN}✅ Python dependencies installed${NC}"

echo ""
echo -e "${BLUE}📁 Creating directories...${NC}"
mkdir -p data
mkdir -p artifacts
mkdir -p logs
mkdir -p tmp
mkdir -p config
echo -e "${GREEN}✅ Directories created${NC}"

echo ""
echo -e "${BLUE}⚙️  Setting up configuration...${NC}"

# Copy example configs if not exists
if [ ! -f ".env" ]; then
    cat > .env << 'EOF'
# NeoHunter Environment Configuration
# Copy this file and fill in your values

# LLM API Keys
ANTHROPIC_API_KEY=your-anthropic-api-key-here
OPENAI_API_KEY=your-openai-api-key-here

# JobHunter Profile
HUNTER_USERNAME=your-username
HUNTER_EMAIL=your-email@example.com
HUNTER_PASSWORD=your-password

# Optional: MCP Server URLs
BROWSER_MCP_URL=http://localhost:3000
GHIDRA_MCP_URL=http://localhost:9000
BURP_MCP_URL=http://localhost:8080

# Application Settings
API_PORT=8080
LOG_LEVEL=info
ENABLE_JOBHUNTER=false
EOF
    echo -e "${GREEN}✅ Created .env file${NC}"
    echo -e "${YELLOW}⚠️  Please edit .env and add your API keys${NC}"
else
    echo -e "${YELLOW}ℹ️  .env already exists, skipping${NC}"
fi

echo ""
echo -e "${BLUE}🔨 Building NeoHunter...${NC}"
go build -o bin/neohunter cmd/neohunter/main.go
echo -e "${GREEN}✅ Build complete: bin/neohunter${NC}"

echo ""
echo -e "${BLUE}🧪 Running tests...${NC}"
go test ./... -v
echo -e "${GREEN}✅ Tests passed${NC}"

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo -e "${BLUE}📖 Next steps:${NC}"
echo "1. Edit .env and add your API keys"
echo "2. Review config/config.yaml"
echo "3. Start NeoHunter: ./scripts/run.sh"
echo "4. Open dashboard: http://localhost:8501"
echo ""
echo -e "${YELLOW}🎯 Happy Hunting!${NC}"
