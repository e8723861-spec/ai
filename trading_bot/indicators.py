"""
Technical Indicators for Trading Signals
"""
import pandas as pd
import numpy as np

class TechnicalIndicators:
    """Calculate technical indicators"""
    
    @staticmethod
    def calculate_rsi(prices, period=14):
        """
        Calculate Relative Strength Index (RSI)
        
        Args:
            prices: Array or Series of prices
            period: RSI period (default 14)
            
        Returns:
            RSI values
        """
        delta = pd.Series(prices).diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.values[-1] if isinstance(rsi, pd.Series) else rsi
    
    @staticmethod
    def calculate_sma(prices, period=20):
        """Calculate Simple Moving Average"""
        return pd.Series(prices).rolling(window=period).mean().values[-1]
    
    @staticmethod
    def calculate_ema(prices, period=12):
        """Calculate Exponential Moving Average"""
        return pd.Series(prices).ewm(span=period, adjust=False).mean().values[-1]
    
    @staticmethod
    def detect_trend(prices, fast_period=20, slow_period=50):
        """
        Detect trend direction
        
        Returns:
            'uptrend', 'downtrend', or 'sideways'
        """
        fast_ma = pd.Series(prices).rolling(window=fast_period).mean().values[-1]
        slow_ma = pd.Series(prices).rolling(window=slow_period).mean().values[-1]
        current_price = prices[-1]
        
        if fast_ma > slow_ma and current_price > fast_ma:
            return 'uptrend'
        elif fast_ma < slow_ma and current_price < fast_ma:
            return 'downtrend'
        else:
            return 'sideways'
    
    @staticmethod
    def detect_fake_breakout(prices, volume=None, threshold=0.02):
        """
        Detect potential fake breakouts
        
        Returns:
            True if likely fake breakout, False otherwise
        """
        if len(prices) < 5:
            return False
        
        # Check for sharp reversal after breakout
        recent_prices = prices[-5:]
        price_range = np.max(recent_prices) - np.min(recent_prices)
        
        if price_range > 0:
            price_change = abs(recent_prices[-1] - recent_prices[-2]) / price_range
            return price_change > threshold
        
        return False
    
    @staticmethod
    def calculate_atr(high, low, close, period=14):
        """
        Calculate Average True Range (ATR) for volatility
        """
        high = pd.Series(high)
        low = pd.Series(low)
        close = pd.Series(close)
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()
        
        return atr.values[-1] if isinstance(atr, pd.Series) else atr
