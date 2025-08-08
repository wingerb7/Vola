#!/bin/bash

# Volatility Bot Management Script
# Server: ubuntu-2gb-fsn1-1 (91.99.145.38) - Falkenstein, Germany
# Gebruik: ./scripts/manage_bot.sh [start|stop|restart|status|logs|monitor|backup]

set -e

SERVICE_NAME="volatility-bot"
BOT_DIR="/home/$USER/volatility-bot"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_status() {
    echo -e "${BLUE}=== Volatility Bot Management ===${NC}"
    echo "Server: ubuntu-2gb-fsn1-1 (91.99.145.38)"
    echo "Location: Falkenstein, Germany"
    echo "Service: $SERVICE_NAME"
    echo "Directory: $BOT_DIR"
    echo "User: $USER"
    echo ""
}

check_service() {
    if systemctl is-active --quiet $SERVICE_NAME; then
        echo -e "${GREEN}✅ Service is running${NC}"
        return 0
    else
        echo -e "${RED}❌ Service is not running${NC}"
        return 1
    fi
}

start_bot() {
    print_status
    echo -e "${YELLOW}🚀 Starting Volatility Bot...${NC}"
    
    if check_service; then
        echo -e "${YELLOW}⚠️  Service is already running${NC}"
        return 0
    fi
    
    sudo systemctl start $SERVICE_NAME
    sleep 2
    
    if check_service; then
        echo -e "${GREEN}✅ Bot started successfully!${NC}"
    else
        echo -e "${RED}❌ Failed to start bot${NC}"
        echo "Check logs: sudo journalctl -u $SERVICE_NAME -n 50"
        return 1
    fi
}

stop_bot() {
    print_status
    echo -e "${YELLOW}🛑 Stopping Volatility Bot...${NC}"
    
    if ! check_service; then
        echo -e "${YELLOW}⚠️  Service is not running${NC}"
        return 0
    fi
    
    sudo systemctl stop $SERVICE_NAME
    sleep 2
    
    if ! check_service; then
        echo -e "${GREEN}✅ Bot stopped successfully!${NC}"
    else
        echo -e "${RED}❌ Failed to stop bot${NC}"
        return 1
    fi
}

restart_bot() {
    print_status
    echo -e "${YELLOW}🔄 Restarting Volatility Bot...${NC}"
    
    sudo systemctl restart $SERVICE_NAME
    sleep 3
    
    if check_service; then
        echo -e "${GREEN}✅ Bot restarted successfully!${NC}"
    else
        echo -e "${RED}❌ Failed to restart bot${NC}"
        echo "Check logs: sudo journalctl -u $SERVICE_NAME -n 50"
        return 1
    fi
}

status_bot() {
    print_status
    echo -e "${BLUE}📊 Service Status:${NC}"
    sudo systemctl status $SERVICE_NAME --no-pager -l
    
    echo ""
    echo -e "${BLUE}📈 Process Info:${NC}"
    ps aux | grep -E "(main.py|volatility-bot)" | grep -v grep || echo "No process found"
    
    echo ""
    echo -e "${BLUE}💾 Disk Usage:${NC}"
    df -h | grep -E "(Filesystem|/dev/)"
    
    echo ""
    echo -e "${BLUE}🧠 Memory Usage:${NC}"
    free -h
}

logs_bot() {
    print_status
    echo -e "${BLUE}📝 Recent Logs:${NC}"
    echo "Systemd logs (last 50 lines):"
    sudo journalctl -u $SERVICE_NAME -n 50 --no-pager
    
    echo ""
    echo -e "${BLUE}📄 Application logs:${NC}"
    if [ -f "$BOT_DIR/volatility_bot.log" ]; then
        echo "Application log (last 20 lines):"
        tail -n 20 "$BOT_DIR/volatility_bot.log"
    else
        echo "No application log found"
    fi
}

monitor_bot() {
    print_status
    echo -e "${BLUE}📊 Real-time Monitoring:${NC}"
    echo "Press Ctrl+C to stop monitoring"
    echo ""
    
    # Real-time monitoring
    watch -n 5 '
        echo "=== Volatility Bot Status ==="
        echo "Server: ubuntu-2gb-fsn1-1 (91.99.145.38)"
        echo "Location: Falkenstein, Germany"
        echo "Timestamp: $(date)"
        echo ""
        echo "Service Status:"
        systemctl is-active volatility-bot
        echo ""
        echo "Memory Usage:"
        free -h | grep -E "(Mem|Swap)"
        echo ""
        echo "Disk Usage:"
        df -h | grep -E "(/dev/)"
        echo ""
        echo "Recent Logs:"
        tail -n 5 /home/'$USER'/volatility-bot/volatility_bot.log 2>/dev/null || echo "No logs found"
    '
}

backup_bot() {
    print_status
    echo -e "${YELLOW}💾 Creating backup...${NC}"
    
    BACKUP_DIR="/home/$USER/backups"
    DATE=$(date +%Y%m%d_%H%M%S)
    
    mkdir -p $BACKUP_DIR
    
    # Stop bot before backup
    if check_service; then
        echo "Stopping bot for backup..."
        sudo systemctl stop $SERVICE_NAME
        sleep 2
    fi
    
    # Create backup
    tar -czf $BACKUP_DIR/volatility-bot_$DATE.tar.gz \
        -C $BOT_DIR \
        data/ \
        simulation/ \
        *.log \
        *.json \
        *.csv 2>/dev/null || true
    
    # Start bot after backup
    if ! check_service; then
        echo "Starting bot after backup..."
        sudo systemctl start $SERVICE_NAME
    fi
    
    # Keep only last 7 backups
    find $BACKUP_DIR -name "volatility-bot_*.tar.gz" -mtime +7 -delete
    
    echo -e "${GREEN}✅ Backup created: volatility-bot_$DATE.tar.gz${NC}"
    echo "Backup location: $BACKUP_DIR"
}

test_bot() {
    print_status
    echo -e "${YELLOW}🧪 Testing bot...${NC}"
    
    cd $BOT_DIR
    
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    echo "Running tests..."
    python test_bot.py
}

# Main script
case "${1:-}" in
    start)
        start_bot
        ;;
    stop)
        stop_bot
        ;;
    restart)
        restart_bot
        ;;
    status)
        status_bot
        ;;
    logs)
        logs_bot
        ;;
    monitor)
        monitor_bot
        ;;
    backup)
        backup_bot
        ;;
    test)
        test_bot
        ;;
    *)
        echo -e "${BLUE}Volatility Bot Management Script${NC}"
        echo "Server: ubuntu-2gb-fsn1-1 (91.99.145.38)"
        echo "Location: Falkenstein, Germany"
        echo ""
        echo "Usage: $0 {start|stop|restart|status|logs|monitor|backup|test}"
        echo ""
        echo "Commands:"
        echo "  start   - Start the bot"
        echo "  stop    - Stop the bot"
        echo "  restart - Restart the bot"
        echo "  status  - Show bot status"
        echo "  logs    - Show recent logs"
        echo "  monitor - Real-time monitoring"
        echo "  backup  - Create backup"
        echo "  test    - Run tests"
        echo ""
        echo "Examples:"
        echo "  $0 start"
        echo "  $0 status"
        echo "  $0 logs"
        exit 1
        ;;
esac
