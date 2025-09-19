"""
Database utilities for Smart Trading AI Assistant
"""

import sqlite3
import json
import logging
import os
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

class DatabaseManager:
    """SQLite database manager for storing watchlist, portfolio, and alerts"""
    
    def __init__(self, db_path: str = "trading_ai.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self) -> None:
        """Initialize database tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create watchlist table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS watchlist (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT UNIQUE NOT NULL,
                    added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create portfolio table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS portfolio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    buy_price REAL NOT NULL,
                    quantity REAL NOT NULL,
                    buy_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(symbol, buy_date)
                )
            ''')
            
            # Create alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    alert_type TEXT NOT NULL,
                    threshold REAL,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    triggered BOOLEAN DEFAULT FALSE,
                    triggered_date TIMESTAMP
                )
            ''')
            
            # Create predictions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    model_type TEXT NOT NULL,
                    predicted_price REAL,
                    lower_bound REAL,
                    upper_bound REAL,
                    confidence REAL,
                    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(symbol, prediction_date)
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def add_to_watchlist(self, symbol: str) -> bool:
        """Add symbol to watchlist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT OR IGNORE INTO watchlist (symbol) VALUES (?)",
                (symbol,)
            )
            
            conn.commit()
            conn.close()
            logger.info(f"Added {symbol} to watchlist")
            return True
        except Exception as e:
            logger.error(f"Error adding {symbol} to watchlist: {e}")
            return False
    
    def remove_from_watchlist(self, symbol: str) -> bool:
        """Remove symbol from watchlist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "DELETE FROM watchlist WHERE symbol = ?",
                (symbol,)
            )
            
            conn.commit()
            conn.close()
            logger.info(f"Removed {symbol} from watchlist")
            return True
        except Exception as e:
            logger.error(f"Error removing {symbol} from watchlist: {e}")
            return False
    
    def get_watchlist(self) -> List[str]:
        """Get all symbols from watchlist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT symbol FROM watchlist")
            symbols = [row[0] for row in cursor.fetchall()]
            
            conn.close()
            return symbols
        except Exception as e:
            logger.error(f"Error retrieving watchlist: {e}")
            return []
    
    def add_portfolio_holding(self, symbol: str, buy_price: float, quantity: float) -> bool:
        """Add holding to portfolio"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO portfolio (symbol, buy_price, quantity) VALUES (?, ?, ?)",
                (symbol, buy_price, quantity)
            )
            
            conn.commit()
            conn.close()
            logger.info(f"Added {quantity} shares of {symbol} at ${buy_price} to portfolio")
            return True
        except Exception as e:
            logger.error(f"Error adding holding to portfolio: {e}")
            return False
    
    def get_portfolio(self) -> List[Dict[str, Any]]:
        """Get all portfolio holdings"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT symbol, buy_price, quantity, buy_date FROM portfolio")
            holdings = [
                {
                    'symbol': row[0],
                    'buy_price': row[1],
                    'quantity': row[2],
                    'buy_date': row[3]
                }
                for row in cursor.fetchall()
            ]
            
            conn.close()
            return holdings
        except Exception as e:
            logger.error(f"Error retrieving portfolio: {e}")
            return []
    
    def save_prediction(self, symbol: str, model_type: str, predicted_price: float,
                       lower_bound: float, upper_bound: float, confidence: float) -> bool:
        """Save prediction result"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO predictions 
                (symbol, model_type, predicted_price, lower_bound, upper_bound, confidence)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (symbol, model_type, predicted_price, lower_bound, upper_bound, confidence))
            
            conn.commit()
            conn.close()
            logger.info(f"Saved {model_type} prediction for {symbol}")
            return True
        except Exception as e:
            logger.error(f"Error saving prediction: {e}")
            return False
    
    def get_recent_predictions(self, symbol: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent predictions for a symbol"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT symbol, model_type, predicted_price, lower_bound, upper_bound, 
                       confidence, prediction_date
                FROM predictions 
                WHERE symbol = ?
                ORDER BY prediction_date DESC
                LIMIT ?
            ''', (symbol, limit))
            
            predictions = [
                {
                    'symbol': row[0],
                    'model_type': row[1],
                    'predicted_price': row[2],
                    'lower_bound': row[3],
                    'upper_bound': row[4],
                    'confidence': row[5],
                    'prediction_date': row[6]
                }
                for row in cursor.fetchall()
            ]
            
            conn.close()
            return predictions
        except Exception as e:
            logger.error(f"Error retrieving predictions: {e}")
            return []

if __name__ == "__main__":
    # Example usage
    db = DatabaseManager()
    
    # Test watchlist functions
    db.add_to_watchlist("AAPL")
    db.add_to_watchlist("TSLA")
    watchlist = db.get_watchlist()
    print(f"Watchlist: {watchlist}")
    
    # Test portfolio functions
    db.add_portfolio_holding("AAPL", 150.0, 10)
    portfolio = db.get_portfolio()
    print(f"Portfolio: {portfolio}")