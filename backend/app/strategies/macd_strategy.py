import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy


class MACDStrategy(BaseStrategy):
    """
    Moving Average Convergence Divergence (MACD) Strategy
    
    Buy when MACD line crosses above signal line
    Sell when MACD line crosses below signal line
    """
    
    def __init__(self, params: dict = None):
        default_params = {
            'fast_period': 12,
            'slow_period': 26,
            'signal_period': 9
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def calculate_macd(self, data: pd.DataFrame) -> tuple:
        """
        Calculate MACD, Signal line, and Histogram.
        
        Args:
            data: DataFrame with 'Close' prices
            
        Returns:
            Tuple of (macd, signal, histogram) Series
        """
        fast = self.params['fast_period']
        slow = self.params['slow_period']
        signal_period = self.params['signal_period']
        
        # Calculate EMAs
        ema_fast = data['Close'].ewm(span=fast, adjust=False).mean()
        ema_slow = data['Close'].ewm(span=slow, adjust=False).mean()
        
        # MACD line
        macd = ema_fast - ema_slow
        
        # Signal line
        signal = macd.ewm(span=signal_period, adjust=False).mean()
        
        # Histogram
        histogram = macd - signal
        
        return macd, signal, histogram
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on MACD.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with 'signal', 'macd', 'macd_signal', 'macd_histogram', and 'position' columns
        """
        self.validate_data(data)
        
        df = data.copy()
        
        # Calculate MACD
        df['macd'], df['macd_signal'], df['macd_histogram'] = self.calculate_macd(df)
        
        # Initialize signal column
        df['signal'] = 0
        
        # Generate signals based on MACD crossovers
        # Buy when MACD crosses above signal line
        macd_cross_above = (df['macd'] > df['macd_signal']) & (df['macd'].shift(1) <= df['macd_signal'].shift(1))
        df.loc[macd_cross_above, 'signal'] = 1
        
        # Sell when MACD crosses below signal line
        macd_cross_below = (df['macd'] < df['macd_signal']) & (df['macd'].shift(1) >= df['macd_signal'].shift(1))
        df.loc[macd_cross_below, 'signal'] = -1
        
        # Generate position
        df['position'] = 0
        in_position = False
        
        for i in range(1, len(df)):
            if df['signal'].iloc[i] == 1 and not in_position:
                df.loc[df.index[i], 'position'] = 1
                in_position = True
            elif df['signal'].iloc[i] == -1 and in_position:
                df.loc[df.index[i], 'position'] = -1
                in_position = False
            elif in_position:
                df.loc[df.index[i], 'position'] = 1
        
        return df
