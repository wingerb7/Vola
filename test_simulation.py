#!/usr/bin/env python3
"""
Test script for the Simulation Module
Tests virtual trading functionality and portfolio tracking
"""

import sys
import os
import logging
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simulation.simulation_manager import SimulationManager, reset_simulation, get_portfolio_summary
from simulation.plot_performance import plot_portfolio_performance, generate_performance_report
from services.market_data import fetch_all_etf_data
from core.risk_engine import RiskEngine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_simulation():
    """Test the simulation module with real data."""
    print("🧪 Testing Simulation Module")
    print("=" * 50)
    
    try:
        # Reset simulation to start fresh
        print("🔄 Resetting simulation...")
        reset_simulation()
        
        # Fetch real ETF data
        print("📊 Fetching ETF data...")
        etf_data = fetch_all_etf_data()
        if not etf_data:
            print("❌ No ETF data received")
            return
        
        print(f"✅ Fetched data for {len(etf_data)} ETFs")
        
        # Generate risk report
        print("🧠 Generating risk report...")
        risk_engine = RiskEngine()
        risk_report = risk_engine.generate_risk_report(etf_data)
        
        print("📋 Risk Report Preview:")
        print("-" * 30)
        lines = risk_report.split('\n')[:10]  # Show first 10 lines
        for line in lines:
            print(line)
        print("...")
        
        # Test simulation
        print("\n💰 Running simulation...")
        from simulation.simulation_manager import simulate_day
        simulation_result = simulate_day(etf_data, risk_report)
        
        print("📊 Simulation Results:")
        print(f"   Total Value: ${simulation_result['total_value']:.2f}")
        print(f"   Cash: ${simulation_result['cash']:.2f}")
        print(f"   Invested: ${simulation_result['invested_value']:.2f}")
        print(f"   Return: {simulation_result['return_pct']:.2f}%")
        print(f"   Transactions Today: {simulation_result['transactions_today']}")
        
        # Get portfolio summary
        print("\n📈 Portfolio Summary:")
        summary = get_portfolio_summary()
        print(f"   Cash: ${summary['cash']:.2f}")
        print(f"   Total Positions: {summary['total_positions']}")
        for symbol, count in summary['positions'].items():
            if count > 0:
                print(f"   {symbol}: {count} positions")
        
        # Test multiple days simulation
        print("\n🔄 Testing multiple days simulation...")
        for day in range(3):
            print(f"   Day {day + 1}: Running simulation...")
            simulation_result = simulate_day(etf_data, risk_report)
            print(f"   Day {day + 1}: Portfolio value ${simulation_result['total_value']:.2f}")
        
        # Generate performance report
        print("\n📊 Generating performance report...")
        generate_performance_report()
        
        print("\n✅ Simulation test completed successfully!")
        print("📁 Check the 'simulation/' directory for generated files")
        
    except Exception as e:
        logger.error(f"Error in simulation test: {e}")
        print(f"❌ Error: {e}")

def test_plotting():
    """Test the plotting functionality."""
    print("\n📈 Testing Plotting Functionality")
    print("=" * 50)
    
    try:
        # Check if we have data to plot
        if not os.path.exists("simulation/daily_snapshot.csv"):
            print("⚠️ No snapshot data found. Run test_simulation() first.")
            return
        
        print("📊 Generating performance plots...")
        plot_portfolio_performance()
        
        print("✅ Plotting test completed!")
        print("📁 Check 'simulation/portfolio_performance.png' for the chart")
        
    except Exception as e:
        logger.error(f"Error in plotting test: {e}")
        print(f"❌ Error: {e}")

def show_portfolio_state():
    """Show current portfolio state."""
    print("\n📋 Current Portfolio State")
    print("=" * 50)
    
    try:
        summary = get_portfolio_summary()
        print(f"💰 Cash: ${summary['cash']:.2f}")
        print(f"📦 Total Positions: {summary['total_positions']}")
        
        if summary['total_positions'] > 0:
            print("\n📊 Positions by ETF:")
            for symbol, count in summary['positions'].items():
                if count > 0:
                    print(f"   {symbol}: {count} positions")
        else:
            print("   No active positions")
        
        # Show portfolio file if it exists
        if os.path.exists("simulation/portfolio_state.json"):
            import json
            with open("simulation/portfolio_state.json", 'r') as f:
                portfolio = json.load(f)
            
            print("\n📄 Portfolio Details:")
            for symbol, positions in portfolio.items():
                if positions:
                    print(f"   {symbol}:")
                    for pos in positions:
                        print(f"     - {pos['amount']} shares @ ${pos['buy_price']:.2f} (hold {pos['hold_days']} days)")
        
    except Exception as e:
        logger.error(f"Error showing portfolio state: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Volatility Bot Simulation Test")
    print("=" * 50)
    
    # Test simulation
    test_simulation()
    
    # Show portfolio state
    show_portfolio_state()
    
    # Test plotting (optional)
    response = input("\n📈 Do you want to test plotting? (y/n): ")
    if response.lower() == 'y':
        test_plotting()
    
    print("\n🎯 Test completed! Check the simulation/ directory for results.")
