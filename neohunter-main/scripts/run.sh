#!/bin/bash
# NeoHunter Run Script
# Starts all components

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}🎯 Starting NeoHunter...${NC}"
echo ""

# Load environment
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}🛑 Shutting down...${NC}"
    kill $(jobs -p) 2>/dev/null || true
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start Go backend
echo -e "${BLUE}🚀 Starting orchestrator...${NC}"
./bin/neohunter --port ${API_PORT:-8080} ${ENABLE_JOBHUNTER:+--jobhunter} &
BACKEND_PID=$!
echo -e "${GREEN}✅ Orchestrator started (PID: $BACKEND_PID)${NC}"

# Wait for backend to be ready
echo -e "${BLUE}⏳ Waiting for API server...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:${API_PORT:-8080}/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ API server ready${NC}"
        break
    fi
    sleep 1
done

echo ""

# Start Streamlit dashboard
echo -e "${BLUE}🌐 Starting web dashboard...${NC}"
source venv/bin/activate
cd web
streamlit run streamlit_app.py --server.port 8501 --server.headless true &
STREAMLIT_PID=$!
echo -e "${GREEN}✅ Dashboard started (PID: $STREAMLIT_PID)${NC}"

echo ""
echo -e "${GREEN}🎉 NeoHunter is running!${NC}"
echo ""
echo -e "${BLUE}📍 URLs:${NC}"
echo "  API Server:  http://localhost:${API_PORT:-8080}"
echo "  Dashboard:   http://localhost:8501"
echo "  API Docs:    http://localhost:${API_PORT:-8080}/docs (soon)"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop${NC}"
echo ""

# Wait for all background jobs
wait
