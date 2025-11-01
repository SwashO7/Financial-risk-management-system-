# AI-Enhanced Financial Risk Management

A sophisticated web application that combines traditional machine learning with real-time data analysis and Retrieval-Augmented Generation (RAG) for intelligent financial risk assessment.

## 🎯 Project Overview

This application demonstrates a hybrid approach to credit risk assessment by:
- Integrating real-time financial news sentiment analysis
- Using XGBoost for risk classification
- Implementing RAG pipeline for intelligent Q&A
- Providing interactive visualizations and insights

## 🏗️ Architecture

### Technology Stack
- **Backend**: FastAPI (Python)
- **ML Models**: XGBoost, Sentence-BERT (Sentence Transformers)
- **Vector Store**: FAISS (Facebook AI Similarity Search)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Visualization**: Chart.js
- **Data Source**: News API (with mock data fallback)

### Project Structure
```
/AI_Financial_Risk_Management
│
├── app.py                      # Main FastAPI application
├── config.py                   # Configuration management
├── requirements.txt            # Python dependencies
├── .env                       # Environment variables
│
├── /ml_models
│   ├── risk_predictor.py      # XGBoost risk classifier
│   ├── sentiment_analyzer.py   # Sentiment analysis engine
│   └── rag_pipeline.py        # RAG implementation
│
├── /data
│   └── news_fetcher.py        # News API integration
│
├── /static
│   ├── /css                   # Stylesheets
│   └── /js                    # Frontend JavaScript
│
└── /templates                 # Jinja2 HTML templates
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Install dependencies**:
```powershell
pip install -r requirements.txt
```

2. **Configure API Keys** (Optional):
   - Open `.env` file
   - Add your News API key: `NEWS_API_KEY=your_key_here`
   - Get free API key from: https://newsapi.org/
   - **Note**: The app works with mock data if no API key is provided

3. **Run the application**:
```powershell
python app.py
```

4. **Access the application**:
   - Open browser to: http://127.0.0.1:8000
   - The app will automatically:
     - Train XGBoost model (if not exists)
     - Fetch financial news
     - Index documents for RAG

## 📊 Features

### Feature 1: Real-Time News Risk Analyzer
**URL**: `/risk-analyzer`

- Fetches latest financial news from News API
- AI-powered sentiment analysis (Positive/Negative/Neutral)
- Sentiment score from -1 to +1
- Visual sentiment distribution chart
- Filter articles by sentiment
- Real-time refresh capability

**Key Technologies**:
- News API integration
- Rule-based sentiment analysis (simulating LLM)
- Chart.js for visualizations

### Feature 2: Financial Data Analyzer & Risk Predictor
**URL**: `/data-analyzer`

- Interactive form for financial data input
- XGBoost-powered risk prediction (Low/Medium/High)
- Combines structured data with RAG-derived sentiment
- Real-time visualizations:
  - Risk score breakdown (doughnut chart)
  - Feature importance comparison (bar chart)
- Intelligent recommendations
- Model confidence metrics

**Key Technologies**:
- XGBoost classifier
- StandardScaler for feature normalization
- Dynamic Chart.js visualizations

**Input Features**:
- Loan Amount ($1,000 - $100,000)
- Annual Income ($10,000 - $1,000,000)
- Credit Score (300 - 850)
- Debt-to-Income Ratio (0% - 100%)
- Employment Length (0 - 50 years)
- Loan Term (36 or 60 months)
- Interest Rate (0% - 35%)
- **Market Sentiment** (auto-computed from news)

### Feature 3: Financial News Chatbot (RAG)
**URL**: `/` (Home page)

- Ask natural language questions about financial news
- RAG pipeline for grounded answers:
  1. **Indexing**: Chunks articles, creates embeddings (Sentence-BERT)
  2. **Retrieval**: FAISS similarity search
  3. **Generation**: Context-aware answer generation
- Shows source attribution with relevance scores
- Real-time chat interface

**Key Technologies**:
- Sentence-BERT (all-MiniLM-L6-v2) for embeddings
- FAISS for vector similarity search
- Simulated LLM generation (rule-based)

## 🔌 API Endpoints

### News Endpoints
- `GET /api/news` - Fetch and analyze financial news
- `GET /api/news/sentiment-summary` - Get aggregate sentiment statistics

### Prediction Endpoints
- `POST /api/predict-risk` - Predict credit risk
  ```json
  {
    "loan_amount": 15000,
    "annual_income": 60000,
    "credit_score": 700,
    "dti": 25,
    "employment_length": 5,
    "loan_term": 60,
    "interest_rate": 12.5
  }
  ```

### RAG Endpoints
- `POST /api/chat` - Query financial news chatbot
  ```json
  {
    "question": "What is the current market sentiment?"
  }
  ```
- `POST /api/index-news` - Force re-indexing of news

### Utility Endpoints
- `GET /api/health` - Health check and component status
- `POST /api/train-model` - Train/retrain XGBoost model

## 🎨 UI/UX Features

- **Responsive Design**: Mobile-first approach
- **Modern UI**: Gradient backgrounds, card-based layouts
- **Real-time Updates**: Loading states, notifications
- **Interactive Charts**: Chart.js visualizations
- **Accessibility**: Semantic HTML, ARIA labels
- **Performance**: Efficient API calls, caching

## 🧠 Machine Learning Details

### XGBoost Risk Predictor
- **Algorithm**: Gradient Boosting Classifier
- **Features**: 8 (7 structured + 1 RAG-derived)
- **Classes**: Binary (Default / No Default)
- **Output**: Risk levels mapped from probabilities
  - Low: < 30% default probability
  - Medium: 30% - 70%
  - High: > 70%
- **Training**: Synthetic Lending Club-style data (5,000 samples)

### Sentiment Analyzer
- **Method**: Keyword-based classification
- **Output**: Sentiment label + score (-1 to +1)
- **Keywords**: 14 positive, 14 negative financial terms
- **Confidence**: Based on signal strength

### RAG Pipeline
- **Embedding Model**: Sentence-BERT (all-MiniLM-L6-v2)
- **Dimension**: 384
- **Chunking**: 500 chars with 50 char overlap
- **Index**: FAISS IndexFlatIP (cosine similarity)
- **Retrieval**: Top-3 most relevant chunks
- **Generation**: Rule-based with context injection

## 📈 Performance & Scalability

- **Model Training**: < 5 seconds on synthetic data
- **News Fetching**: < 2 seconds (cached for efficiency)
- **Embedding Generation**: ~100ms per article
- **Risk Prediction**: < 50ms per request
- **RAG Query**: < 200ms (embed + retrieve + generate)

## 🔒 Security Considerations

- Input validation with Pydantic models
- XSS prevention with HTML escaping
- CORS configuration for API access
- Environment variable protection
- No sensitive data logging

## 🛠️ Development

### Adding Real LLM Integration

To replace simulated LLM with real GPT-4:

1. **Install OpenAI SDK**:
```powershell
pip install openai
```

2. **Update `.env`**:
```
OPENAI_API_KEY=your_key_here
```

3. **Modify `sentiment_analyzer.py`** and `rag_pipeline.py` to call OpenAI API

### Training on Real Data

To train on actual Lending Club data:

1. Download dataset from Kaggle
2. Place CSV in `data/sample_data/`
3. Update `risk_predictor.py` train_model() call with path
4. POST to `/api/train-model`

## 📝 Future Enhancements

- [ ] Real-time news streaming (WebSockets)
- [ ] User authentication and personalized risk profiles
- [ ] Historical trend analysis
- [ ] Multi-model ensemble predictions
- [ ] Export reports as PDF
- [ ] Integration with real credit bureau data
- [ ] A/B testing framework
- [ ] Model explainability dashboard (SHAP values)

## 🐛 Troubleshooting

### "Import could not be resolved" errors
These are linting warnings. Install dependencies: `pip install -r requirements.txt`

### Model not loading
Delete `ml_models/saved_models/` and restart. Model will retrain automatically.

### News not loading
Check internet connection or API key. App falls back to mock data.

### RAG chatbot not responding
Ensure news is indexed. Click "Refresh News" on risk analyzer page.

## 📚 Resources

- [XGBoost Documentation](https://xgboost.readthedocs.io/)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [FastAPI](https://fastapi.tiangolo.com/)
- [News API](https://newsapi.org/)

## 📄 License

This project is for educational purposes. Not intended for production financial decisions.

## 👥 Contributors

AI Financial Risk Management System - Built with FastAPI, XGBoost, and RAG

---

**Note**: This is a prototype demonstrating AI-enhanced risk management concepts. For production use, implement proper data governance, model validation, and regulatory compliance.
