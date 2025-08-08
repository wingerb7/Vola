# 📊 Volatility Risk Bot - Visuele Flow

## 🎯 **Hoofdflow Diagram**

```mermaid
graph TD
    A[🚀 Bot Start] --> B{⏰ Market Hours?}
    B -->|No| C[😴 Sleep - Outside Market Hours]
    B -->|Yes| D[📊 Fetch ETF Data]
    
    D --> E[🏭 ETF Factory]
    E --> F[📈 Yahoo Finance API]
    F --> G[💾 Save to Historical Data]
    
    G --> H[🧠 Risk Engine]
    H --> I[📊 Calculate Metrics]
    
    I --> I1[📈 Sharpe Ratio]
    I --> I2[⚠️ Value at Risk]
    I --> I3[📉 Max Drawdown]
    I --> I4[📊 Beta Calculation]
    I --> I5[📏 Position Sizing]
    
    I1 --> J[📋 Generate Risk Report]
    I2 --> J
    I3 --> J
    I4 --> J
    I5 --> J
    
    J --> K{🚨 Urgent Alerts?}
    K -->|Yes| L[🔔 Send Urgent Alert]
    K -->|No| M[📊 Send Regular Report]
    
    L --> N[💡 Strategy Engine]
    M --> N
    
    N --> O[📈 ETF-Specific Strategy]
    O --> P{🎯 Buy Signal?}
    P -->|Yes| Q[💬 Send Strategy Advice]
    P -->|No| R[⏳ Wait for Better Conditions]
    
    Q --> S[📅 Schedule Next Check]
    R --> S
    
    S --> T{🔄 Continue?}
    T -->|Yes| B
    T -->|No| U[🛑 Bot Stop]
    
    C --> V[⏰ Wait 60s]
    V --> B
```

## 🔄 **Data Flow Diagram**

```mermaid
graph LR
    subgraph "External Sources"
        A1[Yahoo Finance API]
        A2[Market Data]
    end
    
    subgraph "Data Layer"
        B1[ETF Factory]
        B2[Market Data Service]
        B3[Historical Data Manager]
    end
    
    subgraph "Core Engine"
        C1[Risk Engine]
        C2[Strategy Engine]
        C3[Task Scheduler]
    end
    
    subgraph "Output Layer"
        D1[Slack Notifier]
        D2[Data Storage]
        D3[Logging]
    end
    
    A1 --> B1
    A2 --> B2
    B1 --> B3
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> D1
    C3 --> D1
    C1 --> D2
    C2 --> D2
    D1 --> D3
```

## ⏰ **Scheduling Flow**

```mermaid
gantt
    title Volatility Bot Scheduling
    dateFormat  HH:mm
    axisFormat %H:%M
    
    section Daily Operations
    Market Hours (14:00-21:00 UTC) :active, market, 14:00, 21:00
    Risk Checks (Every 60min)      :risk, 14:00, 21:00
    Data Fetching                  :data, 14:00, 21:00
    
    section Scheduled Reports
    Daily Report (09:00)           :daily, 09:00, 09:30
    Weekly Report (Monday 09:00)   :weekly, monday 09:00, monday 09:30
    
    section Alerts
    Urgent Alerts                  :alerts, 14:00, 21:00
    Strategy Advice                :advice, 14:00, 21:00
```

## 🧠 **Risk Engine Flow**

```mermaid
flowchart TD
    A[📊 ETF Data Input] --> B[📈 Calculate Returns]
    B --> C[📊 Calculate Volatility]
    B --> D[📈 Calculate Sharpe Ratio]
    B --> E[⚠️ Calculate VaR]
    B --> F[📉 Calculate Max Drawdown]
    B --> G[📊 Calculate Beta]
    
    C --> H[📏 Position Sizing Logic]
    D --> H
    E --> H
    
    H --> I{📊 Risk Assessment}
    I -->|Low Risk| J[🟢 BUY LARGE]
    I -->|Medium Risk| K[🟡 BUY MEDIUM]
    I -->|High Risk| L[🔴 AVOID/WAIT]
    
    J --> M[📋 Generate Report]
    K --> M
    L --> M
    
    M --> N[🔔 Send to Slack]
```

