"""
Sentiment analysis using Hugging Face Transformers
"""

import requests
import logging
from typing import Dict, List, Optional, Tuple
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    """Sentiment analysis using FinBERT or DistilBERT"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.model_name = "ProsusAI/finbert"  # Default to FinBERT
        self.sentiment_pipeline = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the sentiment analysis model"""
        try:
            logger.info(f"Loading sentiment model: {self.model_name}")
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                tokenizer=self.model_name
            )
            logger.info("Sentiment model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading sentiment model: {e}")
            logger.info("Falling back to DistilBERT")
            try:
                self.model_name = "distilbert-base-uncased-finetuned-sst-2-english"
                self.sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model=self.model_name,
                    tokenizer=self.model_name
                )
                logger.info("DistilBERT model loaded successfully")
            except Exception as e2:
                logger.error(f"Error loading fallback model: {e2}")
                self.sentiment_pipeline = None
    
    def analyze_sentiment(self, text: str) -> Optional[Dict]:
        """Analyze sentiment of a text"""
        try:
            if self.sentiment_pipeline is None:
                logger.warning("Sentiment pipeline not initialized")
                return None
            
            result = self.sentiment_pipeline(text)[0]
            
            # Convert to score between -1 and 1
            if result['label'] == 'POSITIVE':
                score = result['score']
            elif result['label'] == 'NEGATIVE':
                score = -result['score']
            else:  # NEUTRAL
                score = 0.0
            
            return {
                'text': text,
                'label': result['label'],
                'confidence': result['score'],
                'score': score
            }
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return None
    
    def analyze_multiple(self, texts: List[str]) -> List[Dict]:
        """Analyze sentiment of multiple texts"""
        results = []
        for text in texts:
            result = self.analyze_sentiment(text)
            if result:
                results.append(result)
        return results
    
    def get_aggregate_score(self, texts: List[str]) -> float:
        """Get aggregate sentiment score for multiple texts"""
        try:
            results = self.analyze_multiple(texts)
            if not results:
                return 0.0
            
            scores = [r['score'] for r in results]
            return float(np.mean(scores))
        except Exception as e:
            logger.error(f"Error calculating aggregate score: {e}")
            return 0.0

class NewsFetcher:
    """Fetch news for sentiment analysis"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"
    
    def fetch_news(self, query: str, days: int = 1) -> List[str]:
        """Fetch recent news articles for a query"""
        try:
            from datetime import datetime, timedelta
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            params = {
                'q': query,
                'from': start_date.strftime('%Y-%m-%d'),
                'to': end_date.strftime('%Y-%m-%d'),
                'sortBy': 'publishedAt',
                'apiKey': self.api_key,
                'language': 'en'
            }
            
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            articles = response.json().get('articles', [])
            headlines = [article['title'] for article in articles if article.get('title')]
            
            return headlines
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []

if __name__ == "__main__":
    # Example usage
    analyzer = SentimentAnalyzer({})
    
    # Test with sample text
    sample_text = "The stock market is performing exceptionally well today with strong gains across multiple sectors."
    result = analyzer.analyze_sentiment(sample_text)
    print(f"Sentiment result: {result}")
    
    # Test aggregate score
    sample_texts = [
        "The company reported strong quarterly earnings, exceeding analyst expectations.",
        "Investors are concerned about the economic outlook and potential recession.",
        "The new product launch has been very successful in the market."
    ]
    
    aggregate_score = analyzer.get_aggregate_score(sample_texts)
    print(f"Aggregate sentiment score: {aggregate_score}")