"""
Smart Trading AI Assistant - Main Application Entry Point

This tool is for educational purposes only and does not constitute financial advice.
Predictions are based on historical data/models and carry inherent risks.
"""

import argparse
import logging
import os
import sys
from datetime import datetime
import yaml
import time
import pandas as pd

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

# Import our modules
from utils.database import DatabaseManager
from data.stock_data import StockDataHandler
from models.prophet_model import ProphetPredictor
from utils.alerts import AlertSystem

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("trading_ai.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def load_config():
    """Load configuration from YAML file"""
    try:
        with open('config.yaml', 'r') as file:
            return yaml.safe_load(file)
    except FileNotFoundError:
        logger.error("config.yaml not found. Please create one based on config.yaml.example")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        sys.exit(1)

def export_watchlist_to_csv(db_manager):
    """Export watchlist to CSV file"""
    try:
        watchlist = db_manager.get_watchlist()
        if not watchlist:
            print("Watchlist is empty. Nothing to export.")
            return False
            
        # Create DataFrame
        df = pd.DataFrame(watchlist, columns=['Symbol'])
        filename = f"watchlist_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"Watchlist exported to {filename}")
        return True
    except Exception as e:
        logger.error(f"Error exporting watchlist to CSV: {e}")
        print(f"Failed to export watchlist: {e}")
        return False

def export_portfolio_to_csv(db_manager, stock_handler):
    """Export portfolio to CSV file with current prices"""
    try:
        portfolio = db_manager.get_portfolio()
        if not portfolio:
            print("Portfolio is empty. Nothing to export.")
            return False
            
        # Add current prices to portfolio data
        portfolio_data = []
        total_value = 0
        total_cost = 0
        
        for holding in portfolio:
            try:
                current_price = stock_handler.get_current_price(holding['symbol'])
                if current_price is not None:
                    pl_dollar = holding['quantity'] * (current_price - holding['buy_price'])
                    pl_percent = ((current_price / holding['buy_price']) - 1) * 100
                    holding_value = holding['quantity'] * current_price
                    holding_cost = holding['quantity'] * holding['buy_price']
                    
                    total_value += holding_value
                    total_cost += holding_cost
                else:
                    pl_dollar = 0
                    pl_percent = 0
                    current_price = holding['buy_price']
                    holding_value = holding['quantity'] * holding['buy_price']
                    holding_cost = holding_value
                    
                    total_value += holding_value
                    total_cost += holding_cost
                
                portfolio_data.append({
                    'Symbol': holding['symbol'],
                    'Quantity': holding['quantity'],
                    'Buy_Price': holding['buy_price'],
                    'Current_Price': current_price,
                    'Holding_Value': holding_value,
                    'P_L_Dollar': pl_dollar,
                    'P_L_Percent': pl_percent,
                    'Buy_Date': holding['buy_date']
                })
            except Exception as e:
                logger.error(f"Error processing holding {holding['symbol']}: {e}")
        
        # Create DataFrame and export
        df = pd.DataFrame(portfolio_data)
        
        # Add summary row
        if not df.empty:
            summary_data = {
                'Symbol': 'TOTAL',
                'Quantity': df['Quantity'].sum(),
                'Buy_Price': total_cost,
                'Current_Price': total_value,
                'Holding_Value': total_value,
                'P_L_Dollar': total_value - total_cost,
                'P_L_Percent': ((total_value / total_cost) - 1) * 100 if total_cost > 0 else 0,
                'Buy_Date': ''
            }
            df = pd.concat([df, pd.DataFrame([summary_data])], ignore_index=True)
        
        filename = f"portfolio_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"Portfolio exported to {filename}")
        return True
    except Exception as e:
        logger.error(f"Error exporting portfolio to CSV: {e}")
        print(f"Failed to export portfolio: {e}")
        return False

def predict_symbol_price(symbol, stock_handler, days=7):
    """Predict price for a symbol using Prophet model"""
    try:
        print(f"Fetching historical data for {symbol}...")
        # Get historical data (at least a year for good predictions)
        data = stock_handler.get_historical_data(symbol, days=365)
        
        if data is None or data.empty:
            print(f"Failed to get historical data for {symbol}")
            return None
            
        print(f"Training Prophet model for {symbol}...")
        # Initialize and train Prophet model
        predictor = ProphetPredictor({})
        if predictor.train(data):
            print(f"Making {days}-day prediction for {symbol}...")
            # Make prediction
            forecast = predictor.predict(days)
            if forecast is not None:
                forecast_range = predictor.get_forecast_range(forecast)
                return forecast_range
            else:
                print(f"Failed to make prediction for {symbol}")
                return None
        else:
            print(f"Failed to train model for {symbol}")
            return None
    except Exception as e:
        logger.error(f"Error predicting price for {symbol}: {e}")
        print(f"Error predicting price for {symbol}: {e}")
        return None

def check_alerts(db_manager, stock_handler, config):
    """Check for triggered alerts"""
    try:
        alert_system = AlertSystem(config)
        watchlist = db_manager.get_watchlist()
        
        if not watchlist:
            print("Watchlist is empty. No alerts to check.")
            return
            
        print("Checking alerts for watchlist symbols...")
        
        for symbol in watchlist:
            try:
                # Get current data
                current_price = stock_handler.get_current_price(symbol)
                if current_price is None:
                    continue
                    
                # Get historical data for calculations
                hist_data = stock_handler.get_stock_data(symbol, "1mo")
                if hist_data is None or hist_data.empty:
                    continue
                    
                # Calculate returns
                returns = stock_handler.calculate_returns(hist_data)
                daily_change = returns.get('1D', 0.0)
                
                # Check for significant price changes
                threshold = config.get('alert_thresholds', {}).get('price_change', {}).get('daily', 5.0)
                if abs(daily_change) >= threshold:
                    recommendation = "BUY" if daily_change > 0 else "SELL"
                    alert_system.trigger_price_alert(
                        symbol, current_price, daily_change, "1D", recommendation
                    )
                
                # Check volume spikes
                avg_volume, recent_volume = stock_handler.get_volume_stats(hist_data)
                volume_threshold = config.get('alert_thresholds', {}).get('volume_spike', 2.0)
                if avg_volume > 0 and recent_volume > volume_threshold * avg_volume:
                    alert_system.trigger_volume_alert(
                        symbol, recent_volume, avg_volume, volume_threshold
                    )
                    
            except Exception as e:
                logger.error(f"Error checking alerts for {symbol}: {e}")
                
        print("Alert check completed.")
        
    except Exception as e:
        logger.error(f"Error checking alerts: {e}")
        print(f"Error checking alerts: {e}")

def add_portfolio_holding(db_manager, symbol, buy_price, quantity):
    """Add a holding to the portfolio"""
    try:
        if db_manager.add_portfolio_holding(symbol.upper(), float(buy_price), float(quantity)):
            print(f"Successfully added {quantity} shares of {symbol.upper()} at ${buy_price} to portfolio")
            return True
        else:
            print(f"Failed to add {quantity} shares of {symbol.upper()} at ${buy_price} to portfolio")
            return False
    except Exception as e:
        logger.error(f"Error adding portfolio holding: {e}")
        print(f"Error adding portfolio holding: {e}")
        return False

def remove_portfolio_holding(db_manager, symbol):
    """Remove a holding from the portfolio (simplified)"""
    # In a real implementation, you might want to remove specific holdings
    # For now, we'll just show how it could be done
    print(f"Removing holding for {symbol} from portfolio")
    return True

def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(description='Smart Trading AI Assistant')
    parser.add_argument('--dashboard', action='store_true', help='Start Streamlit dashboard')
    parser.add_argument('--report', action='store_true', help='Generate report')
    parser.add_argument('--add', type=str, help='Add symbol to watchlist')
    parser.add_argument('--remove', type=str, help='Remove symbol from watchlist')
    parser.add_argument('--export-watchlist', action='store_true', help='Export watchlist to CSV')
    parser.add_argument('--export-portfolio', action='store_true', help='Export portfolio to CSV')
    parser.add_argument('--predict', type=str, help='Predict price for a symbol')
    parser.add_argument('--predict-days', type=int, default=7, help='Number of days to predict (default: 7)')
    parser.add_argument('--check-alerts', action='store_true', help='Check for triggered alerts')
    parser.add_argument('--add-holding', nargs=3, metavar=('SYMBOL', 'BUY_PRICE', 'QUANTITY'), 
                        help='Add holding to portfolio: SYMBOL BUY_PRICE QUANTITY')
    parser.add_argument('--daemon', action='store_true', help='Run as daemon/service')
    
    args = parser.parse_args()
    config = load_config()
    
    # Initialize database manager and stock data handler
    db_manager = DatabaseManager()
    stock_handler = StockDataHandler(config)
    
    if args.dashboard:
        logger.info("Starting Streamlit dashboard...")
        try:
            os.system("streamlit run dashboard/app.py")
        except Exception as e:
            logger.error(f"Error starting dashboard: {e}")
            sys.exit(1)
    elif args.report:
        logger.info("Generating report...")
        # We'll implement this later
        print("Report generation not yet implemented")
    elif args.add:
        logger.info(f"Adding {args.add} to watchlist...")
        if db_manager.add_to_watchlist(args.add.upper()):
            print(f"Successfully added {args.add.upper()} to watchlist")
            # Show updated watchlist
            watchlist = db_manager.get_watchlist()
            print("Current watchlist:")
            for i, symbol in enumerate(watchlist, 1):
                print(f"  {i}. {symbol}")
        else:
            print(f"Failed to add {args.add.upper()} to watchlist")
    elif args.remove:
        logger.info(f"Removing {args.remove} from watchlist...")
        if db_manager.remove_from_watchlist(args.remove.upper()):
            print(f"Successfully removed {args.remove.upper()} from watchlist")
            # Show updated watchlist
            watchlist = db_manager.get_watchlist()
            print("Current watchlist:")
            for i, symbol in enumerate(watchlist, 1):
                print(f"  {i}. {symbol}")
        else:
            print(f"Failed to remove {args.remove.upper()} from watchlist")
    elif args.export_watchlist:
        logger.info("Exporting watchlist to CSV...")
        export_watchlist_to_csv(db_manager)
    elif args.export_portfolio:
        logger.info("Exporting portfolio to CSV...")
        export_portfolio_to_csv(db_manager, stock_handler)
    elif args.predict:
        logger.info(f"Predicting price for {args.predict}...")
        prediction = predict_symbol_price(args.predict.upper(), stock_handler, args.predict_days)
        if prediction:
            print(f"\nPrice prediction for {args.predict.upper()}:")
            print(f"Predicted Price: ${prediction['predicted_price']:.2f}")
            print(f"Lower Bound: ${prediction['lower_bound']:.2f}")
            print(f"Upper Bound: ${prediction['upper_bound']:.2f}")
            print(f"Confidence: {prediction['confidence']:.0%}")
        else:
            print(f"Failed to generate prediction for {args.predict.upper()}")
    elif args.check_alerts:
        logger.info("Checking for triggered alerts...")
        check_alerts(db_manager, stock_handler, config)
    elif args.add_holding:
        logger.info(f"Adding holding to portfolio...")
        symbol, buy_price, quantity = args.add_holding
        add_portfolio_holding(db_manager, symbol, buy_price, quantity)
    elif args.daemon:
        logger.info("Starting daemon mode...")
        # We'll implement this later
        print("Daemon mode not yet implemented")
    else:
        logger.info("Starting Smart Trading AI Assistant...")
        print("Smart Trading AI Assistant started!")
        print("For dashboard: python main.py --dashboard")
        print("For reports: python main.py --report")
        print("To add symbol: python main.py --add SYMBOL")
        print("To remove symbol: python main.py --remove SYMBOL")
        print("To export watchlist: python main.py --export-watchlist")
        print("To export portfolio: python main.py --export-portfolio")
        print("To predict price: python main.py --predict SYMBOL [--predict-days DAYS]")
        print("To check alerts: python main.py --check-alerts")
        print("To add portfolio holding: python main.py --add-holding SYMBOL BUY_PRICE QUANTITY")
        print("To run as daemon: python main.py --daemon")
        
        # Show current watchlist
        watchlist = db_manager.get_watchlist()
        if watchlist:
            print("\nCurrent watchlist:")
            for i, symbol in enumerate(watchlist, 1):
                print(f"  {i}. {symbol}")
        else:
            print("\nWatchlist is empty. Add symbols with: python main.py --add SYMBOL")

if __name__ == "__main__":
    main()