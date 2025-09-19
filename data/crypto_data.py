"""
Cryptocurrency data retrieval using CoinGecko API
"""

import requests
import pandas as pd
import logging
from typing import Dict, List, Optional
import time
from datetime import datetime

logger = logging.getLogger(__name__)

class CryptoDataHandler:
    """Handles cryptocurrency data retrieval and processing"""
    
    def __init__(self, config: Dict, api_key: Optional[str] = None):
        self.config = config
        self.api_key = api_key
        self.base_url = "https://api.coingecko.com/api/v3"
        if api_key:
            self.base_url = "https://api.coingecko.com/api/v3" #"https://pro-api.coingecko.com/api/v3"
    
    def get_crypto_data(self, symbol: str, days: int = 30) -> Optional[pd.DataFrame]:
        """
        Retrieve cryptocurrency data for a given symbol
        
        Args:
            symbol: Cryptocurrency symbol (e.g., bitcoin)
            days: Number of days of historical data to retrieve
            
        Returns:
            DataFrame with crypto data or None if error
        """
        try:
            # CoinGecko uses coin IDs, not symbols, so we need to map common ones
            symbol_map = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum',
                'ADA': 'cardano',
                'DOT': 'polkadot',
                'LINK': 'chainlink',
                'LTC': 'litecoin',
                'BCH': 'bitcoin-cash',
                'XRP': 'ripple',
                'USDT': 'tether',
                'USDC': 'usd-coin'
            }
            
            coin_id = symbol_map.get(symbol.upper(), symbol.lower())
            
            url = f"{self.base_url}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily'
            }
            
            if self.api_key:
                params['x_cg_pro_api_key'] = self.api_key
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Convert to DataFrame
            prices = data.get('prices', [])
            if not prices:
                logger.warning(f"No price data returned for {symbol}")
                return None
            
            df = pd.DataFrame(prices, columns=['timestamp', 'price'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            return df
        except Exception as e:
            logger.error(f"Error retrieving data for {symbol}: {e}")
            return None
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a cryptocurrency"""
        try:
            symbol_map = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum',
                'ADA': 'cardano',
                'DOT': 'polkadot',
                'LINK': 'chainlink',
                'LTC': 'litecoin',
                'BCH': 'bitcoin-cash',
                'XRP': 'ripple',
                'USDT': 'tether',
                'USDC': 'usd-coin'
            }
            
            coin_id = symbol_map.get(symbol.upper(), symbol.lower())
            
            url = f"{self.base_url}/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': 'usd'
            }
            
            if self.api_key:
                params['x_cg_pro_api_key'] = self.api_key
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get(coin_id, {}).get('usd')
        except Exception as e:
            logger.error(f"Error getting current price for {symbol}: {e}")
            return None
    
    def get_top_coins(self, limit: int = 100) -> List[Dict]:
        """Get top cryptocurrencies by market cap"""
        try:
            url = f"{self.base_url}/coins/markets"
            params = {
                'vs_currency': 'usd',
                'order': 'market_cap_desc',
                'per_page': limit,
                'page': 1,
                'sparkline': False
            }
            
            if self.api_key:
                params['x_cg_pro_api_key'] = self.api_key
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"Error getting top coins: {e}")
            return []

if __name__ == "__main__":
    # Example usage
    handler = CryptoDataHandler({})
    
    # Test with a symbol
    data = handler.get_crypto_data("BTC", 30)
    if data is not None:
        print(f"BTC data shape: {data.shape}")
        print(f"Current price: {handler.get_current_price('BTC')}")