## 📊 **ETF Processing Flow**

```mermaid
graph TD
    subgraph "ETF Factory"
        A1[TQQQ ETF]
        A2[SOXL ETF]
        A3[TECL ETF]
        A4[FNGU ETF]
        A5[ARKK ETF]
        A6[SPY ETF]
        A7[QQQ ETF]
    end
    
    subgraph "Data Processing"
        B1[Fetch Historical Data]
        B2[Calculate Metrics]
        B3[Risk Assessment]
    end
    
    subgraph "Strategy Engine"
        C1[TQQQ Strategy]
        C2[SOXL Strategy]
        C3[TECL Strategy]
        C4[FNGU Strategy]
        C5[ARKK Strategy]
        C6[SPY Strategy]
        C7[QQQ Strategy]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    A5 --> B1
    A6 --> B1
    A7 --> B1
    
    B1 --> B2
    B2 --> B3
    
    B3 --> C1
    B3 --> C2
    B3 --> C3
    B3 --> C4
    B3 --> C5
    B3 --> C6
    B3 --> C7
```

## 🔔 **Notification Flow**

```mermaid
sequenceDiagram
    participant Bot as VolatilityBot
    participant Risk as RiskEngine
    participant Strategy as StrategyEngine
    participant Slack as SlackNotifier
    participant Data as HistoricalData
    
    Bot->>Risk: Generate Risk Report
    Risk->>Data: Load Historical Data
    Data-->>Risk: ETF Data
    Risk->>Risk: Calculate Metrics
    Risk-->>Bot: Risk Report
    
    Bot->>Risk: Check Urgent Alerts
    Risk-->>Bot: Urgent Alerts (if any)
    
    Bot->>Strategy: Get Strategy Advice
    Strategy-->>Bot: Trading Recommendations
    
    Bot->>Slack: Send Urgent Alert (if any)
    Bot->>Slack: Send Regular Report
    Bot->>Slack: Send Strategy Advice (if BUY)
    
    Slack-->>Bot: Success/Failure
```

## 📈 **Risk Metrics Calculation Flow**

```mermaid
flowchart LR
    A[📊 Daily Returns] --> B[📈 Sharpe Ratio]
    A --> C[⚠️ Value at Risk]
    A --> D[📉 Max Drawdown]
    A --> E[📊 Beta vs Market]
    
    B --> F[📏 Position Sizing]
    C --> F
    D --> F
    E --> F
    
    F --> G{🎯 Risk Level}
    G -->|Low| H[🟢 BUY LARGE]
    G -->|Medium| I[🟡 BUY MEDIUM]
    G -->|High| J[🔴 AVOID/WAIT]
    
    H --> K[📋 Final Report]
    I --> K
    J --> K
```

## 🎯 **Decision Making Flow**

```mermaid
graph TD
    A[📊 ETF Data] --> B{📈 Sharpe > 1.5?}
    B -->|Yes| C{📊 Volatility < 3%?}
    B -->|No| D{📈 Sharpe > 1.0?}
    
    C -->|Yes| E[🟢 BUY LARGE<br/>50% of cash<br/>7-14 days]
    C -->|No| D
    
    D -->|Yes| F{📊 Volatility < 4%?}
    D -->|No| G{📈 Sharpe > 0.5?}
    
    F -->|Yes| H[🟡 BUY MEDIUM<br/>25% of cash<br/>5-10 days]
    F -->|No| G
    
    G -->|Yes| I{📊 Volatility < 5%?}
    G -->|No| J[🔴 AVOID/WAIT<br/>High risk]
    
    I -->|Yes| K[🟡 BUY SMALL<br/>10% of cash<br/>3-7 days]
    I -->|No| J
    
    E --> L[📋 Generate Report]
    H --> L
    K --> L
    J --> L
```

