"""
Prophet model for stock/crypto price prediction
"""

import pandas as pd
import numpy as np
from prophet import Prophet
import logging
from typing import Dict, List, Optional, Tuple
import warnings

# Suppress Prophet warnings
warnings.filterwarnings("ignore")

logger = logging.getLogger(__name__)

class ProphetPredictor:
    """Prophet-based price predictor"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.model = None
    
    def prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare data for Prophet model"""
        # Prophet requires 'ds' (date) and 'y' (value) columns
        df = data.reset_index()[['Date', 'Close']].copy()
        df.columns = ['ds', 'y']
        # Remove timezone information if present
        if hasattr(df['ds'], 'dt') and df['ds'].dt.tz is not None:
            df['ds'] = df['ds'].dt.tz_localize(None)
        # Ensure ds is datetime
        df['ds'] = pd.to_datetime(df['ds'])
        return df
    
    def train(self, data: pd.DataFrame) -> bool:
        """Train the Prophet model"""
        try:
            # Prepare data
            df = self.prepare_data(data)
            
            # Initialize and fit model
            self.model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=True
            )
            self.model.fit(df)
            return True
        except Exception as e:
            logger.error(f"Error training Prophet model: {e}")
            return False
    
    def predict(self, periods: int = 7) -> Optional[pd.DataFrame]:
        """Make predictions for future periods"""
        try:
            if self.model is None:
                logger.warning("Model not trained yet")
                return None
            
            # Create future dataframe
            future = self.model.make_future_dataframe(periods=periods)
            
            # Make predictions
            forecast = self.model.predict(future)
            
            # Return only future predictions
            return forecast.tail(periods)
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            return None
    
    def get_forecast_range(self, forecast: pd.DataFrame) -> Dict[str, float]:
        """Extract forecast range with confidence intervals"""
        try:
            if forecast is None or forecast.empty:
                return {}
            
            # Get the last prediction
            last_row = forecast.iloc[-1]
            
            return {
                'date': last_row['ds'],
                'predicted_price': last_row['yhat'],
                'lower_bound': last_row['yhat_lower'],
                'upper_bound': last_row['yhat_upper'],
                'confidence': 0.8  # Prophet default
            }
        except Exception as e:
            logger.error(f"Error getting forecast range: {e}")
            return {}

if __name__ == "__main__":
    # Example usage
    # This would typically be run with actual stock data
    pass