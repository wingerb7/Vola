from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class TradingStrategy:
    """Trading strategieën voor verschillende ETFs."""
    
    def __init__(self):
        self.strategies = {
            'TQQQ': self._tqqq_strategy,
            'SOXL': self._soxl_strategy,
            'TECL': self._tecl_strategy,
            'FNGU': self._fngu_strategy,
            'ARKK': self._arkk_strategy,
            'SPY': self._spy_strategy,
            'QQQ': self._qqq_strategy
        }
    
    def get_strategy_advice(self, symbol: str, etf_data: Dict) -> Dict:
        """Haal strategie advies op voor een specifieke ETF."""
        if symbol in self.strategies:
            return self.strategies[symbol](etf_data)
        else:
            return self._default_strategy(etf_data)
    
    def _tqqq_strategy(self, etf_data: Dict) -> Dict:
        """TQQQ specifieke strategie - 3x leveraged QQQ."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # TQQQ strategie: meer conservatief vanwege 3x leverage
        if sharpe > 1.2 and volatility < 0.03:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Good Sharpe ratio and low volatility for TQQQ',
                'holding_period': '5-7 days',
                'stop_loss': '8%',
                'take_profit': '15%'
            }
        elif sharpe > 0.8 and volatility < 0.04:
            return {
                'action': 'BUY',
                'size': 'SMALL',
                'reason': 'Moderate conditions for TQQQ',
                'holding_period': '3-5 days',
                'stop_loss': '10%',
                'take_profit': '12%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'High risk conditions for TQQQ',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _soxl_strategy(self, etf_data: Dict) -> Dict:
        """SOXL specifieke strategie - 3x leveraged semiconductor."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # SOXL strategie: zeer conservatief vanwege extreme volatiliteit
        if sharpe > 1.5 and volatility < 0.025:
            return {
                'action': 'BUY',
                'size': 'SMALL',
                'reason': 'Excellent conditions for SOXL',
                'holding_period': '2-4 days',
                'stop_loss': '12%',
                'take_profit': '20%'
            }
        elif sharpe > 1.0 and volatility < 0.035:
            return {
                'action': 'BUY',
                'size': 'VERY_SMALL',
                'reason': 'Acceptable conditions for SOXL',
                'holding_period': '1-3 days',
                'stop_loss': '15%',
                'take_profit': '18%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'Too risky for SOXL',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _tecl_strategy(self, etf_data: Dict) -> Dict:
        """TECL specifieke strategie - 3x leveraged technology."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # TECL strategie: gematigd conservatief
        if sharpe > 1.3 and volatility < 0.03:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Good conditions for TECL',
                'holding_period': '4-6 days',
                'stop_loss': '10%',
                'take_profit': '15%'
            }
        elif sharpe > 0.9 and volatility < 0.04:
            return {
                'action': 'BUY',
                'size': 'SMALL',
                'reason': 'Moderate conditions for TECL',
                'holding_period': '3-5 days',
                'stop_loss': '12%',
                'take_profit': '12%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'High risk for TECL',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _fngu_strategy(self, etf_data: Dict) -> Dict:
        """FNGU specifieke strategie - 3x leveraged FANG+."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # FNGU strategie: vergelijkbaar met TQQQ
        if sharpe > 1.2 and volatility < 0.03:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Good conditions for FNGU',
                'holding_period': '5-7 days',
                'stop_loss': '8%',
                'take_profit': '15%'
            }
        elif sharpe > 0.8 and volatility < 0.04:
            return {
                'action': 'BUY',
                'size': 'SMALL',
                'reason': 'Moderate conditions for FNGU',
                'holding_period': '3-5 days',
                'stop_loss': '10%',
                'take_profit': '12%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'High risk for FNGU',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _arkk_strategy(self, etf_data: Dict) -> Dict:
        """ARKK specifieke strategie - ARK Innovation ETF."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # ARKK strategie: meer agressief vanwege niet-leveraged
        if sharpe > 1.0 and volatility < 0.04:
            return {
                'action': 'BUY',
                'size': 'LARGE',
                'reason': 'Good conditions for ARKK',
                'holding_period': '7-10 days',
                'stop_loss': '6%',
                'take_profit': '12%'
            }
        elif sharpe > 0.6 and volatility < 0.05:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Moderate conditions for ARKK',
                'holding_period': '5-7 days',
                'stop_loss': '8%',
                'take_profit': '10%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'Poor conditions for ARKK',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _spy_strategy(self, etf_data: Dict) -> Dict:
        """SPY specifieke strategie - S&P 500 ETF."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # SPY strategie: meest conservatief
        if sharpe > 0.8 and volatility < 0.02:
            return {
                'action': 'BUY',
                'size': 'LARGE',
                'reason': 'Excellent conditions for SPY',
                'holding_period': '10-14 days',
                'stop_loss': '4%',
                'take_profit': '8%'
            }
        elif sharpe > 0.5 and volatility < 0.025:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Good conditions for SPY',
                'holding_period': '7-10 days',
                'stop_loss': '5%',
                'take_profit': '6%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'Poor conditions for SPY',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _qqq_strategy(self, etf_data: Dict) -> Dict:
        """QQQ specifieke strategie - Nasdaq-100 ETF."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        var = etf_data.get('var', 0)
        
        # QQQ strategie: gematigd agressief
        if sharpe > 1.0 and volatility < 0.025:
            return {
                'action': 'BUY',
                'size': 'LARGE',
                'reason': 'Excellent conditions for QQQ',
                'holding_period': '8-12 days',
                'stop_loss': '5%',
                'take_profit': '10%'
            }
        elif sharpe > 0.7 and volatility < 0.03:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Good conditions for QQQ',
                'holding_period': '6-8 days',
                'stop_loss': '6%',
                'take_profit': '8%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'Poor conditions for QQQ',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            }
    
    def _default_strategy(self, etf_data: Dict) -> Dict:
        """Default strategie voor onbekende ETFs."""
        volatility = etf_data.get('volatility', 0)
        sharpe = etf_data.get('sharpe', 0)
        
        if sharpe > 1.0 and volatility < 0.03:
            return {
                'action': 'BUY',
                'size': 'MEDIUM',
                'reason': 'Good conditions',
                'holding_period': '5-7 days',
                'stop_loss': '8%',
                'take_profit': '12%'
            }
        else:
            return {
                'action': 'AVOID',
                'size': 'NONE',
                'reason': 'High risk',
                'holding_period': 'Wait',
                'stop_loss': 'N/A',
                'take_profit': 'N/A'
            } 