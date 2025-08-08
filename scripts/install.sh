#!/bin/bash

# Complete Volatility Bot Installation Script voor Hetzner Server
# Server: ubuntu-2gb-fsn1-1 (91.99.145.38) - Falkenstein, Germany
# Gebruik: ./scripts/install.sh

set -e

echo "🚀 Volatility Bot Complete Installation"
echo "======================================"
echo "Server: ubuntu-2gb-fsn1-1"
echo "IP: 91.99.145.38"
echo "Location: Falkenstein, Germany"
echo "Specs: CPX11 | x86 | 40 GB | eu-central"
echo ""

# Check of we root zijn
if [ "$EUID" -eq 0 ]; then
    echo "❌ Voer dit script niet uit als root"
    exit 1
fi

# Check of we in de juiste directory zijn
if [ ! -f "main.py" ]; then
    echo "❌ Voer dit script uit vanuit de volatility-bot directory"
    exit 1
fi

# Variables
APP_DIR="/home/$USER/volatility-bot"
CURRENT_DIR=$(pwd)

echo "📁 Application directory: $APP_DIR"
echo "📁 Current directory: $CURRENT_DIR"
echo ""

# Step 1: Server setup
echo "🖥️  Step 1: Server setup..."
echo "=========================="

# Update system
echo "📦 System updaten..."
sudo apt update && sudo apt upgrade -y

# Install essential packages
echo "🔧 Essential packages installeren..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    wget \
    htop \
    nano \
    vim \
    ufw \
    fail2ban \
    logrotate \
    cron \
    unzip \
    build-essential \
    python3-dev

# Setup firewall
echo "🔥 Firewall configureren..."
sudo ufw --force enable
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw status

# Setup fail2ban
echo "🛡️  Fail2ban configureren..."
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# Step 2: Application setup
echo ""
echo "📁 Step 2: Application setup..."
echo "=============================="

# Create application directory
echo "📁 Application directory maken..."
mkdir -p $APP_DIR

# Copy files to application directory
echo "📋 Bestanden kopiëren..."
cp -r * $APP_DIR/
cd $APP_DIR

# Create virtual environment
echo "🔧 Virtual environment maken..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📦 Python packages installeren..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "📁 Directories maken..."
mkdir -p data logs simulation backups

# Set permissions
echo "🔐 Permissions instellen..."
chmod +x main.py
chmod +x test_bot.py
chmod +x test_simulation.py
chmod +x scripts/*.sh

# Step 3: Environment setup
echo ""
echo "⚙️  Step 3: Environment setup..."
echo "==============================="

# Copy environment file
if [ -f "env.example" ]; then
    cp env.example .env
    echo "📄 .env bestand gekopieerd van env.example"
    echo "⚠️  Configureer .env bestand met je Slack tokens:"
    echo "   nano .env"
else
    echo "⚠️  Geen env.example gevonden. Maak handmatig .env bestand aan."
fi

# Step 4: Systemd service
echo ""
echo "⚙️  Step 4: Systemd service..."
echo "============================="

# Create systemd service
echo "⚙️  Systemd service maken..."
sudo tee /etc/systemd/system/volatility-bot.service > /dev/null <<EOF
[Unit]
Description=Volatility Risk Bot
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
ExecStart=$APP_DIR/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable volatility-bot.service

# Step 5: Monitoring and backup
echo ""
echo "📊 Step 5: Monitoring en backup..."
echo "================================="

# Setup logrotate
echo "📝 Logrotate configureren..."
sudo tee /etc/logrotate.d/volatility-bot > /dev/null <<EOF
$APP_DIR/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 $USER $USER
    postrotate
        systemctl reload volatility-bot > /dev/null 2>&1 || true
    endscript
}
EOF

# Create monitoring script
echo "📊 Monitoring script maken..."
cat > $APP_DIR/monitor_bot.sh <<'EOF'
#!/bin/bash
echo "=== Volatility Bot Status ==="
echo "Server: ubuntu-2gb-fsn1-1 (91.99.145.38)"
echo "Location: Falkenstein, Germany"
echo "Timestamp: $(date)"
echo ""

# Check service status
echo "Service Status:"
systemctl is-active volatility-bot
echo ""

# Check disk usage
echo "Disk Usage:"
df -h | grep -E "(Filesystem|/dev/)"
echo ""

# Check memory usage
echo "Memory Usage:"
free -h
echo ""

# Check bot logs
echo "Recent Bot Logs:"
tail -n 10 /home/'$USER'/volatility-bot/volatility_bot.log 2>/dev/null || echo "No logs found"
echo ""

# Check process
echo "Bot Process:"
ps aux | grep -E "(main.py|volatility-bot)" | grep -v grep || echo "No process found"
EOF

chmod +x $APP_DIR/monitor_bot.sh

# Setup cron job voor monitoring
echo "⏰ Cron job voor monitoring..."
(crontab -l 2>/dev/null; echo "*/30 * * * * $APP_DIR/monitor_bot.sh >> $APP_DIR/bot_monitoring.log 2>&1") | crontab -

