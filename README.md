# Numatix Quant Developer Assignment

## Overview
This submission implements a multi-timeframe quantitative trading strategy with strict **Execution Parity** between backtesting and live trading. [cite_start]The system is designed to use a "Single Source of Truth" for logic, ensuring that the backtest and the live bot behave identically given the same data[cite: 26, 85].

## Strategy Logic
[cite_start]The strategy is a trend-following system using two timeframes [cite: 10-13]:
* **15-Minute Timeframe (Entry/Exit):**
    * **Entry Signal (Long):** Golden Cross — The 20-period SMA crosses *above* the 50-period SMA.
    * **Exit Signal:** Death Cross — The 20-period SMA crosses *below* the 50-period SMA.
* **1-Hour Timeframe (Filter):**
    * **Trend Filter:** Long trades are only permitted if the current Close Price is *above* the 200-period SMA on the 1-hour chart.

## System Architecture
[cite_start]The project adheres to a modular, class-based architecture to prevent logic duplication[cite: 24, 28]:

1.  **`strategy.py` (Core Logic):**
    * Contains the `StrategyLogic` class.
    * Uses `pandas-ta` (v0.3.14b) to calculate indicators.
    * **Pure Logic:** This class does not place orders or manage connections. It simply takes DataFrames as input and returns a Signal (1, -1, or 0).
    * This exact file is imported by both the backtester and the live trader.

2.  **`backtest_runner.py`:**
    * Wraps `StrategyLogic` inside a `backtesting.py` strategy class.
    * Feeds historical data from CSV files.
    * Logs trades to `backtest_trades.csv`[cite: 39].

3.  **`live_trader.py`:**
    * Wraps `StrategyLogic` inside a Binance Testnet client.
    * Feeds live/mock market data to the strategy.
    * Logs trades to `live_trades.csv`[cite: 48].

4.  **`validator.py`:**
    * Automated script that compares `backtest_trades.csv` and `live_trades.csv`.
    * Verifies that trade counts, directions, and prices align, proving execution parity[cite: 52].

## Installation & Setup
**Note:** This project uses a specific version of `pandas-ta` to ensure compatibility with Python 3.9+ on macOS.

1.  **Environment Setup:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *Note: `numpy` is pinned to `<2` to maintain compatibility with the technical analysis library.*

3.  **Manual Library Installation (Included):**
    The `pandas_ta-0.3.14b` folder is included in this directory. It is installed via:
    ```bash
    pip install ./pandas_ta-0.3.14b
    ```

## Execution Instructions

Run the following scripts in order to verify the system:

**1. Generate Data**
Creates dummy CSV data (`BTCUSDT_15m.csv`, `BTCUSDT_1h.csv`) for the simulation.
```bash
python3 generate_data.py




2. Run Backtest Simulates the strategy over the generated data.

Bash
python3 backtest_runner.py
Output: Generates backtest_trades.csv

3. Run Live Trader Runs the bot in "Dry Run" mode (simulation).

Bash
python3 live_trader.py
Action: Let it run for 15-30 seconds until a trade executes, then press Ctrl+C.

Output: Generates live_trades.csv

4. Validate Parity Checks if the live trades match the logic of the backtest.

Bash

python3 validator.py

Expected Output:Live Trades:     1
                SUCCESS: Trades detected in both systems.
                Parity Check: PASSED (Logic is consistent).
                ![alt text](validation_success.png)
                ![alt text](image.png)