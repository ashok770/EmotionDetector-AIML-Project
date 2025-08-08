// DOM Elements
const textInput = document.getElementById('text-input');
const analyzeBtn = document.getElementById('analyze-btn');
const clearBtn = document.getElementById('clear-btn');
const resultsSection = document.getElementById('results-section');
const loadingSection = document.getElementById('loading-section');
const emotionIcon = document.getElementById('emotion-icon');
const emotionLabel = document.getElementById('emotion-label');
const emotionConfidence = document.getElementById('emotion-confidence');
const responseText = document.getElementById('response-text');
const copyResponseBtn = document.getElementById('copy-response');
const newResponseBtn = document.getElementById('new-response');

// Emotion icons mapping
const emotionIcons = {
    'joy': 'fas fa-laugh',
    'sadness': 'fas fa-sad-tear',
    'anger': 'fas fa-angry',
    'fear': 'fas fa-fearful',
    'surprise': 'fas fa-surprise',
    'disgust': 'fas fa-dizzy',
    'neutral': 'fas fa-meh'
};

// Emotion colors mapping
const emotionColors = {
    'joy': '#28a745',
    'sadness': '#6f42c1',
    'anger': '#dc3545',
    'fear': '#fd7e14',
    'surprise': '#ffc107',
    'disgust': '#6c757d',
    'neutral': '#17a2b8'
};

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    setupAnimations();
});

// Setup event listeners
function setupEventListeners() {
    analyzeBtn.addEventListener('click', analyzeEmotions);
    clearBtn.addEventListener('click', clearInput);
    copyResponseBtn.addEventListener('click', copyResponse);
    newResponseBtn.addEventListener('click', generateNewResponse);
    
    // Enter key to analyze
    textInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && e.ctrlKey) {
            analyzeEmotions();
        }
    });
    
    // Auto-resize textarea
    textInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = this.scrollHeight + 'px';
    });
}

// Setup animations
function setupAnimations() {
    // Add entrance animations
    const elements = document.querySelectorAll('.input-section, .header');
    elements.forEach((el, index) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        setTimeout(() => {
            el.style.transition = 'all 0.6s ease';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, index * 200);
    });
}

