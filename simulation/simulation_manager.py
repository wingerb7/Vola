import json
import csv
import os
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
from dataclasses import dataclass, asdict
import pandas as pd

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

@dataclass
class Position:
    """Represents a virtual position in an ETF."""
    buy_date: str
    buy_price: float
    amount: int
    hold_days: int
    symbol: str

@dataclass
class Transaction:
    """Represents a buy or sell transaction."""
    timestamp: str
    action: str  # 'BUY' or 'SELL'
    symbol: str
    price: float
    amount: int
    hold_days: int
    total_value: float

class SimulationManager:
    """Manages virtual trading simulation and portfolio tracking."""
    
    def __init__(self, data_dir: str = "simulation"):
        self.data_dir = data_dir
        self.portfolio_file = os.path.join(data_dir, "portfolio_state.json")
        self.transaction_file = os.path.join(data_dir, "transaction_log.csv")
        self.snapshot_file = os.path.join(data_dir, "daily_snapshot.csv")
        
        # Ensure data directory exists
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize portfolio state
        self.portfolio = self._load_portfolio()
        
        # Starting capital (can be made configurable)
        self.starting_capital = 1000.0
        self.current_cash = self.starting_capital
        
        logger.info(f"Simulation Manager initialized with ${self.starting_capital} starting capital")
    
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
    
    def _load_portfolio(self) -> Dict[str, List[Dict]]:
        """Load portfolio state from JSON file."""
        if os.path.exists(self.portfolio_file):
            try:
                with open(self.portfolio_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading portfolio: {e}")
        
        # Return empty portfolio for all tracked ETFs
        from config import TRACKED_ETFS
        return {etf: [] for etf in TRACKED_ETFS}
    
    def _save_portfolio(self):
        """Save portfolio state to JSON file."""
        try:
            # Convert NumPy types to Python native types
            converted_portfolio = self._convert_numpy_types(self.portfolio)
            
            with open(self.portfolio_file, 'w') as f:
                json.dump(converted_portfolio, f, indent=2, cls=NumpyEncoder)
        except Exception as e:
            logger.error(f"Error saving portfolio: {e}")
    
    def _log_transaction(self, transaction: Transaction):
        """Log a transaction to CSV file."""
        try:
            file_exists = os.path.exists(self.transaction_file)
            with open(self.transaction_file, 'a', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=asdict(transaction).keys())
                
                if not file_exists:
                    writer.writeheader()
                
                writer.writerow(asdict(transaction))
        except Exception as e:
            logger.error(f"Error logging transaction: {e}")
    
    def _save_daily_snapshot(self, total_value: float):
        """Save daily portfolio snapshot."""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            file_exists = os.path.exists(self.snapshot_file)
            
            with open(self.snapshot_file, 'a', newline='') as f:
                writer = csv.writer(f)
                
                if not file_exists:
                    writer.writerow(['date', 'total_value'])
                
                writer.writerow([today, f"{total_value:.2f}"])
        except Exception as e:
            logger.error(f"Error saving daily snapshot: {e}")
    
    def _calculate_position_value(self, position: Dict, current_price: float) -> float:
        """Calculate current value of a position."""
        return position['amount'] * current_price
    
    def _calculate_total_portfolio_value(self, etf_data: List[Dict]) -> float:
        """Calculate total portfolio value including cash."""
        total_value = self.current_cash
        
        # Create price lookup
        price_lookup = {etf['symbol']: etf['price'] for etf in etf_data}
        
        # Calculate value of all positions
        for symbol, positions in self.portfolio.items():
            if symbol in price_lookup:
                current_price = price_lookup[symbol]
                for position in positions:
                    position_value = self._calculate_position_value(position, current_price)
                    total_value += position_value
        
        return total_value
    
    def _should_buy(self, buy_advice: str) -> bool:
        """Determine if we should execute a buy based on advice."""
        return buy_advice in ["Buy 50% of cash reserve", "Buy 25% of cash reserve", "Buy 10% of cash reserve"]
    
    def _calculate_buy_amount(self, buy_advice: str, current_price: float) -> int:
        """Calculate how many shares to buy based on advice."""
        if "50%" in buy_advice:
            cash_to_use = self.current_cash * 0.5
        elif "25%" in buy_advice:
            cash_to_use = self.current_cash * 0.25
        elif "10%" in buy_advice:
            cash_to_use = self.current_cash * 0.1
        else:
            return 0
        
        return int(cash_to_use / current_price)
    
    def _should_sell(self, position: Dict) -> bool:
        """Check if a position should be sold based on hold period."""
        buy_date = datetime.strptime(position['buy_date'], '%Y-%m-%d')
        today = datetime.now()
        days_held = (today - buy_date).days
        
        return days_held >= position['hold_days']
    
    def simulate_day(self, etf_data: List[Dict], risk_report: str) -> Dict:
        """Main simulation function - processes one day of trading."""
        logger.info("Starting daily simulation...")
        
        today = datetime.now().strftime('%Y-%m-%d')
        transactions_made = []
        
        # Process each ETF
        for etf in etf_data:
            symbol = etf['symbol']
            current_price = etf['price']
            
            # Check for sell signals (expired hold periods)
            positions_to_sell = []
            for position in self.portfolio[symbol]:
                if self._should_sell(position):
                    positions_to_sell.append(position)
            
            # Execute sells
            for position in positions_to_sell:
                sell_value = self._calculate_position_value(position, current_price)
                self.current_cash += sell_value
                
                # Remove from portfolio
                self.portfolio[symbol].remove(position)
                
                # Log transaction
                transaction = Transaction(
                    timestamp=today,
                    action="SELL",
                    symbol=symbol,
                    price=current_price,
                    amount=position['amount'],
                    hold_days=position['hold_days'],
                    total_value=sell_value
                )
                self._log_transaction(transaction)
                transactions_made.append(transaction)
                
                logger.info(f"Sold {position['amount']} {symbol} at ${current_price:.2f} for ${sell_value:.2f}")
            
            # Check for buy signals from risk report
            # Extract buy advice from risk report (simplified parsing)
            if "BUY" in risk_report and symbol in risk_report:
                # Find the buy advice for this symbol
                lines = risk_report.split('\n')
                buy_advice = None
                for line in lines:
                    if symbol in line and ("Buy" in line or "BUY" in line):
                        if "50%" in line:
                            buy_advice = "Buy 50% of cash reserve"
                        elif "25%" in line:
                            buy_advice = "Buy 25% of cash reserve"
                        elif "10%" in line:
                            buy_advice = "Buy 10% of cash reserve"
                        break
                
                if buy_advice and self._should_buy(buy_advice):
                    shares_to_buy = self._calculate_buy_amount(buy_advice, current_price)
                    
                    if shares_to_buy > 0 and self.current_cash >= (shares_to_buy * current_price):
                        # Execute buy
                        buy_value = shares_to_buy * current_price
                        self.current_cash -= buy_value
                        
                        # Determine hold period based on advice
                        if "50%" in buy_advice:
                            hold_days = 10  # 7-14 days, use 10
                        elif "25%" in buy_advice:
                            hold_days = 7   # 5-10 days, use 7
                        else:
                            hold_days = 5   # 3-7 days, use 5
                        
                        # Add to portfolio
                        new_position = {
                            'buy_date': today,
                            'buy_price': current_price,
                            'amount': shares_to_buy,
                            'hold_days': hold_days
                        }
                        self.portfolio[symbol].append(new_position)
                        
                        # Log transaction
                        transaction = Transaction(
                            timestamp=today,
                            action="BUY",
                            symbol=symbol,
                            price=current_price,
                            amount=shares_to_buy,
                            hold_days=hold_days,
                            total_value=buy_value
                        )
                        self._log_transaction(transaction)
                        transactions_made.append(transaction)
                        
                        logger.info(f"Bought {shares_to_buy} {symbol} at ${current_price:.2f} for ${buy_value:.2f}")
        
        # Calculate total portfolio value
        total_value = self._calculate_total_portfolio_value(etf_data)
        
        # Save daily snapshot
        self._save_daily_snapshot(total_value)
        
        # Save updated portfolio
        self._save_portfolio()
        
        # Calculate performance metrics
        performance = {
            'total_value': total_value,
            'cash': self.current_cash,
            'invested_value': total_value - self.current_cash,
            'return_pct': ((total_value - self.starting_capital) / self.starting_capital) * 100,
            'transactions_today': len(transactions_made)
        }
        
        logger.info(f"Simulation complete. Portfolio value: ${total_value:.2f} (Return: {performance['return_pct']:.2f}%)")
        
        return performance
    
    def get_portfolio_summary(self) -> Dict:
        """Get current portfolio summary."""
        return {
            'cash': self.current_cash,
            'positions': {symbol: len(positions) for symbol, positions in self.portfolio.items()},
            'total_positions': sum(len(positions) for positions in self.portfolio.values())
        }
    
    def reset_simulation(self):
        """Reset simulation to starting state."""
        self.portfolio = {etf: [] for etf in self.portfolio.keys()}
        self.current_cash = self.starting_capital
        self._save_portfolio()
        
        # Clear log files
        for file_path in [self.transaction_file, self.snapshot_file]:
            if os.path.exists(file_path):
                os.remove(file_path)
        
        logger.info("Simulation reset to starting state")


# Global simulation manager instance
simulation_manager = SimulationManager()


def simulate_day(etf_data: List[Dict], risk_report: str) -> Dict:
    """Convenience function to run daily simulation."""
    return simulation_manager.simulate_day(etf_data, risk_report)


def get_portfolio_summary() -> Dict:
    """Get current portfolio summary."""
    return simulation_manager.get_portfolio_summary()


def reset_simulation():
    """Reset simulation to starting state."""
    simulation_manager.reset_simulation()
