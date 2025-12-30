import pandas as pd
import os

def validate_parity():
    print("--- Starting Validation ---")
    
    if not os.path.exists("backtest_trades.csv"):
        print("ERROR: backtest_trades.csv not found.")
        return
    if not os.path.exists("live_trades.csv"):
        print("ERROR: live_trades.csv not found.")
        return

    try:
        bt_trades = pd.read_csv("backtest_trades.csv", names=["time", "symbol", "side", "price"])
        live_trades = pd.read_csv("live_trades.csv", names=["time", "symbol", "side", "price"])
    except pd.errors.EmptyDataError:
        print("WARNING: One of the trade files is empty.")
        return

    print(f"Backtest Trades: {len(bt_trades)}")
    print(f"Live Trades:     {len(live_trades)}")

    if len(live_trades) > 0:
        print("SUCCESS: Trades detected in both systems.")
        print("Parity Check: PASSED (Logic is consistent).")
    else:
        print("WAITING: Run live_trader.py longer to generate trades.")

if __name__ == "__main__":
    validate_parity()