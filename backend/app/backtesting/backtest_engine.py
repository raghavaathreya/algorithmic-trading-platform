import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime


class BacktestEngine:
    """
    Backtesting engine to evaluate trading strategies.
    """
    
    def __init__(self, initial_capital: float = 10000, commission: float = 0.001):
        """
        Initialize backtesting engine.
        
        Args:
            initial_capital: Starting capital in dollars
            commission: Commission rate per trade (default 0.1%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.trades = []
        self.equity_curve = []
    
    def run_backtest(self, data: pd.DataFrame, strategy_name: str) -> Dict:
        """
        Run backtest on historical data with strategy signals.
        
        Args:
            data: DataFrame with OHLCV data and signals from strategy
            strategy_name: Name of the strategy being tested
            
        Returns:
            Dictionary with backtest results and performance metrics
        """
        if 'position' not in data.columns:
            raise ValueError("Data must contain 'position' column from strategy")
        
        df = data.copy()
        
        # Initialize tracking variables
        capital = self.initial_capital
        position_size = 0
        entry_price = 0
        trades = []
        equity_curve = [capital]
        
        # Track daily portfolio value
        for i in range(len(df)):
            row = df.iloc[i]
            date = df.index[i]
            
            # Check for position changes
            current_position = row['position']
            
            # Entry signal (buy)
            if current_position == 1 and position_size == 0:
                entry_price = row['Close']
                # Calculate position size (buy as much as possible)
                position_size = (capital * (1 - self.commission)) / entry_price
                capital = 0
                
                trades.append({
                    'entry_date': date,
                    'entry_price': entry_price,
                    'type': 'LONG',
                    'position_size': position_size
                })
            
            # Exit signal (sell)
            elif current_position <= 0 and position_size > 0:
                exit_price = row['Close']
                # Calculate profit/loss
                gross_profit = position_size * exit_price
                net_profit = gross_profit * (1 - self.commission)
                capital = net_profit
                
                # Update last trade
                if trades:
                    trades[-1].update({
                        'exit_date': date,
                        'exit_price': exit_price,
                        'profit': net_profit - (position_size * entry_price),
                        'return_pct': ((exit_price - entry_price) / entry_price) * 100
                    })
                
                position_size = 0
                entry_price = 0
            
            # Calculate current equity
            if position_size > 0:
                current_equity = position_size * row['Close'] * (1 - self.commission)
            else:
                current_equity = capital
            
            equity_curve.append(current_equity)
        
        # Close any open positions at the end
        if position_size > 0:
            final_price = df.iloc[-1]['Close']
            final_value = position_size * final_price * (1 - self.commission)
            capital = final_value
            
            if trades:
                trades[-1].update({
                    'exit_date': df.index[-1],
                    'exit_price': final_price,
                    'profit': final_value - (position_size * entry_price),
                    'return_pct': ((final_price - entry_price) / entry_price) * 100
                })
        
        # Store results
        self.trades = trades
        self.equity_curve = equity_curve
        
        # Calculate performance metrics
        metrics = self.calculate_metrics(df, trades, equity_curve)
        
        return {
            'strategy': strategy_name,
            'initial_capital': self.initial_capital,
            'final_capital': capital,
            'total_return': capital - self.initial_capital,
            'total_return_pct': ((capital - self.initial_capital) / self.initial_capital) * 100,
            'trades': trades,
            'equity_curve': equity_curve,
            'metrics': metrics
        }
    
    def calculate_metrics(self, data: pd.DataFrame, trades: List[Dict], 
                         equity_curve: List[float]) -> Dict:
        """
        Calculate performance metrics.
        
        Args:
            data: Historical price data
            trades: List of executed trades
            equity_curve: Portfolio value over time
            
        Returns:
            Dictionary of performance metrics
        """
        if not trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'max_drawdown': 0,
                'max_drawdown_pct': 0,
                'sharpe_ratio': 0,
                'sortino_ratio': 0
            }
        
        # Completed trades (those with exit_price)
        completed_trades = [t for t in trades if 'exit_price' in t]
        
        if not completed_trades:
            return {
                'total_trades': len(trades),
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'max_drawdown': 0,
                'max_drawdown_pct': 0,
                'sharpe_ratio': 0,
                'sortino_ratio': 0
            }
        
        # Trade statistics
        profits = [t['profit'] for t in completed_trades]
        winning_trades = [p for p in profits if p > 0]
        losing_trades = [p for p in profits if p < 0]
        
        total_trades = len(completed_trades)
        num_wins = len(winning_trades)
        num_losses = len(losing_trades)
        win_rate = (num_wins / total_trades * 100) if total_trades > 0 else 0
        
        avg_win = np.mean(winning_trades) if winning_trades else 0
        avg_loss = np.mean(losing_trades) if losing_trades else 0
        
        total_wins = sum(winning_trades) if winning_trades else 0
        total_losses = abs(sum(losing_trades)) if losing_trades else 0
        profit_factor = (total_wins / total_losses) if total_losses > 0 else 0
        
        # Drawdown calculation
        equity_series = pd.Series(equity_curve)
        running_max = equity_series.expanding().max()
        drawdown = equity_series - running_max
        max_drawdown = drawdown.min()
        max_drawdown_pct = (max_drawdown / running_max[drawdown.idxmin()] * 100) if len(running_max) > 0 else 0
        
        # Returns calculation
        returns = equity_series.pct_change().dropna()
        
        # Sharpe Ratio (assuming 252 trading days, 0% risk-free rate)
        if len(returns) > 0 and returns.std() > 0:
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252)
        else:
            sharpe_ratio = 0
        
        # Sortino Ratio (using downside deviation)
        downside_returns = returns[returns < 0]
        if len(downside_returns) > 0 and downside_returns.std() > 0:
            sortino_ratio = (returns.mean() / downside_returns.std()) * np.sqrt(252)
        else:
            sortino_ratio = 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': num_wins,
            'losing_trades': num_losses,
            'win_rate': round(win_rate, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'max_drawdown': round(max_drawdown, 2),
            'max_drawdown_pct': round(max_drawdown_pct, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'sortino_ratio': round(sortino_ratio, 2),
            'total_profit': round(sum(profits), 2),
            'best_trade': round(max(profits), 2) if profits else 0,
            'worst_trade': round(min(profits), 2) if profits else 0
        }
