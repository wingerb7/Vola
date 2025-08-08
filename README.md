# 📈 Volatility Risk Bot

Een geavanceerde Slack-integrated bot die volatiliteit monitort, risico metrics berekent en actionable trading adviezen geeft voor leveraged ETFs.

## 🎯 Features

- **Real-time monitoring** van 7 ETFs (TQQQ, SOXL, TECL, FNGU, ARKK, SPY, QQQ)
- **Geavanceerde risico berekeningen** (volatiliteit, Sharpe ratio, VaR, drawdown, beta)
- **ETF-specifieke trading strategieën** met custom risico profielen
- **Automatische Slack notificaties** met urgente waarschuwingen
- **Dagelijkse en wekelijkse rapporten** met actionable adviezen
- **Historische data opslag** en backup functionaliteit
- **Virtuele trading simulatie** voor backtesting
- **24/7 server deployment** ready

## 🏗️ Architectuur

```
volatility_bot/
├── core/                    # 🧠 Risico-logica & strategieën
│   ├── risk_engine.py      # Geavanceerde risico berekeningen
│   └── strategy.py         # ETF-specifieke trading strategieën
├── data/                   # 💾 Historische data opslag
│   └── historical_data.py  # Data management en opslag
├── etfs/                   # 📈 Elke ETF als eigen module
│   ├── tqqq.py            # TQQQ specifieke implementatie
│   ├── soxl.py            # SOXL specifieke implementatie
│   ├── tecl.py            # TECL specifieke implementatie
│   ├── fngu.py            # FNGU specifieke implementatie
│   ├── arkk.py            # ARKK specifieke implementatie
│   ├── spy.py             # SPY specifieke implementatie
│   ├── qqq.py             # QQQ specifieke implementatie
│   └── etf_factory.py     # Centrale ETF management
├── notifiers/              # 🔔 Slack, email, of andere notificaties
│   └── slack_webhook.py   # Geavanceerde Slack integratie
├── scheduler/              # ⏰ Dagelijkse en uur-triggers
│   └── task_scheduler.py  # Flexibele task scheduling
├── services/               # 🔄 Bestaande services
│   └── market_data.py     # Marktdata ophalen
├── simulation/             # 📈 Virtuele trading simulatie
│   ├── simulation_manager.py # Portfolio tracking & trading logic
│   ├── plot_performance.py   # Performance grafieken & rapporten
│   └── README.md             # Simulatie documentatie
├── tests/                  # 🧪 Testbestanden
│   ├── test_risk_engine.py # Unit tests
│   └── test_main_bot.py    # Integration tests
├── scripts/                # 🚀 Deployment scripts
│   ├── install.sh         # Complete installation script
│   ├── deploy.sh          # Deployment script
│   ├── manage_bot.sh      # Bot management script
│   └── setup_server.sh    # Server setup script
├── config.py              # ⚙️ Centrale instellingen
├── main.py                # 🚀 Hoofdapplicatie
├── requirements.txt       # 📦 Dependencies
├── requirements-dev.txt   # 📦 Development dependencies
├── setup.py               # 📦 Package setup
├── Dockerfile             # 🐳 Docker container
├── docker-compose.yml     # 🐳 Docker orchestration
└── README.md              # 📚 Deze file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Git
- Slack workspace (voor notificaties)

### Local Installation

1. **Clone repository**
   ```bash
   git clone https://github.com/yourusername/volatility-bot.git
   cd volatility-bot
   ```

2. **Setup virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp env.example .env
   nano .env  # Configureer Slack tokens
   ```

5. **Test installation**
   ```bash
   python test_bot.py
   ```

6. **Run bot**
   ```bash
   python main.py
   ```

### Server Deployment

Voor 24/7 operation op een server:

1. **Upload naar server**
   ```bash
   scp -r volatility_bot/ root@your-server-ip:/home/
   ```

2. **SSH naar server**
   ```bash
   ssh root@your-server-ip
   ```

3. **Run installation**
   ```bash
   cd /home/volatility_bot
   chmod +x scripts/install.sh
   ./scripts/install.sh
   ```

4. **Start service**
   ```bash
   sudo systemctl start volatility-bot
   sudo systemctl status volatility-bot
   ```

## ⚙️ Configuration

### Environment Variables

Maak een `.env` bestand aan met de volgende variabelen:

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

### Risk Thresholds

Bewerk `config.py` om thresholds aan te passen:

