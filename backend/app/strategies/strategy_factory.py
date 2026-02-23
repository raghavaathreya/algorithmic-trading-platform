from typing import Dict
from .base_strategy import BaseStrategy
from .rsi_strategy import RSIStrategy
from .macd_strategy import MACDStrategy
from .bollinger_bands_strategy import BollingerBandsStrategy
from .mean_reversion_strategy import MeanReversionStrategy


class StrategyFactory:
    """
    Factory class to create strategy instances.
    """
    
    _strategies = {
        'rsi': RSIStrategy,
        'macd': MACDStrategy,
        'bollinger_bands': BollingerBandsStrategy,
        'mean_reversion': MeanReversionStrategy
    }
    
    @classmethod
    def create_strategy(cls, strategy_name: str, params: Dict = None) -> BaseStrategy:
        """
        Create a strategy instance by name.
        
        Args:
            strategy_name: Name of the strategy
            params: Strategy parameters
            
        Returns:
            Strategy instance
            
        Raises:
            ValueError: If strategy name is not found
        """
        strategy_name = strategy_name.lower()
        
        if strategy_name not in cls._strategies:
            available = ', '.join(cls._strategies.keys())
            raise ValueError(f"Unknown strategy: {strategy_name}. Available: {available}")
        
        return cls._strategies[strategy_name](params)
    
    @classmethod
    def get_available_strategies(cls) -> list:
        """Get list of available strategy names."""
        return list(cls._strategies.keys())
    
    @classmethod
    def get_strategy_info(cls, strategy_name: str) -> Dict:
        """
        Get information about a strategy.
        
        Args:
            strategy_name: Name of the strategy
            
        Returns:
            Dictionary with strategy information
        """
        strategy_name = strategy_name.lower()
        
        if strategy_name not in cls._strategies:
            raise ValueError(f"Unknown strategy: {strategy_name}")
        
        strategy_class = cls._strategies[strategy_name]
        instance = strategy_class()
        
        return {
            'name': strategy_name,
            'class_name': strategy_class.__name__,
            'description': strategy_class.__doc__.strip() if strategy_class.__doc__ else '',
            'default_params': instance.get_params()
        }
