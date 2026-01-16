#!/bin/bash
# NeoHunter OpenSUSE Leap 16 Setup Script
# Complete installation and configuration for NeoHunter

set -e

echo "🎯 NeoHunter OpenSUSE Leap 16 Setup"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root for security reasons."
   print_status "Please run as a regular user with sudo privileges."
   exit 1
fi

# Detect OpenSUSE Leap version
print_status "Detecting OpenSUSE Leap version..."
if [ -f /etc/os-release ]; then
    . /etc/os-release
    if [[ $ID == "opensuse-leap" ]]; then
        print_success "Detected OpenSUSE Leap $VERSION"
    else
        print_error "This script is designed for OpenSUSE Leap. Detected: $ID"
        exit 1
    fi
else
    print_error "Cannot detect operating system version."
    exit 1
fi

# Update system packages
print_status "Updating system packages..."
sudo zypper update -y

# Install system dependencies
print_status "Installing system dependencies..."
sudo zypper install -y \
    python3 \
    python3-pip \
    python3-venv \
    nodejs18 \
    npm18 \
    git \
    curl \
    wget \
    vim \
    htop \
    tree \
    make \
    gcc \
    g++ \
    openssl \
    ca-certificates \
    firewall-config \
    systemd-devel

# Install Python development headers
print_status "Installing Python development dependencies..."
sudo zypper install -y python3-devel

# Check Python version
python3_version=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
required_version="3.10"

if [[ "$(printf '%s\n' "$required_version" "$python3_version" | sort -V | head -n1)" != "$required_version" ]]; then
    print_error "Python 3.10+ required. Found: $python3_version"
    exit 1
fi

print_success "Python version check passed: $python3_version"

# Create NeoHunter user and group (optional)
print_status "Setting up NeoHunter user..."
if ! id "neohunter" &>/dev/null; then
    sudo useradd -m -s /bin/bash neohunter
    print_success "Created neohunter user"
fi

# Create application directory
APP_DIR="$HOME/neohunter"
if [ ! -d "$APP_DIR" ]; then
    print_status "Creating application directory: $APP_DIR"
    mkdir -p "$APP_DIR"
fi

cd "$APP_DIR"

# Create virtual environment
print_status "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python requirements
print_status "Installing Python requirements..."
if [ -f "interface/requirements.txt" ]; then
    pip install -r interface/requirements.txt
else
    print_warning "requirements.txt not found, installing basic dependencies..."
    pip install streamlit requests websocket-client plotly pandas numpy
fi

# Install additional development tools
print_status "Installing development tools..."
pip install \
    pytest \
    black \
    flake8 \
    mypy \
    pre-commit \
    bandit \
    safety

# Install Node.js dependencies if package.json exists
if [ -f "package.json" ]; then
    print_status "Installing Node.js dependencies..."
    npm install
fi

# Setup firewall rules
print_status "Configuring firewall..."
sudo firewall-cmd --permanent --add-port=8501/tcp  # Streamlit
sudo firewall-cmd --permanent --add-port=8080/tcp  # API
sudo firewall-cmd --permanent --add-port=8081/tcp  # WebSocket
sudo firewall-cmd --reload

# Create systemd service
print_status "Creating systemd service..."
sudo tee /etc/systemd/system/neohunter.service > /dev/null <<EOF
[Unit]
Description=NeoHunter Elite Bug Bounty Agent
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
ExecStart=$APP_DIR/venv/bin/python -m streamlit run interface/main.py --server.port 8501 --server.address 0.0.0.0
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
sudo systemctl daemon-reload

# Create desktop shortcut
print_status "Creating desktop shortcuts..."
mkdir -p "$HOME/Desktop"
tee "$HOME/Desktop/NeoHunter.desktop" > /dev/null <<EOF
[Desktop Entry]
Name=NeoHunter
Comment=Elite Bug Bounty Agent Dashboard
Exec=$APP_DIR/venv/bin/python -m streamlit run $APP_DIR/interface/main.py
Icon=applications-development
Terminal=true
Type=Application
Categories=Development;Security;
EOF

chmod +x "$HOME/Desktop/NeoHunter.desktop"

# Create start script
print_status "Creating start scripts..."
tee "$APP_DIR/start.sh" > /dev/null <<EOF
#!/bin/bash
source $APP_DIR/venv/bin/activate
cd $APP_DIR
echo "🎯 Starting NeoHunter..."
echo "Dashboard: http://localhost:8501"
echo "API: http://localhost:8080"
python -m streamlit run interface/main.py --server.port 8501 --server.address 0.0.0.0
EOF

chmod +x "$APP_DIR/start.sh"

