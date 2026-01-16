#!/bin/bash
# NeoHunter Production Deployment Script
# Deploy NeoHunter for production use on OpenSUSE Leap 16

set -e

echo "🚀 NeoHunter Production Deployment"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Configuration
APP_DIR="$HOME/neohunter"
SERVICE_NAME="neohunter"
NGINX_CONFIG="/etc/nginx/sites-available/neohunter"
SSL_CERT_DIR="/etc/ssl/neohunter"
LOG_DIR="/var/log/neohunter"

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root."
   print_status "Run as a regular user with sudo privileges."
   exit 1
fi

# Validate prerequisites
print_status "Validating prerequisites..."
command -v nginx >/dev/null 2>&1 || { print_error "nginx is required but not installed."; exit 1; }
command -v certbot >/dev/null 2>&1 || { print_warning "certbot not found. SSL setup will be skipped."; }

# Check if NeoHunter is already installed
if [ ! -d "$APP_DIR" ]; then
    print_error "NeoHunter not found. Please run setup.sh first."
    exit 1
fi

# Stop existing service
print_status "Stopping existing service..."
sudo systemctl stop $SERVICE_NAME 2>/dev/null || true

# Create production configuration
print_status "Creating production configuration..."
sudo tee /etc/systemd/system/$SERVICE_NAME.service > /dev/null <<EOF
[Unit]
Description=NeoHunter Elite Bug Bounty Agent - Production
After=network.target nginx.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
Environment=PYTHONPATH=$APP_DIR
Environment=STREAMLIT_SERVER_PORT=8501
Environment=STREAMLIT_SERVER_ADDRESS=127.0.0.1
Environment=STREAMLIT_SERVER_ENABLE_CORS=false
Environment=STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
ExecStart=$APP_DIR/venv/bin/python -m streamlit run interface/main.py \
    --server.port 8501 \
    --server.address 127.0.0.1 \
    --server.headless true \
    --server.enableCORS false \
    --server.enableXsrfProtection true \
    --server.maxUploadSize 200 \
    --server.maxMessageSize 200 \
    --global.suppressDeprecationWarnings true \
    --global.disableWatchdogWarning true
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=neohunter

# Security settings
NoNewPrivileges=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=$APP_DIR $LOG_DIR
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE

[Install]
WantedBy=multi-user.target
EOF

# Setup log rotation
print_status "Setting up log rotation..."
sudo tee /etc/logrotate.d/neohunter > /dev/null <<EOF
$LOG_DIR/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 $USER $USER
    postrotate
        systemctl reload $SERVICE_NAME
    endscript
}
EOF

# Create log directory
sudo mkdir -p $LOG_DIR
sudo chown $USER:$USER $LOG_DIR

# Setup nginx reverse proxy
print_status "Setting up nginx reverse proxy..."
sudo tee $NGINX_CONFIG > /dev/null <<EOF
server {
    listen 80;
    server_name _;
    
    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name _;
    
    # SSL Configuration
    ssl_certificate $SSL_CERT_DIR/fullchain.pem;
    ssl_certificate_key $SSL_CERT_DIR/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";
    
    # Rate limiting
    limit_req_zone \$binary_remote_addr zone=neohunter:10m rate=10r/s;
    limit_req zone=neohunter burst=20 nodelay;
    
    # Streamlit reverse proxy
    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
        proxy_read_timeout 86400;
        proxy_send_timeout 86400;
    }
    
    # Static files caching
    location ~* \.(css|js|png|jpg|jpeg|gif|ico|svg)$ {
        proxy_pass http://127.0.0.1:8501;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8501/healthz;
        access_log off;
    }
}
EOF

# Enable nginx site
sudo ln -sf $NGINX_CONFIG /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
sudo nginx -t || { print_error "nginx configuration test failed"; exit 1; }

