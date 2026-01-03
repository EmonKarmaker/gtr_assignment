"""
Main entry point for Algorithmic Trading Strategy
Author: Emon
Usage: python main.py
"""

from trading_strategy import TradingStrategy
import sys


def main():
    """
    Main function to run the algorithmic trading strategy.
    Uses Golden Cross / Death Cross strategy with $5000 budget.
    """
    
    # Configuration
    SYMBOL = "AAPL"
    FROM_DATE = "2018-01-01"
    TO_DATE = "2023-12-31"
    BUDGET = 5000.0
    
    print("\n" + "=" * 70)
    print("ALGORITHMIC TRADING ADVENTURE")
    print("=" * 70)
    print(f"""
    Strategy: Golden Cross / Death Cross
    - Buy Signal:  50-day MA crosses ABOVE 200-day MA (Golden Cross)
    - Sell Signal: 50-day MA crosses BELOW 200-day MA (Death Cross)
    
    Configuration:
    - Symbol:     {SYMBOL}
    - Period:     {FROM_DATE} to {TO_DATE}
    - Budget:     ${BUDGET:,.2f}
    """)
    print("=" * 70)
    
    try:
        # Initialize the trading strategy
        strategy = TradingStrategy(
            symbol=SYMBOL,
            from_date=FROM_DATE,
            to_date=TO_DATE,
            budget=BUDGET
        )
        
        # Run the complete strategy
        results = strategy.run()
        
        # Print detailed trade history
        print("\n" + "=" * 70)
        print("📋 DETAILED TRADE HISTORY")
        print("=" * 70)
        
        trade_df = strategy.get_trade_history()
        if not trade_df.empty:
            for idx, trade in trade_df.iterrows():
                print(f"\nTrade #{idx + 1}:")
                print(f"  Date:    {trade['date'].strftime('%Y-%m-%d')}")
                print(f"  Action:  {trade['action']}")
                print(f"  Signal:  {trade['signal']}")
                print(f"  Price:   ${trade['price']:.2f}")
                print(f"  Shares:  {trade['shares']}")
                if trade['cost']:
                    print(f"  Cost:    ${trade['cost']:.2f}")
                if trade['revenue']:
                    print(f"  Revenue: ${trade['revenue']:.2f}")
                if trade['profit']:
                    print(f"  Profit:  ${trade['profit']:.2f}")
                print(f"  Budget:  ${trade['budget_remaining']:.2f}")
        
        print("\n" + "=" * 70)
        print("✅ TRADING SIMULATION COMPLETED SUCCESSFULLY")
        print("=" * 70)
        
        return results
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


def run_multiple_symbols():
    """
    Optional: Run strategy on multiple symbols for comparison.
    """
    symbols = ["AAPL", "GOOGL", "MSFT", "AMZN"]
    results_comparison = []
    
    for symbol in symbols:
        print(f"\n{'#' * 70}")
        print(f"# Testing {symbol}")
        print(f"{'#' * 70}")
        
        try:
            strategy = TradingStrategy(
                symbol=symbol,
                from_date="2018-01-01",
                to_date="2023-12-31",
                budget=5000.0
            )
            results = strategy.run()
            results_comparison.append(results)
        except Exception as e:
            print(f"Error with {symbol}: {e}")
    
    # Print comparison
    print("\n" + "=" * 70)
    print("📊 MULTI-SYMBOL COMPARISON")
    print("=" * 70)
    print(f"{'Symbol':<10} {'Initial':>12} {'Final':>12} {'Profit':>12} {'%':>8} {'Win Rate':>10}")
    print("-" * 70)
    
    for r in results_comparison:
        print(f"{r['symbol']:<10} "
              f"${r['initial_budget']:>10,.2f} "
              f"${r['final_budget']:>10,.2f} "
              f"${r['total_profit']:>10,.2f} "
              f"{r['profit_percentage']:>7.2f}% "
              f"{r['win_rate']:>9.2f}%")
    
    print("=" * 70)


if __name__ == "__main__":
    # Run single symbol strategy (as per task requirement)
    main()
    
    # Uncomment below to run multi-symbol comparison
    # run_multiple_symbols()
