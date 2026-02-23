#!/usr/bin/env python3
"""
Test script to verify the backtesting engine works correctly
"""
import sys
sys.path.insert(0, '/home/claude/algorithmic-trading-platform/backend')

from app.strategies.strategy_factory import StrategyFactory
from app.backtesting.backtest_engine import BacktestEngine
from app.utils.data_fetcher import DataFetcher

def test_backtest():
    print("🚀 Testing Algorithmic Trading Platform Backend\n")
    
    # Test 1: Strategy Factory
    print("✓ Testing Strategy Factory...")
    strategies = StrategyFactory.get_available_strategies()
    print(f"  Available strategies: {strategies}")
    
    # Test 2: Data Fetcher
    print("\n✓ Testing Data Fetcher...")
    print("  Fetching AAPL data for last 6 months...")
    try:
        data = DataFetcher.get_historical_data('AAPL', period='6mo')
        print(f"  ✓ Fetched {len(data)} data points")
        print(f"  Date range: {data['Date'].min()} to {data['Date'].max()}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    
    # Test 3: RSI Strategy
    print("\n✓ Testing RSI Strategy...")
    try:
        rsi_strategy = StrategyFactory.create_strategy('rsi')
        data_with_signals = rsi_strategy.generate_signals(data)
        print(f"  ✓ Generated signals for {len(data_with_signals)} data points")
        
        # Count signals
        buy_signals = (data_with_signals['signal'] == 1).sum()
        sell_signals = (data_with_signals['signal'] == -1).sum()
        print(f"  Buy signals: {buy_signals}, Sell signals: {sell_signals}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    
    # Test 4: Backtest Engine
    print("\n✓ Testing Backtest Engine...")
    try:
        engine = BacktestEngine(initial_capital=10000, commission=0.001)
        results = engine.run_backtest(data_with_signals, 'rsi')
        
        print(f"  Initial Capital: ${results['initial_capital']:,.2f}")
        print(f"  Final Capital: ${results['final_capital']:,.2f}")
        print(f"  Total Return: ${results['total_return']:,.2f} ({results['total_return_pct']:.2f}%)")
        print(f"  Total Trades: {results['metrics']['total_trades']}")
        print(f"  Win Rate: {results['metrics']['win_rate']}%")
        print(f"  Sharpe Ratio: {results['metrics']['sharpe_ratio']}")
        print(f"  Max Drawdown: {results['metrics']['max_drawdown_pct']:.2f}%")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    
    # Test 5: MACD Strategy
    print("\n✓ Testing MACD Strategy...")
    try:
        macd_strategy = StrategyFactory.create_strategy('macd')
        data_with_macd = macd_strategy.generate_signals(data)
        results_macd = engine.run_backtest(data_with_macd, 'macd')
        print(f"  MACD Return: {results_macd['total_return_pct']:.2f}%")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    
    # Test 6: Current Price
    print("\n✓ Testing Live Price Fetcher...")
    try:
        current = DataFetcher.get_current_price('AAPL')
        print(f"  Current AAPL Price: ${current['current_price']}")
        print(f"  Company: {current['company_name']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    
    print("\n" + "="*50)
    print("✅ All tests passed! Backend is working correctly.")
    print("="*50)
    
    return True

if __name__ == '__main__':
    success = test_backtest()
    sys.exit(0 if success else 1)
