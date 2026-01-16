#!/bin/bash
# NeoHunter Quick Start Script
# One-command deployment and startup for OpenSUSE Leap 16

set -e

echo "🎯 NeoHunter Quick Start"
echo "======================="

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }

# Check if we're in the right directory
if [ ! -f "setup.sh" ]; then
    echo "❌ setup.sh not found. Please run this script from the NeoHunter root directory."
    exit 1
fi

print_status "Starting NeoHunter quick deployment..."

# Step 1: Run setup
print_status "Step 1/4: Running system setup..."
chmod +x setup.sh
./setup.sh

# Step 2: Validate installation
print_status "Step 2/4: Validating installation..."
if [ -f "interface/quick_test.py" ]; then
    cd interface && python quick_test.py && cd ..
else
    print_warning "Quick test not found, skipping validation"
fi

# Step 3: Run basic tests
print_status "Step 3/4: Running basic tests..."
chmod +x test_runner.py
python test_runner.py --type all --verbose || print_warning "Some tests failed, but continuing..."

# Step 4: Start the application
print_status "Step 4/4: Starting NeoHunter..."

# Check if we're in the right directory
APP_DIR="$HOME/neohunter"
if [ -d "$APP_DIR" ]; then
    print_status "Found installation at $APP_DIR"
    cd "$APP_DIR"
    
    if [ -f "start.sh" ]; then
        print_status "Starting NeoHunter service..."
        chmod +x start.sh
        ./start.sh
    else
        print_status "Starting Streamlit directly..."
        source venv/bin/activate
        cd interface
        streamlit run demo.py --server.port 8501 --server.address 0.0.0.0
    fi
else
    print_status "Starting from current directory..."
    # Install dependencies if needed
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    source venv/bin/activate
    pip install -r interface/requirements.txt
    
    # Start the demo
    cd interface
    streamlit run demo.py --server.port 8501 --server.address 0.0.0.0
fi

print_success "🎉 NeoHunter is starting up!"
echo ""
echo "🌐 Access Points:"
echo "  • Demo Interface: http://localhost:8501"
echo "  • Full Interface: http://localhost:8501 (use main.py)"
echo ""
echo "🧪 Testing Tools:"
echo "  • Interactive Tests: python interactive_test.py"
echo "  • MCP Validator: python mcp_validator.py"
echo "  • Widget Tester: python widget_tester.py"
echo "  • Peripheral Monitor: python peripheral_monitor.py"
echo ""
echo "📚 Documentation:"
echo "  • README: interface/README.md"
echo "  • Setup Guide: setup.sh --help"
echo ""
print_success "Ready to hunt! 🎯"
