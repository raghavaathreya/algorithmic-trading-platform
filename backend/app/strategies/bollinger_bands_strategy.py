import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy


class BollingerBandsStrategy(BaseStrategy):
    """
    Bollinger Bands Strategy
    
    Buy when price touches or crosses below lower band (oversold)
    Sell when price touches or crosses above upper band (overbought)
    """
    
    def __init__(self, params: dict = None):
        default_params = {
            'period': 20,
            'std_dev': 2
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def calculate_bollinger_bands(self, data: pd.DataFrame) -> tuple:
        """
        Calculate Bollinger Bands.
        
        Args:
            data: DataFrame with 'Close' prices
            
        Returns:
            Tuple of (upper_band, middle_band, lower_band) Series
        """
        period = self.params['period']
        std_dev = self.params['std_dev']
        
        # Middle band (SMA)
        middle_band = data['Close'].rolling(window=period).mean()
        
        # Standard deviation
        std = data['Close'].rolling(window=period).std()
        
        # Upper and lower bands
        upper_band = middle_band + (std * std_dev)
        lower_band = middle_band - (std * std_dev)
        
        return upper_band, middle_band, lower_band
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on Bollinger Bands.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with 'signal', 'bb_upper', 'bb_middle', 'bb_lower', 'bb_width', and 'position' columns
        """
        self.validate_data(data)
        
        df = data.copy()
        
        # Calculate Bollinger Bands
        df['bb_upper'], df['bb_middle'], df['bb_lower'] = self.calculate_bollinger_bands(df)
        
        # Calculate band width (volatility indicator)
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        
        # Calculate percent B (%B) - position within bands
        df['percent_b'] = (df['Close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
        
        # Initialize signal column
        df['signal'] = 0
        
        # Buy signal: Price touches or crosses below lower band
        buy_condition = (df['Close'] <= df['bb_lower']) | (
            (df['Close'].shift(1) > df['bb_lower'].shift(1)) & 
            (df['Close'] <= df['bb_lower'])
        )
        df.loc[buy_condition, 'signal'] = 1
        
        # Sell signal: Price touches or crosses above upper band
        sell_condition = (df['Close'] >= df['bb_upper']) | (
            (df['Close'].shift(1) < df['bb_upper'].shift(1)) & 
            (df['Close'] >= df['bb_upper'])
        )
        df.loc[sell_condition, 'signal'] = -1
        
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
