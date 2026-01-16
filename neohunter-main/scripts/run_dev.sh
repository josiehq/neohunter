#!/bin/bash
# Development mode with auto-reload

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Starting NeoHunter in development mode...${NC}"

# Load environment
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Function to cleanup
cleanup() {
    echo ""
    echo "Stopping development servers..."
    kill $(jobs -p) 2>/dev/null || true
    exit 0
}

trap cleanup SIGINT SIGTERM

# Watch and rebuild Go on changes
echo -e "${BLUE}📦 Starting Go with auto-reload...${NC}"
if command -v air &> /dev/null; then
    air &
    GO_PID=$!
else
    echo -e "${YELLOW}⚠️  'air' not found. Install with: go install github.com/cosmtrek/air@latest${NC}"
    echo "Running without auto-reload..."
    go build -o bin/neohunter cmd/neohunter/main.go
    ./bin/neohunter &
    GO_PID=$!
fi

sleep 3

# Start Streamlit in dev mode
echo -e "${BLUE}🌐 Starting Streamlit with auto-reload...${NC}"
source venv/bin/activate
cd web
streamlit run streamlit_app.py --server.port 8501 --server.runOnSave true &
STREAMLIT_PID=$!

echo ""
echo -e "${GREEN}✅ Development servers running${NC}"
echo "  - Go API will auto-reload on .go file changes"
echo "  - Streamlit will auto-reload on .py file changes"
echo ""

wait
