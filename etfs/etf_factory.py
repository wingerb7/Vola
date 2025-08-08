from typing import Dict, List, Optional, Any
import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

class ETFFactory:
    """Factory voor het beheren van alle ETF instances."""
    
    def __init__(self):
        self.etfs = {}
        self._initialize_etfs()
    
    def _convert_numpy_types(self, data: Any) -> Any:
        """Convert NumPy types to Python native types."""
        if isinstance(data, dict):
            return {key: self._convert_numpy_types(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._convert_numpy_types(item) for item in data]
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
    
    def _initialize_etfs(self):
        """Initialiseer alle beschikbare ETFs."""
        try:
            from .tqqq import TQQQETF
            from .soxl import SOXLETF
            from .tecl import TECLETF
            from .fngu import FNGUETF
            from .arkk import ARKKETF
            from .spy import SPYETF
            from .qqq import QQQETF
            
            self.etfs = {
                'TQQQ': TQQQETF(),
                'SOXL': SOXLETF(),
                'TECL': TECLETF(),
                'FNGU': FNGUETF(),
                'ARKK': ARKKETF(),
                'SPY': SPYETF(),
                'QQQ': QQQETF()
            }
            
            logger.info(f"Initialized {len(self.etfs)} ETFs")
            
        except ImportError as e:
            logger.error(f"Error importing ETF modules: {e}")
            self.etfs = {}
    
    def get_etf(self, symbol: str) -> Optional[object]:
        """Haal een specifieke ETF op."""
        return self.etfs.get(symbol.upper())
    
    def get_all_etfs(self) -> Dict[str, object]:
        """Haal alle ETFs op."""
        return self.etfs.copy()
    
    def get_etf_symbols(self) -> List[str]:
        """Haal alle ETF symbols op."""
        return list(self.etfs.keys())
    
    def fetch_all_etf_data(self) -> List[Dict]:
        """Haal data op voor alle ETFs."""
        etf_data = []
        
        for symbol, etf in self.etfs.items():
            try:
                data = etf.fetch_data()
                if data and data.get('price', 0) > 0:
                    # Convert NumPy types to Python native types
                    converted_data = self._convert_numpy_types(data)
                    etf_data.append(converted_data)
                    logger.info(f"Fetched data for {symbol}: ${converted_data['price']:.2f}")
                else:
                    logger.warning(f"No valid data for {symbol}")
            except Exception as e:
                logger.error(f"Error fetching data for {symbol}: {e}")
        
        return etf_data
    
    def get_etf_risk_profiles(self) -> Dict[str, Dict]:
        """Haal risico profielen op voor alle ETFs."""
        risk_profiles = {}
        
        for symbol, etf in self.etfs.items():
            try:
                risk_profiles[symbol] = etf.get_risk_profile()
            except Exception as e:
                logger.error(f"Error getting risk profile for {symbol}: {e}")
        
        return risk_profiles
    
    def get_leveraged_etfs(self) -> List[str]:
        """Haal alle leveraged ETFs op."""
        leveraged = []
        for symbol, etf in self.etfs.items():
            if hasattr(etf, 'leverage') and etf.leverage > 1:
                leveraged.append(symbol)
        return leveraged
    
    def get_non_leveraged_etfs(self) -> List[str]:
        """Haal alle non-leveraged ETFs op."""
        non_leveraged = []
        for symbol, etf in self.etfs.items():
            if hasattr(etf, 'leverage') and etf.leverage == 1:
                non_leveraged.append(symbol)
        return non_leveraged
