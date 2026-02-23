from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import pandas as pd
from datetime import datetime
import asyncio
import json

from app.strategies.strategy_factory import StrategyFactory
from app.backtesting.backtest_engine import BacktestEngine
from app.utils.data_fetcher import DataFetcher

# Initialize FastAPI app
app = FastAPI(
    title="Algorithmic Trading Platform API",
    description="Backend API for backtesting and live trading strategies",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class BacktestRequest(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    strategy: str = Field(..., description="Strategy name (rsi, macd, bollinger_bands, mean_reversion)")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
    period: str = Field("1y", description="Time period if dates not provided")
    initial_capital: float = Field(10000, description="Initial capital")
    strategy_params: Optional[Dict] = Field(None, description="Strategy parameters")

class LiveDataRequest(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")

class MultiTickerRequest(BaseModel):
    tickers: List[str] = Field(..., description="List of ticker symbols")
    period: str = Field("1y", description="Time period")

class StrategySignalRequest(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    strategy: str = Field(..., description="Strategy name")
    period: str = Field("1mo", description="Time period for analysis")
    strategy_params: Optional[Dict] = Field(None, description="Strategy parameters")


# WebSocket connection manager for live data
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Algorithmic Trading Platform API",
        "version": "1.0.0",
        "endpoints": {
            "strategies": "/api/strategies",
            "backtest": "/api/backtest",
            "live_price": "/api/live-price/{ticker}",
            "current_signal": "/api/signal",
            "websocket": "/ws/live/{ticker}"
        }
    }

@app.get("/api/strategies")
async def get_strategies():
    """Get list of available trading strategies."""
    strategies = StrategyFactory.get_available_strategies()
    
    strategy_info = []
    for strategy_name in strategies:
        info = StrategyFactory.get_strategy_info(strategy_name)
        strategy_info.append(info)
    
    return {
        "strategies": strategy_info,
        "count": len(strategy_info)
    }

@app.post("/api/backtest")
async def run_backtest(request: BacktestRequest):
    """
    Run a backtest on historical data with specified strategy.
    """
    try:
        # Fetch historical data
        if request.start_date and request.end_date:
            data = DataFetcher.get_historical_data(
                request.ticker,
                start_date=request.start_date,
                end_date=request.end_date
            )
        else:
            data = DataFetcher.get_historical_data(
                request.ticker,
                period=request.period
            )
        
        # Create strategy instance
        strategy = StrategyFactory.create_strategy(
            request.strategy,
            params=request.strategy_params
        )
        
        # Generate signals
        data_with_signals = strategy.generate_signals(data)
        
        # Run backtest
        backtest_engine = BacktestEngine(
            initial_capital=request.initial_capital,
            commission=0.001
        )
        
        results = backtest_engine.run_backtest(data_with_signals, request.strategy)
        
        # Prepare response data
        # Convert equity curve to list of dicts with dates
        equity_data = []
        for i, equity in enumerate(results['equity_curve']):
            if i < len(data_with_signals):
                equity_data.append({
                    'date': data_with_signals.iloc[i]['Date'].isoformat() if i < len(data_with_signals) else None,
                    'equity': round(equity, 2)
                })
        
        # Add price and indicator data
        chart_data = []
        for idx, row in data_with_signals.iterrows():
            point = {
                'date': row['Date'].isoformat(),
                'open': round(row['Open'], 2),
                'high': round(row['High'], 2),
                'low': round(row['Low'], 2),
                'close': round(row['Close'], 2),
                'volume': int(row['Volume']),
                'signal': int(row['signal']) if 'signal' in row else 0,
                'position': int(row['position']) if 'position' in row else 0
            }
            
            # Add strategy-specific indicators
            if request.strategy == 'rsi' and 'rsi' in row:
                point['rsi'] = round(row['rsi'], 2) if pd.notna(row['rsi']) else None
            elif request.strategy == 'macd':
                if 'macd' in row:
                    point['macd'] = round(row['macd'], 2) if pd.notna(row['macd']) else None
                if 'macd_signal' in row:
                    point['macd_signal'] = round(row['macd_signal'], 2) if pd.notna(row['macd_signal']) else None
                if 'macd_histogram' in row:
                    point['macd_histogram'] = round(row['macd_histogram'], 2) if pd.notna(row['macd_histogram']) else None
            elif request.strategy == 'bollinger_bands':
                if 'bb_upper' in row:
                    point['bb_upper'] = round(row['bb_upper'], 2) if pd.notna(row['bb_upper']) else None
                if 'bb_middle' in row:
                    point['bb_middle'] = round(row['bb_middle'], 2) if pd.notna(row['bb_middle']) else None
                if 'bb_lower' in row:
                    point['bb_lower'] = round(row['bb_lower'], 2) if pd.notna(row['bb_lower']) else None
            elif request.strategy == 'mean_reversion':
                if 'zscore' in row:
                    point['zscore'] = round(row['zscore'], 2) if pd.notna(row['zscore']) else None
                if 'ma' in row:
                    point['ma'] = round(row['ma'], 2) if pd.notna(row['ma']) else None
            
            chart_data.append(point)
        
        return {
            "success": True,
            "ticker": request.ticker,
            "strategy": request.strategy,
            "period": f"{request.start_date} to {request.end_date}" if request.start_date else request.period,
            "initial_capital": results['initial_capital'],
            "final_capital": round(results['final_capital'], 2),
            "total_return": round(results['total_return'], 2),
            "total_return_pct": round(results['total_return_pct'], 2),
            "metrics": results['metrics'],
            "trades": results['trades'],
            "equity_curve": equity_data,
            "chart_data": chart_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/live-price/{ticker}")
async def get_live_price(ticker: str):
    """
    Get current price and information for a ticker.
    """
    try:
        price_data = DataFetcher.get_current_price(ticker)
        return {
            "success": True,
            "data": price_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/signal")
async def get_current_signal(request: StrategySignalRequest):
    """
    Get current trading signal for a ticker based on strategy.
    """
    try:
        # Fetch recent data
        data = DataFetcher.get_historical_data(
            request.ticker,
            period=request.period
        )
        
        # Create strategy and generate signals
        strategy = StrategyFactory.create_strategy(
            request.strategy,
            params=request.strategy_params
        )
        
        data_with_signals = strategy.generate_signals(data)
        
        # Get the most recent signal
        latest = data_with_signals.iloc[-1]
        
        signal_map = {
            1: "BUY",
            -1: "SELL",
            0: "HOLD"
        }
        
        response = {
            "success": True,
            "ticker": request.ticker,
            "strategy": request.strategy,
            "current_price": round(latest['Close'], 2),
            "signal": signal_map.get(int(latest['signal']), "HOLD"),
            "position": int(latest['position']),
            "timestamp": latest['Date'].isoformat()
        }
        
        # Add strategy-specific data
        if request.strategy == 'rsi' and 'rsi' in latest:
            response['rsi'] = round(latest['rsi'], 2) if pd.notna(latest['rsi']) else None
        elif request.strategy == 'macd':
            if 'macd' in latest:
                response['macd'] = round(latest['macd'], 2) if pd.notna(latest['macd']) else None
            if 'macd_signal' in latest:
                response['macd_signal'] = round(latest['macd_signal'], 2) if pd.notna(latest['macd_signal']) else None
        elif request.strategy == 'bollinger_bands':
            if 'bb_upper' in latest:
                response['bb_upper'] = round(latest['bb_upper'], 2) if pd.notna(latest['bb_upper']) else None
            if 'bb_middle' in latest:
                response['bb_middle'] = round(latest['bb_middle'], 2) if pd.notna(latest['bb_middle']) else None
            if 'bb_lower' in latest:
                response['bb_lower'] = round(latest['bb_lower'], 2) if pd.notna(latest['bb_lower']) else None
        elif request.strategy == 'mean_reversion':
            if 'zscore' in latest:
                response['zscore'] = round(latest['zscore'], 2) if pd.notna(latest['zscore']) else None
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/live/{ticker}")
async def websocket_live_data(websocket: WebSocket, ticker: str):
    """
    WebSocket endpoint for real-time price updates.
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Fetch current price
            try:
                price_data = DataFetcher.get_current_price(ticker)
                await websocket.send_json({
                    "type": "price_update",
                    "data": price_data
                })
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
            
            # Wait 5 seconds before next update
            await asyncio.sleep(5)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
