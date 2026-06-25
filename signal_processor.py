import pandas as pd

class SignalProcessor:
    def __init__(self):
        pass

    def detect_bullish_order_block(self, df: pd.DataFrame, swing_length=5) -> pd.Series:
        """
        A Bullish OB is confirmed when a Break of Structure (BOS) occurs 
        over a recent swing high.
        """
        df['is_swing_high'] = (df['High'] == df['High'].rolling(window=swing_length*2, center=True).max())
        df['active_pivot_high'] = df['High'].where(df['is_swing_high']).ffill()
        df['has_bullish_bos'] = (df['Close'] > df['active_pivot_high']) & (df['Close'].shift(1) <= df['active_pivot_high'].shift(1))
        
        return df['has_bullish_bos']

    def detect_bearish_order_block(self, df: pd.DataFrame, swing_length=5) -> pd.Series:
        """
        A Bearish OB is confirmed when a Break of Structure (BOS) occurs 
        below a recent swing low.
        """
        # 1. Detect Swing Lows (Pivots)
        # rolling min centered ensures the low is the lowest within the window
        df['is_swing_low'] = (df['Low'] == df['Low'].rolling(window=swing_length*2, center=True).min())
        
        # 2. Track the most recent un-broken Pivot Low
        # ffill() carries the last established pivot forward until a new one forms
        df['active_pivot_low'] = df['Low'].where(df['is_swing_low']).ffill()
        
        # 3. Detect the Break of Structure (BOS) downward
        # This occurs when today's close crosses strictly below the active pivot low
        df['has_bearish_bos'] = (df['Close'] < df['active_pivot_low']) & (df['Close'].shift(1) >= df['active_pivot_low'].shift(1))
        
        return df['has_bearish_bos']

    def generate_signals(self, stock_data_dict: dict) -> list:
        """
        Scans the dictionary of DataFrames and returns a list of actionable alerts
        for both Bullish and Bearish Order Blocks based on the End-of-Day (EOD) close.
        """
        alerts = []
        swing_length = 5
        
        for ticker, df in stock_data_dict.items():
            if df.empty or len(df) < (swing_length * 2):
                continue
                
            # Run both detection algorithms
            df['Bullish_OB'] = self.detect_bullish_order_block(df, swing_length=swing_length)
            df['Bearish_OB'] = self.detect_bearish_order_block(df, swing_length=swing_length)
            
            latest_data = df.iloc[-1] 
            latest_time = df.index[-1].strftime('%Y-%m-%d')
            close_price = latest_data['Close']
            
            # Check for Bullish Signal
            if latest_data['Bullish_OB']:
                alerts.append({
                    "ticker": ticker,
                    "date": latest_time,
                    "price": round(close_price, 2),
                    "signal_type": "🟦 Bullish Order Block"
                })
            # Check for Bearish Signal (using elif to avoid duplicate alerting on the same day)
            elif latest_data['Bearish_OB']:
                alerts.append({
                    "ticker": ticker,
                    "date": latest_time,
                    "price": round(close_price, 2),
                    "signal_type": "🟥 Bearish Order Block"
                })
                
        return alerts