# Setup backup script
echo "💾 Backup script maken..."
cat > $APP_DIR/backup_bot.sh <<'EOF'
#!/bin/bash
BACKUP_DIR="/home/'$USER'/volatility-bot/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BOT_DIR="/home/'$USER'/volatility-bot"

mkdir -p $BACKUP_DIR

# Create backup
tar -czf $BACKUP_DIR/volatility-bot_$DATE.tar.gz \
    -C $BOT_DIR \
    data/ \
    simulation/ \
    *.log \
    *.json \
    *.csv 2>/dev/null || true

# Keep only last 7 backups
find $BACKUP_DIR -name "volatility-bot_*.tar.gz" -mtime +7 -delete

echo "Backup created: volatility-bot_$DATE.tar.gz"
EOF

chmod +x $APP_DIR/backup_bot.sh

# Setup daily backup
(crontab -l 2>/dev/null; echo "0 2 * * * $APP_DIR/backup_bot.sh >> $APP_DIR/backup.log 2>&1") | crontab -

# Step 6: Final setup
echo ""
echo "✅ Step 6: Final setup..."
echo "========================"

# Test the installation
echo "🧪 Installation testen..."
cd $APP_DIR
source venv/bin/activate

# Test imports
echo "📦 Testing imports..."
python -c "
import sys
sys.path.append('.')
try:
    from core.risk_engine import RiskEngine
    from core.strategy import TradingStrategy
    from data.historical_data import HistoricalDataManager
    print('✅ All imports successful')
except ImportError as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)
"

echo ""
echo "🎉 Installation voltooid!"
echo "========================"
echo ""
echo "📋 Volgende stappen:"
echo ""
echo "1. Configureer environment variables:"
echo "   cd $APP_DIR"
echo "   nano .env"
echo ""
echo "2. Test de bot:"
echo "   cd $APP_DIR"
echo "   source venv/bin/activate"
echo "   python test_bot.py"
echo ""
echo "3. Start de service:"
echo "   sudo systemctl start volatility-bot"
echo ""
echo "4. Check status:"
echo "   sudo systemctl status volatility-bot"
echo ""
echo "5. Bekijk logs:"
echo "   sudo journalctl -u volatility-bot -f"
echo ""
echo "6. Monitor de bot:"
echo "   $APP_DIR/monitor_bot.sh"
echo ""
echo "7. Manage de bot:"
echo "   $APP_DIR/scripts/manage_bot.sh [start|stop|restart|status|logs|monitor|backup]"
echo ""
echo "📁 Application directory: $APP_DIR"
echo "📁 Logs: $APP_DIR/volatility_bot.log"
echo "📁 Backups: $APP_DIR/backups/"
echo ""
echo "🔗 Useful commands:"
echo "   sudo systemctl start volatility-bot    # Start bot"
echo "   sudo systemctl stop volatility-bot     # Stop bot"
echo "   sudo systemctl restart volatility-bot  # Restart bot"
echo "   sudo systemctl status volatility-bot   # Check status"
echo "   sudo journalctl -u volatility-bot -f   # View logs"
echo ""
echo "🌍 Server Details:"
echo "   Name: ubuntu-2gb-fsn1-1"
echo "   IP: 91.99.145.38"
echo "   Location: Falkenstein, Germany"
echo "   Specs: CPX11 | x86 | 40 GB | eu-central"
echo ""
echo "✅ Volatility Bot is ready to run!"
