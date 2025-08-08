from flask import Flask, render_template, request, jsonify
import re
import random
import os

app = Flask(__name__)

# Emotion keywords for rule-based detection
EMOTION_KEYWORDS = {
    'joy': ['happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'fantastic', 'delighted', 'thrilled', 'ecstatic', 'elated', 'cheerful', 'jubilant', 'pleased', 'content', 'satisfied', 'grateful', 'blessed', 'fortunate', 'lucky'],
    'sadness': ['sad', 'depressed', 'lonely', 'miss', 'grief', 'sorrow', 'melancholy', 'blue', 'down', 'unhappy', 'miserable', 'heartbroken', 'devastated', 'disappointed', 'hopeless', 'despair', 'gloomy', 'sorrowful', 'tearful', 'weepy'],
    'anger': ['angry', 'mad', 'furious', 'hate', 'rage', 'irritated', 'annoyed', 'frustrated', 'outraged', 'livid', 'enraged', 'hostile', 'aggressive', 'bitter', 'resentful', 'vengeful', 'wrathful', 'irate', 'incensed', 'fuming'],
    'fear': ['scared', 'afraid', 'worried', 'anxious', 'terrified', 'frightened', 'panicked', 'nervous', 'tense', 'stressed', 'apprehensive', 'dread', 'horror', 'alarm', 'distress', 'uneasy', 'restless', 'jittery', 'edgy', 'paranoid'],
    'surprise': ['wow', 'amazing', 'incredible', 'unexpected', 'shocked', 'astonished', 'stunned', 'bewildered', 'perplexed', 'confused', 'startled', 'dumbfounded', 'flabbergasted', 'astounded', 'thunderstruck', 'gobsmacked', 'mind-blowing', 'jaw-dropping', 'eye-opening', 'remarkable'],
    'disgust': ['disgusting', 'revolting', 'nauseating', 'repulsive', 'sickening', 'vile', 'gross', 'yucky', 'nasty', 'filthy', 'dirty', 'contaminated', 'polluted', 'corrupted', 'spoiled', 'rotten', 'putrid', 'foul', 'stinking', 'offensive']
}

# Intelligent response templates
RESPONSE_TEMPLATES = {
    'joy': [
        "I can feel the joy and positivity radiating from your message! Your enthusiasm is absolutely contagious. It's wonderful to see such positive energy - keep spreading that happiness!",
        "Your happiness is so palpable in these words! Joy like this is precious and should be celebrated. You're shining bright and it's beautiful to witness.",
        "What wonderful energy you're sharing! Your joy is infectious and brings light to those around you. This positive spirit is truly uplifting.",
        "I can sense the genuine happiness in your message! Your positive outlook is inspiring and reminds us all of the beauty in life's simple pleasures."
    ],
    'sadness': [
        "I sense some sadness in your words, and I want you to know that it's completely okay to feel this way. Your feelings are valid, and you're not alone in this journey. Remember that difficult times are temporary, and brighter days are ahead.",
        "I hear the pain in your message, and I want you to know that your feelings matter. It's okay to not be okay sometimes. You're stronger than you think, and this too shall pass.",
        "I can feel the weight of your emotions, and I want you to know that you're not alone. It's brave to acknowledge these feelings. Remember that healing takes time, and it's okay to take things one day at a time.",
        "Your sadness is real and valid. It's okay to feel this way, and you don't have to rush through these emotions. You're doing the best you can, and that's enough."
    ],
    'anger': [
        "I can feel the anger in your message, and I understand that frustration. It's natural to feel this way when things don't go as planned. Taking deep breaths and stepping back can help you find clarity. Remember, your feelings are valid, but they don't define you.",
        "I sense the frustration in your words, and it's completely understandable. Anger is a natural response to injustice or disappointment. Try to channel this energy into something constructive, and remember that this feeling will pass.",
        "Your anger is justified, and it's okay to feel this way. Sometimes anger can be a powerful motivator for change. Take a moment to breathe and consider what you can control in this situation.",
        "I can feel the intensity of your emotions, and I want you to know that it's okay to be angry. This feeling won't last forever, and you have the strength to work through it."
    ],
    'fear': [
        "I sense some fear or anxiety in your words, and I want you to know that it's completely normal to feel this way when facing uncertainty. Remember that you're stronger than you think, and taking small steps forward can help. You don't have to face this alone.",
        "I can feel the worry in your message, and I understand how overwhelming fear can be. It's okay to be afraid, but remember that you have the courage within you to face whatever comes your way.",
        "Your anxiety is real, and it's okay to feel this way. Fear often comes from caring deeply about something. Take things one step at a time, and remember that you're capable of handling whatever life brings.",
        "I sense the uncertainty in your words, and I want you to know that it's natural to feel afraid when facing the unknown. You're not alone in this, and you have more strength than you realize."
    ],
    'surprise': [
        "I can feel the surprise and wonder in your message! It's exciting when life presents us with unexpected moments. Embrace this feeling of amazement and let it fuel your curiosity and excitement!",
        "What an incredible moment you're experiencing! Surprise can be such a beautiful emotion that opens us up to new possibilities. Enjoy this feeling of wonder and discovery!",
        "Your astonishment is palpable! These unexpected moments are what make life so interesting and beautiful. Let this surprise inspire you and bring you joy!",
        "I can sense the amazement in your words! Surprise often brings with it a sense of wonder and excitement. Embrace this feeling and let it remind you of life's beautiful unpredictability!"
    ],
    'disgust': [
        "I can sense the strong reaction in your message. Sometimes things can be truly upsetting or disappointing. It's okay to feel this way, and your feelings are valid. Remember that you can choose how to respond to difficult situations.",
        "I understand your strong reaction to this situation. Sometimes things can be genuinely upsetting or frustrating. It's okay to feel this way, and you have the right to your emotions.",
        "Your feelings about this are completely valid. Sometimes situations can be truly disappointing or upsetting. Remember that you have the power to choose how to move forward from here.",
        "I can feel the intensity of your reaction, and I understand why you might feel this way. It's okay to be upset or disappointed. Your feelings matter, and you deserve to be heard."
    ],
    'neutral': [
        "I can sense a calm, balanced tone in your message. This suggests you're in a thoughtful state of mind. Sometimes neutrality can be a sign of contentment or careful reflection. Is there anything specific you'd like to explore or discuss further?",
        "Your message carries a sense of calm and balance. This thoughtful state can be quite peaceful and allows for clear thinking. Is there anything particular on your mind that you'd like to share?",
        "I notice a measured, contemplative tone in your words. This balanced state of mind can be very valuable for processing thoughts and feelings. What's on your mind today?",
        "Your message has a calm, steady quality to it. This balanced emotional state can be quite grounding and allows for clear perspective. Is there anything you'd like to explore or discuss?"
    ]
}

class SimpleEmotionDetector:
    def __init__(self):
        pass
        
    def detect_emotions(self, text):
        """Simple rule-based emotion detection"""
        text_lower = text.lower()
        emotion_scores = {
            'joy': 0.1, 'sadness': 0.1, 'anger': 0.1, 
            'fear': 0.1, 'surprise': 0.1, 'disgust': 0.1, 'neutral': 0.4
        }
        
        # Keyword-based scoring
        for emotion, keywords in EMOTION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    emotion_scores[emotion] += 0.3
        
        # Punctuation-based adjustments
        if text.count('!') > 2:
            emotion_scores['surprise'] += 0.2
        if text.count('?') > 2:
            emotion_scores['fear'] += 0.1
        
        # Basic sentiment analysis
        positive_words = ['good', 'great', 'excellent', 'wonderful', 'fantastic', 'amazing', 'love', 'like', 'enjoy']
        negative_words = ['bad', 'terrible', 'awful', 'hate', 'dislike', 'horrible', 'worst']
        
        for word in positive_words:
            if word in text_lower:
                emotion_scores['joy'] += 0.2
                
        for word in negative_words:
            if word in text_lower:
                emotion_scores['sadness'] += 0.2
        
        # Normalize scores
        total_score = sum(emotion_scores.values())
        if total_score > 0:
            emotion_scores = {k: v/total_score for k, v in emotion_scores.items()}
        
        return emotion_scores
    
    def get_primary_emotion(self, emotion_scores):
        """Get the primary emotion with highest score"""
        return max(emotion_scores.items(), key=lambda x: x[1])
    
    def generate_response(self, text, primary_emotion, emotion_scores):
        """Generate intelligent response based on detected emotions"""
        emotion = primary_emotion[0]
        confidence = primary_emotion[1]
        
        # Get response template
        templates = RESPONSE_TEMPLATES.get(emotion, RESPONSE_TEMPLATES['neutral'])
        
        # Select random template
        response = random.choice(templates)
        
        # Add personalized elements based on confidence
        if confidence > 0.7:
            response += " Your emotions are very clear and strong."
        elif confidence > 0.5:
            response += " I can sense these emotions quite clearly."
        else:
            response += " There might be mixed emotions here, and that's perfectly normal."
        
        return response

# Initialize emotion detector
emotion_detector = SimpleEmotionDetector()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_emotions():
    """Analyze emotions in text"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Detect emotions
        emotion_scores = emotion_detector.detect_emotions(text)
        primary_emotion, confidence = emotion_detector.get_primary_emotion(emotion_scores)
        
        # Generate intelligent response
        response = emotion_detector.generate_response(text, (primary_emotion, confidence), emotion_scores)
        
        return jsonify({
            'emotions': emotion_scores,
            'primary_emotion': primary_emotion,
            'confidence': confidence,
            'response': response
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate-response', methods=['POST'])
def generate_new_response():
    """Generate a new response for the same text"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Detect emotions again
        emotion_scores = emotion_detector.detect_emotions(text)
        primary_emotion, confidence = emotion_detector.get_primary_emotion(emotion_scores)
        
        # Generate alternative response
        response = emotion_detector.generate_response(text, (primary_emotion, confidence), emotion_scores)
        
        return jsonify({
            'response': response
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Emotion Detector is running'})

if __name__ == '__main__':
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('model', exist_ok=True)
    
    print("🚀 Starting Emotion Detector Web App (Simple Version)...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🔍 API Endpoints:")
    print("   - POST /analyze - Analyze emotions in text")
    print("   - POST /generate-response - Generate new response")
    print("   - GET /health - Health check")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 