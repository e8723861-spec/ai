"""
Position Management and Risk Control
"""
from datetime import datetime, timedelta
import json
import os
from logger import setup_logger

logger = setup_logger(__name__)

class PositionManager:
    """Manage open positions and risk"""
    
    def __init__(self):
        """Initialize position manager"""
        self.positions_file = 'positions.json'
        self.positions = self._load_positions()
        self.last_buy_time = {}  # Track cooldown
    
    def _load_positions(self):
        """Load positions from file"""
        if os.path.exists(self.positions_file):
            try:
                with open(self.positions_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading positions: {e}")
                return {}
        return {}
    
    def _save_positions(self):
        """Save positions to file"""
        try:
            with open(self.positions_file, 'w') as f:
                json.dump(self.positions, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving positions: {e}")
    
    def add_position(self, symbol, entry_price, quantity, stop_loss, take_profit):
        """
        Add a new position
        
        Args:
            symbol: Trading pair
            entry_price: Entry price
            quantity: Position quantity
            stop_loss: Stop loss price
            take_profit: Take profit price
        """
        self.positions[symbol] = {
            'entry_price': entry_price,
            'quantity': quantity,
            'entry_time': datetime.now().isoformat(),
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'pnl': 0,
            'pnl_percent': 0
        }
        self._save_positions()
        logger.info(f"Position added: {symbol} @ {entry_price} (SL: {stop_loss}, TP: {take_profit})")
    
    def close_position(self, symbol, exit_price, reason='Manual'):
        """
        Close a position
        
        Args:
            symbol: Trading pair
            exit_price: Exit price
            reason: Reason for closing (Stop Loss, Take Profit, Manual, etc.)
        """
        if symbol not in self.positions:
            logger.warning(f"Position {symbol} not found")
            return False
        
        position = self.positions[symbol]
        entry_price = position['entry_price']
        quantity = position['quantity']
        
        # Calculate P&L
        pnl = (exit_price - entry_price) * quantity
        pnl_percent = ((exit_price - entry_price) / entry_price) * 100
        
        logger.info(
            f"Position closed: {symbol} @ {exit_price} | "
            f"Reason: {reason} | PnL: ${pnl:.2f} ({pnl_percent:.2f}%)"
        )
        
        del self.positions[symbol]
        self._save_positions()
        
        return True
    
    def update_position(self, symbol, current_price):
        """
        Update position with current price
        
        Args:
            symbol: Trading pair
            current_price: Current market price
        """
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        entry_price = position['entry_price']
        quantity = position['quantity']
        
        position['pnl'] = (current_price - entry_price) * quantity
        position['pnl_percent'] = ((current_price - entry_price) / entry_price) * 100
        
        self._save_positions()
    
    def get_position(self, symbol):
        """Get position details"""
        return self.positions.get(symbol)
    
    def get_all_positions(self):
        """Get all open positions"""
        return self.positions
    
    def count_open_positions(self):
        """Count number of open positions"""
        return len(self.positions)
    
    def check_stop_loss(self, symbol, current_price):
        """
        Check if position hit stop loss
        
        Returns:
            True if stop loss hit, False otherwise
        """
        if symbol not in self.positions:
            return False
        
        position = self.positions[symbol]
        if current_price <= position['stop_loss']:
            return True
        
        return False
    
    def check_take_profit(self, symbol, current_price):
        """
        Check if position hit take profit
        
        Returns:
            True if take profit hit, False otherwise
        """
        if symbol not in self.positions:
            return False
        
        position = self.positions[symbol]
        if current_price >= position['take_profit']:
            return True
        
        return False
    
    def set_cooldown(self, symbol, minutes):
        """Set cooldown timer for a symbol"""
        self.last_buy_time[symbol] = datetime.now() + timedelta(minutes=minutes)
    
    def is_in_cooldown(self, symbol, cooldown_minutes):
        """Check if symbol is in cooldown"""
        if symbol not in self.last_buy_time:
            return False
        
        return datetime.now() < self.last_buy_time[symbol]
    
    def get_total_invested(self):
        """Get total amount invested in open positions"""
        total = 0
        for symbol, position in self.positions.items():
            total += position['entry_price'] * position['quantity']
        return total
    
    def get_total_pnl(self):
        """Get total P&L from all positions"""
        total_pnl = 0
        for position in self.positions.values():
            total_pnl += position['pnl']
        return total_pnl
