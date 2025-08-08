import os
import requests
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class SlackWebhookNotifier:
    """Slack notificatie handler via webhook."""
    
    def __init__(self):
        self.webhook_url = os.getenv("SLACK_WEBHOOK_URL")
        
        if not self.webhook_url:
            logger.error("SLACK_WEBHOOK_URL not found in environment variables")
            self.webhook_url = None
    
    def send_message(self, message: str) -> bool:
        """Verstuur een bericht naar Slack via webhook."""
        if not self.webhook_url:
            logger.error("Slack webhook URL not configured")
            return False
        
        try:
            payload = {
                "text": message
            }
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("Message sent to Slack via webhook")
                return True
            else:
                logger.error(f"Slack webhook error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending to Slack webhook: {e}")
            return False
    
    def send_urgent_alert(self, alerts: List[str]) -> bool:
        """Verstuur urgente waarschuwingen."""
        if not alerts:
            return True
        
        message = "🚨 *URGENTE VOLATILITEIT WAARSCHUWINGEN* 🚨\n\n" + "\n".join(alerts)
        return self.send_message(message)
    
    def send_daily_report(self, report: str) -> bool:
        """Verstuur dagelijks rapport."""
        return self.send_message(report)
    
    def send_weekly_report(self, report: str) -> bool:
        """Verstuur wekelijks rapport."""
        return self.send_message(report)
    
    def send_strategy_advice(self, advice: Dict) -> bool:
        """Verstuur strategie advies."""
        if not advice:
            return True
        
        message = self._format_strategy_advice(advice)
        return self.send_message(message)
    
    def _format_strategy_advice(self, advice: Dict) -> str:
        """Format strategie advies voor Slack."""
        symbol = advice.get('symbol', 'Unknown')
        action = advice.get('action', 'UNKNOWN')
        size = advice.get('size', 'NONE')
        reason = advice.get('reason', 'No reason provided')
        holding_period = advice.get('holding_period', 'Unknown')
        stop_loss = advice.get('stop_loss', 'N/A')
        take_profit = advice.get('take_profit', 'N/A')
        
        emoji = "🟢" if action == "BUY" else "🔴" if action == "AVOID" else "🟡"
        
        message = f"{emoji} *STRATEGIE ADVIES - {symbol}* {emoji}\n"
        message += f"📊 *Actie:* {action}\n"
        message += f"📏 *Grootte:* {size}\n"
        message += f"💡 *Reden:* {reason}\n"
        message += f"⏰ *Holding periode:* {holding_period}\n"
        message += f"🛑 *Stop loss:* {stop_loss}\n"
        message += f"🎯 *Take profit:* {take_profit}\n"
        
        return message
    
    def test_connection(self) -> bool:
        """Test de Slack webhook verbinding."""
        if not self.webhook_url:
            return False
        
        try:
            test_message = "🧪 *BOT TEST* - Volatility Risk Bot v2.0 is working correctly!"
            return self.send_message(test_message)
        except Exception as e:
            logger.error(f"Error testing Slack webhook: {e}")
            return False
