# Advanced Trading Bot - 10 Altcoins Strategy

A professional Python trading bot with RSI indicators, risk management, and automated buy/sell logic for trading 10 altcoins on Binance.

## Features

✅ **Fast Decision Making** - Analyzes 5-minute candles for quick entry/exit signals
✅ **RSI Indicators** - Buy when RSI < 30 (oversold), Sell when RSI > 70 (overbought)
✅ **Risk Management** - Stop loss, take profit, position sizing, fee awareness
✅ **Fee & Slippage Protection** - Accounts for Binance fees (0.1%) and slippage (0.5%)
✅ **Fake Breakout Detection** - Identifies and avoids fake breakouts
✅ **Trend Filter** - Only trades in appropriate market conditions
✅ **Cooldown Mechanism** - Prevents overtrading on same pair
✅ **Position Management** - Tracks entries, exits, P&L
✅ **Comprehensive Logging** - Detailed trade logs and account summaries

## Installation

### 1. Install Python 3.9+
```bash
python --version
```

### 2. Clone or create the bot directory
```bash
cd trading_bot
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Get Binance API Keys
1. Go to https://www.binance.com/en/account/api-management
2. Create new API key (enable spot trading)
3. Note: Do NOT enable withdraw or transfer permissions for security

### 5. Configure Environment Variables
```bash
cp .env.example .env
```

Edit `.env` and add your Binance credentials:
```
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret
INITIAL_BALANCE=27
```

## Trading Parameters

### Risk Management
- **STOP_LOSS_PERCENT**: 3% - Automatically sells if price drops 3%
- **TAKE_PROFIT_PERCENT**: 8% - Automatically sells if price rises 8%
- **MAX_POSITION_SIZE**: 0.95 - Risk 95% of balance per trade
- **MAX_OPEN_POSITIONS**: 3 - Maximum 3 concurrent trades

### Technical Indicators
- **RSI_PERIOD**: 14 - Standard RSI period
- **RSI_OVERSOLD**: 30 - Buy signal threshold
- **RSI_OVERBOUGHT**: 70 - Sell signal threshold

### Protection
- **COOLDOWN_MINUTES**: 5 - Wait 5 minutes between trades on same pair
- **TREND_FILTER_ENABLED**: True - Only trade in uptrends/sideways
- **USE_STOP_LOSS**: True - Enable stop loss protection

### Altcoins Traded
1. ETH (Ethereum)
2. ADA (Cardano)
3. DOGE (Dogecoin)
4. XRP (Ripple)
5. LINK (Chainlink)
6. LTC (Litecoin)
7. MATIC (Polygon)
8. AVAX (Avalanche)
9. SOL (Solana)
10. UNI (Uniswap)

## Usage

### Testing with Paper Trading (Recommended First)

Set `TESTNET = True` in `config.py` to test without real money.

### Run the Bot
```bash
python trading_bot.py
```

The bot will:
1. Connect to Binance API
2. Check 10 altcoins every 60 seconds
3. Log all trades and decisions to `logs/`
4. Display account summary after each cycle

### Monitor Trading
Check the log file:
```bash
tail -f logs/trading_bot_*.log
```

## Trading Logic

### BUY Conditions (ALL must be met)
1. RSI < 30 (oversold)
2. No existing position in that pair
3. Less than 3 open positions
4. Not in 5-minute cooldown
5. Trend is uptrend or sideways (not downtrend)
6. No fake breakout detected

### SELL Conditions (ANY triggered)
1. Stop loss hit (price down 3%)
2. Take profit hit (price up 8%)
3. RSI > 70 (overbought)

## File Structure

```
trading_bot/
├── config.py              # Configuration and API keys
├── trading_bot.py         # Main bot logic
├── binance_client.py      # Binance API wrapper
├── indicators.py          # Technical indicators (RSI, SMA, EMA, ATR)
├── position_manager.py    # Position tracking and risk management
├── logger.py              # Logging configuration
├── requirements.txt       # Python dependencies
├── .env                   # API credentials (git-ignored)
├── .env.example          # Example env file
├── positions.json        # Open positions tracking
└── logs/                 # Trade logs directory
```

## Fee Structure (Binance Spot)

- **Maker Fee**: 0.1%
- **Taker Fee**: 0.1%
- **Bot accounts for both** in position sizing calculations

## Important Notes

⚠️ **WARNING**: 
- This is NOT guaranteed to make 99% profit or 100% profit
- Markets are unpredictable - losses are possible
- Start with small amounts (like $27) to test
- Only risk money you can afford to lose
- Paper trading is recommended before live trading

✅ **Best Practices**:
- Test with testnet first
- Start with $27 for low risk
- Monitor logs regularly
- Have stop losses enabled
- Don't turn off risk management features
- Check logs for errors daily

## Troubleshooting

**Issue**: "BinanceAPIException: Invalid API key"
- Solution: Double-check API key and secret in `.env`

**Issue**: "Insufficient balance"
- Solution: Check USDT balance on Binance
- Bot needs enough for buy + fees

**Issue**: "No orders being placed"
- Solution: Check logs, verify API permissions, check cooldown

**Issue**: "ConnectionError"
- Solution: Check internet connection, Binance server status

## Performance Monitoring

The bot logs:
- Entry/exit prices and reasons
- P&L for each trade
- RSI values
- Account balance
- Open positions

Review `logs/` directory daily for performance analysis.

## Advanced Configuration

Edit `config.py` to customize:
- RSI thresholds
- Stop loss/take profit percentages
- Position sizes
- Trading pairs
- Update intervals

## API Rate Limits

- Binance allows 1200 requests per minute (spot trading)
- Bot uses ~20 requests per cycle
- Safe with 60-second cycle interval

## Support & Updates

- Check logs for detailed trading decisions
- Adjust parameters based on market conditions
- Monitor account regularly

---

**Remember**: This is a professional tool, but no trading bot is perfect. Use proper risk management at all times.
