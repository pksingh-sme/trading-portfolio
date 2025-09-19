"""
Unit tests for database operations in Smart Trading AI Assistant
"""

import pytest
import sys
import os
import tempfile
import sqlite3

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.database import DatabaseManager

def test_database_initialization():
    """Test DatabaseManager initialization"""
    # Create a temporary database file for testing
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = DatabaseManager(db_path)
        assert db is not None
        
        # Check that tables were created
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check watchlist table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='watchlist'")
        assert cursor.fetchone() is not None
        
        # Check portfolio table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='portfolio'")
        assert cursor.fetchone() is not None
        
        # Check alerts table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='alerts'")
        assert cursor.fetchone() is not None
        
        # Check predictions table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='predictions'")
        assert cursor.fetchone() is not None
        
        conn.close()
    finally:
        # Clean up temporary file
        os.unlink(db_path)

def test_watchlist_operations():
    """Test watchlist add/remove operations"""
    # Create a temporary database file for testing
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = DatabaseManager(db_path)
        
        # Test adding to watchlist
        result = db.add_to_watchlist("AAPL")
        assert result == True
        
        # Test adding duplicate (should not fail but return True)
        result = db.add_to_watchlist("AAPL")
        assert result == True
        
        # Test getting watchlist
        watchlist = db.get_watchlist()
        assert "AAPL" in watchlist
        
        # Test removing from watchlist
        result = db.remove_from_watchlist("AAPL")
        assert result == True
        
        # Verify removal
        watchlist = db.get_watchlist()
        assert "AAPL" not in watchlist
    finally:
        # Clean up temporary file
        os.unlink(db_path)

def test_portfolio_operations():
    """Test portfolio operations"""
    # Create a temporary database file for testing
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp_file:
        db_path = tmp_file.name
    
    try:
        db = DatabaseManager(db_path)
        
        # Test adding portfolio holding
        result = db.add_portfolio_holding("AAPL", 150.0, 10)
        assert result == True
        
        # Test getting portfolio
        portfolio = db.get_portfolio()
        assert len(portfolio) == 1
        assert portfolio[0]['symbol'] == "AAPL"
        assert portfolio[0]['buy_price'] == 150.0
        assert portfolio[0]['quantity'] == 10
    finally:
        # Clean up temporary file
        os.unlink(db_path)

if __name__ == "__main__":
    pytest.main([__file__])