#!/usr/bin/env python3
"""
Test script voor de Volatility Risk Bot - Nieuwe Modulaire Architectuur
Voer dit uit om de functionaliteit te testen zonder de volledige monitoring loop.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.risk_engine import RiskEngine
from core.strategy import TradingStrategy
from data.historical_data import HistoricalDataManager
from notifiers.slack_webhook import SlackWebhookNotifier as SlackNotifier
from scheduler.task_scheduler import TaskScheduler
from services.market_data import fetch_all_etf_data, get_etf_factory
from config import TRACKED_ETFS, THRESHOLDS
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_configuration():
    """Test configuratie."""
    print("\n🔍 Testing configuration...")
    
    print(f"   Tracked ETFs: {TRACKED_ETFS}")
    print(f"   Volatility threshold: {THRESHOLDS['volatility']:.2%}")
    print(f"   Sharpe threshold: {THRESHOLDS['sharpe']}")
    print(f"   VaR limit: {THRESHOLDS['var_limit']:.2%}")
    print(f"   Max drawdown: {THRESHOLDS['max_drawdown']:.2%}")
    print(f"   Beta limit: {THRESHOLDS['beta_limit']}")
    
    print("✅ Configuration loaded successfully")

def test_etf_factory():
    """Test ETF factory."""
    print("\n🔍 Testing ETF factory...")
    
    try:
        factory = get_etf_factory()
        if factory:
            symbols = factory.get_etf_symbols()
            print(f"✅ ETF factory initialized with {len(symbols)} ETFs: {symbols}")
            
            # Test leveraged vs non-leveraged
            leveraged = factory.get_leveraged_etfs()
            non_leveraged = factory.get_non_leveraged_etfs()
            print(f"   Leveraged ETFs: {leveraged}")
            print(f"   Non-leveraged ETFs: {non_leveraged}")
            
            return True
        else:
            print("❌ ETF factory failed to initialize")
            return False
    except Exception as e:
        print(f"❌ Error testing ETF factory: {e}")
        return False

def test_market_data():
    """Test marktdata ophalen."""
    print("\n🔍 Testing market data...")
    
    try:
        etf_data = fetch_all_etf_data()
        print(f"✅ Successfully fetched data for {len(etf_data)} ETFs")
        
        for etf in etf_data:
            print(f"   {etf['symbol']}: ${etf['price']:.2f}, Vol: {etf['volatility']:.2%}")
        
        return etf_data
    except Exception as e:
        print(f"❌ Error fetching market data: {e}")
        return None

def test_risk_engine(etf_data):
    """Test risico berekeningen."""
    print("\n🔍 Testing risk engine...")
    
    try:
        risk_engine = RiskEngine()
        report = risk_engine.generate_risk_report(etf_data)
        print("✅ Risk report generated successfully")
        print("\n" + "="*50)
        print("RISK REPORT PREVIEW:")
        print("="*50)
        print(report[:1000] + "..." if len(report) > 1000 else report)
        print("="*50)
        
        return report
    except Exception as e:
        print(f"❌ Error generating risk report: {e}")
        return None

def test_strategy_engine(etf_data):
    """Test strategie engine."""
    print("\n🔍 Testing strategy engine...")
    
    try:
        strategy_engine = TradingStrategy()
        
        for etf in etf_data[:3]:  # Test eerste 3 ETFs
            symbol = etf['symbol']
            advice = strategy_engine.get_strategy_advice(symbol, etf)
            print(f"   {symbol}: {advice['action']} - {advice['size']} ({advice['holding_period']})")
        
        print("✅ Strategy engine working correctly")
        return True
    except Exception as e:
        print(f"❌ Error testing strategy engine: {e}")
        return False

def test_urgent_alerts(etf_data):
    """Test urgente alerts."""
    print("\n🔍 Testing urgent alerts...")
    
    try:
        risk_engine = RiskEngine()
        alerts = risk_engine.check_urgent_alerts(etf_data)
        if alerts:
            print(f"⚠️ Found {len(alerts)} urgent alerts:")
            for alert in alerts[:3]:  # Show first 3 alerts
                print(f"   {alert}")
        else:
            print("✅ No urgent alerts detected")
        
        return alerts
    except Exception as e:
        print(f"❌ Error checking urgent alerts: {e}")
        return None

def test_data_manager():
    """Test data manager."""
    print("\n🔍 Testing data manager...")
    
    try:
        data_manager = HistoricalDataManager()
        
        # Test saving and loading
        test_data = {
            'symbol': 'TEST',
            'price': 100.0,
            'volatility': 0.02
        }
        
        success = data_manager.save_etf_data('TEST', test_data)
        if success:
            loaded_data = data_manager.load_etf_data('TEST')
            if loaded_data:
                print("✅ Data manager working correctly")
                return True
        
        print("❌ Data manager test failed")
        return False
    except Exception as e:
        print(f"❌ Error testing data manager: {e}")
        return False

def test_task_scheduler():
    """Test task scheduler."""
    print("\n🔍 Testing task scheduler...")
    
    try:
        scheduler = TaskScheduler()
        
        # Test adding a task
        def test_task():
            pass
        
        success = scheduler.add_daily_task(test_task, "10:00", "test_task")
        if success:
            status = scheduler.get_task_status()
            print(f"✅ Task scheduler working correctly ({status['total_tasks']} tasks)")
            return True
        
        print("❌ Task scheduler test failed")
        return False
    except Exception as e:
        print(f"❌ Error testing task scheduler: {e}")
        return False

def test_slack_integration():
    """Test Slack integratie."""
    print("\n🔍 Testing Slack integration...")
    
    try:
        slack_notifier = SlackNotifier()
        if slack_notifier.test_connection():
            print("✅ Slack connection successful")
            
            # Test message
            test_message = "🧪 *BOT TEST* - Volatility Risk Bot v2.0 is working correctly!"
            if slack_notifier.send_message(test_message):
                print("✅ Test message sent successfully")
                return True
            else:
                print("❌ Failed to send test message")
                return False
        else:
            print("❌ Slack connection failed")
            return False
    except Exception as e:
        print(f"❌ Error testing Slack integration: {e}")
        return False

def main():
    """Main test function."""
    print("🚀 Starting Volatility Risk Bot v2.0 Tests...")
    print("="*60)
    
    # Test configuration
    test_configuration()
    
    # Test ETF factory
    etf_factory_ok = test_etf_factory()
    
    # Test market data
    etf_data = test_market_data()
    if not etf_data:
        print("❌ Cannot continue without market data")
        return
    
    # Test risk calculations
    report = test_risk_engine(etf_data)
    if not report:
        print("❌ Cannot continue without risk report")
        return
    
    # Test strategy engine
    strategy_ok = test_strategy_engine(etf_data)
    
    # Test urgent alerts
    alerts = test_urgent_alerts(etf_data)
    
    # Test data manager
    data_manager_ok = test_data_manager()
    
    # Test task scheduler
    scheduler_ok = test_task_scheduler()
    
    # Test Slack integration
    slack_ok = test_slack_integration()
    
    # Summary
    print("\n" + "="*60)
    print("📋 TEST SUMMARY")
    print("="*60)
    print(f"✅ ETF factory: {'OK' if etf_factory_ok else 'FAILED'}")
    print(f"✅ Market data: {'OK' if etf_data else 'FAILED'}")
    print(f"✅ Risk engine: {'OK' if report else 'FAILED'}")
    print(f"✅ Strategy engine: {'OK' if strategy_ok else 'FAILED'}")
    print(f"✅ Urgent alerts: {'OK' if alerts is not None else 'FAILED'}")
    print(f"✅ Data manager: {'OK' if data_manager_ok else 'FAILED'}")
    print(f"✅ Task scheduler: {'OK' if scheduler_ok else 'FAILED'}")
    print(f"✅ Slack integration: {'OK' if slack_ok else 'FAILED'}")
    
    all_tests_passed = all([
        etf_factory_ok, etf_data, report, strategy_ok, 
        alerts is not None, data_manager_ok, scheduler_ok, slack_ok
    ])
    
    if all_tests_passed:
        print("\n🎉 All tests passed! Bot v2.0 is ready to run.")
        print("💡 Run 'python3 main.py' to start the bot.")
    else:
        print("\n⚠️ Some tests failed. Check the configuration and try again.")
    
    print("="*60)

if __name__ == "__main__":
    main() 