# Algorithmic Trading Platform

A full-stack web application for backtesting trading strategies and monitoring live market data with real-time signals.

## 🚀 Features

### Backtesting Module
- **Multiple Trading Strategies**: RSI, MACD, Bollinger Bands, Mean Reversion
- **Performance Analytics**: Sharpe Ratio, Max Drawdown, Win Rate, Profit Factor
- **Interactive Charts**: Equity curve, price action with buy/sell signals
- **Trade History**: Detailed breakdown of all executed trades
- **Customizable Parameters**: Adjust initial capital and strategy parameters

### Live Trading Monitor
- **Real-time Price Data**: Live stock price updates via Yahoo Finance
- **Strategy Signals**: Current buy/sell/hold signals based on selected strategy
- **Live Charts**: Real-time price visualization
- **Multi-ticker Support**: Monitor any stock ticker

### Technical Features
- **Backend**: Python FastAPI with async support
- **Frontend**: Vue.js 3 with Composition API
- **Charting**: Chart.js for professional visualizations
- **Styling**: Tailwind CSS with dark trading theme
- **Deployment**: Docker & Docker Compose ready

## 📊 Trading Strategies

### 1. RSI (Relative Strength Index)
- Buy when RSI < 30 (oversold)
- Sell when RSI > 70 (overbought)
- Default period: 14 days

### 2. MACD (Moving Average Convergence Divergence)
- Buy when MACD crosses above signal line
- Sell when MACD crosses below signal line
- Fast: 12, Slow: 26, Signal: 9

### 3. Bollinger Bands
- Buy when price touches lower band
- Sell when price touches upper band
- Period: 20, Std Dev: 2

### 4. Mean Reversion
- Buy when price deviates significantly below moving average
- Sell when price deviates significantly above moving average
- Uses Z-score for deviation measurement

## 🛠️ Tech Stack

**Backend:**
- Python 3.11
- FastAPI
- yfinance (market data)
- pandas, numpy (data processing)
- uvicorn (ASGI server)

**Frontend:**
- Vue.js 3
- Vite
- Chart.js
- Tailwind CSS
- Axios

**DevOps:**
- Docker
- Docker Compose

## 📦 Installation & Setup

### Prerequisites
- Docker & Docker Compose
- Git

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd algorithmic-trading-platform
```

2. **Start the application**
```bash
docker-compose up --build
```

3. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Setup (Without Docker)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📖 Usage

### Running a Backtest

1. Navigate to the **Backtest** tab
2. Enter a stock ticker (e.g., AAPL, TSLA, GOOGL)
3. Select a trading strategy
4. Choose the time period
5. Set initial capital
6. Click "Run Backtest"
7. Analyze the results:
   - Performance metrics
   - Equity curve chart
   - Price chart with buy/sell signals
   - Trade history table

### Monitoring Live Prices

1. Navigate to the **Live Trading** tab
2. Enter a stock ticker
3. Select a strategy (optional)
4. Click "Start Monitoring"
5. View real-time:
   - Current price
   - OHLC data
   - Trading signal (if strategy selected)
   - Live price chart

## 🏗️ Project Structure

```
algorithmic-trading-platform/
├── backend/
│   ├── app/
│   │   ├── strategies/          # Trading strategy implementations
│   │   │   ├── base_strategy.py
│   │   │   ├── rsi_strategy.py
│   │   │   ├── macd_strategy.py
│   │   │   ├── bollinger_bands_strategy.py
│   │   │   └── mean_reversion_strategy.py
│   │   ├── backtesting/         # Backtesting engine
│   │   │   └── backtest_engine.py
│   │   ├── utils/               # Utilities
│   │   │   └── data_fetcher.py
│   │   └── main.py              # FastAPI application
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/          # Vue components
│   │   │   ├── EquityCurveChart.vue
│   │   │   ├── PriceChart.vue
│   │   │   ├── LivePriceChart.vue
│   │   │   └── TradesTable.vue
│   │   ├── views/               # Page components
│   │   │   ├── BacktestDashboard.vue
│   │   │   └── LiveTradingView.vue
│   │   ├── services/            # API services
│   │   │   └── api.js
│   │   ├── router/              # Vue Router
│   │   │   └── index.js
│   │   ├── assets/              # Styles
│   │   │   └── main.css
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
└── docker-compose.yml
```

## 🔌 API Endpoints

### GET /api/strategies
Get list of available trading strategies

### POST /api/backtest
Run a backtest with specified parameters
```json
{
  "ticker": "AAPL",
  "strategy": "rsi",
  "period": "1y",
  "initial_capital": 10000
}
```

### GET /api/live-price/{ticker}
Get current price for a ticker

### POST /api/signal
Get current trading signal
```json
{
  "ticker": "AAPL",
  "strategy": "macd",
  "period": "1mo"
}
```

### WebSocket /ws/live/{ticker}
Real-time price updates for a ticker

## 📈 Performance Metrics Explained

- **Total Return**: Absolute and percentage return on initial capital
- **Win Rate**: Percentage of profitable trades
- **Sharpe Ratio**: Risk-adjusted return (higher is better)
- **Max Drawdown**: Largest peak-to-trough decline
- **Profit Factor**: Ratio of gross profits to gross losses
- **Sortino Ratio**: Downside risk-adjusted return

## 🔮 Future Enhancements

- [ ] Machine Learning price prediction (LSTM)
- [ ] Portfolio optimization
- [ ] Multi-strategy comparison
- [ ] Real-time paper trading
- [ ] Advanced risk management
- [ ] Historical strategy optimization
- [ ] Export results to PDF/Excel
- [ ] User authentication
- [ ] Database for storing backtest results

## 👨‍💻 Author

**Raghavendra G V**
- Backend Software Engineer
- 2+ years experience
- Specializing in Python, Node.js, and Cloud Technologies

## 📝 License

This is a portfolio project for educational and demonstration purposes.

## 🤝 Contributing

This is a personal portfolio project, but suggestions and feedback are welcome!

## ⚠️ Disclaimer

This application is for educational and demonstration purposes only. It should not be used for actual trading decisions. Always consult with a financial advisor before making investment decisions.
