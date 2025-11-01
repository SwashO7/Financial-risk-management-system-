"""
Simple test script to verify the application can start
"""

print("Testing imports...")

print("1. Testing FastAPI...")
from fastapi import FastAPI
print("   ✓ FastAPI OK")

print("2. Testing config...")
import config
print("   ✓ Config OK")

print("3. Testing data fetcher...")
from data.news_fetcher import get_news_fetcher
print("   ✓ News Fetcher OK")

print("4. Testing sentiment analyzer...")
from ml_models.sentiment_analyzer import get_sentiment_analyzer
print("   ✓ Sentiment Analyzer OK")

print("5. Testing XGBoost...")
from ml_models.risk_predictor import get_risk_predictor
print("   ✓ Risk Predictor OK (note: will create model on first use)")

print("\n6. Testing Torch (this may fail on Windows)...")
try:
    import torch
    print("   ✓ Torch OK")
except Exception as e:
    print(f"   ✗ Torch Error: {e}")
    print("   Note: This is a known Windows DLL issue")

print("\n7. Testing Sentence Transformers...")
try:
    from sentence_transformers import SentenceTransformer
    print("   ✓ Sentence Transformers OK")
except Exception as e:
    print(f"   ✗ Sentence Transformers Error: {e}")

print("\n8. Testing FAISS...")
try:
    import faiss
    print("   ✓ FAISS OK")
except Exception as e:
    print(f"   ✗ FAISS Error: {e}")

print("\n" + "="*60)
print("BASIC TESTS COMPLETE")
print("="*60)
