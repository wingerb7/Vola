# 🚀 Volatility Bot Deployment Guide - Hetzner Server

## 📋 Overzicht

Deze guide helpt je om de Volatility Bot te deployen op je Hetzner server voor 24/7 operation.

**Server Details:**
- **Name**: ubuntu-2gb-fsn1-1
- **IP**: 91.99.145.38
- **Location**: Falkenstein, Germany
- **Specs**: CPX11 | x86 | 40 GB | eu-central

## 🎯 Deployment Opties

### Optie 1: Directe Installatie (Aanbevolen)
- Eenvoudigste methode
- Systemd service voor automatische restarts
- Volledige controle over de omgeving

### Optie 2: Docker Deployment
- Geïsoleerde omgeving
- Eenvoudige scaling
- Consistent across environments

## 🖥️ Server Requirements

### Minimum Requirements ✅
- **OS**: Ubuntu 20.04 LTS of hoger ✅
- **CPU**: 1 vCPU ✅
- **RAM**: 2GB ✅
- **Storage**: 20GB ✅ (40GB available)
- **Network**: 1Gbps ✅

### Aanbevolen Requirements
- **OS**: Ubuntu 22.04 LTS ✅
- **CPU**: 2 vCPU (1 vCPU available)
- **RAM**: 4GB (2GB available)
- **Storage**: 50GB SSD (40GB available)
- **Network**: 1Gbps ✅

## 🚀 Optie 1: Directe Installatie

### Stap 1: Server Voorbereiden

```bash
# SSH naar je server
ssh root@91.99.145.38

# Update system
apt update && apt upgrade -y

# Install essential packages
apt install -y python3 python3-pip python3-venv git curl wget htop nano vim ufw fail2ban

# Setup firewall
ufw --force enable
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw status

# Setup fail2ban
systemctl enable fail2ban
systemctl start fail2ban
```

### Stap 2: Application Deployen

```bash
# Ga naar home directory
cd /home

# Clone repository (als je git gebruikt)
git clone <your-repo-url> volatility-bot
cd volatility-bot

# Of kopieer bestanden handmatig
# scp -r /path/to/volatility-bot root@91.99.145.38:/home/volatility-bot

# Maak virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Maak directories
mkdir -p data logs simulation backups

# Set permissions
chmod +x main.py test_bot.py test_simulation.py
chmod +x scripts/*.sh
```

### Stap 3: Environment Configureren

```bash
# Kopieer environment file
cp env.example .env

# Configureer environment variables
nano .env
```

**Belangrijke environment variables:**
```bash
# Slack Configuration
SLACK_BOT_TOKEN=your-slack-bot-token
SLACK_CHANNEL_ID=your-channel-id
SLACK_WEBHOOK_URL=your-webhook-url

# Monitoring Settings
CHECK_INTERVAL_MINUTES=60
DAILY_REPORT_TIME=09:00
WEEKLY_REPORT_DAY=monday

# Trading Hours (UTC)
MARKET_OPEN_HOUR=14
MARKET_CLOSE_HOUR=21

# Logging
LOG_LEVEL=INFO
LOG_FILE=volatility_bot.log
```

### Stap 4: Systemd Service

```bash
# Maak systemd service
sudo tee /etc/systemd/system/volatility-bot.service > /dev/null <<EOF
[Unit]
Description=Volatility Risk Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/volatility-bot
Environment=PATH=/home/volatility-bot/venv/bin
ExecStart=/home/volatility-bot/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload

# Enable service
systemctl enable volatility-bot.service
```

### Stap 5: Service Starten

```bash
# Start de service
systemctl start volatility-bot

# Check status
systemctl status volatility-bot

# Bekijk logs
journalctl -u volatility-bot -f
```

## 🐳 Optie 2: Docker Deployment

### Stap 1: Docker Installeren

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
usermod -aG docker $USER
```

### Stap 2: Application Deployen

```bash
# Clone repository
git clone <your-repo-url> volatility-bot
cd volatility-bot

# Configureer environment
cp env.example .env
nano .env

# Build en start containers
docker-compose up -d --build
```

### Stap 3: Monitoring

```bash
# Check container status
docker-compose ps

# Bekijk logs
docker-compose logs -f volatility-bot

# Stop containers
docker-compose down
```

## 📊 Monitoring & Management

### Service Management

```bash
# Start bot
sudo systemctl start volatility-bot

# Stop bot
sudo systemctl stop volatility-bot

# Restart bot
sudo systemctl restart volatility-bot

# Check status
sudo systemctl status volatility-bot

# Enable auto-start
sudo systemctl enable volatility-bot
```

### Log Monitoring

```bash
# Systemd logs
sudo journalctl -u volatility-bot -f

# Application logs
tail -f /home/volatility-bot/volatility_bot.log

# Error logs
sudo journalctl -u volatility-bot -p err
```

### Performance Monitoring

```bash
# Check resource usage
htop

