"""
Algorithmic Trading Strategy using Golden Cross / Death Cross
Author: Emon
Description: A class-based trading tool that uses 50-day and 200-day moving averages
             to identify buy (golden cross) and sell (death cross) signals.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional


class TradingStrategy:
    """
    Algorithmic trading strategy using Golden Cross / Death Cross signals.
    
    Golden Cross: 50-day MA crosses above 200-day MA (Buy signal)
    Death Cross: 50-day MA crosses below 200-day MA (Sell signal)
    """
    
    def __init__(self, symbol: str, from_date: str, to_date: str, budget: float = 5000.0):
        """
        Initialize trading strategy with parameters.
        
        Args:
            symbol: Stock ticker symbol (e.g., "AAPL")
            from_date: Start date in "YYYY-MM-DD" format
            to_date: End date in "YYYY-MM-DD" format
            budget: Initial trading budget (default $5000)
        """
        self.symbol = symbol.upper()
        self.from_date = from_date
        self.to_date = to_date
        self.budget = budget
        self.initial_budget = budget
        self.data: Optional[pd.DataFrame] = None
        self.position = 0  # Number of shares held
        self.trades: List[Dict] = []  # Trade history
        
    def fetch_data(self) -> pd.DataFrame:
        """
        Download historical data using yfinance.
        
        Returns:
            DataFrame with historical OHLCV data
        """
        print(f"\n{'='*60}")
        print(f"FETCHING DATA FOR {self.symbol}")
        print(f"{'='*60}")
        print(f"Period: {self.from_date} to {self.to_date}")
        
        self.data = yf.download(
            self.symbol, 
            start=self.from_date, 
            end=self.to_date,
            progress=False
        )
        
        if self.data.empty:
            raise ValueError(f"No data found for symbol {self.symbol}")
        
        print(f"✓ Downloaded {len(self.data)} records")
        return self.data
    
    def clean_data(self) -> pd.DataFrame:
        """
        Remove duplicates and handle NaN values with forward fill.
        
        Returns:
            Cleaned DataFrame
        """
        if self.data is None:
            raise ValueError("No data available. Call fetch_data() first.")
        
        initial_count = len(self.data)
        
        # Remove duplicate indices
        self.data = self.data[~self.data.index.duplicated(keep='first')]
        duplicates_removed = initial_count - len(self.data)
        
        # Forward fill NaN values
        nan_count = self.data.isna().sum().sum()
        self.data = self.data.ffill()
        
        # Drop any remaining NaN rows (at the beginning if any)
        self.data = self.data.dropna()
        
        print(f"\n{'='*60}")
        print("DATA CLEANUP")
        print(f"{'='*60}")
        print(f"✓ Duplicates removed: {duplicates_removed}")
        print(f"✓ NaN values forward-filled: {nan_count}")
        print(f"✓ Clean records: {len(self.data)}")
        
        return self.data
    
    def compute_moving_averages(self) -> pd.DataFrame:
        """
        Compute 50-day and 200-day moving averages.
        
        Returns:
            DataFrame with MA50 and MA200 columns added
        """
        if self.data is None:
            raise ValueError("No data available. Call fetch_data() first.")
        
        # Handle multi-level columns from yfinance
        if isinstance(self.data.columns, pd.MultiIndex):
            close_col = ('Close', self.symbol)
            if close_col in self.data.columns:
                close_prices = self.data[close_col]
            else:
                close_prices = self.data['Close'].iloc[:, 0] if isinstance(self.data['Close'], pd.DataFrame) else self.data['Close']
        else:
            close_prices = self.data['Close']
        
        self.data['MA50'] = close_prices.rolling(window=50).mean()
        self.data['MA200'] = close_prices.rolling(window=200).mean()
        
        # Drop rows where MA200 is NaN (first 199 rows)
        self.data = self.data.dropna()
        
        print(f"\n{'='*60}")
        print("MOVING AVERAGES COMPUTED")
        print(f"{'='*60}")
        print(f"✓ 50-day MA calculated")
        print(f"✓ 200-day MA calculated")
        print(f"✓ Tradeable records (after MA warmup): {len(self.data)}")
        
        return self.data
    
    def identify_signals(self) -> pd.DataFrame:
        """
        Identify golden cross (buy) and death cross (sell) signals.
        
        Returns:
            DataFrame with Signal column added
        """
        if 'MA50' not in self.data.columns:
            raise ValueError("Moving averages not computed. Call compute_moving_averages() first.")
        
        # Initialize signal column
        self.data['Signal'] = 0
        
        # Calculate MA difference
        self.data['MA_Diff'] = self.data['MA50'] - self.data['MA200']
        self.data['MA_Diff_Prev'] = self.data['MA_Diff'].shift(1)
        
        # Golden Cross: MA_Diff changes from negative/zero to positive
        golden_cross_mask = (self.data['MA_Diff'] > 0) & (self.data['MA_Diff_Prev'] <= 0)
        self.data.loc[golden_cross_mask, 'Signal'] = 1
        
        # Death Cross: MA_Diff changes from positive/zero to negative
        death_cross_mask = (self.data['MA_Diff'] < 0) & (self.data['MA_Diff_Prev'] >= 0)
        self.data.loc[death_cross_mask, 'Signal'] = -1
        
        golden_crosses = (self.data['Signal'] == 1).sum()
        death_crosses = (self.data['Signal'] == -1).sum()
        
        print(f"\n{'='*60}")
        print("SIGNAL IDENTIFICATION")
        print(f"{'='*60}")
        print(f"✓ Golden Crosses (Buy Signals): {golden_crosses}")
        print(f"✓ Death Crosses (Sell Signals): {death_crosses}")
        
        return self.data
    
    def _get_close_price(self, row) -> float:
        """Extract close price handling both single and multi-level columns."""
        try:
            if isinstance(self.data.columns, pd.MultiIndex):
                close_col = ('Close', self.symbol)
                if close_col in row.index:
                    val = row[close_col]
                else:
                    val = row['Close']
            else:
                val = row['Close']
            
            # Handle if val is a Series (extract scalar)
            if hasattr(val, 'iloc'):
                return float(val.iloc[0])
            return float(val)
        except Exception:
            # Fallback: try to get Close directly
            val = row['Close']
            if hasattr(val, 'iloc'):
                return float(val.iloc[0])
            return float(val)
    
    def execute_strategy(self) -> List[Dict]:
        """
        Execute the trading strategy based on signals.
        
        Returns:
            List of trade dictionaries
        """
        if 'Signal' not in self.data.columns:
            raise ValueError("Signals not identified. Call identify_signals() first.")
        
        print(f"\n{'='*60}")
        print("EXECUTING TRADING STRATEGY")
        print(f"{'='*60}")
        print(f"Starting Budget: ${self.initial_budget:.2f}")
        print("-" * 60)
        
        self.position = 0
        self.budget = self.initial_budget
        self.trades = []
        buy_price = 0.0
        
        data_list = list(self.data.iterrows())
        total_rows = len(data_list)
        
        for i, (date, row) in enumerate(data_list):
            close_price = self._get_close_price(row)
            # Convert signal to scalar value to avoid Series ambiguity
            signal_val = row['Signal']
            signal = int(signal_val.iloc[0]) if hasattr(signal_val, 'iloc') else int(signal_val)
            is_last_row = (i == total_rows - 1)
            
            # Buy signal (Golden Cross) - only if not in position
            if signal == 1 and self.position == 0:
                # Calculate maximum shares we can buy
                shares_to_buy = int(self.budget // close_price)
                
                if shares_to_buy > 0:
                    cost = shares_to_buy * close_price
                    self.budget -= cost
                    self.position = shares_to_buy
                    buy_price = close_price
                    
                    trade = {
                        'date': date,
                        'action': 'BUY',
                        'signal': 'Golden Cross',
                        'price': close_price,
                        'shares': shares_to_buy,
                        'cost': cost,
                        'revenue': None,
                        'profit': None,
                        'budget_remaining': self.budget
                    }
                    self.trades.append(trade)
                    
                    print(f"🟢 BUY  | {date.strftime('%Y-%m-%d')} | "
                          f"Price: ${close_price:.2f} | "
                          f"Shares: {shares_to_buy} | "
                          f"Cost: ${cost:.2f}")
            
            # Sell signal (Death Cross) - only if in position
            elif signal == -1 and self.position > 0:
                revenue = self.position * close_price
                profit = revenue - (self.position * buy_price)
                self.budget += revenue
                
                trade = {
                    'date': date,
                    'action': 'SELL',
                    'signal': 'Death Cross',
                    'price': close_price,
                    'shares': self.position,
                    'cost': None,
                    'revenue': revenue,
                    'profit': profit,
                    'budget_remaining': self.budget
                }
                self.trades.append(trade)
                
                profit_emoji = "📈" if profit > 0 else "📉"
                print(f"🔴 SELL | {date.strftime('%Y-%m-%d')} | "
                      f"Price: ${close_price:.2f} | "
                      f"Shares: {self.position} | "
                      f"Revenue: ${revenue:.2f} | "
                      f"Profit: {profit_emoji} ${profit:.2f}")
                
                self.position = 0
                buy_price = 0.0
            
            # Force close on last row if still in position
            if is_last_row and self.position > 0:
                revenue = self.position * close_price
                profit = revenue - (self.position * buy_price)
                self.budget += revenue
                
                trade = {
                    'date': date,
                    'action': 'FORCE_SELL',
                    'signal': 'End of Period',
                    'price': close_price,
                    'shares': self.position,
                    'cost': None,
                    'revenue': revenue,
                    'profit': profit,
                    'budget_remaining': self.budget
                }
                self.trades.append(trade)
                
                profit_emoji = "📈" if profit > 0 else "📉"
                print(f"⚠️  FORCE SELL | {date.strftime('%Y-%m-%d')} | "
                      f"Price: ${close_price:.2f} | "
                      f"Shares: {self.position} | "
                      f"Revenue: ${revenue:.2f} | "
                      f"Profit: {profit_emoji} ${profit:.2f}")
                
                self.position = 0
        
        return self.trades
    
    def evaluate_performance(self) -> Dict:
        """
        Calculate and return performance metrics.
        
        Returns:
            Dictionary containing performance metrics
        """
        total_profit = self.budget - self.initial_budget
        profit_percentage = (total_profit / self.initial_budget) * 100
        
        # Count completed trades (sells only)
        sell_trades = [t for t in self.trades if t['action'] in ['SELL', 'FORCE_SELL']]
        total_trades = len(sell_trades)
        winning_trades = len([t for t in sell_trades if t['profit'] and t['profit'] > 0])
        losing_trades = total_trades - winning_trades
        
        # Calculate additional metrics
        total_gains = sum(t['profit'] for t in sell_trades if t['profit'] and t['profit'] > 0)
        total_losses = sum(t['profit'] for t in sell_trades if t['profit'] and t['profit'] < 0)
        
        results = {
            'symbol': self.symbol,
            'period_start': self.from_date,
            'period_end': self.to_date,
            'initial_budget': self.initial_budget,
            'final_budget': self.budget,
            'total_profit': total_profit,
            'profit_percentage': profit_percentage,
            'total_completed_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': (winning_trades / total_trades * 100) if total_trades > 0 else 0,
            'total_gains': total_gains,
            'total_losses': total_losses
        }
        
        print(f"\n{'='*60}")
        print("📊 TRADING PERFORMANCE SUMMARY")
        print(f"{'='*60}")
        print(f"Symbol:              {results['symbol']}")
        print(f"Period:              {results['period_start']} to {results['period_end']}")
        print(f"-" * 60)
        print(f"Initial Budget:      ${results['initial_budget']:,.2f}")
        print(f"Final Budget:        ${results['final_budget']:,.2f}")
        print(f"-" * 60)
        
        profit_indicator = "📈 PROFIT" if results['total_profit'] > 0 else "📉 LOSS"
        print(f"Total P/L:           ${results['total_profit']:,.2f} ({results['profit_percentage']:.2f}%) {profit_indicator}")
        print(f"-" * 60)
        print(f"Completed Trades:    {results['total_completed_trades']}")
        print(f"Winning Trades:      {results['winning_trades']}")
        print(f"Losing Trades:       {results['losing_trades']}")
        print(f"Win Rate:            {results['win_rate']:.2f}%")
        print(f"-" * 60)
        print(f"Total Gains:         ${results['total_gains']:,.2f}")
        print(f"Total Losses:        ${results['total_losses']:,.2f}")
        print(f"{'='*60}")
        
        return results
    
    def get_trade_history(self) -> pd.DataFrame:
        """
        Get trade history as a DataFrame.
        
        Returns:
            DataFrame with trade history
        """
        if not self.trades:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.trades)
        df['date'] = pd.to_datetime(df['date'])
        return df
    
    def run(self) -> Dict:
        """
        Run the complete trading strategy pipeline.
        
        Returns:
            Dictionary containing performance metrics
        """
        print("\n" + "🚀" * 30)
        print("STARTING ALGORITHMIC TRADING STRATEGY")
        print("🚀" * 30)
        
        self.fetch_data()
        self.clean_data()
        self.compute_moving_averages()
        self.identify_signals()
        self.execute_strategy()
        
        return self.evaluate_performance()


# Allow direct execution for testing
if __name__ == "__main__":
    # Test with AAPL
    strategy = TradingStrategy("AAPL", "2018-01-01", "2023-12-31", 5000.0)
    results = strategy.run()