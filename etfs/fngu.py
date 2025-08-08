import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class FNGUETF:
    """FNGU ETF specifieke implementatie."""
    
    def __init__(self):
        self.symbol = "FNGU"
        self.name = "MicroSectors FANG+ Index 3X Leveraged ETN"
        self.leverage = 3
        self.description = "3x leveraged FANG+ (Tech Giants)"
    
    def fetch_data(self, period: str = "1y") -> Dict:
        """Haal FNGU data op."""
        try:
            stock = yf.Ticker(self.symbol)
            data = stock.history(period=period)
            
            if data.empty:
                logger.warning(f"No data found for {self.symbol}")
                return self._empty_data()
            
            # Bereken returns
            data['Returns'] = data['Close'].pct_change()
            daily_returns = data['Returns'].dropna().tolist()
            
            # Bereken volatiliteit (30-dagen rolling)
            if len(data) >= 30:
                volatility = data['Returns'].rolling(window=30).std().iloc[-1] * np.sqrt(252)
            else:
                volatility = data['Returns'].std() * np.sqrt(252) if len(data) > 1 else 0.0
            
            return {
                "symbol": self.symbol,
                "name": self.name,
                "leverage": self.leverage,
                "price": data['Close'].iloc[-1],
                "daily_returns": daily_returns,
                "volatility": volatility,
                "volume": data['Volume'].iloc[-1],
                "high": data['High'].iloc[-1],
                "low": data['Low'].iloc[-1],
                "open": data['Open'].iloc[-1],
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching data for {self.symbol}: {e}")
            return self._empty_data()
    
    def _empty_data(self) -> Dict:
        """Return lege data structuur."""
        return {
            "symbol": self.symbol,
            "name": self.name,
            "leverage": self.leverage,
            "price": 0.0,
            "daily_returns": [],
            "volatility": 0.0,
            "volume": 0,
            "high": 0.0,
            "low": 0.0,
            "open": 0.0,
            "last_updated": datetime.now().isoformat()
        }
    
    def get_risk_profile(self) -> Dict:
        """Haal risico profiel op voor FNGU."""
        return {
            "max_position_size": "20%",  # Conservatief voor 3x leverage
            "stop_loss": "8%",
            "take_profit": "15%",
            "max_holding_period": "7 days",
            "volatility_threshold": 0.03,  # 3% daily
            "sharpe_threshold": 1.2
        }
