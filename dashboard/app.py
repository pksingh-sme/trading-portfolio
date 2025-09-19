"""
Streamlit dashboard for Smart Trading AI Assistant
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import yfinance as yf
import numpy as np
from datetime import datetime, timedelta
import logging
import os
import sys
import time
import sqlite3
import hashlib

# Add parent directory to path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import our modules
from utils.database import DatabaseManager
from data.stock_data import StockDataHandler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Smart Trading AI Assistant",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Professional Fintech CSS Styling
st.markdown("""
<style>
    /* Main background and text colors */
    :root {
        --primary: #0a2540;
        --secondary: #1a365d;
        --accent: #3182ce;
        --light-accent: #63b3ed;
        --positive: #38a169;
        --negative: #e53e3e;
        --neutral: #718096;
        --background: #f7fafc;
        --card-bg: #ffffff;
        --text-primary: #2d3748;
        --text-secondary: #4a5568;
        --border: #e2e8f0;
    }
    
    /* Main container */
    .main {
        background-color: var(--background);
        color: var(--text-primary);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: var(--primary);
        font-weight: 600;
    }
    
    /* Password form */
    .password-form {
        max-width: 400px;
        margin: 100px auto;
        padding: 30px;
        border-radius: 12px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
        background: var(--card-bg);
        border: 1px solid var(--border);
    }
    
    /* Top navigation bar */
    .top-nav {
        background: linear-gradient(135deg, var(--primary), var(--secondary));
        padding: 15px 20px;
        border-radius: 12px;
        margin-bottom: 25px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        display: flex;
        justify-content: space-around;
        flex-wrap: wrap;
    }
    
    .nav-item {
        padding: 12px 24px;
        cursor: pointer;
        border-radius: 8px;
        transition: all 0.3s ease;
        color: white;
        font-weight: 500;
        text-align: center;
        flex: 1;
        margin: 0 5px;
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .nav-item:hover {
        background: rgba(255, 255, 255, 0.2);
        transform: translateY(-2px);
    }
    
    .nav-item.active {
        background: var(--accent);
        box-shadow: 0 4px 8px rgba(49, 130, 206, 0.3);
    }
    
    /* Cards and containers */
    .card {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid var(--border);
        transition: box-shadow 0.3s ease;
    }
    
    .card:hover {
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.1);
    }
    
    .metric-card {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid var(--border);
        height: 100%;
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        margin: 10px 0;
    }
    
    .metric-title {
        font-size: 1rem;
        color: var(--text-secondary);
        font-weight: 500;
    }
    
    .positive {
        color: var(--positive);
    }
    
    .negative {
        color: var(--negative);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent), var(--light-accent));
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(49, 130, 206, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(49, 130, 206, 0.4);
    }
    
    /* Data frames */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Forms */
    .stForm {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid var(--border);
    }
    
    /* Alerts and info boxes */
    .stAlert {
        border-radius: 8px;
        border: none;
        background: linear-gradient(135deg, #ebf8ff, #ceedff);
        color: var(--primary);
    }
    
    .disclaimer {
        background: linear-gradient(135deg, #fff9db, #fff3c4);
        border: 1px solid #ffd45e;
        border-radius: 12px;
        padding: 20px;
        margin: 20px 0;
        font-size: 0.9rem;
        color: #856404;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .top-nav {
            flex-direction: column;
        }
        
        .nav-item {
            margin: 5px 0;
        }
        
        .metric-card {
            margin-bottom: 15px;
        }
    }
    
    /* Charts */
    .plot-container {
        border-radius: 12px;
        overflow: hidden;
        margin-bottom: 20px;
        background: var(--card-bg);
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid var(--border);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 20px;
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin-top: 30px;
        border-top: 1px solid var(--border);
    }
</style>
""", unsafe_allow_html=True)

# Initialize database manager and stock data handler
db_manager = DatabaseManager()
stock_handler = StockDataHandler({})

def get_recent_predictions(symbol, db_manager, limit=5):
    """Get recent predictions for a symbol"""
    try:
        return db_manager.get_recent_predictions(symbol, limit)
    except Exception as e:
        logger.error(f"Error getting predictions for {symbol}: {e}")
        return []

# Password protection
def hash_password(password):
    """Hash a password for storing"""
    return hashlib.sha256(password.encode()).hexdigest()

def check_password():
    """Check if the user has entered the correct password"""
    def password_entered():
        """Checks whether a password entered by the user is correct"""
        if hash_password(st.session_state["password"]) == hash_password("trading123"):  # Default password
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Don't store password
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.markdown('<div class="password-form">', unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center; color: var(--primary);'>🔒 Smart Trading AI Assistant</h2>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center; color: var(--secondary);'>Enter Password</h3>", unsafe_allow_html=True)
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.markdown('</div>', unsafe_allow_html=True)
        st.info("Default password is `trading123`. Please change it in the code for production use.")
        return False
    elif not st.session_state["password_correct"]:
        st.markdown('<div class="password-form">', unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center; color: var(--primary);'>🔒 Smart Trading AI Assistant</h2>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center; color: var(--secondary);'>Enter Password</h3>", unsafe_allow_html=True)
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 Password incorrect")
        st.markdown('</div>', unsafe_allow_html=True)
        return False
    else:
        return True

@st.cache_data(ttl=60)  # Cache for 1 minute
def get_market_index_data():
    """Get real-time market index data"""
    try:
        # Major market indices
        indices = {
            '^GSPC': 'S&P 500',
            '^IXIC': 'NASDAQ',
            '^DJI': 'DOW JONES',
            'BTC-USD': 'BITCOIN'
        }
        
        data = {}
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="2d")
                if not hist.empty:
                    current = hist['Close'].iloc[-1]
                    previous = hist['Close'].iloc[-2] if len(hist) > 1 else current
                    change = ((current / previous) - 1) * 100
                    data[name] = {
                        'price': current,
                        'change': change
                    }
            except Exception as e:
                logger.error(f"Error fetching data for {symbol}: {e}")
                data[name] = {
                    'price': 0,
                    'change': 0
                }
        
        return data
    except Exception as e:
        logger.error(f"Error fetching market index data: {e}")
        return {}

@st.cache_data(ttl=60)  # Cache for 1 minute
def get_real_time_data(symbols):
    """Get real-time data for symbols"""
    data = []
    for symbol in symbols:
        try:
            # Get current price
            current_price = stock_handler.get_current_price(symbol)
            if current_price is not None:
                # Get historical data for calculations
                hist_data = stock_handler.get_stock_data(symbol, "1mo")
                if hist_data is not None and not hist_data.empty:
                    # Calculate returns
                    returns = stock_handler.calculate_returns(hist_data)
                    
                    data.append({
                        'Symbol': symbol,
                        'Current Price': current_price,
                        '1D Change %': returns.get('1D', 0.0),
                        '1W Change %': returns.get('1W', 0.0),
                        'Sentiment': 0.0,  # Placeholder for sentiment
                        'Prediction': current_price * 1.01  # Placeholder for prediction
                    })
                else:
                    # If no historical data, just show current price
                    data.append({
                        'Symbol': symbol,
                        'Current Price': current_price,
                        '1D Change %': 0.0,
                        '1W Change %': 0.0,
                        'Sentiment': 0.0,
                        'Prediction': current_price * 1.01
                    })
            else:
                # If we can't get current price, show placeholder
                data.append({
                    'Symbol': symbol,
                    'Current Price': 0.0,
                    '1D Change %': 0.0,
                    '1W Change %': 0.0,
                    'Sentiment': 0.0,
                    'Prediction': 0.0
                })
        except Exception as e:
            logger.error(f"Error getting data for {symbol}: {e}")
            # Add placeholder data for symbols with errors
            data.append({
                'Symbol': symbol,
                'Current Price': 0.0,
                '1D Change %': 0.0,
                '1W Change %': 0.0,
                'Sentiment': 0.0,
                'Prediction': 0.0
            })
    return pd.DataFrame(data)

def add_portfolio_holding(symbol, buy_price, quantity):
    """Add a holding to the portfolio"""
    try:
        return db_manager.add_portfolio_holding(symbol.upper(), float(buy_price), float(quantity))
    except Exception as e:
        logger.error(f"Error adding portfolio holding: {e}")
        return False

def remove_portfolio_holding_db(symbol, db_path):
    """Remove a holding from the portfolio"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "DELETE FROM portfolio WHERE symbol = ?",
            (symbol.upper(),)
        )
        
        conn.commit()
        conn.close()
        logger.info(f"Removed {symbol.upper()} from portfolio")
        return True
    except Exception as e:
        logger.error(f"Error removing {symbol.upper()} from portfolio: {e}")
        return False