```python
THRESHOLDS = {
    "volatility": 0.04,  # 4% daily volatility
    "sharpe": 1.0,       # Minimum Sharpe ratio
    "var_limit": -0.05,  # 5% Value at Risk limit
    "max_drawdown": 0.15, # 15% maximum drawdown
    "beta_limit": 2.0    # Maximum beta
}
```

## 📊 Usage

### Basic Commands

```bash
# Start bot
python main.py

# Test bot
python test_bot.py

# Run simulation
python test_simulation.py

# Check status (server)
sudo systemctl status volatility-bot

# View logs
sudo journalctl -u volatility-bot -f
```

### Management Commands (Server)

```bash
# Start/stop/restart
sudo systemctl start volatility-bot
sudo systemctl stop volatility-bot
sudo systemctl restart volatility-bot

# Monitor
./scripts/manage_bot.sh monitor

# Check status
./scripts/manage_bot.sh status

# View logs
./scripts/manage_bot.sh logs

# Create backup
./scripts/manage_bot.sh backup
```

## 🧪 Testing

### Run Tests

```bash
# All tests
python -m pytest tests/

# Specific test
python -m pytest tests/test_risk_engine.py

# With coverage
python -m pytest tests/ --cov=. --cov-report=html
```

### Test Components

```bash
# Test risk engine
python -c "from core.risk_engine import RiskEngine; print('OK')"

# Test ETF factory
python -c "from etfs.etf_factory import ETFFactory; print('OK')"

# Test market data
python -c "from services.market_data import fetch_all_etf_data; print(fetch_all_etf_data())"
```

## 📈 Simulation

De bot bevat een virtuele trading simulatie voor backtesting:

```bash
# Run simulation
python test_simulation.py

# Generate performance report
python simulation/plot_performance.py

# Check portfolio status
python -c "from simulation.simulation_manager import get_portfolio_summary; print(get_portfolio_summary())"
```

## 🔧 Development

### Setup Development Environment

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Setup pre-commit hooks
pre-commit install

# Run linting
black .
flake8 .

# Run type checking
mypy .
```

### Project Structure

- **`core/`** - Core business logic
- **`etfs/`** - ETF-specific implementations
- **`services/`** - External service integrations
- **`notifiers/`** - Notification systems
- **`simulation/`** - Virtual trading simulation
- **`tests/`** - Test suite
- **`scripts/`** - Deployment and management scripts

## 🚀 Deployment

### Docker Deployment

```bash
# Build and run with Docker
docker-compose up -d --build

# Check status
docker-compose ps

# View logs
docker-compose logs -f volatility-bot
```

### Server Deployment

Zie [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) voor uitgebreide server deployment instructies.

## 📊 Monitoring

### Health Checks

```bash
# Check bot health
./scripts/manage_bot.sh status

# Monitor real-time
./scripts/manage_bot.sh monitor

# View recent logs
./scripts/manage_bot.sh logs
```

### Performance Monitoring

```bash
# Check resource usage
htop

# Check disk usage
df -h

# Check memory usage
free -h
```

## 🔄 Backup & Recovery

### Automated Backups

```bash
# Setup daily backup
crontab -e
# Add: 0 2 * * * /home/volatility-bot/backup_bot.sh

# Manual backup
./scripts/manage_bot.sh backup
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

## 🤝 Contributing

1. Fork het project
2. Maak een feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit je changes (`git commit -m 'Add some AmazingFeature'`)
4. Push naar de branch (`git push origin feature/AmazingFeature`)
5. Open een Pull Request

### Code Standards

- **Type hints**: Alle functies moeten type hints hebben
- **Docstrings**: Alle classes en functies moeten docstrings hebben
- **Testing**: Nieuwe features moeten tests hebben
- **Formatting**: Gebruik Black voor code formatting

## 📄 License

Dit project is gelicenseerd onder de MIT License - zie [LICENSE](LICENSE) voor details.

## 🆘 Support

Voor vragen of problemen:

1. **Documentation**: Check deze README
2. **Issues**: Open een GitHub issue
3. **Discussions**: Gebruik GitHub Discussions
4. **Email**: Contact via email (indien beschikbaar)

## 📊 Project Status

- ✅ **Core Functionality**: Volledig geïmplementeerd
- ✅ **Testing**: Unit tests en integration tests
- ✅ **Documentation**: Uitgebreide documentatie
- ✅ **Deployment**: Server deployment scripts
- ✅ **Monitoring**: Health checks en logging
- ✅ **Backup**: Automated backup system
- 🚧 **Advanced Features**: ML integration, real-time data
- 📋 **Future**: Web dashboard, broker integration

---

**🎯 Volatility Bot is klaar voor 24/7 operation!**
