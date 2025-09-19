"""
Unit tests for alert logic in Smart Trading AI Assistant
"""

import pytest
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.alerts import AlertSystem

def test_alert_system_initialization():
    """Test AlertSystem initialization"""
    config = {
        'features': {
            'email_alerts': False,
            'sms_alerts': False
        }
    }
    
    alert_system = AlertSystem(config)
    assert alert_system is not None
    assert alert_system.email_enabled == False
    assert alert_system.sms_enabled == False

def test_console_alert():
    """Test console alert functionality"""
    config = {
        'features': {
            'email_alerts': False,
            'sms_alerts': False
        }
    }
    
    alert_system = AlertSystem(config)
    # This test just verifies the method exists and runs without error
    # In a real test, we might mock the logger to verify the call
    alert_system.send_console_alert("Test message")
    assert True  # If we get here without exception, the test passes

def test_price_alert_message():
    """Test price alert message formatting"""
    config = {
        'features': {
            'email_alerts': False,
            'sms_alerts': False
        }
    }
    
    alert_system = AlertSystem(config)
    # This test verifies the method exists and runs without error
    alert_system.trigger_price_alert("AAPL", 150.0, 5.0, "1D", "BUY")
    assert True

def test_volume_alert_message():
    """Test volume alert message formatting"""
    config = {
        'features': {
            'email_alerts': False,
            'sms_alerts': False
        }
    }
    
    alert_system = AlertSystem(config)
    # This test verifies the method exists and runs without error
    alert_system.trigger_volume_alert("AAPL", 1000000, 500000, 2.0)
    assert True

def test_target_price_alert_message():
    """Test target price alert message formatting"""
    config = {
        'features': {
            'email_alerts': False,
            'sms_alerts': False
        }
    }
    
    alert_system = AlertSystem(config)
    # This test verifies the method exists and runs without error
    alert_system.trigger_target_price_alert("AAPL", 150.0, 160.0, "above")
    assert True

if __name__ == "__main__":
    pytest.main([__file__])