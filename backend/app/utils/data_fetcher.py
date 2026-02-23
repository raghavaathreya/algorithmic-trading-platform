import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
from .mock_data import generate_mock_stock_data, get_mock_current_price


class DataFetcher:
    """
    Utility class to fetch historical and real-time stock data.
    """
    
    @staticmethod
    def get_historical_data(
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        period: str = '1y'
    ) -> pd.DataFrame:
        """
        Fetch historical stock data from Yahoo Finance.
        Falls back to mock data if network fails.
        
        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            period: Time period if dates not provided ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max')
            
        Returns:
            DataFrame with OHLCV data
        """
        try:
            stock = yf.Ticker(ticker)
            
            if start_date and end_date:
                data = stock.history(start=start_date, end=end_date)
            else:
                data = stock.history(period=period)
            
            if data.empty:
                raise ValueError(f"No data found for ticker {ticker}")
            
            # Reset index to have Date as a column
            data.reset_index(inplace=True)
            
            # Ensure we have the required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_cols if col not in data.columns]
            
            if missing_cols:
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            return data
            
        except Exception as e:
            # Fallback to mock data if real data fetch fails
            print(f"Warning: Using mock data for {ticker} - {str(e)}")
            
            # Convert period to number of days
            period_days = {
                '1d': 1, '5d': 5, '1mo': 30, '3mo': 90,
                '6mo': 180, '1y': 252, '2y': 504, '5y': 1260
            }
            days = period_days.get(period, 252)
            
            return generate_mock_stock_data(ticker, days=days)
    
    @staticmethod
    def get_current_price(ticker: str) -> dict:
        """
        Get current/latest price and info for a ticker.
        Falls back to mock data if network fails.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dictionary with current price information
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Get the most recent price data
            hist = stock.history(period='1d')
            
            if hist.empty:
                raise ValueError(f"No current data available for {ticker}")
            
            current_price = hist['Close'].iloc[-1]
            
            return {
                'ticker': ticker,
                'current_price': round(current_price, 2),
                'open': round(hist['Open'].iloc[-1], 2),
                'high': round(hist['High'].iloc[-1], 2),
                'low': round(hist['Low'].iloc[-1], 2),
                'volume': int(hist['Volume'].iloc[-1]),
                'company_name': info.get('longName', ticker),
                'currency': info.get('currency', 'USD'),
                'market_cap': info.get('marketCap', 'N/A'),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            # Fallback to mock data
            print(f"Warning: Using mock price data for {ticker} - {str(e)}")
            return get_mock_current_price(ticker)
    
    @staticmethod
    def get_multiple_tickers(tickers: list, period: str = '1y') -> dict:
        """
        Fetch data for multiple tickers.
        
        Args:
            tickers: List of ticker symbols
            period: Time period for historical data
            
        Returns:
            Dictionary with ticker as key and DataFrame as value
        """
        results = {}
        
        for ticker in tickers:
            try:
                data = DataFetcher.get_historical_data(ticker, period=period)
                results[ticker] = data
            except Exception as e:
                print(f"Warning: Could not fetch data for {ticker}: {str(e)}")
                results[ticker] = None
        
        return results
    
    @staticmethod
    def validate_ticker(ticker: str) -> bool:
        """
        Validate if a ticker symbol exists.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            True if ticker is valid, False otherwise
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Check if we got valid info
            if 'regularMarketPrice' in info or 'currentPrice' in info:
                return True
            return False
            
        except:
            return False