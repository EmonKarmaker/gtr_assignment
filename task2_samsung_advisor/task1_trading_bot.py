# task1_trading_bot.py
import pandas as pd

class AlgorithmicTrader:
    """Algorithmic trading bot"""

    def __init__(self, symbol: str, start_date: str, end_date: str, budget: float = 10000):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.budget = budget
        self.positions = 0
        self.history = []

    def simple_strategy(self, price_data: pd.Series):
        """Dummy strategy: buy on even index, sell on odd index."""
        for i, price in enumerate(price_data):
            if i % 2 == 0:
                self.buy(price)
            else:
                self.sell(price)

    def buy(self, price: float):
        shares = int(self.budget / price)
        self.positions += shares
        self.budget -= shares * price
        self.history.append(f"Bought {shares} at {price}")

    def sell(self, price: float):
        self.budget += self.positions * price
        self.history.append(f"Sold {self.positions} at {price}")
        self.positions = 0

    def get_summary(self):
        return {
            "symbol": self.symbol,
            "budget": self.budget,
            "positions": self.positions,
            "history": self.history
        }


# Example usage
if __name__ == "__main__":
    trader = AlgorithmicTrader("AAPL", "2022-01-01", "2023-12-31", budget=5000)
    prices = pd.Series([100, 105, 102, 108])
    trader.simple_strategy(prices)
    print(trader.get_summary())
