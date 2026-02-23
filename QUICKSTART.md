# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Option 1: Docker (Recommended)

**Prerequisites:**
- Docker installed
- Docker Compose installed

**Steps:**

1. **Navigate to project directory**
```bash
cd algorithmic-trading-platform
```

2. **Start the application**
```bash
docker-compose up --build
```

3. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

4. **Stop the application**
```bash
docker-compose down
```

### Option 2: Local Development

**Prerequisites:**
- Python 3.11+
- Node.js 20+
- npm

**Backend Setup:**

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend Setup (in new terminal):**

```bash
cd frontend
npm install
npm run dev
```

Access at http://localhost:3000

## 📝 First Backtest

1. Open http://localhost:3000
2. Navigate to **Backtest** tab
3. Configuration:
   - Ticker: `AAPL`
   - Strategy: `RSI`
   - Period: `1 Year`
   - Initial Capital: `$10,000`
4. Click **Run Backtest**
5. View results!

## 🎯 Try Different Strategies

### RSI Strategy
- Best for: Identifying overbought/oversold conditions
- Parameters: Period (14), Overbought (70), Oversold (30)

### MACD Strategy  
- Best for: Trend following
- Parameters: Fast (12), Slow (26), Signal (9)

### Bollinger Bands
- Best for: Volatility-based trading
- Parameters: Period (20), Std Dev (2)

### Mean Reversion
- Best for: Trading range-bound stocks
- Parameters: Period (20), Entry Threshold (2.0)

## 📊 Live Trading Monitor

1. Navigate to **Live Trading** tab
2. Enter ticker (e.g., `TSLA`)
3. Select strategy (optional)
4. Click **Start Monitoring**
5. Watch real-time updates!

## 🔧 Customization

### Modify Strategy Parameters

Edit `backend/app/strategies/` files to adjust default parameters.

### Change UI Theme

Edit `frontend/tailwind.config.js` to customize colors.

### Add New Strategies

1. Create new strategy class in `backend/app/strategies/`
2. Inherit from `BaseStrategy`
3. Implement `generate_signals()` method
4. Register in `StrategyFactory`

## 🐛 Troubleshooting

**Backend won't start:**
- Check Python version: `python --version` (need 3.11+)
- Install dependencies: `pip install -r requirements.txt`

**Frontend won't start:**
- Check Node version: `node --version` (need 20+)
- Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`

**No data loading:**
- Yahoo Finance API might be rate-limited
- Try different ticker
- Check network connection

**Docker issues:**
- Clear Docker cache: `docker system prune -a`
- Rebuild: `docker-compose up --build --force-recreate`

## 📚 Next Steps

1. **Explore API Documentation**: http://localhost:8000/docs
2. **Read Full README**: See `README.md`
3. **Test Different Tickers**: Try TSLA, GOOGL, MSFT, NVDA
4. **Compare Strategies**: Run multiple backtests
5. **Customize Parameters**: Experiment with strategy settings

## 💡 Pro Tips

- Use longer time periods (2y, 5y) for more reliable backtests
- Compare multiple strategies on the same ticker
- Watch for high Sharpe Ratios (>1.0 is good)
- Be cautious of strategies with few trades (<10)
- Max Drawdown shows worst-case scenario

## 🎓 Learning Resources

- **Backtesting Basics**: Understanding historical performance
- **Technical Indicators**: RSI, MACD, Bollinger Bands
- **Risk Metrics**: Sharpe Ratio, Sortino Ratio, Max Drawdown
- **Portfolio Theory**: Diversification and correlation

## ⚠️ Important Notes

- This is for **educational purposes only**
- **Not financial advice**
- **Paper trading recommended** before real money
- Past performance ≠ future results
- Always do your own research

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the full README.md
3. Check Docker logs: `docker-compose logs`

---

Built with ❤️ by Raghavendra G V
