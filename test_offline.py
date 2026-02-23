#!/usr/bin/env python3
"""
Offline test script using mock data
"""
import sys
sys.path.insert(0, '/home/claude/algorithmic-trading-platform/backend')

from app.strategies.strategy_factory import StrategyFactory
from app.backtesting.backtest_engine import BacktestEngine
from app.utils.mock_data import generate_mock_stock_data, get_mock_current_price

def test_backtest_offline():
    print("🚀 Testing Algorithmic Trading Platform (Offline Mode)\n")
    
    # Test 1: Strategy Factory
    print("✓ Testing Strategy Factory...")
    strategies = StrategyFactory.get_available_strategies()
    print(f"  Available strategies: {strategies}")
    
    # Test 2: Mock Data Generation
    print("\n✓ Generating Mock Data...")
    data = generate_mock_stock_data('AAPL', days=252, start_price=150)
    print(f"  ✓ Generated {len(data)} data points")
    print(f"  Date range: {data['Date'].min()} to {data['Date'].max()}")
    print(f"  Price range: ${data['Close'].min():.2f} - ${data['Close'].max():.2f}")
    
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
        
        # Show RSI stats
        rsi_mean = data_with_signals['rsi'].mean()
        rsi_max = data_with_signals['rsi'].max()
        rsi_min = data_with_signals['rsi'].min()
        print(f"  RSI range: {rsi_min:.2f} - {rsi_max:.2f} (mean: {rsi_mean:.2f})")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 4: Backtest Engine with RSI
    print("\n✓ Testing Backtest Engine with RSI...")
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
        print(f"  Profit Factor: {results['metrics']['profit_factor']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 5: MACD Strategy
    print("\n✓ Testing MACD Strategy...")
    try:
        macd_strategy = StrategyFactory.create_strategy('macd')
        data_with_macd = macd_strategy.generate_signals(data)
        
        buy_signals = (data_with_macd['signal'] == 1).sum()
        sell_signals = (data_with_macd['signal'] == -1).sum()
        print(f"  Buy signals: {buy_signals}, Sell signals: {sell_signals}")
        
        results_macd = engine.run_backtest(data_with_macd, 'macd')
        print(f"  MACD Return: {results_macd['total_return_pct']:.2f}%")
        print(f"  Total Trades: {results_macd['metrics']['total_trades']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 6: Bollinger Bands Strategy
    print("\n✓ Testing Bollinger Bands Strategy...")
    try:
        bb_strategy = StrategyFactory.create_strategy('bollinger_bands')
        data_with_bb = bb_strategy.generate_signals(data)
        
        buy_signals = (data_with_bb['signal'] == 1).sum()
        sell_signals = (data_with_bb['signal'] == -1).sum()
        print(f"  Buy signals: {buy_signals}, Sell signals: {sell_signals}")
        
        results_bb = engine.run_backtest(data_with_bb, 'bollinger_bands')
        print(f"  Bollinger Bands Return: {results_bb['total_return_pct']:.2f}%")
        print(f"  Total Trades: {results_bb['metrics']['total_trades']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 7: Mean Reversion Strategy
    print("\n✓ Testing Mean Reversion Strategy...")
    try:
        mr_strategy = StrategyFactory.create_strategy('mean_reversion')
        data_with_mr = mr_strategy.generate_signals(data)
        
        buy_signals = (data_with_mr['signal'] == 1).sum()
        sell_signals = (data_with_mr['signal'] == -1).sum()
        print(f"  Buy signals: {buy_signals}, Sell signals: {sell_signals}")
        
        results_mr = engine.run_backtest(data_with_mr, 'mean_reversion')
        print(f"  Mean Reversion Return: {results_mr['total_return_pct']:.2f}%")
        print(f"  Total Trades: {results_mr['metrics']['total_trades']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 8: Mock Current Price
    print("\n✓ Testing Mock Current Price...")
    try:
        current = get_mock_current_price('AAPL')
        print(f"  Mock AAPL Price: ${current['current_price']}")
        print(f"  Company: {current['company_name']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False
    
    # Summary
    print("\n" + "="*60)
    print("📊 Strategy Performance Comparison (1 Year)")
    print("="*60)
    print(f"{'Strategy':<20} {'Return %':<15} {'Trades':<10} {'Win Rate':<10}")
    print("-"*60)
    print(f"{'RSI':<20} {results['total_return_pct']:>13.2f}% {results['metrics']['total_trades']:>8} {results['metrics']['win_rate']:>8.2f}%")
    print(f"{'MACD':<20} {results_macd['total_return_pct']:>13.2f}% {results_macd['metrics']['total_trades']:>8} {results_macd['metrics']['win_rate']:>8.2f}%")
    print(f"{'Bollinger Bands':<20} {results_bb['total_return_pct']:>13.2f}% {results_bb['metrics']['total_trades']:>8} {results_bb['metrics']['win_rate']:>8.2f}%")
    print(f"{'Mean Reversion':<20} {results_mr['total_return_pct']:>13.2f}% {results_mr['metrics']['total_trades']:>8} {results_mr['metrics']['win_rate']:>8.2f}%")
    print("="*60)
    
    print("\n✅ All tests passed! Backend is working correctly.")
    
    return True

if __name__ == '__main__':
    success = test_backtest_offline()
    sys.exit(0 if success else 1)
