"""
LSTM model for stock/crypto price prediction (optional)
"""

import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import logging
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

class LSTMModel(nn.Module):
    """LSTM neural network for time series prediction"""
    
    def __init__(self, input_size=1, hidden_layer_size=50, output_size=1, num_layers=2):
        super(LSTMModel, self).__init__()
        self.hidden_layer_size = hidden_layer_size
        self.num_layers = num_layers
        
        self.lstm = nn.LSTM(input_size, hidden_layer_size, num_layers, batch_first=True)
        self.linear = nn.Linear(hidden_layer_size, output_size)
        
    def forward(self, input_seq):
        h_0 = torch.zeros(self.num_layers, input_seq.size(0), self.hidden_layer_size)
        c_0 = torch.zeros(self.num_layers, input_seq.size(0), self.hidden_layer_size)
        
        lstm_out, _ = self.lstm(input_seq, (h_0, c_0))
        predictions = self.linear(lstm_out[:, -1])
        return predictions

class LSTMPredictor:
    """LSTM-based price predictor"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.model = None
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.sequence_length = 60  # Use 60 days of data to predict next day
    
    def prepare_data(self, data: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM model"""
        try:
            # Use closing prices
            prices = data['Close'].values.reshape(-1, 1)
            
            # Scale the data
            scaled_data = self.scaler.fit_transform(prices)
            
            # Create sequences
            X, y = [], []
            for i in range(self.sequence_length, len(scaled_data)):
                X.append(scaled_data[i-self.sequence_length:i, 0])
                y.append(scaled_data[i, 0])
            
            X, y = np.array(X), np.array(y)
            
            # Reshape for LSTM [samples, time steps, features]
            X = np.reshape(X, (X.shape[0], X.shape[1], 1))
            
            return X, y
        except Exception as e:
            logger.error(f"Error preparing data for LSTM: {e}")
            return np.array([]), np.array([])
    
    def train(self, data: pd.DataFrame, epochs: int = 50) -> bool:
        """Train the LSTM model"""
        try:
            # Prepare data
            X, y = self.prepare_data(data)
            
            if X.size == 0 or y.size == 0:
                logger.warning("No data to train on")
                return False
            
            # Convert to PyTorch tensors
            X_train = torch.FloatTensor(X)
            y_train = torch.FloatTensor(y)
            
            # Initialize model
            self.model = LSTMModel()
            loss_function = nn.MSELoss()
            optimizer = torch.optim.Adam(self.model.parameters(), lr=0.001)
            
            # Training loop
            for epoch in range(epochs):
                self.model.train()
                optimizer.zero_grad()
                
                y_pred = self.model(X_train)
                loss = loss_function(y_pred.squeeze(), y_train)
                
                loss.backward()
                optimizer.step()
                
                if epoch % 10 == 0:
                    logger.info(f'Epoch {epoch}, Loss: {loss.item()}')
            
            return True
        except Exception as e:
            logger.error(f"Error training LSTM model: {e}")
            return False
    
    def predict(self, data: pd.DataFrame, days: int = 7) -> Optional[List[float]]:
        """Make predictions for future days"""
        try:
            if self.model is None:
                logger.warning("Model not trained yet")
                return None
            
            # Get the last sequence from the data
            prices = data['Close'].values.reshape(-1, 1)
            scaled_data = self.scaler.transform(prices)
            
            # Start with the last sequence
            last_sequence = scaled_data[-self.sequence_length:].reshape(1, -1)
            predictions = []
            
            self.model.eval()
            with torch.no_grad():
                for _ in range(days):
                    # Reshape for LSTM
                    X_test = torch.FloatTensor(last_sequence.reshape((1, self.sequence_length, 1)))
                    
                    # Get prediction
                    pred = self.model(X_test)
                    pred_value = pred.item()
                    predictions.append(pred_value)
                    
                    # Update sequence for next prediction
                    last_sequence = np.append(last_sequence[:, 1:], [[pred_value]], axis=1)
            
            # Inverse transform to get actual prices
            predictions = np.array(predictions).reshape(-1, 1)
            predictions = self.scaler.inverse_transform(predictions)
            
            return predictions.flatten().tolist()
        except Exception as e:
            logger.error(f"Error making LSTM predictions: {e}")
            return None

if __name__ == "__main__":
    # Example usage
    # This would typically be run with actual stock data
    pass