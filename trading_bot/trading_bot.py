"""
Main Trading Bot
Fast decision-making, RSI-based trading with risk management
"""
import time
from datetime import datetime
import config
from logger import setup_logger
from indicators import TechnicalIndicators
from binance_client import BinanceClientWrapper
from position_manager import PositionManager

logger = setup_logger(__name__)

class TradingBot:
    """Main trading bot class"""
    
    def __init__(self):
        """Initialize the trading bot"""
        self.client = BinanceClientWrapper()
        self.position_manager = PositionManager()
        self.indicators = TechnicalIndicators()
        self.wallet_balance = config.INITIAL_BALANCE
        
        logger.info("="*50)
        logger.info(f"Trading Bot Started")
        logger.info(f"Initial Balance: ${self.wallet_balance}")
        logger.info(f"Trading Pairs: {config.TRADING_PAIRS}")
        logger.info(f"RSI Oversold: {config.RSI_OVERSOLD}, Overbought: {config.RSI_OVERBOUGHT}")
        logger.info("="*50)
    
    def calculate_position_size(self, current_price, account_balance):
        """
        Calculate position size based on account balance
        
        Args:
            current_price: Current price of the asset
            account_balance: Available account balance
            
        Returns:
            Quantity to buy
        """
        # Use MAX_POSITION_SIZE% of available balance per trade
        position_value = account_balance * config.MAX_POSITION_SIZE / len(config.TRADING_PAIRS)
        
        # Account for fees (buy and potential sell fees)
        total_fees = config.BINANCE_TAKER_FEE * 2  # Buy and sell fees
        available_after_fees = position_value * (1 - total_fees)
        
        quantity = available_after_fees / current_price
        
        # Round down to avoid precision errors
        return round(quantity, 8)
    
    def should_buy(self, symbol, current_price, prices):
        """
        Determine if we should buy
        
        Args:
            symbol: Trading pair
            current_price: Current price
            prices: Recent price history
            
        Returns:
            True if buy signal triggered, False otherwise
        """
        if self.position_manager.get_position(symbol):
            return False  # Already have position
        
        if self.position_manager.count_open_positions() >= config.MAX_OPEN_POSITIONS:
            logger.warning(f"Max positions reached ({config.MAX_OPEN_POSITIONS})")
            return False  # Max positions reached
        
        if self.position_manager.is_in_cooldown(symbol, config.COOLDOWN_MINUTES):
            return False  # In cooldown
        
        # Calculate RSI
        rsi = self.indicators.calculate_rsi(prices, config.RSI_PERIOD)
        
        if rsi is None or rsi < config.RSI_OVERSOLD:
            return False
        
        # Trend filter: Only buy in uptrend or sideways (not downtrend)
        if config.TREND_FILTER_ENABLED:
            trend = self.indicators.detect_trend(prices)
            if trend == 'downtrend':
                logger.debug(f"{symbol}: Downtrend detected, skipping buy")
                return False
        
        # Fake breakout detection
        if self.indicators.detect_fake_breakout(prices):
            logger.debug(f"{symbol}: Potential fake breakout detected")
            return False
        
        # RSI Oversold signal (buy signal)
        logger.info(f"BUY SIGNAL: {symbol} - RSI: {rsi:.2f}")
        return True
    
    def should_sell(self, symbol, current_price, prices):
        """
        Determine if we should sell
        
        Args:
            symbol: Trading pair
            current_price: Current price
            prices: Recent price history
            
        Returns:
            Tuple of (should_sell, reason)
        """
        position = self.position_manager.get_position(symbol)
        if not position:
            return False, None
        
        # Check stop loss
        if config.USE_STOP_LOSS and self.position_manager.check_stop_loss(symbol, current_price):
            logger.warning(f"STOP LOSS HIT: {symbol} @ {current_price}")
            return True, "Stop Loss"
        
        # Check take profit
        if self.position_manager.check_take_profit(symbol, current_price):
            logger.info(f"TAKE PROFIT HIT: {symbol} @ {current_price}")
            return True, "Take Profit"
        
        # RSI Overbought signal (sell signal)
        rsi = self.indicators.calculate_rsi(prices, config.RSI_PERIOD)
        
        if rsi is not None and rsi > config.RSI_OVERBOUGHT:
            logger.info(f"SELL SIGNAL: {symbol} - RSI: {rsi:.2f}")
            return True, "RSI Overbought"
        
        return False, None
    
    def execute_buy(self, symbol, quantity, current_price):
        """
        Execute buy order with risk management
        
        Args:
            symbol: Trading pair
            quantity: Quantity to buy
            current_price: Current price
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Calculate costs including fees
            buy_cost = current_price * quantity
            total_fee = buy_cost * config.BINANCE_TAKER_FEE
            total_cost = buy_cost + total_fee
            
            # Check balance
            balances = self.client.get_account_balance()
            usdt_balance = balances.get('USDT', {}).get('free', 0)
            
            if usdt_balance < total_cost:
                logger.warning(f"Insufficient balance. Need: ${total_cost:.2f}, Have: ${usdt_balance:.2f}")
                return False
            
            # Place buy order
            order = self.client.place_buy_order(symbol, quantity)
            
            if not order:
                return False
            
            # Calculate stop loss and take profit
            stop_loss = current_price * (1 - config.STOP_LOSS_PERCENT / 100)
            take_profit = current_price * (1 + config.TAKE_PROFIT_PERCENT / 100)
            
            # Add position
            self.position_manager.add_position(symbol, current_price, quantity, stop_loss, take_profit)
            self.position_manager.set_cooldown(symbol, config.COOLDOWN_MINUTES)
            
            logger.info(
                f"✓ BUY EXECUTED: {symbol} | "
                f"Price: ${current_price:.4f} | Qty: {quantity:.8f} | "
                f"Cost: ${total_cost:.2f} | SL: ${stop_loss:.4f} | TP: ${take_profit:.4f}"
            )
            
            return True
        
        except Exception as e:
            logger.error(f"Error executing buy for {symbol}: {e}")
            return False
    
    def execute_sell(self, symbol, current_price, reason="Manual"):
        """
        Execute sell order
        
        Args:
            symbol: Trading pair
            current_price: Current price
            reason: Reason for selling
            
        Returns:
            True if successful, False otherwise
        """
        try:
            position = self.position_manager.get_position(symbol)
            if not position:
                logger.warning(f"No position for {symbol}")
                return False
            
            quantity = position['quantity']
            
            # Account for slippage
            sell_price = current_price * (1 - config.SLIPPAGE_PERCENT / 100)
            
            # Place sell order
            order = self.client.place_sell_order(symbol, quantity)
            
            if not order:
                return False
            
            # Calculate P&L
            pnl = (current_price - position['entry_price']) * quantity
            pnl_percent = ((current_price - position['entry_price']) / position['entry_price']) * 100
            
            # Close position
            self.position_manager.close_position(symbol, current_price, reason)
            
            logger.info(
                f"✓ SELL EXECUTED: {symbol} | "
                f"Price: ${current_price:.4f} | Qty: {quantity:.8f} | "
                f"P&L: ${pnl:.2f} ({pnl_percent:.2f}%) | Reason: {reason}"
            )
            
            return True
        
        except Exception as e:
            logger.error(f"Error executing sell for {symbol}: {e}")
            return False
    
    def process_symbol(self, symbol):
        """
        Process single symbol for trading
        
        Args:
            symbol: Trading pair to process
        """
        try:
            # Get current price
            current_price = self.client.get_current_price(symbol)
            if current_price is None:
                return
            
            # Get price history for indicators
            klines = self.client.get_klines(symbol, config.FAST_TIMEFRAME, limit=100)
            if not klines:
                return
            
            prices = [float(kline[4]) for kline in klines]  # Close prices
            
            # Update position
            self.position_manager.update_position(symbol, current_price)
            
            # Check sell conditions
            position = self.position_manager.get_position(symbol)
            if position:
                should_sell, reason = self.should_sell(symbol, current_price, prices)
                if should_sell:
                    self.execute_sell(symbol, current_price, reason)
                return
            
            # Check buy conditions
            if self.should_buy(symbol, current_price, prices):
                quantity = self.calculate_position_size(current_price, config.INITIAL_BALANCE)
                if quantity > 0:
                    self.execute_buy(symbol, quantity, current_price)
        
        except Exception as e:
            logger.error(f"Error processing {symbol}: {e}")
    
    def get_account_summary(self):
        """Get account summary"""
        balances = self.client.get_account_balance()
        total_balance = balances.get('USDT', {}).get('total', 0)
        
        open_positions = self.position_manager.get_all_positions()
        total_pnl = self.position_manager.get_total_pnl()
        
        logger.info("="*50)
        logger.info("ACCOUNT SUMMARY")
        logger.info(f"USDT Balance: ${total_balance:.2f}")
        logger.info(f"Open Positions: {len(open_positions)}")
        logger.info(f"Total P&L: ${total_pnl:.2f}")
        logger.info("="*50)
    
    def run_cycle(self):
        """
        Run one trading cycle
        """
        logger.info(f"\n--- Cycle Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")
        
        for symbol in config.TRADING_PAIRS:
            self.process_symbol(symbol)
            time.sleep(0.1)  # Small delay between API calls
        
        self.get_account_summary()
    
    def run(self, interval_seconds=60):
        """
        Run the trading bot continuously
        
        Args:
            interval_seconds: Interval between trading cycles
        """
        try:
            logger.info(f"Bot running with {interval_seconds}s cycle interval")
            
            while True:
                try:
                    self.run_cycle()
                except Exception as e:
                    logger.error(f"Cycle error: {e}")
                
                logger.info(f"Sleeping for {interval_seconds} seconds...")
                time.sleep(interval_seconds)
        
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {e}")

if __name__ == "__main__":
    bot = TradingBot()
    bot.run(interval_seconds=60)  # Run cycle every 60 seconds