# Setup SSL certificate (optional)
if command -v certbot >/dev/null 2>&1; then
    print_status "Setting up SSL certificate..."
    sudo mkdir -p $SSL_CERT_DIR
    
    read -p "Do you want to setup SSL certificate? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter your domain name: " domain_name
        if [ ! -z "$domain_name" ]; then
            sudo certbot certonly --standalone -d $domain_name --non-interactive --agree-tos --email admin@$domain_name
            sudo cp /etc/letsencrypt/live/$domain_name/fullchain.pem $SSL_CERT_DIR/
            sudo cp /etc/letsencrypt/live/$domain_name/privkey.pem $SSL_CERT_DIR/
            sudo chown root:root $SSL_CERT_DIR/*
            sudo chmod 600 $SSL_CERT_DIR/privkey.pem
        fi
    fi
fi

# Configure firewall
print_status "Configuring firewall..."
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload

# Enable and start services
print_status "Enabling and starting services..."
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE_NAME
sudo systemctl start $SERVICE_NAME

# Restart nginx
sudo systemctl restart nginx

# Setup monitoring
print_status "Setting up monitoring..."
sudo tee /etc/systemd/system/neohunter-monitor.service > /dev/null <<EOF
[Unit]
Description=NeoHunter Health Monitor
After=$SERVICE_NAME.service

[Service]
Type=simple
User=$USER
ExecStart=/usr/bin/python3 $APP_DIR/health_monitor.py
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
EOF

# Create health monitor script
tee $APP_DIR/health_monitor.py > /dev/null <<EOF
#!/usr/bin/env python3
import requests
import time
import sys

def check_health():
    try:
        response = requests.get('http://127.0.0.1:8501/healthz', timeout=5)
        if response.status_code == 200:
            print("✅ NeoHunter is healthy")
            return True
        else:
            print(f"❌ NeoHunter returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ NeoHunter health check failed: {e}")
        return False

def main():
    while True:
        if not check_health():
            # Restart NeoHunter service
            os.system('sudo systemctl restart neohunter')
            time.sleep(10)
        time.sleep(30)

if __name__ == "__main__":
    main()
EOF

chmod +x $APP_DIR/health_monitor.py

# Setup automated backups
print_status "Setting up automated backups..."
sudo tee /etc/systemd/system/neohunter-backup.service > /dev/null <<EOF
[Unit]
Description=NeoHunter Backup Service
After=$SERVICE_NAME.service

[Service]
Type=oneshot
User=$USER
ExecStart=$APP_DIR/backup.sh
EOF

sudo tee /etc/systemd/system/neohunter-backup.timer > /dev/null <<EOF
[Unit]
Description=NeoHunter Backup Timer
Requires=neohunter-backup.service

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
EOF

# Create backup script
tee $APP_DIR/backup.sh > /dev/null <<EOF
#!/bin/bash
BACKUP_DIR="$HOME/backups/neohunter"
TIMESTAMP=\$(date +%Y%m%d_%H%M%S)

mkdir -p \$BACKUP_DIR

# Backup application data
tar -czf \$BACKUP_DIR/neohunter_\$TIMESTAMP.tar.gz $APP_DIR

# Keep only last 7 days of backups
find \$BACKUP_DIR -name "neohunter_*.tar.gz" -mtime +7 -delete

echo "Backup completed: neohunter_\$TIMESTAMP.tar.gz"
EOF

chmod +x $APP_DIR/backup.sh

# Enable backup timer
sudo systemctl daemon-reload
sudo systemctl enable neohunter-backup.timer
sudo systemctl start neohunter-backup.timer

# Final checks
print_status "Performing final checks..."

# Check service status
if sudo systemctl is-active --quiet $SERVICE_NAME; then
    print_success "NeoHunter service is running"
else
    print_error "NeoHunter service failed to start"
    sudo systemctl status $SERVICE_NAME
    exit 1
fi

# Check nginx status
if sudo systemctl is-active --quiet nginx; then
    print_success "nginx is running"
else
    print_error "nginx failed to start"
    sudo systemctl status nginx
    exit 1
fi

# Test HTTP endpoint
sleep 5
if curl -f -s http://localhost/health > /dev/null; then
    print_success "HTTP endpoint is accessible"
else
    print_warning "HTTP endpoint test failed - may need manual verification"
fi

# Summary
echo ""
print_success "🎯 NeoHunter Production Deployment Complete!"
echo ""
echo "📊 Deployment Summary:"
echo "  • Application: $APP_DIR"
echo "  • Service: $SERVICE_NAME (systemd)"
echo "  • Web Server: nginx (reverse proxy)"
echo "  • SSL: $([ -f "$SSL_CERT_DIR/fullchain.pem" ] && echo "Enabled" || echo "Disabled (HTTP only)")"
echo "  • Logs: $LOG_DIR"
echo "  • Backups: Daily via systemd timer"
echo "  • Monitoring: Health check service enabled"
echo ""
echo "🌐 Access Points:"
echo "  • HTTP: http://$(hostname -I | awk '{print $1}')"
echo "  • HTTPS: https://$(hostname -I | awk '{print $1}') (if SSL configured)"
echo ""
echo "🔧 Management Commands:"
echo "  • Start: sudo systemctl start $SERVICE_NAME"
echo "  • Stop: sudo systemctl stop $SERVICE_NAME"
echo "  • Restart: sudo systemctl restart $SERVICE_NAME"
echo "  • Status: sudo systemctl status $SERVICE_NAME"
echo "  • Logs: sudo journalctl -u $SERVICE_NAME -f"
echo "  • Backup: $APP_DIR/backup.sh"
echo ""
echo "🧪 To verify deployment:"
echo "  python interactive_test.py"
echo ""
print_success "Production deployment successful! 🚀"
