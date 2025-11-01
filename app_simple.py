"""
AI Financial Risk Management - Simplified Version (No RAG)
Works without PyTorch/Sentence-Transformers for Windows compatibility.
Includes Features 1 & 2. Feature 3 (RAG) disabled.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
import uvicorn

# Import working modules only
from data.news_fetcher import get_news_fetcher
from ml_models.sentiment_analyzer import get_sentiment_analyzer
from ml_models.risk_predictor import get_risk_predictor
from utils.helpers import validate_financial_data, sanitize_input
import config

# Use lightweight RAG pipeline (no PyTorch dependency!)
from ml_models.rag_pipeline_lite import get_lightweight_rag_pipeline
RAG_AVAILABLE = True  # Always available now!
rag_pipeline = get_lightweight_rag_pipeline()
print("✓ Lightweight RAG pipeline loaded (TF-IDF based, no PyTorch needed)!")

# Initialize FastAPI app
app = FastAPI(
    title="AI Financial Risk Management (Simplified)",
    description="Features 1 & 2 active. RAG chatbot requires PyTorch fix.",
    version="1.0.0-simplified"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize components
news_fetcher = get_news_fetcher()
sentiment_analyzer = get_sentiment_analyzer()
risk_predictor = get_risk_predictor()

# Cache for news articles
_news_cache = []


# Pydantic models
class RiskPredictionRequest(BaseModel):
    loan_amount: float = Field(..., gt=0, le=100000)
    annual_income: float = Field(..., gt=0, le=1000000)
    dti: float = Field(..., ge=0, le=100)
    credit_score: float = Field(..., ge=300, le=850)
    employment_length: float = Field(..., ge=0, le=50)
    loan_term: int
    interest_rate: float = Field(..., ge=0, le=35)


# HTML Routes
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Landing page with RAG chatbot (if available)"""
    template = "index.html" if RAG_AVAILABLE else "index_simple.html"
    return templates.TemplateResponse(template, {
        "request": request,
        "rag_available": RAG_AVAILABLE
    })


@app.get("/risk-analyzer", response_class=HTMLResponse)
async def risk_analyzer_page(request: Request):
    """Real-time news risk analyzer page"""
    return templates.TemplateResponse("risk_analyzer.html", {"request": request})


@app.get("/data-analyzer", response_class=HTMLResponse)
async def data_analyzer_page(request: Request):
    """Financial data analyzer and predictor page"""
    return templates.TemplateResponse("data_analyzer.html", {"request": request})


# API Routes
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0-adaptive",
        "features": {
            "news_analyzer": "active",
            "risk_predictor": "active",
            "rag_chatbot": "active" if RAG_AVAILABLE else "disabled - requires PyTorch"
        },
        "components": {
            "news_fetcher": "operational",
            "sentiment_analyzer": "operational",
            "risk_predictor": "operational" if risk_predictor.model is not None else "training_required",
            "rag_pipeline": "operational" if RAG_AVAILABLE else "unavailable"
        }
    }


@app.get("/api/news")
async def fetch_news(refresh: bool = False):
    """Fetch and analyze financial news with sentiment"""
    global _news_cache
    
    try:
        if _news_cache and not refresh:
            return {"articles": _news_cache, "cached": True}
        
        articles = news_fetcher.fetch_financial_news()
        
        if not articles:
            return {"articles": [], "error": "No articles available"}
        
        articles_with_sentiment = sentiment_analyzer.batch_analyze(articles)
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
    """Get aggregate sentiment statistics"""
    global _news_cache
    
    if not _news_cache:
        await fetch_news()
    
    if not _news_cache:
        return {"error": "No news data available"}
    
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
    """Predict credit risk"""
    try:
        global _news_cache
        if not _news_cache:
            await fetch_news()
        
        avg_sentiment = sentiment_analyzer.get_average_sentiment(_news_cache) if _news_cache else 0.0
        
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
        
        is_valid, error_msg = validate_financial_data(features)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        prediction = risk_predictor.predict_risk(features)
        prediction["input_data"] = features
        
        return prediction
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/api/train-model")
async def train_model():
    """Train/retrain the XGBoost model"""
    try:
        metrics = risk_predictor.train_model()
        return {"status": "success", "metrics": metrics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training error: {str(e)}")


@app.post("/api/chat")
async def chat(query: dict):
    """RAG-based chatbot - available if PyTorch loaded successfully"""
    if not RAG_AVAILABLE or rag_pipeline is None:
        return {
            "answer": "⚠️ The RAG chatbot is currently unavailable due to PyTorch compatibility issues. Please restart your terminal/computer after installing Visual C++ Redistributable, then run `python app.py` (not app_simple.py).",
            "sources": [],
            "error": "RAG pipeline not available"
        }
    
    try:
        question = sanitize_input(query.get("question", ""))
        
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
    """Force re-indexing of news articles for RAG pipeline"""
    if not RAG_AVAILABLE or rag_pipeline is None:
        return {
            "status": "unavailable",
            "message": "RAG pipeline not available"
        }
    
    try:
        global _news_cache
        
        if not _news_cache:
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


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    print("=" * 70)
    print("AI Financial Risk Management System Starting")
    print("=" * 70)
    
    if not RAG_AVAILABLE:
        print("\n⚠️  NOTICE: RAG Chatbot (Feature 3) is disabled")
        print("   Reason: PyTorch/Sentence-Transformers import failed")
        print("   Fix: See PYTORCH_FIX.md for solutions\n")
    else:
        print("\n✓ RAG Chatbot is ENABLED and ready!\n")
    
    # Check if model needs training
    if risk_predictor.model is None:
        print("⚠️  XGBoost model not found. Training new model...")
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
        
        # Index for RAG if available
        if RAG_AVAILABLE and rag_pipeline is not None and _news_cache:
            print("\n🔍 Indexing articles for RAG pipeline...")
            num_chunks = rag_pipeline.index_documents(_news_cache)
            print(f"✓ Indexed {num_chunks} chunks")
            
    except Exception as e:
        print(f"✗ Error during startup: {e}")
    
    print("\n" + "=" * 70)
    print(f"🚀 Server ready at http://{config.APP_HOST}:{config.APP_PORT}")
    print("=" * 70)
    print("\n✓ Feature 1: News Risk Analyzer - ACTIVE")
    print("✓ Feature 2: Data Analyzer & Predictor - ACTIVE")
    if RAG_AVAILABLE:
        print("✓ Feature 3: RAG Chatbot - ACTIVE")
    else:
        print("✗ Feature 3: RAG Chatbot - DISABLED (needs PyTorch fix)")
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    uvicorn.run(
        "app_simple:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=config.DEBUG_MODE
    )
