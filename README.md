# Smart Trading AI Assistant 🤖📈

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A comprehensive Python application for monitoring U.S. stock and cryptocurrency markets with AI-powered predictions, sentiment analysis, portfolio tracking, and real-time alerts.

**Note**: This tool is for educational purposes only and does not constitute financial advice. Predictions are based on historical data/models and carry inherent risks.

## 🚀 Quick Start

1. Clone the repository:
   ```bash
   git clone https://github.com/pksingh-sme/trading-portfolio.git
   cd trading-portfolio
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. Configure the application:
   ```bash
   # Edit config.yaml with your preferences
   ```

6. Run the application:
   ```bash
   python main.py
   ```

## 🔒 Production Security

The application now includes password protection for the dashboard:
- **Default Password**: `trading123`
- **Change Password**: Modify the `check_password()` function in `dashboard/app.py`
- **Security Features**: SHA-256 hashed passwords, secure session management

## 📊 Dashboard

Start the interactive dashboard with live data refresh:
```bash
python main.py --dashboard
```

The dashboard features:
- **Top Navigation Bar**: Modern interface with page navigation at the top
- **Password Protection**: Secure access to the application
- **Real-time market indices tracking** (S&P 500, NASDAQ, DOW JONES, BITCOIN)
- **Auto-refresh every minute** for up-to-date information
- **Watchlist management** with sequence numbering
- **Portfolio tracking** with add/remove holdings functionality
- **Performance visualization** with interactive charts

## 🏗️ Project Structure

```
trading-portfolio/
├── main.py                 # Entry point
├── config.yaml             # Configuration file
├── config.yaml.example     # Configuration template
├── .env.example           # Environment variables template
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── data/                  # Data retrieval modules
│   ├── __init__.py
│   ├── stock_data.py      # Stock data handler
│   └── crypto_data.py     # Crypto data handler
├── models/                # AI models and prediction logic
│   ├── __init__.py
│   ├── prophet_model.py   # Prophet prediction model
│   ├── lstm_model.py      # LSTM prediction model
│   └── sentiment.py       # Sentiment analysis
├── dashboard/             # Streamlit dashboard
│   ├── __init__.py
│   └── app.py             # Dashboard application
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── alerts.py          # Alert system
│   ├── database.py        # Database operations
│   └── scheduler.py       # Task scheduler
├── reports/               # Report generation
│   ├── __init__.py
│   └── generator.py       # PDF report generator
└── tests/                 # Unit tests
    ├── __init__.py
    ├── test_data.py
    ├── test_models.py
    ├── test_utils.py
    └── test_reports.py
```

## ⚙️ Configuration

### Environment Variables (.env)

Create a `.env` file with your API keys:

```env
# Twilio for SMS alerts (https://twilio.com)
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=your_twilio_phone_number

# Email settings for alerts
EMAIL_ADDRESS=your_email_address
EMAIL_PASSWORD=your_email_password

# CoinGecko API (optional, for crypto data)
COINGECKO_API_KEY=your_coingecko_api_key
```

### Application Settings (config.yaml)

```yaml
# Market settings
market_hours:
  start: "09:30"
  end: "16:00"
  timezone: "US/Eastern"

# Watchlist
watchlist:
  - "AAPL"
  - "TSLA"
  - "BTC-USD"

# Alert settings
alert_thresholds:
  price_change:
    daily: 5.0       # Percent change in 1 day
    weekly: 5.0      # Percent change in 1 week
  volume_spike: 2.0  # Multiplier for volume spike detection

# Prediction settings
prediction:
  model: "prophet"  # or "lstm"
  days: 7           # Number of days to predict

# Enabled features
features:
  crypto: true
  sentiment_analysis: true
  email_alerts: false
  sms_alerts: false
```

## ▶️ Usage

### Command Line Interface

```bash
# Start the main application
python main.py

# Start the Streamlit dashboard with live data
python main.py --dashboard

# Add symbol to watchlist
python main.py --add SYMBOL

# Remove symbol from watchlist
python main.py --remove SYMBOL

# Export watchlist to CSV
python main.py --export-watchlist

# Export portfolio to CSV
python main.py --export-portfolio

# Generate price prediction
python main.py --predict SYMBOL [--predict-days DAYS]

# Check for triggered alerts
python main.py --check-alerts

# Add portfolio holding
python main.py --add-holding SYMBOL BUY_PRICE QUANTITY

# Run as daemon/service
python main.py --daemon
```

### Dashboard Features

The web dashboard provides:
- **Market Overview**: Real-time market indices with auto-refresh
- **Watchlist**: Manage tracked symbols with sequence numbering
- **Portfolio**: Track investments with real-time valuation
- **Market Heatmap**: Sector performance visualization
- **Reports**: Generate analysis reports

## 🧪 Testing

Run unit tests with pytest:
```bash
pytest tests/
```

## 🛡️ Disclaimer

This tool is for educational purposes only and does not constitute financial advice. Predictions are based on historical data/models and carry inherent risks. Always do your own research before making investment decisions.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.