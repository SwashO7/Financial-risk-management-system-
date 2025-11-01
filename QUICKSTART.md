# Quick Start Guide - AI Financial Risk Management

## 🚀 5-Minute Setup

### Step 1: Install Dependencies
Open PowerShell in the project directory and run:

```powershell
pip install -r requirements.txt
```

**Installation Time**: ~2-3 minutes (downloads ML models)

### Step 2: Configure (Optional)
The app works out-of-the-box with mock data. For real news:

1. Get free API key: https://newsapi.org/register
2. Open `.env` file
3. Replace `your_news_api_key_here` with your actual key

### Step 3: Run Application
```powershell
python app.py
```

You should see:
```
============================================================
AI Financial Risk Management System Starting...
============================================================

⚠️  XGBoost model not found. Training new model...
✓ Model trained successfully

📰 Fetching initial news articles...
✓ Fetched and analyzed 6 articles

🔍 Indexing articles for RAG pipeline...
✓ Indexed 42 chunks

============================================================
🚀 Server ready at http://127.0.0.1:8000
============================================================
```

### Step 4: Access Application
Open browser to: **http://127.0.0.1:8000**

---

## 📱 Using the Application

### 1. Home Page - RAG Chatbot
**Try these questions**:
- "What's the current market sentiment?"
- "What are the main financial risks today?"
- "How is the banking sector performing?"
- "Tell me about Federal Reserve policy"

### 2. News Risk Analyzer (`/risk-analyzer`)
**Features**:
- View all financial news with sentiment analysis
- Filter by: Positive, Neutral, Negative
- See sentiment distribution chart
- Click "Refresh News" for latest articles

### 3. Data Analyzer (`/data-analyzer`)
**Try these scenarios**:

**Low Risk Profile**:
- Loan Amount: $10,000
- Annual Income: $80,000
- Credit Score: 750
- DTI: 20%
- Employment: 10 years
- Loan Term: 36 months
- Interest Rate: 9%

**High Risk Profile**:
- Loan Amount: $40,000
- Annual Income: $45,000
- Credit Score: 620
- DTI: 45%
- Employment: 2 years
- Loan Term: 60 months
- Interest Rate: 22%

---

## 🔧 Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution**: Run `pip install -r requirements.txt`

### Issue: Port 8000 already in use
**Solution**: Change port in `.env`:
```
APP_PORT=8080
```

### Issue: Model training fails
**Solution**: Check Python version (requires 3.8+):
```powershell
python --version
```

### Issue: News not loading
**Solution**: App falls back to mock data automatically. No action needed.

### Issue: Slow initial startup
**Solution**: Normal! First run downloads ML models (~100MB). Subsequent starts are fast.

---

## 🎯 What to Explore

1. **RAG Chatbot**: Ask complex questions about financial news
2. **Sentiment Analysis**: See how AI interprets market news
3. **Risk Prediction**: Test different financial scenarios
4. **Visualizations**: Interactive Chart.js charts
5. **API Documentation**: Visit http://127.0.0.1:8000/docs

---

## 📊 Technical Details

### Architecture Components

**Backend (Python)**:
- FastAPI web framework
- XGBoost for ML predictions
- Sentence-BERT for embeddings
- FAISS for vector search

**Frontend (Vanilla JS)**:
- Responsive CSS Grid/Flexbox
- Chart.js visualizations
- Fetch API for backend calls
- No framework dependencies

**Data Flow**:
1. News API → sentiment_analyzer → frontend
2. User form → risk_predictor (XGBoost + sentiment) → visualizations
3. User question → RAG (embed → FAISS → generate) → answer

---

## 🔄 Development Workflow

### Test API Endpoints

**Health Check**:
```powershell
curl http://127.0.0.1:8000/api/health
```

**Fetch News**:
```powershell
curl http://127.0.0.1:8000/api/news
```

**Predict Risk** (PowerShell):
```powershell
$body = @{
    loan_amount = 15000
    annual_income = 60000
    credit_score = 700
    dti = 25
    employment_length = 5
    loan_term = 60
    interest_rate = 12.5
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/predict-risk" -Method Post -Body $body -ContentType "application/json"
```

**Chat Query**:
```powershell
$body = @{
    question = "What is the market outlook?"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/chat" -Method Post -Body $body -ContentType "application/json"
```

### Retrain Model
Visit: http://127.0.0.1:8000/api/train-model (POST)

Or via PowerShell:
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/train-model" -Method Post
```

---

## 📈 Performance Tips

1. **First run**: Allow 30-60 seconds for model downloads
2. **Caching**: News cached after first fetch (refresh manually)
3. **Memory**: ~500MB RAM for models
4. **Browser**: Chrome/Edge recommended for best Chart.js performance

---

## 🎓 Learning Objectives

This project demonstrates:

✅ **Full-stack AI development**
✅ **RESTful API design**
✅ **ML model integration**
✅ **RAG pipeline implementation**
✅ **Real-time data processing**
✅ **Interactive visualizations**
✅ **Production-ready code structure**

---

## 📚 Next Steps

1. **Customize**: Modify sentiment keywords in `config.py`
2. **Extend**: Add more news sources
3. **Experiment**: Train with real Lending Club data
4. **Deploy**: Use Docker + cloud platform
5. **Integrate**: Connect real LLM (GPT-4, Claude)

---

## 💡 Pro Tips

- Use browser DevTools (F12) to see API calls
- Check terminal for detailed logs
- Modify `config.py` for easy customization
- All ML models saved in `ml_models/saved_models/`
- Clear cache: Delete saved models folder

---

## 🆘 Getting Help

1. Check `README.md` for detailed documentation
2. Review API docs: http://127.0.0.1:8000/docs
3. Inspect browser console for frontend errors
4. Check terminal output for backend errors

---

**Happy Building! 🚀**
