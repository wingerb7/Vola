#!/bin/bash

# Hetzner Server Setup Script voor Volatility Bot
# Server: ubuntu-2gb-fsn1-1 (91.99.145.38) - Falkenstein, Germany
# Gebruik: ./scripts/setup_server.sh

set -e

echo "🖥️  Hetzner Server Setup Script"
echo "================================"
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

# Create application user (optioneel)
echo "👤 Application user maken..."
read -p "Wil je een aparte user maken voor de bot? (y/n): " create_user
if [[ $create_user == "y" ]]; then
    sudo useradd -m -s /bin/bash volatility-bot
    sudo usermod -aG sudo volatility-bot
    echo "User 'volatility-bot' aangemaakt"
    echo "Gebruik: sudo su - volatility-bot"
fi

# Setup logrotate
echo "📝 Logrotate configureren..."
sudo tee /etc/logrotate.d/volatility-bot > /dev/null <<EOF
/home/*/volatility-bot/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 \$USER \$USER
    postrotate
        systemctl reload volatility-bot > /dev/null 2>&1 || true
    endscript
}
EOF

# Setup monitoring
echo "📊 Monitoring setup..."
sudo apt install -y htop iotop nethogs

# Create monitoring script
cat > ~/monitor_bot.sh <<'EOF'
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

chmod +x ~/monitor_bot.sh

# Setup cron job voor monitoring
echo "⏰ Cron job voor monitoring..."
(crontab -l 2>/dev/null; echo "*/30 * * * * ~/monitor_bot.sh >> ~/bot_monitoring.log 2>&1") | crontab -

# Setup backup script
echo "💾 Backup script maken..."
cat > ~/backup_bot.sh <<'EOF'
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

chmod +x ~/backup_bot.sh

# Setup daily backup
(crontab -l 2>/dev/null; echo "0 2 * * * ~/backup_bot.sh >> ~/backup.log 2>&1") | crontab -

echo "✅ Server setup voltooid!"
echo ""
echo "📋 Volgende stappen:"
echo "1. Deploy de bot:"
echo "   ./scripts/deploy.sh"
echo ""
echo "2. Configureer environment:"
echo "   cp env.example .env"
echo "   nano .env"
echo ""
echo "3. Start de service:"
echo "   sudo systemctl start volatility-bot"
echo ""
echo "4. Monitor de bot:"
echo "   ~/monitor_bot.sh"
echo ""
echo "5. Check backups:"
echo "   ls -la ~/backups/"
echo ""
echo "🌍 Server Details:"
echo "   Name: ubuntu-2gb-fsn1-1"
echo "   IP: 91.99.145.38"
echo "   Location: Falkenstein, Germany"
echo "   Specs: CPX11 | x86 | 40 GB | eu-central"
