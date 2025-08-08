import time
import schedule
import logging
import signal
import sys
from datetime import datetime, timedelta
from typing import List, Dict
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.risk_engine import RiskEngine
from core.strategy import TradingStrategy
from data.historical_data import HistoricalDataManager
from notifiers.slack_webhook import SlackWebhookNotifier as SlackNotifier
from scheduler.task_scheduler import TaskScheduler
from services.market_data import fetch_all_etf_data
from simulation.simulation_manager import simulate_day
from config import (
    CHECK_INTERVAL_MINUTES, DAILY_REPORT_TIME, WEEKLY_REPORT_DAY, 
    MARKET_OPEN_HOUR, MARKET_CLOSE_HOUR, TRACKED_ETFS, LOG_LEVEL, LOG_FILE
)

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VolatilityBot:
    def __init__(self):
        self.last_check = None
        self.last_alert_time = {}
        self.alert_cooldown = 3600  # 1 hour cooldown between alerts
        self.running = True  # Flag to control the main loop
        
        # Initialize components
        self.risk_engine = RiskEngine()
        self.strategy_engine = TradingStrategy()
        self.data_manager = HistoricalDataManager()
        self.slack_notifier = SlackNotifier()
        self.task_scheduler = TaskScheduler()
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
    def shutdown(self) -> None:
        """Graceful shutdown van de bot."""
        logger.info("🛑 Shutting down VolatilityBot...")
        self.running = False
        
        try:
            # Stop task scheduler
            if hasattr(self.task_scheduler, 'stop'):
                self.task_scheduler.stop()
                logger.info("Task scheduler stopped")
        except Exception as e:
            logger.error(f"Error stopping task scheduler: {e}")
        
        try:
            # Final health check
            final_health = self.health_check()
            logger.info(f"Final health status: {final_health}")
        except Exception as e:
            logger.error(f"Error during final health check: {e}")
        
        logger.info("✅ VolatilityBot shutdown complete")

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        logger.info(f"Received signal {signum}. Shutting down gracefully...")
        self.shutdown()
    
    def health_check(self) -> Dict[str, bool]:
        """Check de gezondheid van alle bot componenten."""
        health_status = {
            'slack_connected': False,
            'data_manager_ok': False,
            'risk_engine_ok': False,
            'strategy_engine_ok': False,
            'last_check': self.last_check is not None,
            'running': self.running
        }
        
        try:
            # Check Slack connection
            health_status['slack_connected'] = self.slack_notifier.test_connection()
        except Exception as e:
            logger.error(f"Health check - Slack connection failed: {e}")
        
        try:
            # Check data manager
            health_status['data_manager_ok'] = self.data_manager is not None and hasattr(self.data_manager, 'ensure_data_dir')
        except Exception as e:
            logger.error(f"Health check - Data manager failed: {e}")
        
        try:
            # Check risk engine
            health_status['risk_engine_ok'] = self.risk_engine is not None and hasattr(self.risk_engine, 'generate_risk_report')
        except Exception as e:
            logger.error(f"Health check - Risk engine failed: {e}")
        
        try:
            # Check strategy engine
            health_status['strategy_engine_ok'] = self.strategy_engine is not None and hasattr(self.strategy_engine, 'get_strategy_advice')
        except Exception as e:
            logger.error(f"Health check - Strategy engine failed: {e}")
        
        return health_status
    
    def log_health_status(self) -> None:
        """Log de huidige gezondheidsstatus."""
        health = self.health_check()
        status_emoji = "🟢" if all(health.values()) else "🟡" if any(health.values()) else "🔴"
        logger.info(f"{status_emoji} Health Status: {health}")
        
        if not all(health.values()):
            failed_components = [k for k, v in health.items() if not v]
            logger.warning(f"⚠️ Failed components: {failed_components}")

    def is_market_hours(self) -> bool:
        """Check of het markturen zijn."""
        now = datetime.utcnow()
        return MARKET_OPEN_HOUR <= now.hour < MARKET_CLOSE_HOUR
    
    def should_send_alert(self, symbol: str) -> bool:
        """Check of er een alert verzonden moet worden (cooldown)."""
        now = datetime.now()
        last_alert = self.last_alert_time.get(symbol)
        
        if not last_alert:
            return True
        
        time_since_last = (now - last_alert).total_seconds()
        return time_since_last > self.alert_cooldown
    
    def run_risk_check(self) -> None:
        """Voer een volledige risico check uit."""
        try:
            logger.info("Starting risk check...")
            
            # Haal ETF data op
            try:
                etf_data = fetch_all_etf_data()
                if not etf_data:
                    logger.error("No ETF data received")
                    return
            except (ConnectionError, TimeoutError) as e:
                logger.error(f"Network error fetching ETF data: {e}")
                return
            except ValueError as e:
                logger.error(f"Data validation error: {e}")
                return
            
            # Sla data op
            for etf in etf_data:
                try:
                    self.data_manager.save_etf_data(etf['symbol'], etf)
                except Exception as e:
                    logger.error(f"Error saving data for {etf['symbol']}: {e}")
            
            # Genereer rapport
            try:
                report = self.risk_engine.generate_risk_report(etf_data)
            except Exception as e:
                logger.error(f"Error generating risk report: {e}")
                return
            
            # Check voor urgente alerts
            try:
                urgent_alerts = self.risk_engine.check_urgent_alerts(etf_data)
            except Exception as e:
                logger.error(f"Error checking urgent alerts: {e}")
                urgent_alerts = []
            
            # Verstuur urgente alerts
            if urgent_alerts:
                logger.warning(f"Found {len(urgent_alerts)} urgent alerts")
                try:
                    self.slack_notifier.send_urgent_alert(urgent_alerts)
                except Exception as e:
                    logger.error(f"Error sending urgent alerts: {e}")
            
            # Verstuur regulier rapport
            try:
                success = self.slack_notifier.send_message(report)
                if success:
                    logger.info("Risk report sent successfully")
                else:
                    logger.error("Failed to send risk report")
            except Exception as e:
                logger.error(f"Error sending risk report: {e}")
            
            # Genereer strategie adviezen
            if hasattr(self, 'strategy_engine'):
                try:
                    for etf in etf_data:
                        strategy_advice = self.strategy_engine.get_strategy_advice(
                            etf['symbol'], etf
                        )
                        if strategy_advice:
                            logger.info(f"Strategy advice for {etf['symbol']}: {strategy_advice}")
                except Exception as e:
                    logger.error(f"Error generating strategy advice: {e}")
            
            # Run simulation
            try:
                simulation_result = simulate_day(etf_data, report)
                logger.info(f"Simulation completed: Portfolio value ${simulation_result['total_value']:.2f} (Return: {simulation_result['return_pct']:.2f}%)")
            except Exception as e:
                logger.error(f"Error in simulation: {e}")
            
            self.last_check = datetime.now()
            
        except Exception as e:
            logger.error(f"Unexpected error in risk check: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
    
    def run_daily_report(self) -> None:
        """Voer dagelijks rapport uit."""
        try:
            logger.info("Running daily report...")
            
            etf_data = fetch_all_etf_data()
            if not etf_data:
                logger.error("No ETF data for daily report")
                return
            
            report = self.risk_engine.generate_risk_report(etf_data)
            daily_message = f"📊 *DAGELIJKS VOLATILITEIT RAPPORT* 📊\n\n{report}"
            
            success = self.slack_notifier.send_daily_report(daily_message)
            if success:
                logger.info("Daily report sent successfully")
            else:
                logger.error("Failed to send daily report")
                
        except Exception as e:
            logger.error(f"Error in daily report: {e}")
    
    def run_weekly_report(self) -> None:
        """Voer wekelijks rapport uit."""
        try:
            logger.info("Running weekly report...")
            
            etf_data = fetch_all_etf_data()
            if not etf_data:
                logger.error("No ETF data for weekly report")
                return
            
            report = self.risk_engine.generate_risk_report(etf_data)
            weekly_message = f"📈 *WEEKLIJKS VOLATILITEIT RAPPORT* 📈\n\n{report}"
            
            success = self.slack_notifier.send_weekly_report(weekly_message)
            if success:
                logger.info("Weekly report sent successfully")
            else:
                logger.error("Failed to send weekly report")
                
        except Exception as e:
            logger.error(f"Error in weekly report: {e}")
    
    def setup_scheduling(self) -> None:
        """Setup scheduling voor verschillende rapporten."""
        # Dagelijks rapport
        self.task_scheduler.add_daily_task(
            self.run_daily_report, 
            DAILY_REPORT_TIME, 
            "daily_report"
        )
        
        # Wekelijks rapport
        self.task_scheduler.add_weekly_task(
            self.run_weekly_report, 
            WEEKLY_REPORT_DAY, 
            DAILY_REPORT_TIME, 
            "weekly_report"
        )
        
        # Interval checks
        self.task_scheduler.add_interval_task(
            self.run_risk_check, 
            CHECK_INTERVAL_MINUTES, 
            "risk_check"
        )
        
        logger.info(f"Scheduling setup complete - Daily: {DAILY_REPORT_TIME}, Weekly: {WEEKLY_REPORT_DAY}")
    
    def run(self) -> None:
        """Start de bot."""
        logger.info("🚀 Starting Volatility Risk Bot...")
        
        # Test Slack connection
        if not self.slack_notifier.test_connection():
            logger.error("Failed to connect to Slack. Exiting.")
            return
        
        # Setup scheduling
        self.setup_scheduling()
        
        # Initial check
        self.run_risk_check()
        
        # Log initial health status
        self.log_health_status()
        
        logger.info(f"Bot started successfully. Checking every {CHECK_INTERVAL_MINUTES} minutes.")
        logger.info("Press Ctrl+C to stop the bot gracefully.")
        
        # Main loop
        health_check_counter = 0
        while self.running:
            try:
                # Run scheduled tasks
                self.task_scheduler.run_pending()
                
                # Periodic health check (every 10 minutes)
                health_check_counter += 1
                if health_check_counter >= 600:  # 10 minutes (600 seconds)
                    self.log_health_status()
                    health_check_counter = 0
                
                # Check if it's time for regular risk check
                if self.last_check is None or \
                   (datetime.now() - self.last_check).total_seconds() > CHECK_INTERVAL_MINUTES * 60:
                    
                    # Only run during market hours
                    if self.is_market_hours():
                        self.run_risk_check()
                    else:
                        logger.info("Outside market hours, skipping risk check")
                
                # Sleep for shorter intervals to allow for graceful shutdown
                for _ in range(60):  # Check every second for shutdown signal
                    if not self.running:
                        break
                    time.sleep(1)
                
            except KeyboardInterrupt:
                logger.info("Received Ctrl+C. Shutting down gracefully...")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}")
                if not self.running:
                    break
                time.sleep(60)
        
        logger.info("Bot stopped successfully. Goodbye!")

def main():
    """Main entry point."""
    bot = None
    try:
        bot = VolatilityBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user (Ctrl+C)")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        sys.exit(1)
    finally:
        if bot:
            bot.shutdown()

if __name__ == "__main__":
    main()
