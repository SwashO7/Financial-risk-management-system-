// Chatbot functionality for RAG-based Q&A

const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');

// Greeting patterns
const greetingPatterns = [
    /^(hi|hello|hey|greetings|good morning|good afternoon|good evening)$/i,
    /^(hi|hello|hey)\s+(there|bot|assistant)?$/i,
    /^how are you\??$/i,
    /^what's up\??$/i,
    /^yo$/i
];

// Greeting responses
const greetingResponses = [
    "Hello! 👋 Great to see you! I'm here to help you with financial news and market insights. What would you like to know?",
    "Hi there! 😊 I'm your financial news assistant, ready to answer your questions about markets, economy, and investments. How can I help you today?",
    "Hey! 💼 Welcome! I can provide insights on the latest financial news, market trends, and economic indicators. What interests you?",
    "Greetings! 📈 I'm here to help you navigate the financial news landscape. Feel free to ask me anything about markets, companies, or economic trends!",
    "Hello! 🌟 I'm doing great, thanks for asking! I'm ready to help you understand financial markets better. What would you like to explore?"
];

// Check if message is a greeting
function isGreeting(text) {
    const cleanText = text.trim().toLowerCase();
    return greetingPatterns.some(pattern => pattern.test(cleanText));
}

// Handle greeting with random response
function handleGreeting() {
    const randomResponse = greetingResponses[Math.floor(Math.random() * greetingResponses.length)];
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';
    messageDiv.innerHTML = `
        <div class="message-content">${randomResponse}</div>
    `;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Send message on Enter key
function handleChatKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Send message function
async function sendMessage() {
    const question = chatInput.value.trim();

    if (!question) {
        return;
    }

    // Disable input while processing
    chatInput.disabled = true;
    sendBtn.disabled = true;

    // Add user message to chat
    addMessage(question, 'user');

    // Clear input
    chatInput.value = '';

    // Check if it's a greeting
    if (isGreeting(question)) {
        handleGreeting();
        chatInput.disabled = false;
        sendBtn.disabled = false;
        chatInput.focus();
        return;
    }

    // Show loading message
    const loadingId = addMessage('Thinking...', 'bot', true);

    try {
        // Call API
        const response = await fetchAPI('/api/chat', {
            method: 'POST',
            body: JSON.stringify({ question })
        });

        // Remove loading message
        removeMessage(loadingId);

        // Add bot response
        addBotResponse(response);

    } catch (error) {
        removeMessage(loadingId);
        addMessage('Sorry, I encountered an error. Please try again.', 'bot');
        showNotification('Error: ' + error.message, 'error');
    } finally {
        // Re-enable input
        chatInput.disabled = false;
        sendBtn.disabled = false;
        chatInput.focus();
    }
}

// Add message to chat
function addMessage(text, type, isLoading = false) {
    const messageDiv = document.createElement('div');
    const messageId = 'msg-' + Date.now();
    messageDiv.id = messageId;
    messageDiv.className = `message ${type}`;

    if (isLoading) {
        messageDiv.innerHTML = `
            <div class="message-content loading">${text}</div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="message-content">${escapeHtml(text)}</div>
        `;
    }

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageId;
}

// Add bot response with sources
function addBotResponse(response) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';

    let html = `<div class="message-content">${formatBotMessage(response.answer)}</div>`;

    if (response.sources && response.sources.length > 0) {
        html += '<div class="message-sources"><strong>Sources:</strong><br>';
        response.sources.forEach(source => {
            html += `• ${escapeHtml(source.source)}: ${escapeHtml(source.title)} 
                     (Relevance: ${(source.relevance_score * 100).toFixed(0)}%)<br>`;
        });
        html += '</div>';
    }

    messageDiv.innerHTML = html;
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Remove message by ID
function removeMessage(messageId) {
    const message = document.getElementById(messageId);
    if (message) {
        message.remove();
    }
}

// Format bot message (preserve line breaks, bold text)
function formatBotMessage(text) {
    // Convert **bold** to <strong>
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Convert newlines to <br>
    text = text.replace(/\n/g, '<br>');
    
    return text;
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    // Focus on input
    chatInput.focus();

    // Example questions (optional)
    const exampleQuestions = [
        "What's the current market sentiment?",
        "What are the main financial risks today?",
        "How is the banking sector performing?"
    ];

    // You could add example question buttons here if desired
});
