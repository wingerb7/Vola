import unittest
import sys
import os
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import VolatilityBot
from config import TRACKED_ETFS, THRESHOLDS

class TestVolatilityBot(unittest.TestCase):
    """Unit tests voor de VolatilityBot class."""
    
    def setUp(self):
        """Setup voor elke test."""
        # Mock de dependencies
        self.mock_risk_engine = Mock()
        self.mock_strategy_engine = Mock()
        self.mock_data_manager = Mock()
        self.mock_slack_notifier = Mock()
        self.mock_task_scheduler = Mock()
        
        # Create temporary directory for test data
        self.test_dir = tempfile.mkdtemp()
        
        # Patch the imports
        self.patcher1 = patch('main.RiskEngine', return_value=self.mock_risk_engine)
        self.patcher2 = patch('main.TradingStrategy', return_value=self.mock_strategy_engine)
        self.patcher3 = patch('main.HistoricalDataManager', return_value=self.mock_data_manager)
        self.patcher4 = patch('main.SlackNotifier', return_value=self.mock_slack_notifier)
        self.patcher5 = patch('main.TaskScheduler', return_value=self.mock_task_scheduler)
        
        self.mock_risk_engine_class = self.patcher1.start()
        self.mock_strategy_engine_class = self.patcher2.start()
        self.mock_data_manager_class = self.patcher3.start()
        self.mock_slack_notifier_class = self.patcher4.start()
        self.mock_task_scheduler_class = self.patcher5.start()
        
        # Create bot instance
        self.bot = VolatilityBot()
    
    def tearDown(self):
        """Cleanup na elke test."""
        # Stop patches
        self.patcher1.stop()
        self.patcher2.stop()
        self.patcher3.stop()
        self.patcher4.stop()
        self.patcher5.stop()
        
        # Remove temporary directory
        shutil.rmtree(self.test_dir)
    
    def test_bot_initialization(self):
        """Test bot initialisatie."""
        self.assertIsNotNone(self.bot)
        self.assertTrue(self.bot.running)
        self.assertIsNone(self.bot.last_check)
        self.assertEqual(self.bot.alert_cooldown, 3600)
    
    def test_health_check(self):
        """Test health check functionaliteit."""
        # Mock health check responses
        self.mock_slack_notifier.test_connection.return_value = True
        self.mock_data_manager.ensure_data_dir = Mock()
        
        health = self.bot.health_check()
        
        self.assertIsInstance(health, dict)
        self.assertIn('slack_connected', health)
        self.assertIn('data_manager_ok', health)
        self.assertIn('risk_engine_ok', health)
        self.assertIn('strategy_engine_ok', health)
        self.assertIn('last_check', health)
        self.assertIn('running', health)
    
    def test_is_market_hours(self):
        """Test market hours checking."""
        # Test tijdens market hours (14:00-21:00 UTC)
        with patch('main.datetime') as mock_datetime:
            mock_datetime.utcnow.return_value.hour = 16  # 16:00 UTC
            self.assertTrue(self.bot.is_market_hours())
            
            mock_datetime.utcnow.return_value.hour = 22  # 22:00 UTC
            self.assertFalse(self.bot.is_market_hours())
    
    def test_should_send_alert(self):
        """Test alert cooldown logic."""
        # Test eerste alert
        self.assertTrue(self.bot.should_send_alert('TQQQ'))
        
        # Test cooldown
        from datetime import datetime, timedelta
        self.bot.last_alert_time['TQQQ'] = datetime.now() - timedelta(minutes=30)
        self.assertFalse(self.bot.should_send_alert('TQQQ'))
        
        # Test na cooldown
        self.bot.last_alert_time['TQQQ'] = datetime.now() - timedelta(hours=2)
        self.assertTrue(self.bot.should_send_alert('TQQQ'))
    
    def test_shutdown(self):
        """Test graceful shutdown."""
        # Mock task scheduler stop method
        self.mock_task_scheduler.stop = Mock()
        
        self.bot.shutdown()
        
        self.assertFalse(self.bot.running)
        self.mock_task_scheduler.stop.assert_called_once()
    
    @patch('main.fetch_all_etf_data')
    def test_run_risk_check_success(self, mock_fetch_data):
        """Test succesvolle risk check."""
        # Mock data
        mock_fetch_data.return_value = [{
            'symbol': 'TQQQ',
            'price': 100.0,
            'daily_returns': [0.01, -0.005, 0.003],
            'volatility': 0.03
        }]
        
        self.mock_risk_engine.generate_risk_report.return_value = "Test report"
        self.mock_risk_engine.check_urgent_alerts.return_value = []
        self.mock_slack_notifier.send_message.return_value = True
        
        # Run risk check
        self.bot.run_risk_check()
        
        # Verify calls
        mock_fetch_data.assert_called_once()
        self.mock_risk_engine.generate_risk_report.assert_called_once()
        self.mock_slack_notifier.send_message.assert_called_once()
    
    @patch('main.fetch_all_etf_data')
    def test_run_risk_check_no_data(self, mock_fetch_data):
        """Test risk check zonder data."""
        mock_fetch_data.return_value = None
        
        # Run risk check
        self.bot.run_risk_check()
        
        # Verify no further processing
        self.mock_risk_engine.generate_risk_report.assert_not_called()
    
    def test_signal_handler(self):
        """Test signal handler."""
        with patch.object(self.bot, 'shutdown') as mock_shutdown:
            self.bot._signal_handler(2, None)  # SIGINT
            mock_shutdown.assert_called_once()
    
    def test_log_health_status(self):
        """Test health status logging."""
        with patch('main.logger') as mock_logger:
            self.bot.log_health_status()
            mock_logger.info.assert_called()

if __name__ == '__main__':
    unittest.main()

