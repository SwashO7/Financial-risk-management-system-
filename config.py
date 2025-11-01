"""
Configuration management for AI Financial Risk Management application.
Loads environment variables and provides centralized settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# API Keys
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

# Application Settings
APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
APP_PORT = int(os.getenv("APP_PORT", 8000))
DEBUG_MODE = os.getenv("DEBUG_MODE", "True").lower() == "true"

# Model Paths
XGBOOST_MODEL_PATH = BASE_DIR / os.getenv("XGBOOST_MODEL_PATH", "ml_models/saved_models/xgboost_model.pkl")
FAISS_INDEX_PATH = BASE_DIR / os.getenv("FAISS_INDEX_PATH", "ml_models/saved_models/faiss_index.index")

# Embedding Model
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# News API Settings
NEWS_API_BASE_URL = "https://newsapi.org/v2"
NEWS_CATEGORIES = ["business", "technology"]
NEWS_LANGUAGE = "en"
NEWS_PAGE_SIZE = 30  # Increased to fetch top 30 articles
NEWS_SORT_BY = "publishedAt"  # Sort by most recent first
NEWS_DOMAINS = "bloomberg.com,reuters.com,wsj.com,ft.com,cnbc.com,marketwatch.com"  # High-quality sources

# Enhanced financial news keywords for better relevance
NEWS_KEYWORDS = [
    "finance", "market risk", "economy", "inflation", "investment trends",
    "stock market", "banking", "financial crisis", "interest rates", 
    "economic growth", "recession", "bull market", "bear market",
    "portfolio", "hedge fund", "venture capital", "IPO", "merger"
]

# Risk Prediction Settings
RISK_THRESHOLDS = {
    "low": 0.3,      # Probability < 0.3 = Low Risk
    "medium": 0.7,   # 0.3 <= Probability < 0.7 = Medium Risk
    "high": 1.0      # Probability >= 0.7 = High Risk
}

# RAG Settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RETRIEVAL = 3
MAX_CONTEXT_LENGTH = 2000

# Feature columns for XGBoost model (Lending Club style)
FEATURE_COLUMNS = [
    "loan_amount",
    "annual_income",
    "dti",  # Debt-to-income ratio
    "credit_score",
    "employment_length",
    "loan_term",
    "interest_rate",
    "sentiment_score"  # RAG-derived feature
]

# Sentiment Analysis
SENTIMENT_KEYWORDS = {
    "positive": ["surge", "growth", "profit", "gain", "success", "bullish", "rally", 
                 "increase", "high", "strong", "positive", "boost", "rise", "up"],
    "negative": ["crash", "loss", "decline", "fall", "bearish", "drop", "risk", 
                 "concern", "warning", "debt", "default", "crisis", "down", "weak", "negative"]
}
