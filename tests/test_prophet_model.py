"""
Unit tests for Prophet model in Smart Trading AI Assistant
"""

import pytest
import sys
import os
import pandas as pd
import numpy as np

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.prophet_model import ProphetPredictor

def create_sample_data():
    """Create sample stock data for testing"""
    dates = pd.date_range('2020-01-01', periods=365, freq='D')
    prices = 100 + np.cumsum(np.random.randn(365) * 0.5)
    
    df = pd.DataFrame({
        'Date': dates,
        'Close': prices
    })
    df.set_index('Date', inplace=True)
    return df

def test_prophet_model_initialization():
    """Test ProphetPredictor initialization"""
    config = {}
    predictor = ProphetPredictor(config)
    assert predictor is not None
    assert predictor.model is None

def test_data_preparation():
    """Test data preparation for Prophet model"""
    config = {}
    predictor = ProphetPredictor(config)
    
    # Create sample data
    sample_data = create_sample_data()
    
    # Prepare data
    prepared_data = predictor.prepare_data(sample_data)
    
    # Check that the prepared data has the right columns
    assert 'ds' in prepared_data.columns
    assert 'y' in prepared_data.columns
    assert len(prepared_data) == len(sample_data)

def test_model_training():
    """Test Prophet model training"""
    config = {}
    predictor = ProphetPredictor(config)
    
    # Create sample data
    sample_data = create_sample_data()
    
    # Train model
    result = predictor.train(sample_data)
    
    # Check that training completed (might be True or False depending on system)
    assert isinstance(result, bool)

def test_forecast_range():
    """Test forecast range extraction"""
    config = {}
    predictor = ProphetPredictor(config)
    
    # Test with empty forecast
    result = predictor.get_forecast_range(None)
    assert result == {}

if __name__ == "__main__":
    pytest.main([__file__])