"""
Sentiment analysis module simulating LLM-based classification of financial news.
Uses rule-based logic with keyword matching to classify sentiment.
"""

import re
from typing import Dict, Tuple
import config


class SentimentAnalyzer:
    """
    Simulates GPT-4 sentiment analysis for financial news.
    Classifies text as Positive, Negative, or Neutral with a score from -1 to +1.
    """
    
    def __init__(self):
        """Initialize the sentiment analyzer with keyword dictionaries."""
        self.positive_keywords = config.SENTIMENT_KEYWORDS["positive"]
        self.negative_keywords = config.SENTIMENT_KEYWORDS["negative"]
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment of financial text.
        
        Args:
            text: Article title, description, or content
            
        Returns:
            Dictionary with keys: sentiment (Positive/Negative/Neutral), 
            score (-1 to +1), confidence (0 to 1)
        """
        if not text:
            return {
                "sentiment": "Neutral",
                "score": 0.0,
                "confidence": 0.5
            }
        
        text_lower = text.lower()
        
        # Count positive and negative keywords
        positive_count = sum(1 for keyword in self.positive_keywords 
                            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower))
        negative_count = sum(1 for keyword in self.negative_keywords 
                            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower))
        
        # Calculate sentiment score
        total_keywords = positive_count + negative_count
        
        if total_keywords == 0:
            sentiment = "Neutral"
            score = 0.0
            confidence = 0.5
        else:
            # Score from -1 (very negative) to +1 (very positive)
            score = (positive_count - negative_count) / max(total_keywords, 1)
            
            # Normalize score to -1 to +1 range with dampening
            score = max(-1.0, min(1.0, score))
            
            # Determine sentiment category
            if score > 0.2:
                sentiment = "Positive"
            elif score < -0.2:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"
            
            # Confidence based on number of keywords found
            confidence = min(0.95, 0.5 + (total_keywords * 0.1))
        
        return {
            "sentiment": sentiment,
            "score": round(score, 2),
            "confidence": round(confidence, 2),
            "positive_signals": positive_count,
            "negative_signals": negative_count
        }
    
    def analyze_article(self, article: Dict) -> Dict:
        """
        Analyze sentiment of a complete news article.
        
        Args:
            article: Dictionary with title, description, and content
            
        Returns:
            Article dictionary with added sentiment analysis
        """
        # Combine title, description, and content for analysis
        text_parts = [
            article.get("title", ""),
            article.get("description", ""),
            article.get("content", "")
        ]
        combined_text = " ".join(filter(None, text_parts))
        
        sentiment_result = self.analyze_sentiment(combined_text)
        
        # Add sentiment to article
        article_with_sentiment = article.copy()
        article_with_sentiment["sentiment"] = sentiment_result
        
        return article_with_sentiment
    
    def batch_analyze(self, articles: list) -> list:
        """
        Analyze sentiment for multiple articles.
        
        Args:
            articles: List of article dictionaries
            
        Returns:
            List of articles with sentiment analysis added
        """
        return [self.analyze_article(article) for article in articles]
    
    def get_average_sentiment(self, articles: list) -> float:
        """
        Calculate average sentiment score across multiple articles.
        
        Args:
            articles: List of articles with sentiment analysis
            
        Returns:
            Average sentiment score from -1 to +1
        """
        if not articles:
            return 0.0
        
        scores = []
        for article in articles:
            if "sentiment" in article and "score" in article["sentiment"]:
                scores.append(article["sentiment"]["score"])
        
        return round(sum(scores) / len(scores), 2) if scores else 0.0


# Singleton instance
_sentiment_analyzer = None

def get_sentiment_analyzer() -> SentimentAnalyzer:
    """Get or create the SentimentAnalyzer singleton instance."""
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentAnalyzer()
    return _sentiment_analyzer
