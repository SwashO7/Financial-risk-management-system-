"""
Main FastAPI application for AI-Enhanced Financial Risk Management.
Provides REST API endpoints for news analysis, risk prediction, and RAG chatbot.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import uvicorn

# Import modules
from data.news_fetcher import get_news_fetcher
from ml_models.sentiment_analyzer import get_sentiment_analyzer
from ml_models.risk_predictor import get_risk_predictor
from ml_models.rag_pipeline import get_rag_pipeline
from utils.helpers import validate_financial_data, sanitize_input
import config

# Initialize FastAPI app
app = FastAPI(
    title="AI Financial Risk Management",
    description="Dynamic risk assessment with ML and RAG",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize components
news_fetcher = get_news_fetcher()
sentiment_analyzer = get_sentiment_analyzer()
risk_predictor = get_risk_predictor()
rag_pipeline = get_rag_pipeline()

# Cache for news articles
_news_cache = []


# Pydantic models for request validation
class RiskPredictionRequest(BaseModel):
    loan_amount: float = Field(..., gt=0, le=100000, description="Loan amount in USD")
    annual_income: float = Field(..., gt=0, le=1000000, description="Annual income in USD")
    dti: float = Field(..., ge=0, le=100, description="Debt-to-income ratio (%)")
    credit_score: float = Field(..., ge=300, le=850, description="Credit score")
    employment_length: float = Field(..., ge=0, le=50, description="Years of employment")
    loan_term: int = Field(..., description="Loan term in months (36 or 60)")
    interest_rate: float = Field(..., ge=0, le=35, description="Interest rate (%)")


class ChatQuery(BaseModel):
    question: str = Field(..., min_length=3, max_length=500, description="User question")


# HTML Routes
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Landing page with RAG chatbot."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/risk-analyzer", response_class=HTMLResponse)
async def risk_analyzer_page(request: Request):
    """Real-time news risk analyzer page."""
    return templates.TemplateResponse("risk_analyzer.html", {"request": request})


@app.get("/data-analyzer", response_class=HTMLResponse)
async def data_analyzer_page(request: Request):
    """Financial data analyzer and predictor page."""
    return templates.TemplateResponse("data_analyzer.html", {"request": request})


# API Routes

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "components": {
            "news_fetcher": "operational",
            "sentiment_analyzer": "operational",
            "risk_predictor": "operational" if risk_predictor.model is not None else "training_required",
            "rag_pipeline": "operational" if rag_pipeline.index is not None else "indexing_required"
        }
    }


@app.get("/api/news")
async def fetch_news(refresh: bool = False):
    """
    Fetch and analyze financial news with sentiment.
    
    Query params:
        refresh: Force refresh news from API
    """
    global _news_cache
    
    try:
        # Use cache if available and not forcing refresh
        if _news_cache and not refresh:
            return {"articles": _news_cache, "cached": True}
        
        # Fetch news
        articles = news_fetcher.fetch_financial_news()
        
        if not articles:
            return {"articles": [], "error": "No articles available"}
        
        # Analyze sentiment for each article
        articles_with_sentiment = sentiment_analyzer.batch_analyze(articles)
        
        # Cache results
        _news_cache = articles_with_sentiment
        
        return {
            "articles": articles_with_sentiment,
            "count": len(articles_with_sentiment),
            "cached": False
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching news: {str(e)}")


@app.get("/api/news/sentiment-summary")
async def sentiment_summary():
    """Get aggregate sentiment statistics from recent news."""
    global _news_cache
    
    if not _news_cache:
        # Fetch news if cache is empty
        await fetch_news()
    
    if not _news_cache:
        return {"error": "No news data available"}
    
    # Calculate statistics
    sentiments = [article.get("sentiment", {}) for article in _news_cache]
    scores = [s.get("score", 0) for s in sentiments if "score" in s]
    
    if not scores:
        return {"error": "No sentiment data available"}
    
    avg_score = sum(scores) / len(scores)
    
    sentiment_counts = {
        "Positive": sum(1 for s in sentiments if s.get("sentiment") == "Positive"),
        "Negative": sum(1 for s in sentiments if s.get("sentiment") == "Negative"),
        "Neutral": sum(1 for s in sentiments if s.get("sentiment") == "Neutral")
    }
    
    return {
        "average_score": round(avg_score, 2),
        "total_articles": len(_news_cache),
        "sentiment_distribution": sentiment_counts,
        "market_outlook": "Positive" if avg_score > 0.1 else "Negative" if avg_score < -0.1 else "Neutral"
    }


@app.post("/api/predict-risk")
async def predict_risk(request: RiskPredictionRequest):
    """
    Predict credit risk for given financial data.
    Combines structured data with RAG-derived sentiment features.
    """
    try:
        # Get current market sentiment from news
        global _news_cache
        if not _news_cache:
            await fetch_news()
        
        avg_sentiment = sentiment_analyzer.get_average_sentiment(_news_cache) if _news_cache else 0.0
        
        # Prepare features
        features = {
            "loan_amount": request.loan_amount,
            "annual_income": request.annual_income,
            "dti": request.dti,
            "credit_score": request.credit_score,
            "employment_length": request.employment_length,
            "loan_term": request.loan_term,
            "interest_rate": request.interest_rate,
            "sentiment_score": avg_sentiment
        }
        
        # Validate
        is_valid, error_msg = validate_financial_data(features)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Predict
        prediction = risk_predictor.predict_risk(features)
        
        # Add input data for visualization
        prediction["input_data"] = features
        
        return prediction
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/api/chat")
async def chat(query: ChatQuery):
    """
    RAG-based chatbot for financial news questions.
    Retrieves relevant context and generates grounded answers.
    """
    try:
        # Sanitize input
        question = sanitize_input(query.question)
        
        if len(question) < 3:
            raise HTTPException(status_code=400, detail="Question too short")
        
        # Ensure news is indexed
        global _news_cache
        if not _news_cache:
            await fetch_news()
        
        # Index documents if not already done
        if rag_pipeline.index is None and _news_cache:
            rag_pipeline.index_documents(_news_cache)
        
        if rag_pipeline.index is None:
            return {
                "answer": "I don't have any financial news data indexed yet. Please wait while I fetch the latest news.",
                "sources": []
            }
        
        # Query RAG pipeline
        result = rag_pipeline.query(question)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@app.post("/api/index-news")
async def index_news():
    """
    Force re-indexing of news articles for RAG pipeline.
    Useful after fetching fresh news.
    """
    try:
        global _news_cache
        
        if not _news_cache:
            # Fetch news first
            await fetch_news(refresh=True)
        
        if not _news_cache:
            raise HTTPException(status_code=400, detail="No news articles to index")
        
        # Index documents
        num_chunks = rag_pipeline.index_documents(_news_cache)
        
        return {
            "status": "success",
            "articles_indexed": len(_news_cache),
            "chunks_created": num_chunks
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing error: {str(e)}")


@app.post("/api/train-model")
async def train_model():
    """
    Train/retrain the XGBoost risk prediction model.
    Uses synthetic data if no training data is available.
    """
    try:
        metrics = risk_predictor.train_model()
        return {
            "status": "success",
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training error: {str(e)}")


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    print("=" * 60)
    print("AI Financial Risk Management System Starting...")
    print("=" * 60)
    
    # Check if model needs training
    if risk_predictor.model is None:
        print("\n⚠️  XGBoost model not found. Training new model...")
        try:
            metrics = risk_predictor.train_model()
            print(f"✓ Model trained successfully: {metrics}")
        except Exception as e:
            print(f"✗ Model training failed: {e}")
    else:
        print("✓ XGBoost model loaded")
    
    # Fetch initial news
    print("\n📰 Fetching initial news articles...")
    try:
        articles = news_fetcher.fetch_financial_news()
        global _news_cache
        _news_cache = sentiment_analyzer.batch_analyze(articles)
        print(f"✓ Fetched and analyzed {len(_news_cache)} articles")
        
        # Index for RAG
        print("\n🔍 Indexing articles for RAG pipeline...")
        num_chunks = rag_pipeline.index_documents(_news_cache)
        print(f"✓ Indexed {num_chunks} chunks")
        
    except Exception as e:
        print(f"✗ Error during startup: {e}")
    
    print("\n" + "=" * 60)
    print(f"🚀 Server ready at http://{config.APP_HOST}:{config.APP_PORT}")
    print("=" * 60 + "\n")


# Main entry point
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=config.DEBUG_MODE
    )
