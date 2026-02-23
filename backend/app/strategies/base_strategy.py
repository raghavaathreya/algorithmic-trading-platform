from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, List, Tuple
import numpy as np


class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies.
    All strategies must implement the generate_signals method.
    """
    
    def __init__(self, params: Dict = None):
        """
        Initialize strategy with parameters.
        
        Args:
            params: Dictionary of strategy-specific parameters
        """
        self.params = params or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate buy/sell signals based on the strategy.
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with additional 'signal' column (1=buy, -1=sell, 0=hold)
        """
        pass
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """
        Validate that the input data has required columns.
        
        Args:
            data: DataFrame to validate
            
        Returns:
            True if valid, raises ValueError otherwise
        """
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing = [col for col in required_columns if col not in data.columns]
        
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        
        if data.empty:
            raise ValueError("Data is empty")
        
        return True
    
    def get_params(self) -> Dict:
        """Get strategy parameters."""
        return self.params
    
    def set_params(self, params: Dict):
        """Set strategy parameters."""
        self.params.update(params)
