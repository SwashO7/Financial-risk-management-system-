// Data Analyzer - Risk Prediction with XGBoost

let riskChart = null;
let featureChart = null;

// Handle form submission
async function handleSubmit(event) {
    event.preventDefault();

    const submitBtn = document.getElementById('submit-btn');
    const form = document.getElementById('risk-form');

    // Disable button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analyzing...';

    // Get form data
    const formData = new FormData(form);
    const data = {};
    formData.forEach((value, key) => {
        data[key] = parseFloat(value);
    });

    try {
        // Call API
        const response = await fetchAPI('/api/predict-risk', {
            method: 'POST',
            body: JSON.stringify(data)
        });

        // Display results
        displayResults(response);

        showNotification('Risk analysis completed', 'success');

    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Analyze Risk';
    }
}

// Display prediction results
function displayResults(result) {
    // Hide no-results, show results
    document.getElementById('no-results').style.display = 'none';
    document.getElementById('results').style.display = 'flex';

    // Update risk badge
    const riskBadge = document.getElementById('risk-badge');
    riskBadge.style.background = result.color;
    document.getElementById('risk-level').textContent = result.risk_level + ' Risk';

    // Update probability
    const probability = (result.probability * 100).toFixed(2);
    document.getElementById('risk-probability').textContent = probability + '%';
    
    const riskProgress = document.getElementById('risk-progress');
    riskProgress.style.width = probability + '%';
    riskProgress.style.background = result.color;

    // Update confidence
    const confidence = (result.confidence * 100).toFixed(2);
    document.getElementById('confidence-score').textContent = confidence + '%';
    
    const confidenceProgress = document.getElementById('confidence-progress');
    confidenceProgress.style.width = confidence + '%';

    // Update top factors
    const factorsList = document.getElementById('factors-list');
    factorsList.innerHTML = result.top_factors.map(factor => `
        <div class="factor-item">
            <span class="factor-name">${factor.name}</span>
            <span class="factor-importance">${(factor.importance * 100).toFixed(1)}%</span>
        </div>
    `).join('');

    // Update recommendation
    document.getElementById('recommendation-text').textContent = result.recommendation;

    // Update recommendation card color
    const recommendationCard = document.querySelector('.recommendation-card');
    if (result.risk_level === 'Low') {
        recommendationCard.style.background = '#e8f5e9';
        recommendationCard.style.borderColor = '#4CAF50';
    } else if (result.risk_level === 'Medium') {
        recommendationCard.style.background = '#fff3e0';
        recommendationCard.style.borderColor = '#FF9800';
    } else {
        recommendationCard.style.background = '#ffebee';
        recommendationCard.style.borderColor = '#f44336';
    }

    // Update charts
    updateRiskChart(result);
    updateFeatureChart(result);

    // Scroll to results
    document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Update risk score breakdown chart
function updateRiskChart(result) {
    const ctx = document.getElementById('risk-chart').getContext('2d');

    if (riskChart) {
        riskChart.destroy();
    }

    const probability = result.probability * 100;
    const noProbability = 100 - probability;

    riskChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Default Risk', 'No Default'],
            datasets: [{
                data: [probability, noProbability],
                backgroundColor: [result.color, '#e0e0e0'],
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
                        font: { size: 12 },
                        padding: 10
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + context.parsed.toFixed(2) + '%';
                        }
                    }
                }
            }
        }
    });
}

// Update feature comparison chart
function updateFeatureChart(result) {
    const ctx = document.getElementById('feature-chart').getContext('2d');

    if (featureChart) {
        featureChart.destroy();
    }

    const inputData = result.input_data;

    // Normalize features for comparison (0-100 scale)
    const features = {
        'Credit Score': (inputData.credit_score / 850 * 100).toFixed(1),
        'DTI Ratio': (inputData.dti).toFixed(1),
        'Income (×$1k)': (inputData.annual_income / 1000).toFixed(0),
        'Loan ($1k)': (inputData.loan_amount / 1000).toFixed(1),
        'Interest Rate': (inputData.interest_rate).toFixed(1),
        'Sentiment': ((inputData.sentiment_score + 1) * 50).toFixed(1) // Convert -1 to 1 → 0 to 100
    };

    featureChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(features),
            datasets: [{
                label: 'Feature Values',
                data: Object.values(features),
                backgroundColor: [
                    '#4CAF50',
                    '#FF9800',
                    '#2196F3',
                    '#9C27B0',
                    '#f44336',
                    '#667eea'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.parsed.y.toFixed(1);
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Value'
                    }
                }
            }
        }
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Form validation feedback
    const inputs = document.querySelectorAll('input');
    inputs.forEach(input => {
        input.addEventListener('input', () => {
            if (input.checkValidity()) {
                input.style.borderColor = '#4CAF50';
            } else {
                input.style.borderColor = '#f44336';
            }
        });
    });
});
