#!/bin/bash
# Install MCP Tools for NeoHunter

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}🔧 Installing MCP Tools...${NC}"
echo ""

MCP_DIR="./mcp-tools"
mkdir -p "$MCP_DIR"

# Browser-use MCP (if using Node.js based)
if command -v npm &> /dev/null; then
    echo -e "${BLUE}📦 Installing browser-use MCP...${NC}"

    if [ ! -d "$MCP_DIR/browser-use" ]; then
        git clone https://github.com/browser-use/mcp-server "$MCP_DIR/browser-use"
        cd "$MCP_DIR/browser-use"
        npm install
        cd -
        echo -e "${GREEN}✅ browser-use MCP installed${NC}"
    else
        echo -e "${YELLOW}ℹ️  browser-use already installed${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  npm not found, skipping browser-use MCP${NC}"
fi

echo ""

# Ghidra MCP
echo -e "${BLUE}📦 Installing Ghidra MCP...${NC}"
if [ ! -d "$MCP_DIR/ghidra-mcp" ]; then
    git clone https://github.com/LaurieWired/GhidraMCP "$MCP_DIR/ghidra-mcp"
    echo -e "${GREEN}✅ Ghidra MCP installed${NC}"
    echo -e "${YELLOW}⚠️  Note: You'll need Ghidra installed separately${NC}"
else
    echo -e "${YELLOW}ℹ️  Ghidra MCP already installed${NC}"
fi

echo ""

# Burp Suite MCP
echo -e "${BLUE}📦 Installing Burp Suite MCP...${NC}"
if [ ! -d "$MCP_DIR/burp-mcp" ]; then
    git clone https://github.com/PortSwigger/mcp-server "$MCP_DIR/burp-mcp"
    echo -e "${GREEN}✅ Burp Suite MCP installed${NC}"
    echo -e "${YELLOW}⚠️  Note: Requires Burp Suite Pro with MCP extension${NC}"
else
    echo -e "${YELLOW}ℹ️  Burp Suite MCP already installed${NC}"
fi

echo ""
echo -e "${GREEN}✅ MCP tools installation complete!${NC}"
echo ""
echo -e "${BLUE}📋 Next steps:${NC}"
echo "1. Configure MCP server URLs in config/config.yaml"
echo "2. Start MCP servers before running NeoHunter"
echo "3. See docs/MCP_SETUP.md for detailed instructions"