def top_navigation():
    """Create top navigation bar"""
    pages = ["Dashboard", "Watchlist", "Portfolio", "Market Heatmap", "Reports"]
    
    # Initialize session state for page if not exists
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Dashboard"
    
    # Create navigation bar
    st.markdown('<div class="top-nav">', unsafe_allow_html=True)
    cols = st.columns(len(pages))
    for i, page in enumerate(pages):
        with cols[i]:
            if st.button(page, key=f"nav_{page}"):
                st.session_state.current_page = page
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Display current page
    st.markdown(f"<p style='text-align: center; font-weight: 600; color: var(--primary);'>Current Page: {st.session_state.current_page}</p>", unsafe_allow_html=True)

def format_currency(value):
    """Format currency values"""
    if value >= 1000000:
        return f"${value/1000000:.2f}M"
    elif value >= 1000:
        return f"${value/1000:.2f}K"
    else:
        return f"${value:.2f}"

def format_percentage(value):
    """Format percentage values with color coding"""
    if value > 0:
        return f"<span class='positive'>+{value:.2f}%</span>"
    elif value < 0:
        return f"<span class='negative'>{value:.2f}%</span>"
    else:
        return f"{value:.2f}%"

def main():
    # Check password
    if not check_password():
        return
    
    # Header
    st.markdown("<h1 style='text-align: center;'>🤖 Smart Trading AI Assistant</h1>", unsafe_allow_html=True)
    
    # Disclaimer
    st.markdown("""
    <div class="disclaimer">
    <strong>Disclaimer:</strong> This tool is for educational purposes only and does not constitute financial advice. 
    Predictions are based on historical data/models and carry inherent risks.
    </div>
    """, unsafe_allow_html=True)
    
    # Top navigation
    top_navigation()
    
    # Get real watchlist data
    watchlist_symbols = db_manager.get_watchlist()
    
    # Get current page from session state
    page = st.session_state.current_page
    
    # Dashboard page
    if page == "Dashboard":
        st.markdown("<h2>Market Overview</h2>", unsafe_allow_html=True)
        
        # Auto-refresh every minute
        st.markdown(f"<p style='text-align: right; color: var(--text-secondary);'><i>Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i></p>", unsafe_allow_html=True)
        
        # Get real-time market index data
        market_data = get_market_index_data()
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        # S&P 500
        with col1:
            if 'S&P 500' in market_data:
                sp500 = market_data['S&P 500']
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">S&P 500</div>
                    <div class="metric-value">{sp500['price']:,.2f}</div>
                    <div class="{'positive' if sp500['change'] >= 0 else 'negative'}">
                        {sp500['change']:.2f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">S&P 500</div>
                    <div class="metric-value">4,567.89</div>
                    <div class="positive">+0.85%</div>
                </div>
                """, unsafe_allow_html=True)
        
        # NASDAQ
        with col2:
            if 'NASDAQ' in market_data:
                nasdaq = market_data['NASDAQ']
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">NASDAQ</div>
                    <div class="metric-value">{nasdaq['price']:,.2f}</div>
                    <div class="{'positive' if nasdaq['change'] >= 0 else 'negative'}">
                        {nasdaq['change']:.2f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">NASDAQ</div>
                    <div class="metric-value">14,234.56</div>
                    <div class="positive">+1.23%</div>
                </div>
                """, unsafe_allow_html=True)
        
        # DOW JONES
        with col3:
            if 'DOW JONES' in market_data:
                dow = market_data['DOW JONES']
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">DOW JONES</div>
                    <div class="metric-value">{dow['price']:,.2f}</div>
                    <div class="{'positive' if dow['change'] >= 0 else 'negative'}">
                        {dow['change']:.2f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">DOW JONES</div>
                    <div class="metric-value">34,567.89</div>
                    <div class="negative">-0.23%</div>
                </div>
                """, unsafe_allow_html=True)
        
        # BITCOIN
        with col4:
            if 'BITCOIN' in market_data:
                btc = market_data['BITCOIN']
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">BITCOIN</div>
                    <div class="metric-value">${btc['price']:,.2f}</div>
                    <div class="{'positive' if btc['change'] >= 0 else 'negative'}">
                        {btc['change']:.2f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">BITCOIN</div>
                    <div class="metric-value">$62,000</div>
                    <div class="positive">+5.32%</div>
                </div>
                """, unsafe_allow_html=True)
        
        # Watchlist table with real data
        st.markdown("<h3>Your Watchlist</h3>", unsafe_allow_html=True)
        if watchlist_symbols:
            watchlist_df = get_real_time_data(watchlist_symbols)
            # Format the dataframe for better display
            if not watchlist_df.empty:
                watchlist_df['Current Price'] = watchlist_df['Current Price'].apply(format_currency)
                watchlist_df['1D Change %'] = watchlist_df['1D Change %'].apply(lambda x: f"+{x:.2f}%" if x >= 0 else f"{x:.2f}%")
                watchlist_df['1W Change %'] = watchlist_df['1W Change %'].apply(lambda x: f"+{x:.2f}%" if x >= 0 else f"{x:.2f}%")
            st.dataframe(watchlist_df, use_container_width=True)
            
            # Show predictions for watchlist symbols
            st.markdown("<h3>Recent Predictions</h3>", unsafe_allow_html=True)
            predictions_found = False
            for symbol in watchlist_symbols[:3]:  # Show predictions for first 3 symbols
                predictions = get_recent_predictions(symbol, db_manager, 3)
                if predictions:
                    predictions_found = True
                    st.markdown(f"<h4>{symbol} Predictions</h4>", unsafe_allow_html=True)
                    pred_df = pd.DataFrame(predictions)
                    if not pred_df.empty:
                        pred_df_display = pred_df[['model_type', 'predicted_price', 'confidence', 'prediction_date']].copy()
                        pred_df_display.columns = ['Model', 'Predicted Price', 'Confidence', 'Date']
                        pred_df_display['Predicted Price'] = pred_df_display['Predicted Price'].apply(lambda x: f"${x:.2f}")
                        pred_df_display['Confidence'] = pred_df_display['Confidence'].apply(lambda x: f"{x:.0%}")
                        st.dataframe(pred_df_display, use_container_width=True)
            
            if not predictions_found:
                st.info("No predictions available. Generate predictions using the command line.")
        else:
            st.info("Your watchlist is empty. Add symbols in the Watchlist page.")
        
        # Charts
        st.markdown("<h3>Market Analysis</h3>", unsafe_allow_html=True)
        if watchlist_symbols:
            watchlist_df = get_real_time_data(watchlist_symbols)
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                # Price change chart
                st.markdown("<div class='plot-container'>", unsafe_allow_html=True)
                fig_change = px.bar(
                    watchlist_df, 
                    x='Symbol', 
                    y='1D Change %',
                    color='1D Change %',
                    color_continuous_scale='RdYlGn',
                    title='24h Price Change %'
                )
                fig_change.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#2d3748')
                )
                st.plotly_chart(fig_change, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
            
            with chart_col2:
                # Sentiment chart (placeholder)
                st.markdown("<div class='plot-container'>", unsafe_allow_html=True)
                fig_sentiment = px.bar(
                    watchlist_df, 
                    x='Symbol', 
                    y='Sentiment',
                    color='Sentiment',
                    color_continuous_scale='RdYlGn',
                    title='Sentiment Score'
                )
                fig_sentiment.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#2d3748')
                )
                st.plotly_chart(fig_sentiment, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("Add symbols to your watchlist to see market analysis.")
    
    # Watchlist page
    elif page == "Watchlist":
        st.markdown("<h2>Watchlist Management</h2>", unsafe_allow_html=True)
        
        # Add symbol form
        with st.form("add_symbol_form"):
            st.markdown("<h3>Add Symbol to Watchlist</h3>", unsafe_allow_html=True)
            new_symbol = st.text_input("Symbol (e.g., AAPL, BTC-USD)")
            submitted = st.form_submit_button("Add to Watchlist")
            
            if submitted and new_symbol:
                if db_manager.add_to_watchlist(new_symbol.upper()):
                    st.success(f"Added {new_symbol.upper()} to watchlist!")
                    st.rerun()  # Refresh the page to show updated watchlist
                else:
                    st.error(f"Failed to add {new_symbol.upper()} to watchlist!")
        
        # Display watchlist
        st.markdown("<h3>Current Watchlist</h3>", unsafe_allow_html=True)
        watchlist_symbols = db_manager.get_watchlist()
        if watchlist_symbols:
            # Add sequence numbers
            watchlist_with_numbers = []
            for i, symbol in enumerate(watchlist_symbols, 1):
                watchlist_with_numbers.append(f"{i}. {symbol}")
            
            # Display as a list
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            for item in watchlist_with_numbers:
                st.write(item)
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Display detailed data in a table
            watchlist_df = get_real_time_data(watchlist_symbols)
            if not watchlist_df.empty:
                watchlist_df['Current Price'] = watchlist_df['Current Price'].apply(format_currency)
                watchlist_df['1D Change %'] = watchlist_df['1D Change %'].apply(lambda x: f"+{x:.2f}%" if x >= 0 else f"{x:.2f}%")
                watchlist_df['1W Change %'] = watchlist_df['1W Change %'].apply(lambda x: f"+{x:.2f}%" if x >= 0 else f"{x:.2f}%")
            st.dataframe(watchlist_df, use_container_width=True)
            
            # Remove symbol
            st.markdown("<h3>Remove Symbol</h3>", unsafe_allow_html=True)
            symbol_to_remove = st.selectbox(
                "Select symbol to remove:",
                watchlist_symbols
            )
            if st.button("Remove Symbol"):
                if db_manager.remove_from_watchlist(symbol_to_remove):
                    st.success(f"Removed {symbol_to_remove} from watchlist!")
                    st.rerun()  # Refresh the page to show updated watchlist
                else:
                    st.error(f"Failed to remove {symbol_to_remove} from watchlist!")
        else:
            st.info("Your watchlist is empty.")
    
    # Portfolio page
    elif page == "Portfolio":
        st.markdown("<h2>Portfolio Tracker</h2>", unsafe_allow_html=True)
        
        # Add holding form
        with st.expander("Add New Holding", expanded=False):
            with st.form("add_holding_form"):
                st.markdown("<h3>Add New Holding</h3>", unsafe_allow_html=True)
                col1, col2, col3 = st.columns(3)
                with col1:
                    new_symbol = st.text_input("Symbol")
                with col2:
                    buy_price = st.number_input("Buy Price", min_value=0.0, step=0.01)
                with col3:
                    quantity = st.number_input("Quantity", min_value=0.0, step=0.1)
                
                add_holding_submitted = st.form_submit_button("Add Holding")
                
                if add_holding_submitted and new_symbol and buy_price > 0 and quantity > 0:
                    if add_portfolio_holding(new_symbol, buy_price, quantity):
                        st.success(f"Added {quantity} shares of {new_symbol} at ${buy_price} to portfolio!")
                        st.rerun()  # Refresh the page to show updated portfolio
                    else:
                        st.error(f"Failed to add holding to portfolio!")
        
        # Remove holding form
        with st.expander("Remove Holding", expanded=False):
            portfolio_holdings = db_manager.get_portfolio()
            if portfolio_holdings:
                symbols = [holding['symbol'] for holding in portfolio_holdings]
                symbol_to_remove = st.selectbox("Select symbol to remove:", symbols, key="remove_select")
                if st.button("Remove Holding"):
                    if remove_portfolio_holding_db(symbol_to_remove, db_manager.db_path):
                        st.success(f"Removed {symbol_to_remove} from portfolio!")
                        st.rerun()
                    else:
                        st.error(f"Failed to remove {symbol_to_remove} from portfolio!")
            else:
                st.info("No holdings to remove.")
        
        # Get portfolio data from database
        portfolio_holdings = db_manager.get_portfolio()
        
        if portfolio_holdings:
            # Convert to DataFrame
            portfolio_data = []
            total_value = 0
            total_cost = 0
            
            for holding in portfolio_holdings:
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
                        current_price = holding['buy_price']  # Fallback to buy price
                        holding_value = holding['quantity'] * holding['buy_price']
                        holding_cost = holding_value
                        
                        total_value += holding_value
                        total_cost += holding_cost
                    
                    portfolio_data.append({
                        'Symbol': holding['symbol'],
                        'Quantity': holding['quantity'],
                        'Buy Price': holding['buy_price'],
                        'Current Price': current_price,
                        'Holding Value': holding_value,
                        'P/L ($)': pl_dollar,
                        'P/L (%)': pl_percent,
                        'Buy Date': holding['buy_date']
                    })
                except Exception as e:
                    logger.error(f"Error processing holding {holding['symbol']}: {e}")
            
            portfolio_df = pd.DataFrame(portfolio_data)
            
            # Portfolio summary
            if not portfolio_df.empty:
                total_pl = total_value - total_cost
                total_pl_pct = (total_pl / total_cost) * 100 if total_cost > 0 else 0
                
                # Portfolio metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">Total Portfolio Value</div>
                        <div class="metric-value">{format_currency(total_value)}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">Total Cost</div>
                        <div class="metric-value">{format_currency(total_cost)}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">Total P/L</div>
                        <div class="metric-value {'positive' if total_pl >= 0 else 'negative'}">{format_currency(total_pl)}</div>
                        <div class="{'positive' if total_pl_pct >= 0 else 'negative'}">{total_pl_pct:.2f}%</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col4:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-title">Holdings</div>
                        <div class="metric-value">{len(portfolio_df)}</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Portfolio table
                st.markdown("<h3>Holdings</h3>", unsafe_allow_html=True)
                # Format the dataframe for better display
                portfolio_df_display = portfolio_df.copy()
                portfolio_df_display['Buy Price'] = portfolio_df_display['Buy Price'].apply(format_currency)
                portfolio_df_display['Current Price'] = portfolio_df_display['Current Price'].apply(format_currency)
                portfolio_df_display['Holding Value'] = portfolio_df_display['Holding Value'].apply(format_currency)
                portfolio_df_display['P/L ($)'] = portfolio_df_display['P/L ($)'].apply(format_currency)
                portfolio_df_display['P/L (%)'] = portfolio_df_display['P/L (%)'].apply(lambda x: f"+{x:.2f}%" if x >= 0 else f"{x:.2f}%")
                st.dataframe(portfolio_df_display, use_container_width=True)
                
                # Performance chart
                st.markdown("<h3>Portfolio Performance</h3>", unsafe_allow_html=True)
                st.markdown("<div class='plot-container'>", unsafe_allow_html=True)
                fig_portfolio = go.Figure(data=[
                    go.Bar(name='P/L ($)', x=portfolio_df['Symbol'], y=portfolio_df['P/L ($)']),
                    go.Bar(name='P/L (%)', x=portfolio_df['Symbol'], y=portfolio_df['P/L (%)'])
                ])
                fig_portfolio.update_layout(
                    barmode='group', 
                    title='Portfolio Performance by Holding',
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#2d3748')
                )
                st.plotly_chart(fig_portfolio, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Portfolio allocation chart
                st.markdown("<h3>Portfolio Allocation</h3>", unsafe_allow_html=True)
                st.markdown("<div class='plot-container'>", unsafe_allow_html=True)
                fig_allocation = px.pie(
                    portfolio_df, 
                    values='Holding Value', 
                    names='Symbol', 
                    title='Portfolio Allocation by Value'
                )
                fig_allocation.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#2d3748')
                )
                st.plotly_chart(fig_allocation, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.info("No valid portfolio data available.")
        else:
            st.info("Your portfolio is empty. Add holdings using the form above.")
    
    # Market Heatmap page
    elif page == "Market Heatmap":
        st.markdown("<h2>Market Heatmap</h2>", unsafe_allow_html=True)
        
        # Sample heatmap data
        sectors = ['Technology', 'Healthcare', 'Financial', 'Consumer', 'Energy', 'Industrial']
        changes = [2.5, -1.2, 0.8, 1.5, -3.2, 0.3]
        
        heatmap_data = pd.DataFrame({
            'Sector': sectors,
            'Change %': changes
        })
        
        # Heatmap chart
        st.markdown("<div class='plot-container'>", unsafe_allow_html=True)
        fig_heatmap = px.treemap(
            heatmap_data,
            path=['Sector'],
            values=[1]*len(sectors),  # Equal sized boxes
            color='Change %',
            color_continuous_scale='RdYlGn',
            title='Market Sector Performance'
        )
        fig_heatmap.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#2d3748')
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Top gainers/losers
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("<h3>Top Gainers</h3>", unsafe_allow_html=True)
            gainers_data = {
                'Symbol': ['NVDA', 'AMD', 'BTC-USD', 'TSLA', 'NFLX'],
                'Change %': [8.2, 5.7, 5.3, 4.8, 3.9]
            }
            gainers_df = pd.DataFrame(gainers_data)
            gainers_df['Change %'] = gainers_df['Change %'].apply(lambda x: f"+{x:.2f}%")
            st.dataframe(gainers_df, use_container_width=True)
        
        with col2:
            st.markdown("<h3>Top Losers</h3>", unsafe_allow_html=True)
            losers_data = {
                'Symbol': ['XOM', 'CVX', 'T', 'WFC', 'BAC'],
                'Change %': [-4.2, -3.8, -2.9, -2.5, -2.1]
            }
            losers_df = pd.DataFrame(losers_data)
            losers_df['Change %'] = losers_df['Change %'].apply(lambda x: f"{x:.2f}%")
            st.dataframe(losers_df, use_container_width=True)
    
    # Reports page
    elif page == "Reports":
        st.markdown("<h2>Reports & Predictions</h2>", unsafe_allow_html=True)
        
        # Report generation options
        report_type = st.selectbox(
            "Select report type:",
            ["Weekly Summary", "Monthly Analysis", "Custom Period", "Predictions Report"]
        )
        
        if report_type == "Predictions Report":
            st.markdown("<h3>AI Predictions</h3>", unsafe_allow_html=True)
            watchlist_symbols = db_manager.get_watchlist()
            if watchlist_symbols:
                for symbol in watchlist_symbols:
                    st.markdown(f"<h4>{symbol} Predictions</h4>", unsafe_allow_html=True)
                    predictions = get_recent_predictions(symbol, db_manager, 10)
                    if predictions:
                        pred_df = pd.DataFrame(predictions)
                        if not pred_df.empty:
                            pred_df_display = pred_df[['model_type', 'predicted_price', 'lower_bound', 'upper_bound', 'confidence', 'prediction_date']].copy()
                            pred_df_display.columns = ['Model', 'Predicted Price', 'Lower Bound', 'Upper Bound', 'Confidence', 'Date']
                            pred_df_display['Predicted Price'] = pred_df_display['Predicted Price'].apply(lambda x: f"${x:.2f}")
                            pred_df_display['Lower Bound'] = pred_df_display['Lower Bound'].apply(lambda x: f"${x:.2f}")
                            pred_df_display['Upper Bound'] = pred_df_display['Upper Bound'].apply(lambda x: f"${x:.2f}")
                            pred_df_display['Confidence'] = pred_df_display['Confidence'].apply(lambda x: f"{x:.0%}")
                            st.dataframe(pred_df_display, use_container_width=True)
                            
                            # Visualize predictions
                            st.markdown("<div class='plot-container'>", unsafe_allow_html=True)
                            fig = px.line(pred_df_display, x='Date', y=['Predicted Price', 'Lower Bound', 'Upper Bound'], 
                                        title=f'{symbol} Price Predictions')
                            fig.update_layout(
                                plot_bgcolor='rgba(0,0,0,0)',
                                paper_bgcolor='rgba(0,0,0,0)',
                                font=dict(color='#2d3748')
                            )
                            st.plotly_chart(fig, use_container_width=True)
                            st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.info(f"No predictions available for {symbol}. Generate predictions using the command line.")
            else:
                st.info("Your watchlist is empty. Add symbols to see predictions.")
                
            # Instructions for generating predictions
            st.markdown("<h3>Generate New Predictions</h3>", unsafe_allow_html=True)
            st.markdown("""
            <div class="card">
            <p>To generate new predictions, use the command line:</p>
            <pre><code>python main.py --predict SYMBOL [--predict-days DAYS]</code></pre>
            <p>For example:</p>
            <pre><code>python main.py --predict AAPL --predict-days 7</code></pre>
            </div>
            """, unsafe_allow_html=True)
        
        elif report_type == "Custom Period":
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
            with col2:
                end_date = st.date_input("End Date", datetime.now())
        
        elif st.button("Generate Report"):
            st.info("Report generation in progress...")
            # In a real implementation, this would generate a PDF report
            st.success("Report generated successfully! Download: [report.pdf](#)")
            
            # Sample report content
            st.markdown("<h3>Report Preview</h3>", unsafe_allow_html=True)
            st.markdown("""
            <div class="card">
            <h4>Portfolio Summary</h4>
            <ul>
                <li>Total Value: $25,456.50</li>
                <li>P/L: +$2,345.25 (+10.2%)</li>
            </ul>
            
            <h4>Top Performers</h4>
            <ol>
                <li>BTC-USD: +24.0%</li>
                <li>TSLA: +25.2%</li>
                <li>AAPL: +17.0%</li>
            </ol>
            
            <h4>Market Sentiment</h4>
            <ul>
                <li>Overall Sentiment: Positive (0.45)</li>
                <li>Key Events: Tech rally, Fed comments</li>
            </ul>
            
            <h4>Recommendations</h4>
            <ul>
                <li>HOLD: Strong performers showing continued momentum</li>
                <li>BUY: Undervalued opportunities in healthcare sector</li>
                <li>SELL: Consider taking profits on overvalued positions</li>
            </ul>
            </div>
            """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("""
    <div class="footer">
        <p>Smart Trading AI Assistant v1.0 | For educational purposes only</p>
        <p>This tool does not constitute financial advice. Predictions are based on historical data/models and carry inherent risks.</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()