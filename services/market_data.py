import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any
import logging
import sys
import os

# Add the etfs directory to Python path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'etfs'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def _convert_numpy_types(data: Any) -> Any:
    """Convert NumPy types to Python native types."""
    if isinstance(data, dict):
        return {key: _convert_numpy_types(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [_convert_numpy_types(item) for item in data]
    elif isinstance(data, np.integer):
        return int(data)
    elif isinstance(data, np.floating):
        return float(data)
    elif isinstance(data, np.ndarray):
        return data.tolist()
    elif pd.isna(data):
        return None
    else:
        return data

def fetch_etf_price(etf: str, period: str = "1y") -> Dict:
    """Haal real-time data op voor een ETF."""
    try:
        stock = yf.Ticker(etf)
        data = stock.history(period=period)
        
        if data.empty:
            logger.warning(f"No data found for {etf}")
            return {
                "symbol": etf,
                "price": 0.0,
                "daily_returns": [],
                "volatility": 0.0,
                "volume": 0,
                "last_updated": datetime.now().isoformat()
            }
        
        # Bereken returns
        data['Returns'] = data['Close'].pct_change()
        daily_returns = data['Returns'].dropna().tolist()
        
        # Bereken volatiliteit (30-dagen rolling)
        if len(data) >= 30:
            volatility = data['Returns'].rolling(window=30).std().iloc[-1] * np.sqrt(252)
        else:
            volatility = data['Returns'].std() * np.sqrt(252) if len(data) > 1 else 0.0
        
        result = {
            "symbol": etf,
            "price": data['Close'].iloc[-1],
            "daily_returns": daily_returns,
            "volatility": volatility,
            "volume": data['Volume'].iloc[-1],
            "high": data['High'].iloc[-1],
            "low": data['Low'].iloc[-1],
            "open": data['Open'].iloc[-1],
            "last_updated": datetime.now().isoformat()
        }
        
        # Convert NumPy types to Python native types
        return _convert_numpy_types(result)
        
    except Exception as e:
        logger.error(f"Error fetching data for {etf}: {e}")
        return {
            "symbol": etf,
            "price": 0.0,
            "daily_returns": [],
            "volatility": 0.0,
            "volume": 0,
            "last_updated": datetime.now().isoformat()
        }

def fetch_all_etf_data() -> List[Dict]:
    """Haal data op voor alle geconfigureerde ETFs."""
    from config import TRACKED_ETFS
    
    # Probeer eerst de ETF factory te gebruiken
    try:
        from etfs.etf_factory import ETFFactory
        factory = ETFFactory()
        etf_data = factory.fetch_all_etf_data()
        
        if etf_data:
            logger.info(f"Successfully fetched data for {len(etf_data)} ETFs using factory")
            return etf_data
        else:
            logger.warning("ETF factory returned no data, falling back to yfinance")
    except Exception as e:
        logger.warning(f"ETF factory failed: {e}, falling back to yfinance")
    
    # Fallback naar de oude methode
    etf_data = []
    for etf in TRACKED_ETFS:
        data = fetch_etf_price(etf)
        etf_data.append(data)
        logger.info(f"Fetched data for {etf}: ${data['price']:.2f}, Vol: {data['volatility']:.2%}")
    
    return etf_data

def get_market_data() -> pd.Series:
    """Haal S&P 500 data op voor beta berekening."""
    try:
        spy = yf.Ticker("^GSPC")
        data = spy.history(period="1y")
        return data['Close']
    except Exception as e:
        logger.error(f"Error fetching market data: {e}")
        return pd.Series()

def get_etf_factory() -> object:
    """Haal de ETF factory op."""
    try:
        from etfs.etf_factory import ETFFactory
        return ETFFactory()
    except ImportError as e:
        logger.error(f"Error importing ETF factory: {e}")
        return None
