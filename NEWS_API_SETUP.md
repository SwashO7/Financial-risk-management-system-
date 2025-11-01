# 📰 News API Setup Guide

## Quick Start (2 Minutes)

### Step 1: Get Your Free API Key

1. Visit: **https://newsapi.org/register**
2. Fill in the form:
   - Email address
   - Choose a password
   - Select "Individual" or "Student" (Free tier)
3. Confirm your email
4. Copy your API key (32-character string)

### Step 2: Configure the Application

1. Open the `.env` file in the project root
2. Replace `your_news_api_key_here` with your actual API key:

```properties
NEWS_API_KEY=abc123def456ghi789jkl012mno345pq
```

3. Save the file

### Step 3: Test It

```bash
python app_simple.py
```

You should see:
```
✓ News API configured with key: abc123de...
🔍 Searching News API: 'finance OR market risk...'
✓ Successfully fetched 30 articles from News API
```

---

## Free Tier Limits

| Feature | Limit |
|---------|-------|
| **Requests per day** | 100 |
| **Articles per request** | Up to 100 |
| **Historical data** | Last 30 days |
| **Commercial use** | No |

**Tip**: 100 requests/day is plenty for development and testing!

---

## What Happens Without an API Key?

✅ **Application still works!**
- Uses 15 high-quality mock articles
- All features remain functional
- Good for demo/testing

❌ **But you won't get:**
- Real-time market news
- Live sentiment analysis
- Current events coverage

---

## Enhanced Query Features

Our implementation uses **intelligent multi-keyword search**:

### Primary Keywords (Auto-selected)
```javascript
"finance", "market risk", "economy", "inflation", "investment trends"
```

### High-Quality News Sources
- Bloomberg
- Reuters
- Wall Street Journal
- Financial Times
- CNBC
- MarketWatch

### Smart Filtering
- Last 3 days only (freshest news)
- Top 30 most relevant articles
- Sorted by publication date
- English language only

---

## Error Handling

Our system handles all common issues:

| Error | What Happens | Solution |
|-------|--------------|----------|
| **Invalid API Key** | Falls back to mock data | Check `.env` file |
| **Rate Limit (429)** | Shows retry time, uses mock | Wait or upgrade plan |
| **No Internet** | Graceful fallback | Check connection |
| **API Down** | Automatic mock data | Try again later |
| **Quota Exceeded** | Clear error message | Upgrade account |

---

## Testing the Integration

### Test 1: Verify API Key Works
```bash
# Run the app and check startup logs
python app_simple.py
```

Look for: `✓ News API configured with key`

### Test 2: Fetch Real News
```bash
# Open http://127.0.0.1:8000/risk-analyzer
# Click "Refresh News" button
```

You should see 30 real articles with current timestamps

### Test 3: Check Sentiment Analysis
Real articles should have varying sentiment scores based on actual content

---

## Troubleshooting

### Problem: "Invalid API key (401)"
**Solution**: 
1. Check if key is exactly 32 characters
2. No extra spaces in `.env` file
3. Key is active (check newsapi.org dashboard)

### Problem: "Rate limit exceeded (429)"
**Solution**: 
1. You've used 100 requests today
2. Wait until tomorrow (resets at midnight UTC)
3. Or upgrade to paid plan

### Problem: "0 articles fetched"
**Solution**:
1. Check internet connection
2. Try broader search keywords
3. Increase `days_back` parameter (default: 3)

### Problem: Still using mock data
**Checklist**:
- [ ] API key in `.env` file
- [ ] Key is 32 characters long
- [ ] No quotes around the key
- [ ] Restarted the application
- [ ] Check terminal for error messages

---

## Advanced Configuration

### Custom Search Query
Edit `app_simple.py` around line 113:

```python
# Fetch more articles
articles = news_fetcher.fetch_financial_news(
    query="tesla OR bitcoin OR fed",  # Custom query
    days_back=7,                      # Last week
    page_size=50                      # 50 articles
)
```

### Filter by Specific Sources
Edit `config.py`:

```python
NEWS_DOMAINS = "bloomberg.com,reuters.com"  # Only these sources
```

### Change Update Frequency
The app fetches news:
- On startup
- When clicking "Refresh News" button

---

## API Upgrade Options

Need more requests? Consider upgrading:

| Plan | Price | Requests/month | History |
|------|-------|----------------|---------|
| **Developer** | Free | 100/day | 1 month |
| **Business** | $449/mo | 250,000/mo | 2 years |
| **Enterprise** | Custom | Unlimited | All time |

For students/hobbyists: **Free tier is sufficient!**

---

## Support

- **News API Docs**: https://newsapi.org/docs
- **Status Page**: https://status.newsapi.org
- **Contact**: support@newsapi.org

---

## Success Indicators

✅ You're successfully using the real API when you see:

1. Startup log shows: `✓ Successfully fetched 30 articles from News API`
2. Article timestamps are within last 3 days
3. Sources include Bloomberg, Reuters, WSJ, etc.
4. Headlines reflect current market events
5. Sentiment varies based on real content

🎉 **Congratulations! You now have real-time financial news integration!**
