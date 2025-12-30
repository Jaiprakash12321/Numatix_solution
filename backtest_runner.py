from backtesting import Backtest, Strategy
from strategy import StrategyLogic
import pandas as pd

class BacktestAdapter(Strategy):
    def init(self):
        # Instantiate the shared logic class
        self.logic = StrategyLogic()
        
        # Resample data for 1h timeframe (simulating multi-timeframe)
        self.df_1h = self.data.df.resample('1h').agg({
            'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'
        }).dropna()

    def next(self):
        current_time = self.data.index[-1]
        
        # Slice data to simulate 'current' moment
        df_15m_slice = self.data.df.loc[:current_time].copy()
        
        # Ensure we don't look ahead into the future for 1H data
        df_1h_slice = self.df_1h.loc[:current_time].copy()
        
        # Pass to shared logic
        signal = self.logic.generate_signal(df_15m_slice, df_1h_slice)

        if signal == 1 and not self.position:
            self.buy()
            self.log_trade("BUY", self.data.Close[-1])
        elif signal == -1 and self.position:
            self.position.close()
            self.log_trade("SELL", self.data.Close[-1])

    def log_trade(self, direction, price):
        record = {
            "timestamp": self.data.index[-1],
            "symbol": "BTCUSDT",
            "direction": direction,
            "price": price
        }
        # Save to CSV
        pd.DataFrame([record]).to_csv("backtest_trades.csv", mode='a', header=False, index=False)

if __name__ == "__main__":
    try:
        # Load Data
        df_15m = pd.read_csv("BTCUSDT_15m.csv", index_col='Time', parse_dates=True)
        
        # Clear previous logs
        open("backtest_trades.csv", "w").close()
        
        # Run Backtest
        bt = Backtest(df_15m, BacktestAdapter, cash=10000)
        stats = bt.run()
        print("Backtest Complete. Trades saved to backtest_trades.csv")
        
    except FileNotFoundError:
        print("Error: BTCUSDT_15m.csv not found. Please run generate_data.py first.")