"""
News API integration for fetching real-time financial news articles.
Enhanced with robust error handling and intelligent fallback mechanisms.
"""

import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import config
import time


class NewsFetcher:
    """Fetches financial news from News API with intelligent fallback."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize NewsFetcher with API key.
        
        Args:
            api_key: News API key. If None, uses config.NEWS_API_KEY
        """
        self.api_key = api_key or config.NEWS_API_KEY
        self.base_url = config.NEWS_API_BASE_URL
        self.last_api_call = None
        self.rate_limit_reset = None
        
        # API key validation
        if not self.api_key or self.api_key == "your_news_api_key_here":
            print("⚠️  WARNING: Valid NEWS_API_KEY not configured.")
            print("   Using mock data. Get your free API key at: https://newsapi.org")
        else:
            print(f"✓ News API configured with key: {self.api_key[:8]}...")
    
    def fetch_financial_news(
        self, 
        query: str = None,
        days_back: int = 3,
        page_size: int = None,
        use_enhanced_query: bool = True
    ) -> List[Dict]:
        """
        Fetch recent financial news articles with enhanced query capabilities.
        
        Args:
            query: Custom search query. If None, uses enhanced multi-keyword search
            days_back: Number of days to look back (default: 3 for freshest news)
            page_size: Number of articles to fetch (default: 30)
            use_enhanced_query: Use multi-keyword search for better results
            
        Returns:
            List of article dictionaries with keys: title, description, content, 
            url, source, publishedAt, urlToImage
        """
        # Validate API key
        if not self._is_api_key_valid():
            print("📰 Fetching mock financial news data...")
            return self._get_mock_news()
        
        # Build enhanced query
        if query is None and use_enhanced_query:
            # Use primary keywords for better relevance
            keywords = config.NEWS_KEYWORDS[:5]  # Top 5 most relevant keywords
            query = " OR ".join(keywords)
        elif query is None:
            query = "financial OR stock market OR economy"
        
        page_size = page_size or config.NEWS_PAGE_SIZE
        from_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        print(f"🔍 Searching News API: '{query}' (last {days_back} days, {page_size} articles)")
        
        # Try primary endpoint: /everything
        articles = self._fetch_from_everything_endpoint(query, from_date, page_size)
        
        # Fallback to top-headlines if everything fails
        if not articles:
            print("⚠️  Trying fallback: top-headlines endpoint...")
            articles = self._fetch_from_top_headlines_endpoint(page_size)
        
        # Final fallback to mock data
        if not articles:
            print("⚠️  All API attempts failed. Using mock data.")
            return self._get_mock_news()
        
        print(f"✓ Successfully fetched {len(articles)} articles from News API")
        return articles
    
    def _is_api_key_valid(self) -> bool:
        """Check if API key is configured and valid."""
        if not self.api_key or self.api_key == "your_news_api_key_here":
            return False
        if len(self.api_key) < 32:  # News API keys are 32 characters
            print(f"⚠️  API key appears invalid (length: {len(self.api_key)})")
            return False
        return True
    
    def _fetch_from_everything_endpoint(
        self, 
        query: str, 
        from_date: str, 
        page_size: int
    ) -> List[Dict]:
        """
        Fetch from /everything endpoint with comprehensive error handling.
        """
        endpoint = f"{self.base_url}/everything"
        params = {
            "q": query,
            "from": from_date,
            "language": config.NEWS_LANGUAGE,
            "sortBy": config.NEWS_SORT_BY,
            "pageSize": page_size,
            "apiKey": self.api_key
        }
        
        # Add high-quality domains if configured
        if hasattr(config, 'NEWS_DOMAINS') and config.NEWS_DOMAINS:
            params["domains"] = config.NEWS_DOMAINS
        
        return self._make_api_request(endpoint, params)
    
    def _fetch_from_top_headlines_endpoint(self, page_size: int) -> List[Dict]:
        """
        Fallback: Fetch from /top-headlines endpoint.
        """
        endpoint = f"{self.base_url}/top-headlines"
        params = {
            "category": "business",
            "language": config.NEWS_LANGUAGE,
            "pageSize": min(page_size, 20),  # Top headlines limited to 20
            "apiKey": self.api_key
        }
        
        return self._make_api_request(endpoint, params)
    
    def _make_api_request(self, endpoint: str, params: Dict) -> List[Dict]:
        """
        Make HTTP request to News API with comprehensive error handling.
        
        Handles:
        - Network errors
        - Rate limiting (429)
        - Invalid API key (401)
        - Quota exceeded (426)
        - Server errors (5xx)
        """
        try:
            response = requests.get(endpoint, params=params, timeout=15)
            
            # Handle specific HTTP status codes
            if response.status_code == 200:
                data = response.json()
                
                if data.get("status") == "ok":
                    articles = data.get("articles", [])
                    if articles:
                        return self._process_articles(articles)
                    else:
                        print("⚠️  API returned 0 articles")
                        return []
                else:
                    # API returned error in response body
                    error_code = data.get("code", "unknown")
                    error_message = data.get("message", "Unknown error")
                    print(f"❌ News API Error [{error_code}]: {error_message}")
                    return []
            
            elif response.status_code == 401:
                print("❌ ERROR: Invalid API key (401 Unauthorized)")
                print("   Please check your NEWS_API_KEY in .env file")
                return []
            
            elif response.status_code == 426:
                print("❌ ERROR: Upgrade Required (426)")
                print("   Your API plan may have limitations. Consider upgrading.")
                return []
            
            elif response.status_code == 429:
                print("❌ ERROR: Rate limit exceeded (429 Too Many Requests)")
                print("   You've hit the daily request limit. Try again later.")
                # Check for rate limit reset time
                retry_after = response.headers.get('Retry-After', 'unknown')
                print(f"   Retry after: {retry_after} seconds")
                return []
            
            elif response.status_code >= 500:
                print(f"❌ ERROR: News API server error ({response.status_code})")
                print("   The service may be temporarily unavailable.")
                return []
            
            else:
                print(f"❌ ERROR: Unexpected status code {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return []
        
        except requests.exceptions.Timeout:
            print("❌ ERROR: Request timeout (15 seconds)")
            print("   The News API is taking too long to respond.")
            return []
        
        except requests.exceptions.ConnectionError:
            print("❌ ERROR: Connection failed")
            print("   Check your internet connection or the API service status.")
            return []
        
        except requests.exceptions.RequestException as e:
            print(f"❌ ERROR: Request failed - {type(e).__name__}")
            print(f"   Details: {str(e)[:200]}")
            return []
        
        except Exception as e:
            print(f"❌ UNEXPECTED ERROR: {type(e).__name__}")
            print(f"   Details: {str(e)[:200]}")
            return []
    
    def _process_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        Process and clean article data from News API.
        Ensures compatibility with sentiment analyzer and frontend.
        """
        processed = []
        
        for article in articles:
            # Skip articles with missing critical data
            title = article.get("title", "").strip()
            if not title or title == "[Removed]":
                continue
            
            # Extract and clean content
            content = article.get("content", "")
            description = article.get("description", "")
            
            # If content is truncated, use description as fallback
            if not content or len(content) < 50:
                content = description
            
            # Skip if no meaningful content
            if not content or len(content) < 30:
                continue
            
            processed_article = {
                "title": title,
                "description": description or "No description available",
                "content": content,
                "url": article.get("url", ""),
                "source": article.get("source", {}).get("name", "Unknown"),
                "publishedAt": article.get("publishedAt", datetime.now().isoformat()),
                "urlToImage": article.get("urlToImage", "")
            }
            
            processed.append(processed_article)
        
        print(f"✓ Processed {len(processed)} valid articles (from {len(articles)} raw)")
        return processed
    
    def _get_mock_news(self) -> List[Dict]:
        """Return mock news data for testing without API key."""
        return [
            {
                "title": "Stock Market Reaches New Highs Amid Economic Recovery",
                "description": "Major indices surge as investors show confidence in economic growth and corporate earnings.",
                "content": "The stock market continued its upward trajectory today, with the S&P 500 reaching new record highs. Analysts attribute the rally to strong corporate earnings reports and positive economic indicators. Technology stocks led the gains, with several major companies reporting better-than-expected quarterly results. Market participants remain optimistic about the economic recovery despite ongoing global challenges.",
                "url": "https://www.ft.com/markets",
                "source": "Financial Times",
                "publishedAt": datetime.now().isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/4CAF50/ffffff?text=Market+Rally"
            },
            {
                "title": "Federal Reserve Signals Potential Interest Rate Changes",
                "description": "Central bank officials indicate flexibility in monetary policy based on inflation data.",
                "content": "The Federal Reserve released statements today suggesting potential adjustments to interest rates in the coming months. Fed officials emphasized their commitment to maintaining price stability while supporting economic growth. Market analysts are closely watching inflation metrics and employment data for clues about the timing and magnitude of any rate changes. The announcement has led to increased volatility in bond markets.",
                "url": "https://www.reuters.com/business/finance/",
                "source": "Reuters",
                "publishedAt": (datetime.now() - timedelta(hours=5)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/2196F3/ffffff?text=Fed+Policy"
            },
            {
                "title": "Tech Sector Faces Regulatory Scrutiny",
                "description": "Government agencies announce increased oversight of major technology companies.",
                "content": "Regulatory bodies have announced plans for enhanced scrutiny of large technology firms, focusing on data privacy, market competition, and consumer protection. The news has created uncertainty among investors, leading to mixed performance in tech stocks. Industry leaders argue that excessive regulation could stifle innovation, while consumer advocates welcome the increased oversight. Legal experts predict prolonged regulatory battles ahead.",
                "url": "https://www.wsj.com/tech",
                "source": "Wall Street Journal",
                "publishedAt": (datetime.now() - timedelta(hours=10)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/FF9800/ffffff?text=Tech+Regulation"
            },
            {
                "title": "Banking Sector Reports Strong Quarterly Earnings",
                "description": "Major banks exceed profit expectations driven by robust lending activity.",
                "content": "The banking sector delivered impressive quarterly results, with several major institutions reporting profits that exceeded analyst expectations. Strong loan growth, particularly in commercial lending, contributed to the positive performance. Credit quality metrics remained stable, with low default rates across most loan categories. Bank executives expressed cautious optimism about the outlook for the remainder of the year.",
                "url": "https://www.bloomberg.com/markets",
                "source": "Bloomberg",
                "publishedAt": (datetime.now() - timedelta(hours=15)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/4CAF50/ffffff?text=Banking+Earnings"
            },
            {
                "title": "Global Supply Chain Disruptions Impact Corporate Profits",
                "description": "Companies warn of continued challenges from logistics bottlenecks and rising costs.",
                "content": "Multiple corporations have issued warnings about the impact of ongoing supply chain disruptions on their profit margins. Shipping delays, component shortages, and rising transportation costs continue to challenge businesses across various sectors. Some companies have announced price increases to offset higher costs, raising concerns about inflationary pressures. Industry experts suggest that supply chain normalization may take longer than initially anticipated.",
                "url": "https://www.cnbc.com/supply-chain/",
                "source": "CNBC",
                "publishedAt": (datetime.now() - timedelta(hours=20)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/f44336/ffffff?text=Supply+Chain"
            },
            {
                "title": "Renewable Energy Investments Hit Record Levels",
                "description": "Green energy sector attracts unprecedented capital as companies commit to sustainability goals.",
                "content": "Investment in renewable energy projects has reached record highs, driven by corporate sustainability commitments and supportive government policies. Solar and wind power installations are expanding rapidly, with costs continuing to decline. Major financial institutions are redirecting capital toward green energy initiatives, viewing the sector as a long-term growth opportunity. Environmental advocates praise the momentum while urging faster action on climate change.",
                "url": "https://www.ft.com/climate-capital",
                "source": "Financial Times",
                "publishedAt": (datetime.now() - timedelta(days=1)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/4CAF50/ffffff?text=Green+Energy"
            },
            {
                "title": "Cryptocurrency Markets Experience Volatility Amid Regulatory Concerns",
                "description": "Bitcoin and major altcoins see sharp price swings as governments debate digital asset regulations.",
                "content": "Cryptocurrency markets experienced significant volatility this week as regulatory discussions intensified globally. Bitcoin dropped below key support levels before recovering, while several altcoins posted double-digit percentage declines. Market participants cite uncertainty around potential regulatory frameworks as the primary driver of selling pressure. Some analysts view the correction as a healthy consolidation, while others warn of further downside risks.",
                "url": "https://www.coindesk.com/markets/",
                "source": "CoinDesk",
                "publishedAt": (datetime.now() - timedelta(hours=3)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/FF9800/ffffff?text=Crypto+Volatility"
            },
            {
                "title": "Manufacturing Sector Shows Signs of Recovery",
                "description": "Factory orders increase as consumer demand rebounds and inventories normalize.",
                "content": "The manufacturing sector is showing clear signs of recovery, with factory orders rising for the third consecutive month. Companies report improved demand across multiple product categories, particularly in consumer goods and industrial equipment. Supply chain improvements have enabled manufacturers to reduce backlogs and restore inventory levels. Industry executives express growing confidence, with many planning to increase capital expenditures in the coming quarters.",
                "url": "https://www.reuters.com/business/manufacturing/",
                "source": "Manufacturing Today",
                "publishedAt": (datetime.now() - timedelta(hours=8)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/2196F3/ffffff?text=Manufacturing"
            },
            {
                "title": "Housing Market Cooling Amid Rising Mortgage Rates",
                "description": "Home sales decline as higher borrowing costs reduce buyer affordability.",
                "content": "The housing market is showing signs of cooling as mortgage rates climb to multi-year highs. Existing home sales declined for the fourth straight month, while new home construction has also slowed. Real estate agents report that buyers are becoming more cautious, often submitting lower offers or delaying purchases. Some economists predict a market stabilization in the coming months, while others anticipate continued softness in home prices.",
                "url": "https://www.reuters.com/markets/us/housing/",
                "source": "Real Estate Weekly",
                "publishedAt": (datetime.now() - timedelta(hours=12)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/f44336/ffffff?text=Housing+Market"
            },
            {
                "title": "Artificial Intelligence Drives Productivity Gains Across Industries",
                "description": "Companies report significant efficiency improvements from AI implementation.",
                "content": "Businesses across various sectors are reporting substantial productivity gains from artificial intelligence implementations. From automated customer service to predictive maintenance in manufacturing, AI technologies are transforming operations. A recent survey indicates that 70% of companies that have adopted AI solutions have seen measurable improvements in efficiency and cost reduction. However, concerns about job displacement and the need for workforce retraining remain prominent topics of discussion.",
                "url": "https://www.wsj.com/tech/ai",
                "source": "Tech Innovation Report",
                "publishedAt": (datetime.now() - timedelta(hours=18)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/9C27B0/ffffff?text=AI+Productivity"
            },
            {
                "title": "Emerging Markets Attract Investor Interest",
                "description": "Fund managers increase allocations to developing economies seeking higher returns.",
                "content": "Emerging market equities are attracting increased attention from institutional investors seeking growth opportunities and portfolio diversification. Countries in Southeast Asia and Latin America have seen notable capital inflows as investors bet on economic expansion in developing regions. Currency markets are also showing strength in several emerging economies, supported by improving trade balances and stable monetary policies. However, geopolitical risks and potential currency fluctuations remain key concerns.",
                "url": "https://www.bloomberg.com/emerging-markets",
                "source": "Global Markets Daily",
                "publishedAt": (datetime.now() - timedelta(hours=24)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/00BCD4/ffffff?text=Emerging+Markets"
            },
            {
                "title": "Healthcare Sector Innovates with Telemedicine Expansion",
                "description": "Digital health platforms experience rapid growth as patients embrace virtual care.",
                "content": "The healthcare industry is undergoing a digital transformation, with telemedicine platforms experiencing explosive growth. Virtual consultations have become mainstream, offering patients convenient access to medical professionals. Healthcare providers are investing heavily in digital infrastructure, from remote monitoring devices to AI-powered diagnostic tools. Insurance companies are also adapting their coverage policies to accommodate telehealth services, signaling long-term industry changes.",
                "url": "https://www.cnbc.com/health-and-science/",
                "source": "Healthcare Innovation",
                "publishedAt": (datetime.now() - timedelta(hours=30)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/4CAF50/ffffff?text=Telemedicine"
            },
            {
                "title": "Corporate Debt Levels Raise Sustainability Concerns",
                "description": "Analysts warn of potential risks as company leverage ratios climb to decade highs.",
                "content": "Corporate debt levels have reached concerning levels across multiple industries, prompting warnings from credit analysts and economists. Companies took advantage of low interest rates in recent years to issue significant amounts of bonds, but rising rates now make debt servicing more expensive. Rating agencies are closely monitoring corporate balance sheets, with several high-profile companies facing potential downgrades. Financial advisors recommend careful evaluation of company debt loads when making investment decisions.",
                "url": "https://www.ft.com/debt-capital-markets",
                "source": "Credit Analysis Weekly",
                "publishedAt": (datetime.now() - timedelta(days=2)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/f44336/ffffff?text=Corporate+Debt"
            },
            {
                "title": "Retail Sector Transforms with E-commerce Integration",
                "description": "Traditional retailers accelerate digital strategies to compete with online giants.",
                "content": "The retail landscape continues its dramatic transformation as brick-and-mortar stores accelerate their digital integration efforts. Major retailers are investing billions in omnichannel capabilities, from same-day delivery to augmented reality shopping experiences. Consumer behavior data shows that shoppers increasingly expect seamless integration between online and physical stores. Retailers that successfully execute digital transformations are seeing strong sales growth, while those lagging behind face mounting competitive pressures.",
                "url": "https://www.reuters.com/business/retail-consumer/",
                "source": "Retail Trends Magazine",
                "publishedAt": (datetime.now() - timedelta(days=2, hours=6)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/FF5722/ffffff?text=Retail+Digital"
            },
            {
                "title": "Labor Market Remains Tight Despite Economic Uncertainty",
                "description": "Unemployment stays near historic lows as businesses struggle to fill open positions.",
                "content": "The labor market continues to demonstrate remarkable resilience, with unemployment rates remaining near historic lows despite broader economic uncertainties. Businesses across industries report difficulty finding qualified workers, leading to upward pressure on wages. Job openings outnumber available workers in many sectors, particularly in technology, healthcare, and skilled trades. Economists debate whether the tight labor market represents sustainable strength or potential wage-driven inflation risks.",
                "url": "https://www.bloomberg.com/economics",
                "source": "Labor Economics Journal",
                "publishedAt": (datetime.now() - timedelta(days=3)).isoformat(),
                "urlToImage": "https://via.placeholder.com/400x200/3F51B5/ffffff?text=Labor+Market"
            }
        ]


# Singleton instance
_news_fetcher = None

def get_news_fetcher() -> NewsFetcher:
    """Get or create the NewsFetcher singleton instance."""
    global _news_fetcher
    if _news_fetcher is None:
        _news_fetcher = NewsFetcher()
    return _news_fetcher
