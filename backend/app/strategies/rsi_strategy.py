import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy


class RSIStrategy(BaseStrategy):
    """
    Relative Strength Index (RSI) Strategy
    
    Buy when RSI crosses above oversold threshold (default 30)
    Sell when RSI crosses above overbought threshold (default 70)
    """
    
    def __init__(self, params: dict = None):
        default_params = {
            'period': 14,
            'overbought': 70,
            'oversold': 30
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def calculate_rsi(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate RSI indicator.
        
        Args:
            data: DataFrame with 'Close' prices
            period: RSI period (default 14)
            
        Returns:
            Series with RSI values
        """
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on RSI.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with 'signal', 'rsi', and 'position' columns
        """
        self.validate_data(data)
        
        df = data.copy()
        period = self.params['period']
        overbought = self.params['overbought']
        oversold = self.params['oversold']
        
        # Calculate RSI
        df['rsi'] = self.calculate_rsi(df, period)
        
        # Initialize signal column
        df['signal'] = 0
        
        # Generate signals
        # Buy signal: RSI crosses above oversold from below
        df.loc[df['rsi'] < oversold, 'signal'] = 1
        
        # Sell signal: RSI crosses above overbought
        df.loc[df['rsi'] > overbought, 'signal'] = -1
        
        # Generate position (1 = long, 0 = no position, -1 = short)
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
