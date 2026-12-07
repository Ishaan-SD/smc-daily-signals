import pandas as pd
import numpy as np

class SignalProcessor:
    def __init__(self, fvg_threshold=0.0):
        # fvg_threshold represents the barDeltaPercent filter from LuxAlgo
        self.fvg_threshold = fvg_threshold 

    def calculate_atr(self, df: pd.DataFrame, length=200) -> pd.Series:
        """Calculates Average True Range (ATR) used in LuxAlgo's volatility filters."""
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        return true_range.rolling(length).mean()

    def detect_bullish_fvg(self, df: pd.DataFrame, min_gap_percent=0.0) -> pd.Series:
        """
        Strictly translates the LuxAlgo Bullish FVG logic, with an added 
        custom quantitative filter to ignore "micro gaps".
        """
        # LuxAlgo variable mapping (3-candle sequence)
        last_2_high = df['High'].shift(2)   # High of Bar 1
        last_close = df['Close'].shift(1)   # Close of Bar 2 (The displacement candle)
        last_open = df['Open'].shift(1)     # Open of Bar 2
        
        # 1. LuxAlgo Displacement Filter (Momentum)
        bar_delta_percent = (last_close - last_open) / (last_open * 100)
        dynamic_threshold = bar_delta_percent.abs().expanding().mean() * 2
        
        # 2. NEW: Actual Gap Size Filter (Structural Width)
        # Calculates the physical gap space as a percentage of the asset's price
        actual_gap_size_percent = (df['Low'] - last_2_high) / last_2_high
        
        # 3. Exact LuxAlgo Condition + Micro-Gap Filter
        fvg_condition = (
            (df['Low'] > last_2_high) & 
            (last_close > last_2_high) & 
            (bar_delta_percent > dynamic_threshold) &
            (actual_gap_size_percent >= min_gap_percent) # <-- The new strictness rule
        )
        
        return fvg_condition
    

    def _detect_order_block(self, df: pd.DataFrame, direction: str, swing_length: int = 5) -> pd.Series:
        """
        Translates LuxAlgo Order Block logic: an OB is confirmed on the first
        Break of Structure (BOS) past the most recent un-broken swing pivot.
        """
        window = swing_length * 2 + 1

        if direction == "bullish":
            is_pivot = df['High'] == df['High'].rolling(window=window, center=True).max()
            active_pivot = df['High'].where(is_pivot).ffill()
            is_broken = df['Close'] > active_pivot
        elif direction == "bearish":
            is_pivot = df['Low'] == df['Low'].rolling(window=window, center=True).min()
            active_pivot = df['Low'].where(is_pivot).ffill()
            is_broken = df['Close'] < active_pivot
        else:
            raise ValueError(f"Unsupported order block direction: {direction}")

        # Trigger only once per pivot (mirrors LuxAlgo's `not pivot.crossed`)
        pivot_id = is_pivot.cumsum()
        already_broken = is_broken.groupby(pivot_id).cummax().astype(bool)
        prev_broken = already_broken.groupby(pivot_id).shift(1, fill_value=False).astype(bool)
        return (already_broken & ~prev_broken).fillna(False)

    def detect_bullish_order_block(self, df: pd.DataFrame, swing_length=5) -> pd.Series:
        """
        Translates LuxAlgo Bullish OB logic (Blue Box): confirmed on bullish BOS.
        """
        return self._detect_order_block(df, direction="bullish", swing_length=swing_length)

    def detect_bearish_order_block(self, df: pd.DataFrame, swing_length=5) -> pd.Series:
        """
        Translates LuxAlgo Bearish OB logic (Red Box / Sell Block): confirmed on bearish BOS.
        """
        return self._detect_order_block(df, direction="bearish", swing_length=swing_length)

    def generate_signals(self, stock_data_dict: dict) -> list:
        """
        Scans the dictionary of DataFrames and returns a list of actionable alerts
        based on the End-of-Day (EOD) closed candle.
        """
        alerts = []
        
        for ticker, df in stock_data_dict.items():
            if df.empty or len(df) < 5:
                continue
                
            df['Bullish_FVG'] = self.detect_bullish_fvg(df)
            df['Bullish_OB'] = self.detect_bullish_order_block(df)
            df['Bearish_OB'] = self.detect_bearish_order_block(df)
            
            # Reverted to iloc[-1]. Since we run this EOD, index -1 is the completed daily candle.
            latest_data = df.iloc[-1] 
            
            # Format timestamp for daily charts (no hours/minutes needed)
            latest_time = df.index[-1].strftime('%Y-%m-%d')
            close_price = latest_data['Close']
            
            if latest_data['Bullish_OB']:
                alerts.append({
                    "ticker": ticker,
                    "date": latest_time,
                    "price": close_price,
                    "signal_type": "🟦 Bullish Order Block"
                })
            if latest_data['Bearish_OB']:
                alerts.append({
                    "ticker": ticker,
                    "date": latest_time,
                    "price": close_price,
                    "signal_type": "🟥 Bearish Order Block"
                })
            # uncomment below if we need to send Bullish FVG signals
            # elif latest_data['Bullish_FVG']:
            #     alerts.append({
            #         "ticker": ticker,
            #         "date": latest_time,
            #         "price": close_price,
            #         "signal_type": "🟩 Bullish Fair Value Gap"
            #     })
                
        return alerts