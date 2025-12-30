import pandas as pd
import numpy as np

def create_dummy_data(filename, freq, periods=3000):
    dates = pd.date_range(start='2024-01-01', periods=periods, freq=freq)
    
    # 1. Base Random Walk
    np.random.seed(42) 
    prices = 50000 + np.cumsum(np.random.randn(periods) * 10)
    
    # 2. THE RIG: Force a massive uptrend in the last 50 candles
    # This guarantees the Short SMA (20) crosses above Long SMA (50)
    # and Price > Filter SMA (200).
    last_50 = np.arange(50)
    ramp = last_50 * 100  # Price jumps $100 every candle
    prices[-50:] = prices[-51] + ramp 
    
    df = pd.DataFrame({
        'Time': dates, 'Open': prices-5, 'High': prices+10, 
        'Low': prices-10, 'Close': prices, 'Volume': 1000
    })
    
    df.to_csv(filename, index=False)
    print(f"Generated {filename} (With GUARANTEED Signal)")

if __name__ == "__main__":
    create_dummy_data("BTCUSDT_15m.csv", "15min")
    create_dummy_data("BTCUSDT_1h.csv", "1h")