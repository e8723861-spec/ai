"""
Binance API Client Wrapper
"""
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
import config
from logger import setup_logger

logger = setup_logger(__name__)

class BinanceClientWrapper:
    """Wrapper for Binance API client"""
    
    def __init__(self):
        """Initialize Binance client"""
        try:
            self.client = Client(
                api_key=config.BINANCE_API_KEY,
                api_secret=config.BINANCE_API_SECRET,
                testnet=config.TESTNET
            )
            logger.info("Binance client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {e}")
            raise
    
    def get_current_price(self, symbol):
        """
        Get current price for a symbol
        
        Args:
            symbol: Trading pair (e.g., 'ETHUSDT')
            
        Returns:
            Current price as float
        """
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except BinanceAPIException as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None
    
    def get_klines(self, symbol, interval, limit=500):
        """
        Get candlestick data
        
        Args:
            symbol: Trading pair
            interval: Time interval (1m, 5m, 1h, etc.)
            limit: Number of candles to fetch
            
        Returns:
            List of candle data
        """
        try:
            klines = self.client.get_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            return klines
        except BinanceAPIException as e:
            logger.error(f"Error fetching klines for {symbol}: {e}")
            return None
    
    def place_buy_order(self, symbol, quantity, order_type='MARKET'):
        """
        Place a buy order
        
        Args:
            symbol: Trading pair
            quantity: Amount to buy
            order_type: Order type (MARKET or LIMIT)
            
        Returns:
            Order result
        """
        try:
            order = self.client.order_market_buy(
                symbol=symbol,
                quantity=quantity
            ) if order_type == 'MARKET' else self.client.order_limit_buy(
                symbol=symbol,
                quantity=quantity,
                price=self.get_current_price(symbol)
            )
            logger.info(f"BUY ORDER PLACED: {symbol} - Quantity: {quantity}")
            return order
        except BinanceOrderException as e:
            logger.error(f"Order exception for {symbol}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error placing buy order for {symbol}: {e}")
            return None
    
    def place_sell_order(self, symbol, quantity, order_type='MARKET'):
        """
        Place a sell order
        
        Args:
            symbol: Trading pair
            quantity: Amount to sell
            order_type: Order type (MARKET or LIMIT)
            
        Returns:
            Order result
        """
        try:
            order = self.client.order_market_sell(
                symbol=symbol,
                quantity=quantity
            ) if order_type == 'MARKET' else self.client.order_limit_sell(
                symbol=symbol,
                quantity=quantity,
                price=self.get_current_price(symbol)
            )
            logger.info(f"SELL ORDER PLACED: {symbol} - Quantity: {quantity}")
            return order
        except BinanceOrderException as e:
            logger.error(f"Order exception for {symbol}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error placing sell order for {symbol}: {e}")
            return None
    
    def get_account_balance(self):
        """
        Get account balance
        
        Returns:
            Dict with asset balances
        """
        try:
            account = self.client.get_account()
            balances = {}
            for balance in account['balances']:
                if float(balance['free']) > 0 or float(balance['locked']) > 0:
                    balances[balance['asset']] = {
                        'free': float(balance['free']),
                        'locked': float(balance['locked']),
                        'total': float(balance['free']) + float(balance['locked'])
                    }
            return balances
        except BinanceAPIException as e:
            logger.error(f"Error fetching account balance: {e}")
            return {}
    
    def get_open_orders(self, symbol=None):
        """
        Get open orders
        
        Args:
            symbol: Optional trading pair to filter by
            
        Returns:
            List of open orders
        """
        try:
            orders = self.client.get_open_orders(symbol=symbol) if symbol else self.client.get_open_orders()
            return orders
        except BinanceAPIException as e:
            logger.error(f"Error fetching open orders: {e}")
            return []
    
    def cancel_order(self, symbol, order_id):
        """
        Cancel an order
        
        Args:
            symbol: Trading pair
            order_id: Order ID to cancel
            
        Returns:
            Cancellation result
        """
        try:
            result = self.client.cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order cancelled: {symbol} - Order ID: {order_id}")
            return result
        except BinanceAPIException as e:
            logger.error(f"Error cancelling order: {e}")
            return None
    
    def get_symbol_info(self, symbol):
        """
        Get symbol trading information (min quantity, precision, etc.)
        
        Args:
            symbol: Trading pair
            
        Returns:
            Symbol info dict
        """
        try:
            info = self.client.get_symbol_info(symbol)
            return info
        except BinanceAPIException as e:
            logger.error(f"Error fetching symbol info for {symbol}: {e}")
            return None
