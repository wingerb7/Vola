#!/bin/bash

# Volatility Bot Deployment Script voor Hetzner Server
# Gebruik: ./scripts/deploy.sh

set -e  # Stop bij errors

echo "🚀 Volatility Bot Deployment Script"
echo "=================================="

# Check of we root zijn
if [ "$EUID" -eq 0 ]; then
    echo "❌ Voer dit script niet uit als root"
    exit 1
fi

# Update system
echo "📦 System updaten..."
sudo apt update && sudo apt upgrade -y

# Install Python dependencies
echo "🐍 Python dependencies installeren..."
sudo apt install -y python3 python3-pip python3-venv git curl wget

# Install system dependencies
echo "🔧 System dependencies installeren..."
sudo apt install -y build-essential python3-dev

# Create application directory
echo "📁 Application directory maken..."
APP_DIR="/home/$USER/volatility-bot"
mkdir -p $APP_DIR
cd $APP_DIR

# Clone repository (als je git gebruikt)
# git clone <your-repo-url> .
# Of kopieer bestanden handmatig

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
mkdir -p data logs simulation

# Set permissions
echo "🔐 Permissions instellen..."
chmod +x main.py
chmod +x test_bot.py
chmod +x test_simulation.py

# Create systemd service
echo "⚙️ Systemd service maken..."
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

echo "✅ Deployment voltooid!"
echo ""
echo "📋 Volgende stappen:"
echo "1. Configureer .env bestand:"
echo "   cp env.example .env"
echo "   nano .env"
echo ""
echo "2. Start de service:"
echo "   sudo systemctl start volatility-bot"
echo ""
echo "3. Check status:"
echo "   sudo systemctl status volatility-bot"
echo ""
echo "4. Bekijk logs:"
echo "   sudo journalctl -u volatility-bot -f"
echo ""
echo "5. Test de bot:"
echo "   source venv/bin/activate"
echo "   python test_bot.py"