# Check disk usage
df -h

# Check memory usage
free -h

# Check process
ps aux | grep volatility-bot
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Service won't start
```bash
# Check service status
sudo systemctl status volatility-bot

# Check logs
sudo journalctl -u volatility-bot -n 50

# Check permissions
ls -la /home/volatility-bot/
```

#### 2. Import errors
```bash
# Activate virtual environment
source /home/volatility-bot/venv/bin/activate

# Test imports
python -c "from core.risk_engine import RiskEngine; print('OK')"
```

#### 3. Slack connection failed
```bash
# Check environment variables
cat /home/volatility-bot/.env

# Test Slack connection
python -c "from notifiers.slack_webhook import SlackWebhookNotifier; n = SlackWebhookNotifier(); print(n.test_connection())"
```

#### 4. No ETF data
```bash
# Check internet connection
ping -c 3 google.com

# Test data fetching
python -c "from services.market_data import fetch_all_etf_data; print(fetch_all_etf_data())"
```

### Performance Issues

#### 1. High memory usage
```bash
# Check memory usage
free -h

# Check process memory
ps aux | grep volatility-bot

# Restart service if needed
sudo systemctl restart volatility-bot
```

#### 2. High disk usage
```bash
# Check disk usage
df -h

# Clean old logs
sudo journalctl --vacuum-time=7d

# Clean old data
find /home/volatility-bot/data -name "*.json" -mtime +30 -delete
```

## 🔄 Backup & Recovery

### Automated Backups

```bash
# Setup daily backup
crontab -e

# Add this line:
0 2 * * * /home/volatility-bot/backup_bot.sh >> /home/volatility-bot/backup.log 2>&1
```

### Manual Backup

```bash
# Create backup
cd /home/volatility-bot
tar -czf backup_$(date +%Y%m%d_%H%M%S).tar.gz data/ simulation/ *.log *.json *.csv
```

### Restore from Backup

```bash
# Stop service
sudo systemctl stop volatility-bot

# Restore backup
cd /home/volatility-bot
tar -xzf backup_YYYYMMDD_HHMMSS.tar.gz

# Start service
sudo systemctl start volatility-bot
```

## 📈 Scaling & Optimization

### Performance Optimization

1. **Increase check interval** in `.env`:
   ```bash
   CHECK_INTERVAL_MINUTES=120  # Check every 2 hours instead of 1
   ```

2. **Optimize logging**:
   ```bash
   LOG_LEVEL=WARNING  # Reduce log verbosity
   ```

3. **Clean old data**:
   ```bash
   # Add to crontab
   0 3 * * * find /home/volatility-bot/data -name "*.json" -mtime +30 -delete
   ```

### Monitoring Setup

```bash
# Install monitoring tools
apt install -y htop iotop nethogs

# Setup monitoring script
cat > /home/volatility-bot/monitor.sh <<'EOF'
#!/bin/bash
echo "=== Volatility Bot Status ==="
echo "Server: ubuntu-2gb-fsn1-1 (91.99.145.38)"
echo "Location: Falkenstein, Germany"
echo "Timestamp: $(date)"
echo ""
echo "Service Status:"
systemctl is-active volatility-bot
echo ""
echo "Memory Usage:"
free -h
echo ""
echo "Disk Usage:"
df -h | grep -E "(/dev/)"
echo ""
echo "Recent Logs:"
tail -n 5 /home/volatility-bot/volatility_bot.log
EOF

chmod +x /home/volatility-bot/monitor.sh

# Add to crontab for regular monitoring
(crontab -l 2>/dev/null; echo "*/30 * * * * /home/volatility-bot/monitor.sh >> /home/volatility-bot/monitoring.log 2>&1") | crontab -
```

## 🎯 Next Steps

1. **Test de deployment**:
   ```bash
   cd /home/volatility-bot
   source venv/bin/activate
   python test_bot.py
   ```

2. **Monitor de bot**:
   ```bash
   sudo journalctl -u volatility-bot -f
   ```

3. **Setup alerts**:
   - Configureer Slack notifications
   - Setup email alerts voor critical errors

4. **Regular maintenance**:
   - Weekly log review
   - Monthly backup verification
   - Quarterly performance review

## 📞 Support

Voor vragen of problemen:

1. **Check logs**: `sudo journalctl -u volatility-bot -f`
2. **Test components**: `python test_bot.py`
3. **Check status**: `sudo systemctl status volatility-bot`
4. **Review documentation**: README.md

---

**✅ Je volatility bot is nu klaar voor 24/7 operation op je Hetzner server!**

**Server Details:**
- **Name**: ubuntu-2gb-fsn1-1
- **IP**: 91.99.145.38
- **Location**: Falkenstein, Germany
- **Specs**: CPX11 | x86 | 40 GB | eu-central
