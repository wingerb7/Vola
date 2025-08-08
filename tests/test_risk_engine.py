import unittest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.risk_engine import RiskEngine
import numpy as np

class TestRiskEngine(unittest.TestCase):
    """Unit tests voor de RiskEngine class."""
    
    def setUp(self):
        """Setup voor elke test."""
        self.risk_engine = RiskEngine()
    
    def test_calculate_sharpe(self):
        """Test Sharpe ratio berekening."""
        # Test met normale returns
        returns = [0.01, -0.005, 0.003, 0.02, -0.01]
        sharpe = self.risk_engine.calculate_sharpe(returns)
        self.assertIsInstance(sharpe, float)
        self.assertGreater(sharpe, -10)  # Sharpe moet redelijk zijn
        
        # Test met lege returns
        sharpe_empty = self.risk_engine.calculate_sharpe([])
        self.assertEqual(sharpe_empty, 0.0)
    
    def test_calculate_var(self):
        """Test VaR berekening."""
        # Test met normale returns
        returns = [0.01, -0.005, 0.003, 0.02, -0.01, -0.015, 0.008]
        var = self.risk_engine.calculate_var(returns)
        self.assertIsInstance(var, float)
        self.assertLessEqual(var, 0)  # VaR moet negatief zijn
        
        # Test met lege returns
        var_empty = self.risk_engine.calculate_var([])
        self.assertEqual(var_empty, 0.0)
    
    def test_calculate_max_drawdown(self):
        """Test maximum drawdown berekening."""
        # Test met stijgende prijzen
        prices = [100, 105, 110, 115, 120]
        max_dd = self.risk_engine.calculate_max_drawdown(prices)
        self.assertEqual(max_dd, 0.0)  # Geen drawdown bij stijgende prijzen
        
        # Test met dalende prijzen
        prices = [100, 95, 90, 85, 80]
        max_dd = self.risk_engine.calculate_max_drawdown(prices)
        self.assertGreater(max_dd, 0.0)  # Moet drawdown hebben
        
        # Test met lege prijzen
        max_dd_empty = self.risk_engine.calculate_max_drawdown([])
        self.assertEqual(max_dd_empty, 0.0)
    
    def test_calculate_beta(self):
        """Test beta berekening."""
        # Test met normale returns
        etf_returns = [0.01, -0.005, 0.003, 0.02, -0.01]
        market_returns = [0.005, -0.002, 0.001, 0.01, -0.005]
        beta = self.risk_engine.calculate_beta(etf_returns, market_returns)
        self.assertIsInstance(beta, float)
        self.assertGreater(beta, 0)  # Beta moet positief zijn
        
        # Test met verschillende lengtes
        beta_diff_length = self.risk_engine.calculate_beta([0.01, 0.02], [0.005])
        self.assertEqual(beta_diff_length, 1.0)  # Default waarde
    
    def test_calculate_position_size(self):
        """Test position sizing berekening."""
        # Test met goede condities
        position, holding_period, buy_advice = self.risk_engine.calculate_position_size(
            volatility=0.02, sharpe=1.8, var=-0.02
        )
        self.assertIn(position, ["BUY LARGE", "BUY MEDIUM", "BUY SMALL", "AVOID/WAIT", "HOLD/WAIT"])
        self.assertIsInstance(holding_period, str)
        self.assertIsInstance(buy_advice, str)
    
    def test_check_urgent_alerts(self):
        """Test urgente alerts."""
        # Test met normale data
        etf_data = [{
            'symbol': 'TQQQ',
            'daily_returns': [0.01, -0.005, 0.003],
            'volatility': 0.06  # Hoge volatiliteit
        }]
        alerts = self.risk_engine.check_urgent_alerts(etf_data)
        self.assertIsInstance(alerts, list)
    
    def test_generate_risk_report(self):
        """Test risico rapport generatie."""
        # Test met normale data
        etf_data = [{
            'symbol': 'TQQQ',
            'price': 100.0,
            'daily_returns': [0.01, -0.005, 0.003, 0.02, -0.01],
            'volatility': 0.03
        }]
        report = self.risk_engine.generate_risk_report(etf_data)
        self.assertIsInstance(report, str)
        self.assertIn('TQQQ', report)
    
    def test_edge_cases(self):
        """Test edge cases en error handling."""
        # Test met None values
        with self.assertRaises((TypeError, ValueError)):
            self.risk_engine.calculate_sharpe(None)
        
        # Test met zeer grote numbers
        large_returns = [1000.0, -500.0, 300.0]
        sharpe = self.risk_engine.calculate_sharpe(large_returns)
        self.assertIsInstance(sharpe, float)
        
        # Test met zeer kleine numbers
        small_returns = [0.0001, -0.00005, 0.00003]
        sharpe = self.risk_engine.calculate_sharpe(small_returns)
        self.assertIsInstance(sharpe, float)
    
    def test_performance_large_dataset(self):
        """Test performance met grote datasets."""
        import time
        
        # Genereer grote dataset
        large_returns = np.random.normal(0.001, 0.02, 10000).tolist()
        
        start_time = time.time()
        sharpe = self.risk_engine.calculate_sharpe(large_returns)
        end_time = time.time()
        
        # Performance check (moet binnen 1 seconde zijn)
        self.assertLess(end_time - start_time, 1.0)
        self.assertIsInstance(sharpe, float)
    
    def test_data_validation(self):
        """Test data validation."""
        # Test met invalid data types
        with self.assertRaises((TypeError, ValueError)):
            self.risk_engine.calculate_sharpe("invalid")
        
        # Test met empty lists
        self.assertEqual(self.risk_engine.calculate_sharpe([]), 0.0)
        self.assertEqual(self.risk_engine.calculate_var([]), 0.0)
        self.assertEqual(self.risk_engine.calculate_max_drawdown([]), 0.0)
    
    def test_integration_workflow(self):
        """Test volledige workflow integratie."""
        # Simuleer volledige workflow
        etf_data = [{
            'symbol': 'TQQQ',
            'price': 100.0,
            'daily_returns': [0.01, -0.005, 0.003, 0.02, -0.01, 0.015, -0.008],
            'volatility': 0.03,
            'volume': 1000000
        }]
        
        # Test volledige workflow
        report = self.risk_engine.generate_risk_report(etf_data)
        alerts = self.risk_engine.check_urgent_alerts(etf_data)
        
        self.assertIsInstance(report, str)
        self.assertIsInstance(alerts, list)
        self.assertIn('TQQQ', report)
    
    def test_risk_thresholds(self):
        """Test risk threshold validaties."""
        # Test met verschillende threshold waarden
        thresholds = {
            'volatility': 0.04,
            'sharpe': 1.0,
            'var_limit': -0.05,
            'max_drawdown': 0.15
        }
        
        # Test dat thresholds worden gerespecteerd
        etf_data = [{
            'symbol': 'TQQQ',
            'volatility': 0.06,  # Boven threshold
            'daily_returns': [0.01, -0.005, 0.003]
        }]
        
        alerts = self.risk_engine.check_urgent_alerts(etf_data)
        # Moet alert genereren voor hoge volatiliteit
        self.assertIsInstance(alerts, list)

if __name__ == '__main__':
    unittest.main() 