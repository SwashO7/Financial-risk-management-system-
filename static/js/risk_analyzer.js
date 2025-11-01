// Risk Analyzer - Financial News with Sentiment Analysis

let allArticles = [];
let currentFilter = 'all';
let sentimentChart = null;

// Load news on page load
document.addEventListener('DOMContentLoaded', () => {
    loadNews();
});

// Load news articles
async function loadNews(refresh = false) {
    const newsContainer = document.getElementById('news-container');
    newsContainer.innerHTML = '<div class="loading">Loading financial news...</div>';

    try {
        const response = await fetchAPI(`/api/news?refresh=${refresh}`);
        allArticles = response.articles || [];

        if (allArticles.length === 0) {
            newsContainer.innerHTML = '<div class="loading">No articles available</div>';
            return;
        }

        // Update summary
        updateSummary();

        // Display articles
        displayArticles(allArticles);

        // Update chart
        updateSentimentChart();

        if (!refresh) {
            showNotification('News loaded successfully', 'success');
        } else {
            showNotification('News refreshed', 'success');
        }

    } catch (error) {
        newsContainer.innerHTML = '<div class="loading">Error loading news</div>';
        showNotification('Error loading news: ' + error.message, 'error');
    }
}

// Refresh news
async function refreshNews() {
    const btn = document.getElementById('refresh-btn');
    btn.disabled = true;
    btn.textContent = '⏳ Refreshing...';

    await loadNews(true);

    btn.disabled = false;
    btn.textContent = '🔄 Refresh News';
}

// Update summary cards
async function updateSummary() {
    try {
        const response = await fetchAPI('/api/news/sentiment-summary');

        document.getElementById('total-articles').textContent = response.total_articles;
        
        const avgScore = response.average_score;
        const scoreDisplay = avgScore > 0 ? `+${avgScore}` : avgScore;
        document.getElementById('avg-sentiment').textContent = scoreDisplay;
        document.getElementById('avg-sentiment').className = 
            avgScore > 0.1 ? 'positive-text' : avgScore < -0.1 ? 'negative-text' : 'neutral-text';

        document.getElementById('market-outlook').textContent = response.market_outlook;
        document.getElementById('market-outlook').className = 
            response.market_outlook === 'Positive' ? 'positive-text' : 
            response.market_outlook === 'Negative' ? 'negative-text' : 'neutral-text';

    } catch (error) {
        console.error('Error updating summary:', error);
    }
}

// Display articles
function displayArticles(articles) {
    const newsContainer = document.getElementById('news-container');
    
    // Filter articles
    const filteredArticles = currentFilter === 'all' 
        ? articles 
        : articles.filter(article => article.sentiment?.sentiment === currentFilter);

    if (filteredArticles.length === 0) {
        newsContainer.innerHTML = '<div class="loading">No articles match the current filter</div>';
        return;
    }

    newsContainer.innerHTML = filteredArticles.map(article => createArticleCard(article)).join('');
}

// Create article card HTML
function createArticleCard(article) {
    const sentiment = article.sentiment || {};
    const sentimentClass = sentiment.sentiment ? sentiment.sentiment.toLowerCase() : 'neutral';
    const sentimentEmoji = sentiment.sentiment === 'Positive' ? '📈' : 
                          sentiment.sentiment === 'Negative' ? '📉' : '📊';

    return `
        <div class="news-card" data-sentiment="${sentiment.sentiment}">
            <img src="${article.urlToImage || 'https://via.placeholder.com/400x200/667eea/ffffff?text=Financial+News'}" 
                 alt="${article.title}" 
                 class="news-image"
                 onerror="this.src='https://via.placeholder.com/400x200/667eea/ffffff?text=Financial+News'">
            
            <div class="news-content">
                <div class="news-source">
                    <span><strong>${article.source}</strong></span>
                    <span>${formatDate(article.publishedAt)}</span>
                </div>

                <h3 class="news-title">${article.title}</h3>
                
                <p class="news-description">${article.description || 'No description available.'}</p>

                <span class="sentiment-badge ${sentimentClass}">
                    ${sentimentEmoji} ${sentiment.sentiment || 'Unknown'}
                </span>

                <div class="sentiment-details">
                    Score: <strong>${sentiment.score !== undefined ? sentiment.score : 'N/A'}</strong> | 
                    Confidence: <strong>${sentiment.confidence !== undefined ? (sentiment.confidence * 100).toFixed(0) + '%' : 'N/A'}</strong>
                </div>

                <a href="${article.url}" target="_blank" class="news-link">
                    Read Full Article →
                </a>
            </div>
        </div>
    `;
}

// Filter news by sentiment
function filterNews(sentiment) {
    currentFilter = sentiment;

    // Update filter buttons
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');

    // Display filtered articles
    displayArticles(allArticles);
}

// Update sentiment chart
async function updateSentimentChart() {
    try {
        const response = await fetchAPI('/api/news/sentiment-summary');
        const distribution = response.sentiment_distribution;

        const ctx = document.getElementById('sentiment-chart').getContext('2d');

        if (sentimentChart) {
            sentimentChart.destroy();
        }

        sentimentChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Positive', 'Neutral', 'Negative'],
                datasets: [{
                    data: [
                        distribution.Positive || 0,
                        distribution.Neutral || 0,
                        distribution.Negative || 0
                    ],
                    backgroundColor: [
                        '#4CAF50',
                        '#2196F3',
                        '#f44336'
                    ],
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            font: {
                                size: 14
                            },
                            padding: 15
                        }
                    },
                    title: {
                        display: false
                    }
                }
            }
        });

    } catch (error) {
        console.error('Error updating chart:', error);
    }
}
