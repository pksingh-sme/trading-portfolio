"""
Stock data retrieval using yfinance
"""

import yfinance as yf
import pandas as pd
import pytz
from datetime import datetime, timedelta
import logging
import time
from typing import Dict, List, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)

class StockDataHandler:
    """Handles stock data retrieval and processing"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.timezone = pytz.timezone(config.get('market_hours', {}).get('timezone', 'US/Eastern'))
        
    def is_market_open(self) -> bool:
        """Check if US stock market is currently open"""
        now = datetime.now(self.timezone)
        market_start = datetime.strptime(
            self.config.get('market_hours', {}).get('start', '09:30'), 
            '%H:%M'
        ).time()
        market_end = datetime.strptime(
            self.config.get('market_hours', {}).get('end', '16:00'), 
            '%H:%M'
        ).time()
        
        # Check if it's a weekday (Monday=0, Sunday=6)
        if now.weekday() >= 5:
            return False
            
        # Check if current time is within market hours
        current_time = now.time()
        return market_start <= current_time <= market_end
    
    def get_stock_data(self, symbol: str, period: str = "1mo") -> Optional[pd.DataFrame]:
        """
        Retrieve stock data for a given symbol
        
        Args:
            symbol: Stock symbol (e.g., AAPL)
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            DataFrame with stock data or None if error
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)
            if data.empty:
                logger.warning(f"No data returned for symbol {symbol}")
                return None
            return data
        except Exception as e:
            logger.error(f"Error retrieving data for {symbol}: {e}")
            return None
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d")
            if not data.empty:
                return data['Close'].iloc[-1]
            return None
        except Exception as e:
            logger.error(f"Error getting current price for {symbol}: {e}")
            return None
    
    def get_historical_data(self, symbol: str, days: int = 365) -> Optional[pd.DataFrame]:
        """Get historical data for a symbol"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=f"{days}d")
            return data if not data.empty else None
        except Exception as e:
            logger.error(f"Error getting historical data for {symbol}: {e}")
            return None
    
    def calculate_returns(self, data: pd.DataFrame, periods: List[str] = ['1D', '1W', '1M']) -> Dict[str, float]:
        """Calculate returns for different periods"""
        returns = {}
        try:
            for period in periods:
                if period == '1D' and len(data) >= 2:
                    returns[period] = (data['Close'].iloc[-1] / data['Close'].iloc[-2] - 1) * 100
                elif period == '1W' and len(data) >= 8:
                    returns[period] = (data['Close'].iloc[-1] / data['Close'].iloc[-8] - 1) * 100
                elif period == '1M' and len(data) >= 31:
                    returns[period] = (data['Close'].iloc[-1] / data['Close'].iloc[-31] - 1) * 100
                else:
                    returns[period] = 0.0
        except Exception as e:
            logger.error(f"Error calculating returns: {e}")
            returns = {p: 0.0 for p in periods}
        return returns
    
    def get_volume_stats(self, data: pd.DataFrame, window: int = 7) -> Tuple[float, float]:
        """Calculate average volume and recent volume for spike detection"""
        try:
            if len(data) >= window:
                avg_volume = data['Volume'].tail(window+1).iloc[:-1].mean()
                recent_volume = data['Volume'].iloc[-1]
                return avg_volume, recent_volume
            return 0, 0
        except Exception as e:
            logger.error(f"Error calculating volume stats: {e}")
            return 0, 0

if __name__ == "__main__":
    # Example usage
    config = {
        'market_hours': {
            'start': '09:30',
            'end': '16:00',
            'timezone': 'US/Eastern'
        }
    }
    
    handler = StockDataHandler(config)
    print(f"Market open: {handler.is_market_open()}")
    
    # Test with a symbol
    data = handler.get_stock_data("AAPL", "1mo")
    if data is not None:
        print(f"AAPL data shape: {data.shape}")
        print(f"Current price: {handler.get_current_price('AAPL')}")
        returns = handler.calculate_returns(data)
        print(f"Returns: {returns}")