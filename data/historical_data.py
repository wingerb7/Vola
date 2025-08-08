import pandas as pd
import json
import os
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

class NumpyEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle NumPy data types."""
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif pd.isna(obj):
            return None
        return super().default(obj)

class HistoricalDataManager:
    """Beheer van historische ETF data."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.ensure_data_dir()
    
    def ensure_data_dir(self):
        """Zorg ervoor dat de data directory bestaat."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            logger.info(f"Created data directory: {self.data_dir}")
    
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
    
    def save_etf_data(self, symbol: str, data: Dict) -> bool:
        """Sla ETF data op als JSON."""
        try:
            filename = os.path.join(self.data_dir, f"{symbol}_data.json")
            
            # Voeg timestamp toe
            data['timestamp'] = datetime.now().isoformat()
            
            # Convert NumPy types to Python native types
            converted_data = self._convert_numpy_types(data)
            
            with open(filename, 'w') as f:
                json.dump(converted_data, f, indent=2, cls=NumpyEncoder)
            
            logger.info(f"Saved data for {symbol}")
            return True
        except Exception as e:
            logger.error(f"Error saving data for {symbol}: {e}")
            return False
    
    def load_etf_data(self, symbol: str) -> Optional[Dict]:
        """Laad ETF data uit JSON."""
        try:
            filename = os.path.join(self.data_dir, f"{symbol}_data.json")
            
            if not os.path.exists(filename):
                return None
            
            with open(filename, 'r') as f:
                data = json.load(f)
            
            logger.info(f"Loaded data for {symbol}")
            return data
        except Exception as e:
            logger.error(f"Error loading data for {symbol}: {e}")
            return None
    
    def get_latest_data(self, symbol: str) -> Optional[Dict]:
        """Haal de meest recente data op voor een ETF."""
        return self.load_etf_data(symbol)
    
    def save_daily_summary(self, summary: Dict) -> bool:
        """Sla dagelijkse samenvatting op."""
        try:
            date_str = datetime.now().strftime('%Y-%m-%d')
            filename = os.path.join(self.data_dir, f"daily_summary_{date_str}.json")
            
            summary['date'] = date_str
            summary['timestamp'] = datetime.now().isoformat()
            
            # Convert NumPy types to Python native types
            converted_summary = self._convert_numpy_types(summary)
            
            with open(filename, 'w') as f:
                json.dump(converted_summary, f, indent=2, cls=NumpyEncoder)
            
            logger.info(f"Saved daily summary for {date_str}")
            return True
        except Exception as e:
            logger.error(f"Error saving daily summary: {e}")
            return False
    
    def load_daily_summary(self, date_str: str) -> Optional[Dict]:
        """Laad dagelijkse samenvatting."""
        try:
            filename = os.path.join(self.data_dir, f"daily_summary_{date_str}.json")
            
            if not os.path.exists(filename):
                return None
            
            with open(filename, 'r') as f:
                data = json.load(f)
            
            return data
        except Exception as e:
            logger.error(f"Error loading daily summary for {date_str}: {e}")
            return None
    
    def cleanup_old_data(self, days_to_keep: int = 30) -> int:
        """Ruim oude data op (ouder dan X dagen)."""
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            deleted_count = 0
            
            for filename in os.listdir(self.data_dir):
                filepath = os.path.join(self.data_dir, filename)
                
                if os.path.isfile(filepath):
                    file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    if file_time < cutoff_date:
                        os.remove(filepath)
                        deleted_count += 1
                        logger.info(f"Deleted old file: {filename}")
            
            logger.info(f"Cleaned up {deleted_count} old files")
            return deleted_count
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
            return 0 