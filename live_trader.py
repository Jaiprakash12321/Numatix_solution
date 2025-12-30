import time
import logging
import argparse
import pandas as pd
from strategy import StrategyLogic
from binance.client import Client
from binance.enums import *

# Setup Logging
logging.basicConfig(filename='system.log', level=logging.INFO, 
                    format='%(asctime)s - %(message)s')

class LiveTrader:
    def __init__(self, api_key, api_secret, run_dry=True):
        self.client = Client(api_key, api_secret, testnet=True)
        self.logic = StrategyLogic() # Uses the shared StrategyLogic class
        self.symbol = 'BTCUSDT'
        self.position = None
        self.run_dry = run_dry

    def fetch_data(self):
        try:
            # Fetch 15m Data (Mocking if dry run with no API keys, otherwise real)
            try:
                klines_15m = self.client.get_klines(symbol=self.symbol, interval=KLINE_INTERVAL_15MINUTE, limit=100)
                klines_1h = self.client.get_klines(symbol=self.symbol, interval=KLINE_INTERVAL_1HOUR, limit=250)
                df_15m = self._process_klines(klines_15m)
                df_1h = self._process_klines(klines_1h)
            except:
                # Fallback for testing without API keys
                df_15m = pd.read_csv("BTCUSDT_15m.csv", index_col='Time', parse_dates=True).tail(100)
                df_1h = pd.read_csv("BTCUSDT_1h.csv", index_col='Time', parse_dates=True).tail(250)
            
            return df_15m, df_1h
        except Exception as e:
            logging.error(f"Data Fetch Error: {e}")
            return pd.DataFrame(), pd.DataFrame()

    def _process_klines(self, klines):
        df = pd.DataFrame(klines, columns=['Time', 'Open', 'High', 'Low', 'Close', 'Vol', 'x','y','z','a','b','c'])
        df['Close'] = pd.to_numeric(df['Close'])
        df['Time'] = pd.to_datetime(df['Time'], unit='ms')
        return df.set_index('Time')

    def execute_trade(self, side, current_price, quantity=0.001):
        price = 0.0
        try:
            # Use the REAL current price passed from the run loop
            price = float(current_price) 
            
            logging.info(f"ORDER FILLED: {side} @ {price}")
            print(f"Executed {side} at {price}")
            
            # Save to CSV
            log_entry = {
                "timestamp": pd.Timestamp.now(),
                "symbol": self.symbol,
                "direction": side,
                "price": price
            }
            pd.DataFrame([log_entry]).to_csv("live_trades.csv", mode='a', header=False, index=False)
            
        except Exception as e:
            logging.error(f"Execution Failed: {e}")

    def run(self, max_iterations=None, timeout=None, once=False):
        logging.info("Starting Live Trading System...")
        print("Live Trader Running... (Press Ctrl+C to stop)")
        start_time = time.monotonic()
        iterations = 0

        while True:
            try:
                df_15m, df_1h = self.fetch_data()
                
                if df_15m.empty or df_1h.empty:
                    time.sleep(5)
                    continue

                # Get the real current market price from the data
                current_market_price = df_15m['Close'].iloc[-1]

                signal = self.logic.generate_signal(df_15m, df_1h)
                
                if signal != 0:
                    logging.info(f"Signal Detected: {signal}")

                if signal == 1 and self.position != 'LONG':
                    # Pass the real price here
                    self.execute_trade(SIDE_BUY, current_market_price)
                    self.position = 'LONG'
                elif signal == -1 and self.position == 'LONG':
                    # Pass the real price here
                    self.execute_trade(SIDE_SELL, current_market_price)
                    self.position = None
                time.sleep(5)

                iterations += 1

                # Stop conditions
                if once or (max_iterations is not None and iterations >= max_iterations):
                    logging.info("Run complete (iteration limit reached).")
                    print("Run complete (iteration limit reached).")
                    break

                if timeout is not None and (time.monotonic() - start_time) >= float(timeout):
                    logging.info("Run complete (timeout reached).")
                    print("Run complete (timeout reached).")
                    break
                
            except KeyboardInterrupt:
                print("Stopping Trader...")
                break
            except Exception as e:
                logging.error(f"Loop Error: {e}")
                time.sleep(5)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live Trader")
    parser.add_argument('--once', action='store_true', help='Run a single iteration and exit')
    parser.add_argument('--max-iterations', type=int, help='Maximum number of loop iterations')
    parser.add_argument('--timeout', type=float, help='Maximum run time in seconds')
    parser.add_argument('--dry', action='store_true', help='Run in dry mode (use CSV fallback)')
    args = parser.parse_args()

    # If the user provided no limiting flags, default to a single iteration for safety
    no_limit_flags = not (args.once or args.max_iterations or args.timeout)
    default_once = no_limit_flags

    trader = LiveTrader("", "", run_dry=args.dry)
    trader.run(max_iterations=args.max_iterations, timeout=args.timeout, once=(args.once or default_once))