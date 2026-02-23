import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_mock_stock_data(ticker='AAPL', days=252, start_price=150):
    """
    Generate realistic mock stock data for testing.
    
    Args:
        ticker: Stock symbol
        days: Number of days of data
        start_price: Starting price
    
    Returns:
        DataFrame with OHLCV data
    """
    np.random.seed(42)  # For reproducibility
    
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    
    # Generate price data with some realistic movement
    returns = np.random.normal(0.0005, 0.02, days)  # Mean return 0.05%, std 2%
    prices = start_price * np.exp(np.cumsum(returns))
    
    data = []
    for i, date in enumerate(dates):
        price = prices[i]
        
        # Add some intraday volatility
        daily_volatility = price * 0.02
        high = price + abs(np.random.normal(0, daily_volatility))
        low = price - abs(np.random.normal(0, daily_volatility))
        open_price = price + np.random.normal(0, daily_volatility / 2)
        
        # Ensure OHLC relationships are valid
        high = max(high, price, open_price, low)
        low = min(low, price, open_price, high)
        
        volume = int(np.random.normal(100000000, 20000000))
        volume = max(volume, 10000000)  # Minimum volume
        
        data.append({
            'Date': date,
            'Open': round(open_price, 2),
            'High': round(high, 2),
            'Low': round(low, 2),
            'Close': round(price, 2),
            'Volume': volume
        })
    
    df = pd.DataFrame(data)
    return df

def get_mock_current_price(ticker='AAPL'):
    """Generate mock current price data."""
    mock_data = generate_mock_stock_data(ticker, days=1)
    latest = mock_data.iloc[-1]
    
    return {
        'ticker': ticker,
        'current_price': round(latest['Close'], 2),
        'open': round(latest['Open'], 2),
        'high': round(latest['High'], 2),
        'low': round(latest['Low'], 2),
        'volume': int(latest['Volume']),
        'company_name': f'{ticker} Inc.',
        'currency': 'USD',
        'market_cap': 3000000000000,
        'timestamp': datetime.now().isoformat()
    }

if __name__ == '__main__':
    # Test the mock data generator
    print("Generating mock stock data...")
    data = generate_mock_stock_data('AAPL', days=252)
    print(f"\nGenerated {len(data)} days of data")
    print(f"\nFirst few rows:")
    print(data.head())
    print(f"\nLast few rows:")
    print(data.tail())
    print(f"\nData summary:")
    print(data.describe())
