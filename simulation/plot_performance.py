import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)

def plot_portfolio_performance(snapshot_file: str = "simulation/daily_snapshot.csv", 
                             transaction_file: str = "simulation/transaction_log.csv"):
    """Plot portfolio performance over time."""
    
    if not os.path.exists(snapshot_file):
        logger.error(f"Snapshot file not found: {snapshot_file}")
        return
    
    # Load data
    try:
        df = pd.read_csv(snapshot_file)
        df['date'] = pd.to_datetime(df['date'])
        df['total_value'] = pd.to_numeric(df['total_value'])
    except Exception as e:
        logger.error(f"Error loading snapshot data: {e}")
        return
    
    # Create the plot
    plt.figure(figsize=(12, 8))
    
    # Main portfolio value line
    plt.plot(df['date'], df['total_value'], 
             linewidth=2, color='#2E86AB', label='Portfolio Value')
    
    # Add starting capital line
    starting_value = df['total_value'].iloc[0] if len(df) > 0 else 1000
    plt.axhline(y=1000, color='red', linestyle='--', alpha=0.7, label='Starting Capital ($1000)')
    
    # Load transaction data if available
    if os.path.exists(transaction_file):
        try:
            transactions = pd.read_csv(transaction_file)
            transactions['timestamp'] = pd.to_datetime(transactions['timestamp'])
            
            # Plot buy points
            buy_transactions = transactions[transactions['action'] == 'BUY']
            if not buy_transactions.empty:
                plt.scatter(buy_transactions['timestamp'], 
                           buy_transactions['total_value'], 
                           color='green', s=100, marker='^', 
                           label='Buy Transactions', alpha=0.7)
            
            # Plot sell points
            sell_transactions = transactions[transactions['action'] == 'SELL']
            if not sell_transactions.empty:
                plt.scatter(sell_transactions['timestamp'], 
                           sell_transactions['total_value'], 
                           color='red', s=100, marker='v', 
                           label='Sell Transactions', alpha=0.7)
        except Exception as e:
            logger.warning(f"Could not load transaction data: {e}")
    
    # Calculate and display performance metrics
    if len(df) > 1:
        initial_value = df['total_value'].iloc[0]
        final_value = df['total_value'].iloc[-1]
        total_return = ((final_value - initial_value) / initial_value) * 100
        
        # Calculate max drawdown
        running_max = df['total_value'].expanding().max()
        drawdown = (df['total_value'] - running_max) / running_max * 100
        max_drawdown = drawdown.min()
        
        # Add performance text
        plt.text(0.02, 0.98, 
                f'Total Return: {total_return:.2f}%\nMax Drawdown: {max_drawdown:.2f}%', 
                transform=plt.gca().transAxes, 
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Customize the plot
    plt.title('Portfolio Performance Simulation', fontsize=16, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Portfolio Value ($)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    # Format x-axis dates
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.gca().xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
    plt.xticks(rotation=45)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save the plot
    output_file = "simulation/portfolio_performance.png"
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    logger.info(f"Performance plot saved to: {output_file}")
    
    # Show the plot
    plt.show()
    
    return df


def plot_etf_performance_breakdown(snapshot_file: str = "simulation/daily_snapshot.csv",
                                 transaction_file: str = "simulation/transaction_log.csv"):
    """Plot performance breakdown by ETF."""
    
    if not os.path.exists(transaction_file):
        logger.error(f"Transaction file not found: {transaction_file}")
        return
    
    try:
        transactions = pd.read_csv(transaction_file)
        transactions['timestamp'] = pd.to_datetime(transactions['timestamp'])
    except Exception as e:
        logger.error(f"Error loading transaction data: {e}")
        return
    
    # Calculate P&L by ETF
    etf_pnl = {}
    
    for symbol in transactions['symbol'].unique():
        symbol_transactions = transactions[transactions['symbol'] == symbol]
        
        total_bought = 0
        total_sold = 0
        
        for _, row in symbol_transactions.iterrows():
            if row['action'] == 'BUY':
                total_bought += row['total_value']
            elif row['action'] == 'SELL':
                total_sold += row['total_value']
        
        pnl = total_sold - total_bought
        etf_pnl[symbol] = pnl
    
    # Create bar chart
    if etf_pnl:
        plt.figure(figsize=(10, 6))
        
        symbols = list(etf_pnl.keys())
        pnl_values = list(etf_pnl.values())
        
        colors = ['green' if pnl > 0 else 'red' for pnl in pnl_values]
        
        bars = plt.bar(symbols, pnl_values, color=colors, alpha=0.7)
        
        # Add value labels on bars
        for bar, pnl in zip(bars, pnl_values):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'${pnl:.2f}', ha='center', va='bottom' if pnl > 0 else 'top')
        
        plt.title('ETF Performance Breakdown', fontsize=16, fontweight='bold')
        plt.xlabel('ETF Symbol', fontsize=12)
        plt.ylabel('Profit/Loss ($)', fontsize=12)
        plt.grid(True, alpha=0.3, axis='y')
        
        # Add zero line
        plt.axhline(y=0, color='black', linestyle='-', alpha=0.5)
        
        plt.tight_layout()
        
        # Save the plot
        output_file = "simulation/etf_performance_breakdown.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"ETF breakdown plot saved to: {output_file}")
        
        plt.show()


def generate_performance_report(snapshot_file: str = "simulation/daily_snapshot.csv",
                              transaction_file: str = "simulation/transaction_log.csv"):
    """Generate a comprehensive performance report."""
    
    report_lines = []
    report_lines.append("📊 PORTFOLIO PERFORMANCE REPORT")
    report_lines.append("=" * 50)
    report_lines.append("")
    
    # Load snapshot data
    if os.path.exists(snapshot_file):
        try:
            df = pd.read_csv(snapshot_file)
            df['date'] = pd.to_datetime(df['date'])
            df['total_value'] = pd.to_numeric(df['total_value'])
            
            if len(df) > 0:
                initial_value = df['total_value'].iloc[0]
                final_value = df['total_value'].iloc[-1]
                total_return = ((final_value - initial_value) / initial_value) * 100
                
                # Calculate max drawdown
                running_max = df['total_value'].expanding().max()
                drawdown = (df['total_value'] - running_max) / running_max * 100
                max_drawdown = drawdown.min()
                
                # Calculate volatility
                daily_returns = df['total_value'].pct_change().dropna()
                volatility = daily_returns.std() * (252 ** 0.5) * 100  # Annualized
                
                report_lines.append(f"📈 Total Return: {total_return:.2f}%")
                report_lines.append(f"📉 Max Drawdown: {max_drawdown:.2f}%")
                report_lines.append(f"📊 Volatility: {volatility:.2f}%")
                report_lines.append(f"💰 Final Value: ${final_value:.2f}")
                report_lines.append(f"📅 Trading Days: {len(df)}")
                report_lines.append("")
        except Exception as e:
            logger.error(f"Error analyzing snapshot data: {e}")
    
    # Load transaction data
    if os.path.exists(transaction_file):
        try:
            transactions = pd.read_csv(transaction_file)
            
            total_buys = len(transactions[transactions['action'] == 'BUY'])
            total_sells = len(transactions[transactions['action'] == 'SELL'])
            
            report_lines.append("🔄 TRADING ACTIVITY")
            report_lines.append("-" * 30)
            report_lines.append(f"Total Buys: {total_buys}")
            report_lines.append(f"Total Sells: {total_sells}")
            report_lines.append(f"Total Transactions: {len(transactions)}")
            report_lines.append("")
            
            # ETF breakdown
            if not transactions.empty:
                report_lines.append("📊 ETF BREAKDOWN")
                report_lines.append("-" * 30)
                
                for symbol in transactions['symbol'].unique():
                    symbol_transactions = transactions[transactions['symbol'] == symbol]
                    symbol_buys = len(symbol_transactions[symbol_transactions['action'] == 'BUY'])
                    symbol_sells = len(symbol_transactions[symbol_transactions['action'] == 'SELL'])
                    
                    report_lines.append(f"{symbol}: {symbol_buys} buys, {symbol_sells} sells")
                
                report_lines.append("")
        except Exception as e:
            logger.error(f"Error analyzing transaction data: {e}")
    
    # Save report
    report_file = "simulation/performance_report.txt"
    with open(report_file, 'w') as f:
        f.write('\n'.join(report_lines))
    
    logger.info(f"Performance report saved to: {report_file}")
    
    # Print report
    print('\n'.join(report_lines))
    
    return report_lines


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    
    print("📊 Generating Portfolio Performance Analysis...")
    print("=" * 50)
    
    # Generate all plots and reports
    try:
        # Main performance plot
        df = plot_portfolio_performance()
        
        # ETF breakdown
        plot_etf_performance_breakdown()
        
        # Performance report
        generate_performance_report()
        
        print("\n✅ All performance analysis complete!")
        print("📁 Check the 'simulation/' directory for generated files:")
        print("   - portfolio_performance.png")
        print("   - etf_performance_breakdown.png")
        print("   - performance_report.txt")
        
    except Exception as e:
        logger.error(f"Error generating performance analysis: {e}")
        print(f"❌ Error: {e}")