# Create service management scripts
tee "$APP_DIR/enable_service.sh" > /dev/null <<EOF
#!/bin/bash
sudo systemctl enable neohunter
sudo systemctl start neohunter
echo "NeoHunter service enabled and started"
echo "Access at: http://localhost:8501"
EOF

chmod +x "$APP_DIR/enable_service.sh"

tee "$APP_DIR/disable_service.sh" > /dev/null <<EOF
#!/bin/bash
sudo systemctl stop neohunter
sudo systemctl disable neohunter
echo "NeoHunter service stopped and disabled"
EOF

chmod +x "$APP_DIR/disable_service.sh"

# Setup log directory
print_status "Setting up log directory..."
mkdir -p "$APP_DIR/logs"
chmod 755 "$APP_DIR/logs"

# Create quick test script
tee "$APP_DIR/quick_test.py" > /dev/null <<'EOF'
#!/usr/bin/env python3
"""Quick validation test for NeoHunter installation"""

import sys
import importlib.util

def test_import(module_name, file_path):
    """Test if a module can be imported"""
    try:
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print(f"✅ {module_name}: OK")
        return True
    except Exception as e:
        print(f"❌ {module_name}: FAILED - {e}")
        return False

def main():
    """Run basic tests"""
    print("🧪 NeoHunter Installation Validation")
    print("=" * 40)
    
    tests = [
        ("state", "interface/core/state.py"),
        ("theme", "interface/core/theme.py"),
        ("api", "interface/core/api.py"),
        ("header", "interface/components/hud/header.py"),
        ("tool_rack", "interface/components/sidebar/tool_rack.py"),
        ("tabs", "interface/components/workspace/tabs.py"),
    ]
    
    passed = 0
    total = len(tests)
    
    for module_name, file_path in tests:
        if test_import(module_name, file_path):
            passed += 1
    
    print(f"\n📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 Installation validation successful!")
        return 0
    else:
        print("⚠️  Some tests failed. Check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
EOF

chmod +x "$APP_DIR/quick_test.py"

# Final setup steps
print_status "Running post-installation validation..."
cd "$APP_DIR"
source venv/bin/activate
python quick_test.py

# Create uninstall script
print_status "Creating uninstall script..."
tee "$APP_DIR/uninstall.sh" > /dev/null <<EOF
#!/bin/bash
# NeoHunter Uninstall Script

echo "🗑️  NeoHunter Uninstall"
echo "======================="

read -p "Are you sure you want to uninstall NeoHunter? (y/N): " -n 1 -r
echo
if [[ ! \$REPLY =~ ^[Yy]\$ ]]; then
    echo "Uninstall cancelled."
    exit 0
fi

# Stop and disable service
sudo systemctl stop neohunter 2>/dev/null || true
sudo systemctl disable neohunter 2>/dev/null || true
sudo rm -f /etc/systemd/system/neohunter.service
sudo systemctl daemon-reload

# Remove user (optional)
read -p "Remove neohunter user? (y/N): " -n 1 -r
echo
if [[ \$REPLY =~ ^[Yy]\$ ]]; then
    sudo userdel -r neohunter 2>/dev/null || true
fi

# Remove application directory
echo "Removing application directory: $APP_DIR"
rm -rf "$APP_DIR"

# Remove desktop shortcut
rm -f "$HOME/Desktop/NeoHunter.desktop"

echo "✅ NeoHunter uninstalled successfully"
EOF

chmod +x "$APP_DIR/uninstall.sh"

# Summary
echo ""
print_success "🎯 NeoHunter Setup Complete!"
echo ""
echo "📁 Installation Details:"
echo "  • Application Directory: $APP_DIR"
echo "  • Virtual Environment: $APP_DIR/venv"
echo "  • Service: neohunter (systemd)"
echo "  • Firewall: Ports 8501, 8080, 8081 opened"
echo ""
echo "🚀 Quick Start Commands:"
echo "  • Start NeoHunter: $APP_DIR/start.sh"
echo "  • Enable Service: $APP_DIR/enable_service.sh"
echo "  • Disable Service: $APP_DIR/disable_service.sh"
echo "  • Run Tests: $APP_DIR/quick_test.py"
echo "  • Uninstall: $APP_DIR/uninstall.sh"
echo ""
echo "🌐 Access Points:"
echo "  • Dashboard: http://localhost:8501"
echo "  • API: http://localhost:8080"
echo ""
echo "🧪 To test the interface, run:"
echo "  cd $APP_DIR && source venv/bin/activate && streamlit run interface/demo.py"
echo ""
print_success "Installation completed successfully! 🎉"
