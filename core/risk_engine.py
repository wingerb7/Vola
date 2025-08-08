import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class RiskEngine:
    """Geavanceerde risico berekening engine voor ETFs."""
    
    def __init__(self, lookback_days: int = 30, confidence_level: float = 0.95):
        self.lookback_days = lookback_days
        self.confidence_level = confidence_level
    
    def calculate_sharpe(self, returns: List[float], risk_free_rate: float = 0.02) -> float:
        """Bereken Sharpe ratio."""
        if not returns or len(returns) < 2:
            return 0.0
        
        returns_array = np.array(returns)
        excess_returns = returns_array - risk_free_rate / 252
        sharpe = excess_returns.mean() / (returns_array.std() + 1e-6) * np.sqrt(252)
        return sharpe

    def calculate_var(self, returns: List[float], confidence: float = 0.95) -> float:
        """Bereken Value at Risk."""
        if not returns:
            return 0.0
        
        return np.percentile(returns, (1 - confidence) * 100)

    def calculate_max_drawdown(self, prices: List[float]) -> float:
        """Bereken maximum drawdown."""
        if not prices or len(prices) < 2:
            return 0.0
        
        prices_array = np.array(prices)
        peak = np.maximum.accumulate(prices_array)
        drawdown = (prices_array - peak) / peak
        return abs(drawdown.min())

    def calculate_beta(self, etf_returns: List[float], market_returns: List[float]) -> float:
        """Bereken beta vs markt."""
        if not etf_returns or not market_returns or len(etf_returns) != len(market_returns):
            return 1.0
        
        etf_array = np.array(etf_returns)
        market_array = np.array(market_returns)
        
        covariance = np.cov(etf_array, market_array)[0, 1]
        market_variance = np.var(market_array)
        
        beta = covariance / market_variance if market_variance != 0 else 1.0
        return beta

    def calculate_position_size(self, volatility: float, sharpe: float, var: float) -> Tuple[str, str, str]:
        """Bereken aanbevolen positie grootte, holding periode en koopadvies."""
        
        # Position sizing logic
        if sharpe > 1.5 and volatility < 0.03:
            position = "BUY LARGE"
            holding_period = "7-14 days"
            buy_advice = "Buy 50% of cash reserve"
        elif sharpe > 1.0 and volatility < 0.04:
            position = "BUY MEDIUM"
            holding_period = "5-10 days"
            buy_advice = "Buy 25% of cash reserve"
        elif sharpe > 0.5 and volatility < 0.05:
            position = "BUY SMALL"
            holding_period = "3-7 days"
            buy_advice = "Buy 10% of cash reserve"
        elif sharpe < 0.0 or volatility > 0.06:
            position = "AVOID/WAIT"
            holding_period = "Wait for better conditions"
            buy_advice = "No action - high risk"
        else:
            position = "HOLD/WAIT"
            holding_period = "Monitor closely"
            buy_advice = "Wait for better entry point"
        
        return position, holding_period, buy_advice

    def generate_risk_report(self, etf_data: List[Dict]) -> str:
        """Genereer een uitgebreid risico rapport."""
        from config import THRESHOLDS
        
        report_lines = []
        report_lines.append("🚨 *VOLATILITY RISK REPORT* 🚨")
        report_lines.append(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("")
        
        total_warnings = 0
        
        for etf in etf_data:
            symbol = etf['symbol']
            price = etf['price']
            returns = etf['daily_returns']
            volatility = etf['volatility']
            
            if not returns:
                report_lines.append(f"❌ {symbol}: No data available")
                continue
            
            # Bereken metrics
            sharpe = self.calculate_sharpe(returns)
            var = self.calculate_var(returns)
            
            # Bereken drawdown (simuleer prijzen uit returns)
            if len(returns) > 0:
                simulated_prices = [100]  # Start met 100
                for ret in returns:
                    simulated_prices.append(simulated_prices[-1] * (1 + ret))
                max_dd = self.calculate_max_drawdown(simulated_prices)
            else:
                max_dd = 0.0
            
            # Bereken beta
            beta = etf.get('beta', 1.0)
            
            # Check thresholds
            warnings = []
            if volatility > THRESHOLDS['volatility']:
                warnings.append(f"⚠️ Hoge volatiliteit ({volatility:.2%})")
            if sharpe < THRESHOLDS['sharpe']:
                warnings.append(f"⚠️ Lage Sharpe ratio ({sharpe:.2f})")
            if var < THRESHOLDS['var_limit']:
                warnings.append(f"⚠️ Hoog VaR ({var:.2%})")
            if max_dd > THRESHOLDS['max_drawdown']:
                warnings.append(f"⚠️ Grote drawdown ({max_dd:.2%})")
            if beta > THRESHOLDS['beta_limit']:
                warnings.append(f"⚠️ Hoge beta ({beta:.2f})")
            
            # Bepaal status emoji
            if warnings:
                status = "🔴"
                total_warnings += len(warnings)
            elif sharpe > 1.0 and volatility < 0.04:
                status = "🟢"
            else:
                status = "🟡"
            
            # Position sizing
            position, holding_period, buy_advice = self.calculate_position_size(volatility, sharpe, var)
            
            # Voeg ETF rapport toe
            report_lines.append(f"{status} *{symbol}* - ${price:.2f}")
            report_lines.append(f"   📊 Sharpe: {sharpe:.2f} | Vol: {volatility:.2%} | VaR: {var:.2%}")
            report_lines.append(f"   📉 Max DD: {max_dd:.2%} | Beta: {beta:.2f}")
            report_lines.append(f"   💡 *Advies: {position}* (exit in {holding_period})")
            report_lines.append(f"   💰 *Koopadvies: {buy_advice}*")
            
            if warnings:
                report_lines.append(f"   ⚠️ *Waarschuwingen:* {' | '.join(warnings)}")
            
            report_lines.append("")
        
        # Samenvatting
        report_lines.append("📋 *SAMENVATTING*")
        if total_warnings == 0:
            report_lines.append("✅ Alle ETFs binnen veilige parameters")
        else:
            report_lines.append(f"⚠️ {total_warnings} waarschuwing(en) gedetecteerd")
        
        report_lines.append("")
        report_lines.append("💡 *TIPS:*")
        report_lines.append("• Hoge volatiliteit = kleinere posities")
        report_lines.append("• Lage Sharpe ratio = vermijd of wacht")
        report_lines.append("• Grote drawdown = risico op verdere daling")
        report_lines.append("• Hoge beta = gevoelig voor marktbewegingen")
        
        return "\n".join(report_lines)

    def check_urgent_alerts(self, etf_data: List[Dict]) -> List[str]:
        """Check voor urgente waarschuwingen die direct verzonden moeten worden."""
        from config import THRESHOLDS
        
        alerts = []
        
        for etf in etf_data:
            symbol = etf['symbol']
            returns = etf['daily_returns']
            volatility = etf['volatility']
            
            if not returns:
                continue
            
            sharpe = self.calculate_sharpe(returns)
            var = self.calculate_var(returns)
            
            # Check voor extreme waarden
            if volatility > THRESHOLDS['volatility'] * 1.5:  # 50% boven threshold
                alerts.append(f"🚨 *URGENT:* {symbol} extreme volatiliteit ({volatility:.2%})")
            
            if var < THRESHOLDS['var_limit'] * 1.5:  # 50% onder threshold
                alerts.append(f"🚨 *URGENT:* {symbol} extreem hoog VaR ({var:.2%})")
            
            if sharpe < -1.0:  # Zeer negatieve Sharpe
                alerts.append(f"🚨 *URGENT:* {symbol} zeer slechte risk-adjusted returns (Sharpe: {sharpe:.2f})")
        
        return alerts 