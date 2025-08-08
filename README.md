# 🧠 Emotion Detector - Intelligent Text Analysis

A machine learning-based web application that detects emotions from text input and provides intelligent, empathetic responses. Built with Flask, modern JavaScript, and advanced NLP techniques.

## ✨ Features

### 🎯 **Core Functionality**
- **Text-based Emotion Detection**: Analyzes 7 primary emotions (Joy, Sadness, Anger, Fear, Surprise, Disgust, Neutral)
- **Intelligent Response Generation**: Provides personalized, empathetic responses based on detected emotions
- **Real-time Analysis**: Instant emotion detection with confidence scores
- **Multiple Response Options**: Generate alternative responses for the same input

### 🎨 **User Interface**
- **Modern Design**: Beautiful gradient UI with glassmorphism effects
- **Responsive Layout**: Works perfectly on desktop, tablet, and mobile devices
- **Smooth Animations**: Engaging transitions and loading animations
- **Interactive Elements**: Animated progress bars, emotion icons, and notifications

### 🔧 **Technical Features**
- **Advanced NLP**: Uses TextBlob, VADER Sentiment, and NLTK for comprehensive analysis
- **Rule-based Detection**: Keyword-based emotion recognition with sentiment analysis
- **Machine Learning Ready**: Extensible architecture for ML model integration
- **RESTful API**: Clean API endpoints for emotion analysis and response generation

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   # If you have git installed
   git clone <repository-url>
   cd Emotion_dector
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open your browser**
   - Go to: `http://localhost:5000`
   - The app will automatically download required NLTK data on first run

## 📁 Project Structure

```
Emotion_dector/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Modern CSS styling
│   └── js/
│       └── script.js     # Interactive JavaScript
├── data/                 # Data storage (auto-created)
└── model/                # ML models (auto-created)
```

## 🎯 How to Use

### **Basic Usage**
1. **Enter Text**: Type or paste your text in the input area
2. **Analyze**: Click "Analyze Emotions" or press Ctrl+Enter
3. **View Results**: See emotion breakdown and intelligent response
4. **Generate More**: Click "Generate New Response" for alternatives

### **Test Examples**
Try these sample texts to see different emotions:

- **Joy**: "I'm so happy and excited about my new job!"
- **Sadness**: "I'm feeling really sad and lonely today"
- **Anger**: "I'm so angry and furious about what happened"
- **Fear**: "I'm scared and worried about the future"
- **Surprise**: "Wow! That's amazing and incredible news!"
- **Neutral**: "Just checking the weather today"

### **Features to Explore**
- **Copy Response**: Click to copy the intelligent response to clipboard
- **Clear Input**: Reset everything with the clear button
- **Keyboard Shortcuts**: Use Ctrl+Enter to analyze quickly
- **Responsive Design**: Try resizing the window to see mobile layout

## 🔧 API Endpoints

### **POST /analyze**
Analyze emotions in text and generate response.

**Request:**
```json
{
    "text": "I'm feeling really happy today!"
}
```

**Response:**
```json
{
    "emotions": {
        "joy": 0.6,
        "sadness": 0.1,
        "anger": 0.05,
        "fear": 0.02,
        "surprise": 0.08,
        "disgust": 0.01,
        "neutral": 0.14
    },
    "primary_emotion": "joy",
    "confidence": 0.6,
    "response": "I can feel the joy and positivity in your message!..."
}
```

### **POST /generate-response**
Generate a new response for the same text.

**Request:**
```json
{
    "text": "I'm feeling really happy today!"
}
```

**Response:**
```json
{
    "response": "Your happiness is so palpable in these words!..."
}
```

### **GET /health**
Health check endpoint.

**Response:**
```json
{
    "status": "healthy",
    "message": "Emotion Detector is running"
}
```

## 🧠 How It Works

### **Emotion Detection Process**
1. **Text Preprocessing**: Clean and normalize input text
2. **Feature Extraction**: Extract sentiment, keywords, and linguistic features
3. **Rule-based Analysis**: Use emotion keywords and sentiment analysis
4. **Score Calculation**: Combine multiple approaches for accurate detection
5. **Response Generation**: Create personalized responses based on detected emotions

### **Technologies Used**
- **Flask**: Web framework for backend API
- **NLTK**: Natural language processing toolkit
- **TextBlob**: Sentiment analysis and text processing
- **VADER**: Valence Aware Dictionary and sEntiment Reasoner
- **scikit-learn**: Machine learning utilities (for future ML models)
- **Modern JavaScript**: ES6+ features for frontend interactivity

## 🎨 Customization

### **Adding New Emotions**
1. Add emotion keywords to `EMOTION_KEYWORDS` in `app.py`
2. Add response templates to `RESPONSE_TEMPLATES`
3. Update the frontend emotion bars in `index.html`

### **Modifying Response Templates**
Edit the `RESPONSE_TEMPLATES` dictionary in `app.py` to customize responses for each emotion.

### **Styling Changes**
Modify `static/css/style.css` to change colors, layout, or animations.

## 🔮 Future Enhancements

### **Planned Features**
- **Machine Learning Models**: Train custom emotion detection models
- **Conversation History**: Remember previous interactions for context
- **Multi-language Support**: Detect emotions in multiple languages
- **Emotion Intensity**: Detect emotion strength levels
- **User Profiles**: Personalized response preferences
- **API Rate Limiting**: Production-ready API management

### **Advanced ML Integration**
- **BERT-based Models**: Use transformer models for better accuracy
- **Custom Training**: Train on domain-specific emotion datasets
- **Ensemble Methods**: Combine multiple ML approaches
- **Real-time Learning**: Improve models with user feedback

## 🐛 Troubleshooting

### **Common Issues**

**NLTK Data Download Error**
```bash
# If you get NLTK data errors, run this in Python:
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
```

**Port Already in Use**
```bash
# Change the port in app.py or kill the process using port 5000
# Windows: netstat -ano | findstr :5000
# Linux/Mac: lsof -i :5000
```

**Missing Dependencies**
```bash
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### **Performance Tips**
- Use shorter text inputs for faster analysis
- The app works best with English text
- Clear browser cache if UI doesn't update

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### **How to Contribute**
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

If you encounter any issues or have questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Open an issue on the repository

---

**Built with ❤️ for empathetic AI interactions**

*Emotion Detector - Making AI more human, one emotion at a time.* 