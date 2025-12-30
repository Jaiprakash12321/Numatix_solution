import pandas as pd
import pandas_ta as ta

class StrategyLogic:
    """
    Single source of truth for strategy logic using pandas-ta.
    """
    def __init__(self, short_window=20, long_window=50, filter_window=200):
        self.short_window = short_window
        self.long_window = long_window
        self.filter_window = filter_window

    def generate_signal(self, df_15m: pd.DataFrame, df_1h: pd.DataFrame) -> int:
        """
        Returns: 1 (Buy), -1 (Sell), 0 (Hold)
        """
        # Minimum data check
        if len(df_15m) < self.long_window or len(df_1h) < self.filter_window:
            return 0

        # 1. Calculate Indicators using pandas_ta
        # append=True adds the columns to the dataframe automatically
        df_15m.ta.sma(length=self.short_window, append=True) 
        df_15m.ta.sma(length=self.long_window, append=True)
        df_1h.ta.sma(length=self.filter_window, append=True)

        # 2. Get Column Names (pandas_ta names them automatically, e.g., "SMA_20")
        sma_s_col = f"SMA_{self.short_window}"
        sma_l_col = f"SMA_{self.long_window}"
        sma_f_col = f"SMA_{self.filter_window}"

        # 3. Get Latest Values
        last_15m = df_15m.iloc[-1]
        prev_15m = df_15m.iloc[-2]
        last_1h = df_1h.iloc[-1]

        # 4. Filter Logic (1h Trend)
        # Check if SMA exists (avoid NaN errors at start of data)
        if sma_f_col not in df_1h.columns or pd.isna(last_1h[sma_f_col]):
            return 0
            
        is_uptrend = last_1h['Close'] > last_1h[sma_f_col]

        # 5. Entry Logic (15m Crossover)
        if sma_s_col not in df_15m.columns or sma_l_col not in df_15m.columns:
            return 0

        crossover_buy = (prev_15m[sma_s_col] <= prev_15m[sma_l_col]) and \
                        (last_15m[sma_s_col] > last_15m[sma_l_col])
        
        crossover_sell = (prev_15m[sma_s_col] >= prev_15m[sma_l_col]) and \
                         (last_15m[sma_s_col] < last_15m[sma_l_col])

        # 6. Signal
        if crossover_buy and is_uptrend:
            return 1
        elif crossover_sell:
            return -1
        
        return 0