# 📈 Simulation & Portfolio Tracker Module

## 🎯 **Doel**

Deze module simuleert virtuele trading op basis van de bot's adviezen en houdt de portefeuillewaarde bij. Hiermee kun je evalueren of de strategieën winstgevend zouden zijn geweest.

## 🧠 **Hoe het werkt**

### **Automatische Virtuele Trading**
- **BUY Signalen**: Automatisch virtuele aankopen bij BUY-adviezen
- **Houdtermijnen**: Automatisch verkopen na de aanbevolen houdperiode
- **Position Sizing**: Gebaseerd op risk metrics (50%, 25%, 10% van cash)
- **Real-time Tracking**: Dagelijkse portefeuillewaarde berekening

### **Data Opslag**
- `portfolio_state.json`: Huidige holdings per ETF
- `transaction_log.csv`: Logboek van alle aankopen/verkopen
- `daily_snapshot.csv`: Dagelijkse portefeuillewaarde voor grafieken

## 📊 **Trading Logica**

### **Buy Signalen**
| Advies | Cash Gebruik | Houdperiode | Risico |
|--------|--------------|-------------|---------|
| "Buy 50% of cash reserve" | 50% | 7-14 dagen | Laag |
| "Buy 25% of cash reserve" | 25% | 5-10 dagen | Medium |
| "Buy 10% of cash reserve" | 10% | 3-7 dagen | Hoog |

### **Sell Signalen**
- Automatisch verkopen na houdperiode
- Gebaseerd op `hold_days` in portfolio state
- Real-time prijs updates via Yahoo Finance

## 🚀 **Gebruik**

### **1. Test de Simulatie**
```bash
python3 test_simulation.py
```

### **2. Genereer Performance Grafieken**
```bash
python3 simulation/plot_performance.py
```

### **3. Bekijk Portfolio Status**
```python
from simulation.simulation_manager import get_portfolio_summary
summary = get_portfolio_summary()
print(f"Cash: ${summary['cash']:.2f}")
print(f"Positions: {summary['total_positions']}")
```

### **4. Reset Simulatie**
```python
from simulation.simulation_manager import reset_simulation
reset_simulation()  # Start opnieuw met $1000
```

## 📈 **Performance Metrics**

### **Automatisch Berekend**
- **Total Return**: Percentage winst/verlies
- **Max Drawdown**: Grootste daling van piek
- **Volatility**: Jaarlijkse volatiliteit
- **Sharpe Ratio**: Risk-adjusted return

### **Trading Statistieken**
- Aantal aankopen/verkopen per ETF
- Gemiddelde houdperiode
- Win/loss ratio per ETF

## 📁 **Bestandsstructuur**

```
simulation/
├── __init__.py                 # Module init
├── simulation_manager.py       # Core trading logic
├── plot_performance.py         # Grafieken & rapporten
├── README.md                   # Deze file
├── portfolio_state.json        # Huidige holdings
├── transaction_log.csv         # Aankoop/verkoop log
├── daily_snapshot.csv          # Dagelijkse waarde
├── portfolio_performance.png   # Performance grafiek
├── etf_performance_breakdown.png # ETF breakdown
└── performance_report.txt      # Tekst rapport
```

## 🔄 **Integratie in Main Loop**

De simulatie draait automatisch na elke risk check:

```python
# In main.py - run_risk_check()
simulation_result = simulate_day(etf_data, report)
logger.info(f"Portfolio: ${simulation_result['total_value']:.2f}")
```

## 📊 **Voorbeeld Output**

### **Portfolio State**
```json
{
  "TQQQ": [
    {
      "buy_date": "2025-08-07",
      "buy_price": 58.23,
      "amount": 10,
      "hold_days": 10
    }
  ],
  "ARKK": []
}
```

### **Transaction Log**
```csv
timestamp,action,symbol,price,amount,hold_days,total_value
2025-08-07,BUY,TQQQ,58.23,10,10,582.30
2025-08-17,SELL,TQQQ,61.10,10,10,611.00
```

### **Performance Report**
```
📊 PORTFOLIO PERFORMANCE REPORT
==================================================

📈 Total Return: 12.45%
📉 Max Drawdown: -3.21%
📊 Volatility: 18.76%
💰 Final Value: $1124.50
📅 Trading Days: 15

🔄 TRADING ACTIVITY
------------------------------
Total Buys: 8
Total Sells: 5
Total Transactions: 13

📊 ETF BREAKDOWN
------------------------------
TQQQ: 3 buys, 2 sells
SOXL: 2 buys, 1 sells
ARKK: 3 buys, 2 sells
```

## 🎯 **Evaluatie in September**

Met deze module kun je in september precies zien:

1. **Had ik $1000 geïnvesteerd, waar stond ik nu?**
2. **Welke ETFs waren het meest winstgevend?**
3. **Was de strategie te conservatief of te agressief?**
4. **Hoeveel transacties waren er (kosten in echte wereld)?**
5. **Wat was de maximale drawdown?**

## 🔧 **Configuratie**

### **Startkapitaal Aanpassen**
```python
# In simulation_manager.py
self.starting_capital = 5000.0  # Verander naar gewenste bedrag
```

### **Houdperiodes Aanpassen**
```python
# In simulate_day() functie
if "50%" in buy_advice:
    hold_days = 14  # Verander van 10 naar 14
```

## 🚨 **Belangrijke Notities**

1. **Virtuele Trading**: Dit is alleen voor evaluatie, geen echte trades
2. **Geen Transactiekosten**: Echte trading heeft wel kosten
3. **Market Timing**: Simulatie gebruikt end-of-day prijzen
4. **Liquidity**: Echte markten hebben spread en slippage

## 📈 **Toekomstige Uitbreidingen**

- [ ] Transactiekosten simuleren
- [ ] Stop-loss en trailing exits
- [ ] Meerdere strategieën vergelijken
- [ ] Real-time portfolio dashboard
- [ ] Backtesting met historische data
- [ ] Risk management regels

---

**Deze module geeft je de data om te bepalen of de bot's strategieën echt werken!** 🎯