// Analyze emotions from text
async function analyzeEmotions() {
    const text = textInput.value.trim();
    
    if (!text) {
        showNotification('Please enter some text to analyze.', 'warning');
        return;
    }
    
    // Show loading
    showLoading(true);
    
    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        
        const data = await response.json();
        displayResults(data);
        
    } catch (error) {
        console.error('Error:', error);
        showNotification('An error occurred while analyzing emotions. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

// Generate sample data based on input text
function generateSampleData(text) {
    const lowerText = text.toLowerCase();
    
    // Simple keyword-based emotion detection for demo
    let emotions = {
        joy: 0.1,
        sadness: 0.1,
        anger: 0.1,
        fear: 0.1,
        surprise: 0.1,
        disgust: 0.1,
        neutral: 0.4
    };
    
    let primaryEmotion = 'neutral';
    let confidence = 0.4;
    let response = "I can sense a balanced mix of emotions in your message. This suggests you're processing various thoughts and feelings.";
    
    // Simple keyword detection
    if (lowerText.includes('happy') || lowerText.includes('joy') || lowerText.includes('excited') || lowerText.includes('great')) {
        emotions.joy = 0.6;
        emotions.neutral = 0.2;
        primaryEmotion = 'joy';
        confidence = 0.6;
        response = "I can feel the joy and positivity in your message! Your enthusiasm is contagious. It's wonderful to see such positive energy.";
    } else if (lowerText.includes('sad') || lowerText.includes('depressed') || lowerText.includes('lonely') || lowerText.includes('miss')) {
        emotions.sadness = 0.7;
        emotions.neutral = 0.1;
        primaryEmotion = 'sadness';
        confidence = 0.7;
        response = "I sense some sadness in your words. It's okay to feel this way, and your feelings are valid. Remember that difficult times are temporary, and you're not alone in this journey.";
    } else if (lowerText.includes('angry') || lowerText.includes('mad') || lowerText.includes('furious') || lowerText.includes('hate')) {
        emotions.anger = 0.8;
        emotions.neutral = 0.1;
        primaryEmotion = 'anger';
        confidence = 0.8;
        response = "I can feel the anger in your message. It's natural to feel frustrated when things don't go as planned. Taking deep breaths and stepping back can help you find clarity.";
    } else if (lowerText.includes('scared') || lowerText.includes('afraid') || lowerText.includes('worried') || lowerText.includes('anxious')) {
        emotions.fear = 0.7;
        emotions.neutral = 0.1;
        primaryEmotion = 'fear';
        confidence = 0.7;
        response = "I sense some fear or anxiety in your words. It's completely normal to feel this way when facing uncertainty. Remember that you're stronger than you think, and taking small steps forward can help.";
    } else if (lowerText.includes('wow') || lowerText.includes('amazing') || lowerText.includes('incredible') || lowerText.includes('unexpected')) {
        emotions.surprise = 0.6;
        emotions.neutral = 0.2;
        primaryEmotion = 'surprise';
        confidence = 0.6;
        response = "I can feel the surprise and wonder in your message! It's exciting when life presents us with unexpected moments. Embrace this feeling of amazement!";
    }
    
    return {
        emotions: emotions,
        primary_emotion: primaryEmotion,
        confidence: confidence,
        response: response
    };
}

// Display analysis results
function displayResults(data) {
    const { emotions, primary_emotion, confidence, response } = data;
    
    // Update primary emotion display
    updatePrimaryEmotion(primary_emotion, confidence);
    
    // Update emotion breakdown bars
    updateEmotionBars(emotions);
    
    // Update intelligent response
    updateResponse(response);
    
    // Show results with animation
    showResults();
}

// Update primary emotion display
function updatePrimaryEmotion(emotion, confidence) {
    const iconClass = emotionIcons[emotion] || 'fas fa-question';
    const color = emotionColors[emotion] || '#667eea';
    
    emotionIcon.className = iconClass;
    emotionIcon.style.color = color;
    emotionLabel.textContent = emotion.charAt(0).toUpperCase() + emotion.slice(1);
    emotionConfidence.textContent = `Confidence: ${Math.round(confidence * 100)}%`;
    
    // Animate the icon
    emotionIcon.style.transform = 'scale(0)';
    setTimeout(() => {
        emotionIcon.style.transition = 'transform 0.3s ease';
        emotionIcon.style.transform = 'scale(1)';
    }, 100);
}

// Update emotion breakdown bars
function updateEmotionBars(emotions) {
    const bars = document.querySelectorAll('.emotion-bar');
    
    bars.forEach(bar => {
        const emotionName = bar.querySelector('.emotion-name').textContent.toLowerCase();
        const barElement = bar.querySelector('.bar');
        const percentageElement = bar.querySelector('.percentage');
        
        const percentage = emotions[emotionName] || 0;
        const width = percentage * 100;
        
        // Animate bar width
        setTimeout(() => {
            barElement.style.width = `${width}%`;
            percentageElement.textContent = `${Math.round(width)}%`;
        }, 200);
    });
}

// Update intelligent response
function updateResponse(response) {
    responseText.innerHTML = `<p>${response}</p>`;
    
    // Add typing animation effect
    const text = responseText.querySelector('p');
    text.style.opacity = '0';
    setTimeout(() => {
        text.style.transition = 'opacity 0.5s ease';
        text.style.opacity = '1';
    }, 500);
}

// Show results section
function showResults() {
    resultsSection.classList.remove('hidden');
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// Show/hide loading
function showLoading(show) {
    if (show) {
        loadingSection.classList.remove('hidden');
        resultsSection.classList.add('hidden');
    } else {
        loadingSection.classList.add('hidden');
    }
}

// Clear input
function clearInput() {
    textInput.value = '';
    textInput.style.height = 'auto';
    resultsSection.classList.add('hidden');
    showNotification('Input cleared!', 'success');
}

// Copy response to clipboard
async function copyResponse() {
    const text = responseText.querySelector('p').textContent;
    
    try {
        await navigator.clipboard.writeText(text);
        showNotification('Response copied to clipboard!', 'success');
        
        // Visual feedback
        copyResponseBtn.innerHTML = '<i class="fas fa-check"></i> Copied!';
        setTimeout(() => {
            copyResponseBtn.innerHTML = '<i class="fas fa-copy"></i> Copy Response';
        }, 2000);
        
    } catch (error) {
        console.error('Failed to copy:', error);
        showNotification('Failed to copy response.', 'error');
    }
}

// Generate new response
async function generateNewResponse() {
    const text = textInput.value.trim();
    
    if (!text) {
        showNotification('Please enter some text first.', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/generate-response', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        
        const data = await response.json();
        updateResponse(data.response);
        showNotification('New response generated!', 'success');
        
    } catch (error) {
        console.error('Error:', error);
        showNotification('Failed to generate new response.', 'error');
    }
}

// Show notification
function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.notification');
    existingNotifications.forEach(notification => notification.remove());
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
        </div>
        <button class="notification-close">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${getNotificationColor(type)};
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 1000;
        display: flex;
        align-items: center;
        gap: 10px;
        max-width: 400px;
        animation: slideInRight 0.3s ease;
    `;
    
    // Add animation styles
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideInRight {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        .notification-content { display: flex; align-items: center; gap: 10px; flex: 1; }
        .notification-close { background: none; border: none; color: white; cursor: pointer; padding: 0; }
    `;
    document.head.appendChild(style);
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        notification.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
    
    // Close button functionality
    notification.querySelector('.notification-close').addEventListener('click', () => {
        notification.remove();
    });
}

// Get notification icon
function getNotificationIcon(type) {
    const icons = {
        'success': 'check-circle',
        'error': 'exclamation-circle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// Get notification color
function getNotificationColor(type) {
    const colors = {
        'success': '#28a745',
        'error': '#dc3545',
        'warning': '#ffc107',
        'info': '#17a2b8'
    };
    return colors[type] || '#17a2b8';
}

// Add some sample data for testing (remove in production)
function addSampleData() {
    // This function can be used for testing without backend
    const sampleData = {
        emotions: {
            joy: 0.3,
            sadness: 0.1,
            anger: 0.05,
            fear: 0.02,
            surprise: 0.08,
            disgust: 0.01,
            neutral: 0.44
        },
        primary_emotion: 'neutral',
        confidence: 0.44,
        response: "I can sense a calm, neutral tone in your message. This suggests you're in a balanced state of mind. Sometimes neutrality can be a sign of contentment or thoughtful reflection. Is there anything specific you'd like to explore or discuss further?"
    };
    
    displayResults(sampleData);
}

// Export functions for testing
window.emotionDetector = {
    analyzeEmotions,
    clearInput,
    copyResponse,
    generateNewResponse,
    addSampleData
}; 