## 🔄 **Main Loop Flow**

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> MarketHoursCheck
    MarketHoursCheck --> OutsideMarketHours: No
    MarketHoursCheck --> FetchData: Yes
    
    OutsideMarketHours --> Wait60s
    Wait60s --> MarketHoursCheck
    
    FetchData --> ProcessData
    ProcessData --> GenerateReport
    GenerateReport --> CheckAlerts
    
    CheckAlerts --> SendUrgentAlert: Alerts Found
    CheckAlerts --> SendRegularReport: No Alerts
    
    SendUrgentAlert --> StrategyAdvice
    SendRegularReport --> StrategyAdvice
    
    StrategyAdvice --> ScheduleNextCheck
    ScheduleNextCheck --> MarketHoursCheck
    
    MarketHoursCheck --> [*]: Stop Signal
```

## 📊 **Performance Metrics Flow**

```mermaid
graph TD
    A[📊 Raw Data] --> B[📈 Returns Calculation]
    B --> C[📊 Volatility (30-day rolling)]
    B --> D[📈 Sharpe Ratio]
    B --> E[⚠️ VaR (95% confidence)]
    B --> F[📉 Max Drawdown]
    B --> G[📊 Beta vs S&P 500]
    
    C --> H[📏 Position Sizing]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I[🎯 Trading Decision]
    I --> J[📋 Risk Report]
    J --> K[🔔 Slack Notification]
```

## 🎯 **Key Decision Points**

| Decision Point | Condition | Action |
|----------------|-----------|--------|
| **Market Hours** | 14:00-21:00 UTC | ✅ Active monitoring |
| **Risk Level** | Sharpe > 1.5 & Vol < 3% | 🟢 BUY LARGE |
| **Risk Level** | Sharpe > 1.0 & Vol < 4% | 🟡 BUY MEDIUM |
| **Risk Level** | Sharpe > 0.5 & Vol < 5% | 🟡 BUY SMALL |
| **Risk Level** | Sharpe < 0.0 or Vol > 6% | 🔴 AVOID/WAIT |
| **Urgent Alert** | Vol > 6% or VaR < -7.5% | 🚨 URGENT ALERT |
| **Daily Report** | 09:00 UTC | 📊 Daily Summary |
| **Weekly Report** | Monday 09:00 UTC | 📈 Weekly Analysis |

## 🔄 **Error Handling Flow**

```mermaid
graph TD
    A[🔄 Process Start] --> B{📊 Data Available?}
    B -->|No| C[⚠️ Log Error]
    B -->|Yes| D{🔗 API Connected?}
    
    C --> E[⏳ Retry in 60s]
    D -->|No| F[⚠️ Network Error]
    D -->|Yes| G{📈 Valid Data?}
    
    F --> E
    G -->|No| H[⚠️ Data Validation Error]
    G -->|Yes| I[✅ Process Success]
    
    H --> E
    I --> J[📋 Continue Flow]
    E --> A
```

---

## 📊 **Flow Samenvatting**

1. **🚀 Initialisatie** - Bot start, componenten laden
2. **⏰ Scheduling** - Market hours check, interval checks
3. **📊 Data Fetching** - ETF data ophalen via Yahoo Finance
4. **🧠 Risk Analysis** - Metrics berekenen (Sharpe, VaR, Drawdown, Beta)
5. **📏 Position Sizing** - Trading beslissingen baseren op risk metrics
6. **📋 Report Generation** - Uitgebreide risk rapporten
7. **🔔 Notifications** - Slack alerts en rapporten
8. **💡 Strategy Advice** - ETF-specifieke trading adviezen
9. **💾 Data Storage** - Historische data opslaan
10. **🔄 Loop** - Terug naar stap 2

**De bot draait continu tijdens markturen en genereert automatisch rapporten en alerts!** 🎯
