import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy


class MeanReversionStrategy(BaseStrategy):
    """
    Mean Reversion Strategy
    
    Buy when price deviates significantly below moving average (oversold)
    Sell when price deviates significantly above moving average (overbought)
    Uses Z-score to measure deviation
    """
    
    def __init__(self, params: dict = None):
        default_params = {
            'period': 20,
            'entry_threshold': 2.0,  # Z-score threshold for entry
            'exit_threshold': 0.5    # Z-score threshold for exit
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def calculate_zscore(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculate Z-score (number of standard deviations from mean).
        
        Args:
            data: DataFrame with 'Close' prices
            
        Returns:
            Series with Z-score values
        """
        period = self.params['period']
        
        # Calculate moving average and standard deviation
        ma = data['Close'].rolling(window=period).mean()
        std = data['Close'].rolling(window=period).std()
        
        # Calculate Z-score
        zscore = (data['Close'] - ma) / std
        
        return zscore, ma
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on Mean Reversion.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with 'signal', 'zscore', 'ma', and 'position' columns
        """
        self.validate_data(data)
        
        df = data.copy()
        entry_threshold = self.params['entry_threshold']
        exit_threshold = self.params['exit_threshold']
        
        # Calculate Z-score and moving average
        df['zscore'], df['ma'] = self.calculate_zscore(df)
        
        # Calculate distance from mean as percentage
        df['deviation_pct'] = ((df['Close'] - df['ma']) / df['ma']) * 100
        
        # Initialize signal column
        df['signal'] = 0
        
        # Buy signal: Price significantly below mean (oversold)
        buy_condition = df['zscore'] < -entry_threshold
        df.loc[buy_condition, 'signal'] = 1
        
        # Sell signal: Price significantly above mean (overbought)
        sell_condition = df['zscore'] > entry_threshold
        df.loc[sell_condition, 'signal'] = -1
        
        # Exit long position when price reverts to mean
        exit_long = (df['zscore'] > -exit_threshold) & (df['zscore'].shift(1) <= -exit_threshold)
        df.loc[exit_long, 'signal'] = -1
        
        # Exit short position when price reverts to mean
        exit_short = (df['zscore'] < exit_threshold) & (df['zscore'].shift(1) >= exit_threshold)
        df.loc[exit_short, 'signal'] = 1
        
        # Generate position with more sophisticated logic
        df['position'] = 0
        position_type = 0  # 0: no position, 1: long, -1: short
        
        for i in range(1, len(df)):
            current_signal = df['signal'].iloc[i]
            current_zscore = df['zscore'].iloc[i]
            
            # Entry signals
            if current_signal == 1 and position_type == 0:
                # Enter long position
                df.loc[df.index[i], 'position'] = 1
                position_type = 1
            elif current_signal == -1 and position_type == 0:
                # Enter short position
                df.loc[df.index[i], 'position'] = -1
                position_type = -1
            
            # Exit signals
            elif position_type == 1:
                if current_zscore > -exit_threshold or current_signal == -1:
                    # Exit long position
                    df.loc[df.index[i], 'position'] = 0
                    position_type = 0
                else:
                    # Maintain long position
                    df.loc[df.index[i], 'position'] = 1
            
            elif position_type == -1:
                if current_zscore < exit_threshold or current_signal == 1:
                    # Exit short position
                    df.loc[df.index[i], 'position'] = 0
                    position_type = 0
                else:
                    # Maintain short position
                    df.loc[df.index[i], 'position'] = -1
        
        return df
