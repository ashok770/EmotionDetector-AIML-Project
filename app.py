from flask import Flask, render_template, request, jsonify
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import pickle
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import random
import os
import warnings
warnings.filterwarnings('ignore')

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

app = Flask(__name__)

# Initialize sentiment analyzers
vader_analyzer = SentimentIntensityAnalyzer()

# Enhanced emotion keywords for better rule-based detection
EMOTION_KEYWORDS = {
    'joy': [
        'happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'fantastic', 'delighted', 'thrilled', 'ecstatic', 
        'elated', 'cheerful', 'jubilant', 'pleased', 'content', 'satisfied', 'grateful', 'blessed', 'fortunate', 'lucky',
        'awesome', 'brilliant', 'perfect', 'beautiful', 'lovely', 'sweet', 'nice', 'good', 'excellent', 'outstanding',
        'superb', 'magnificent', 'splendid', 'glorious', 'marvelous', 'terrific', 'fabulous', 'incredible', 'unbelievable',
        'stunning', 'breathtaking', 'overjoyed', 'gleeful', 'merry', 'jolly', 'upbeat', 'positive', 'optimistic', 'hopeful'
    ],
    'sadness': [
        'sad', 'depressed', 'lonely', 'miss', 'grief', 'sorrow', 'melancholy', 'blue', 'down', 'unhappy', 'miserable', 
        'heartbroken', 'devastated', 'disappointed', 'hopeless', 'despair', 'gloomy', 'sorrowful', 'tearful', 'weepy',
        'crying', 'sobbing', 'wailing', 'mourning', 'bereaved', 'forlorn', 'dejected', 'crestfallen', 'disheartened',
        'discouraged', 'defeated', 'crushed', 'broken', 'hurt', 'pain', 'suffering', 'anguish', 'agony', 'torment',
        'distress', 'woe', 'misery', 'desolation', 'emptiness', 'void', 'hollow', 'numb', 'dead', 'lifeless', 'dull'
    ],
    'anger': [
        'angry', 'mad', 'furious', 'hate', 'rage', 'irritated', 'annoyed', 'frustrated', 'outraged', 'livid', 
        'enraged', 'hostile', 'aggressive', 'bitter', 'resentful', 'vengeful', 'wrathful', 'irate', 'incensed', 'fuming',
        'seething', 'boiling', 'steaming', 'raging', 'storming', 'thunderous', 'explosive', 'violent', 'fierce', 'savage',
        'brutal', 'cruel', 'vicious', 'malicious', 'spiteful', 'mean', 'nasty', 'harsh', 'rough', 'tough', 'hard',
        'difficult', 'challenging', 'problematic', 'troublesome', 'bothersome', 'irksome', 'vexing', 'exasperating'
    ],
    'fear': [
        'scared', 'afraid', 'worried', 'anxious', 'terrified', 'frightened', 'panicked', 'nervous', 'tense', 'stressed', 
        'apprehensive', 'dread', 'horror', 'alarm', 'distress', 'uneasy', 'restless', 'jittery', 'edgy', 'paranoid',
        'fearful', 'timid', 'shy', 'cowardly', 'chicken', 'wimpy', 'weak', 'helpless', 'powerless', 'vulnerable',
        'exposed', 'defenseless', 'unprotected', 'unsafe', 'dangerous', 'risky', 'hazardous', 'threatening', 'menacing',
        'intimidating', 'daunting', 'overwhelming', 'petrified', 'horrified', 'shocked', 'stunned', 'dumbfounded'
    ],
    'surprise': [
        'wow', 'amazing', 'incredible', 'unexpected', 'shocked', 'astonished', 'stunned', 'bewildered', 'perplexed', 
        'confused', 'startled', 'dumbfounded', 'flabbergasted', 'astounded', 'thunderstruck', 'gobsmacked', 'mind-blowing',
        'jaw-dropping', 'eye-opening', 'remarkable', 'extraordinary', 'phenomenal', 'miraculous', 'magical', 'mystical',
        'unbelievable', 'impossible', 'unreal', 'fantastic', 'wonderful', 'marvelous', 'spectacular', 'dramatic',
        'sudden', 'abrupt', 'unforeseen', 'unanticipated', 'unpredicted', 'unplanned', 'spontaneous', 'random'
    ],
    'disgust': [
        'disgusting', 'revolting', 'nauseating', 'repulsive', 'sickening', 'vile', 'gross', 'yucky', 'nasty', 'filthy', 
        'dirty', 'contaminated', 'polluted', 'corrupted', 'spoiled', 'rotten', 'putrid', 'foul', 'stinking', 'offensive',
        'repugnant', 'abhorrent', 'loathsome', 'detestable', 'despicable', 'contemptible', 'hateful', 'odious', 'vicious',
        'malicious', 'spiteful', 'mean', 'cruel', 'brutal', 'savage', 'barbaric', 'inhuman', 'monstrous', 'evil',
        'wicked', 'sinful', 'immoral', 'unethical', 'wrong', 'bad', 'terrible', 'awful', 'horrible', 'dreadful'
    ],
    'love': [
        'love', 'adore', 'cherish', 'treasure', 'precious', 'beloved', 'darling', 'sweetheart', 'honey', 'dear',
        'affectionate', 'caring', 'tender', 'gentle', 'kind', 'warm', 'loving', 'passionate', 'romantic', 'intimate',
        'close', 'connected', 'bonded', 'united', 'together', 'family', 'friend', 'companion', 'partner', 'soulmate',
        'heart', 'soul', 'spirit', 'beautiful', 'gorgeous', 'stunning', 'attractive', 'appealing', 'charming', 'lovely'
    ]
}

# Enhanced response templates with more variety and empathy
RESPONSE_TEMPLATES = {
    'joy': [
        "I can feel the joy and positivity radiating from your message! Your enthusiasm is absolutely contagious. It's wonderful to see such positive energy - keep spreading that happiness! 🌟",
        "Your happiness is so palpable in these words! Joy like this is precious and should be celebrated. You're shining bright and it's beautiful to witness. ✨",
        "What wonderful energy you're sharing! Your joy is infectious and brings light to those around you. This positive spirit is truly uplifting. 🌞",
        "I can sense the genuine happiness in your message! Your positive outlook is inspiring and reminds us all of the beauty in life's simple pleasures. 🎉",
        "Your joy is absolutely beautiful! It's heartwarming to see such genuine happiness. Keep embracing these wonderful moments! 🌈"
    ],
    'sadness': [
        "I sense some sadness in your words, and I want you to know that it's completely okay to feel this way. Your feelings are valid, and you're not alone in this journey. Remember that difficult times are temporary, and brighter days are ahead. 💙",
        "I hear the pain in your message, and I want you to know that your feelings matter. It's okay to not be okay sometimes. You're stronger than you think, and this too shall pass. 🌧️",
        "I can feel the weight of your emotions, and I want you to know that you're not alone. It's brave to acknowledge these feelings. Remember that healing takes time, and it's okay to take things one day at a time. 🤗",
        "Your sadness is real and valid. It's okay to feel this way, and you don't have to rush through these emotions. You're doing the best you can, and that's enough. 💜",
        "I can sense the heaviness in your heart, and I want you to know that your feelings are heard. You're not alone in this, and it's okay to lean on others for support. 🌱"
    ],
    'anger': [
        "I can feel the anger in your message, and I understand that frustration. It's natural to feel this way when things don't go as planned. Taking deep breaths and stepping back can help you find clarity. Remember, your feelings are valid, but they don't define you. 🔥",
        "I sense the frustration in your words, and it's completely understandable. Anger is a natural response to injustice or disappointment. Try to channel this energy into something constructive, and remember that this feeling will pass. ⚡",
        "Your anger is justified, and it's okay to feel this way. Sometimes anger can be a powerful motivator for change. Take a moment to breathe and consider what you can control in this situation. 💪",
        "I can feel the intensity of your emotions, and I want you to know that it's okay to be angry. This feeling won't last forever, and you have the strength to work through it. 🌪️",
        "Your frustration is completely valid. Anger often comes from caring deeply about something. Take time to process these feelings, and remember that you have the power to choose how to respond. 🛡️"
    ],
    'fear': [
        "I sense some fear or anxiety in your words, and I want you to know that it's completely normal to feel this way when facing uncertainty. Remember that you're stronger than you think, and taking small steps forward can help. You don't have to face this alone. 🦋",
        "I can feel the worry in your message, and I understand how overwhelming fear can be. It's okay to be afraid, but remember that you have the courage within you to face whatever comes your way. 🛡️",
        "Your anxiety is real, and it's okay to feel this way. Fear often comes from caring deeply about something. Take things one step at a time, and remember that you're capable of handling whatever life brings. 🌟",
        "I sense the uncertainty in your words, and I want you to know that it's natural to feel afraid when facing the unknown. You're not alone in this, and you have more strength than you realize. 💫",
        "Your fear is understandable, and it's okay to feel this way. Remember that fear is often a sign that you're stepping outside your comfort zone, which is where growth happens. 🌱"
    ],
    'surprise': [
        "I can feel the surprise and wonder in your message! It's exciting when life presents us with unexpected moments. Embrace this feeling of amazement and let it fuel your curiosity and excitement! 🎊",
        "What an incredible moment you're experiencing! Surprise can be such a beautiful emotion that opens us up to new possibilities. Enjoy this feeling of wonder and discovery! ✨",
        "Your astonishment is palpable! These unexpected moments are what make life so interesting and beautiful. Let this surprise inspire you and bring you joy! 🌟",
        "I can sense the amazement in your words! Surprise often brings with it a sense of wonder and excitement. Embrace this feeling and let it remind you of life's beautiful unpredictability! 🎉",
        "Wow! Your surprise is absolutely contagious! These unexpected moments are what make life so magical. Let this feeling of wonder fill you with joy and excitement! 🌈"
    ],
    'disgust': [
        "I can sense the strong reaction in your message. Sometimes things can be truly upsetting or disappointing. It's okay to feel this way, and your feelings are valid. Remember that you can choose how to respond to difficult situations. 🤢",
        "I understand your strong reaction to this situation. Sometimes things can be genuinely upsetting or frustrating. It's okay to feel this way, and you have the right to your emotions. 😤",
        "Your feelings about this are completely valid. Sometimes situations can be truly disappointing or upsetting. Remember that you have the power to choose how to move forward from here. 💪",
        "I can feel the intensity of your reaction, and I understand why you might feel this way. It's okay to be upset or disappointed. Your feelings matter, and you deserve to be heard. 🗣️",
        "Your reaction is completely understandable. Sometimes things can be genuinely upsetting or frustrating. Remember that you have control over how you choose to respond and move forward. 🛡️"
    ],
    'love': [
        "I can feel the love and warmth in your message! Love is such a beautiful and powerful emotion that connects us all. Your capacity for love is truly inspiring and brings light to the world. ❤️",
        "Your love is absolutely beautiful! It's heartwarming to see such genuine affection and care. Love like this makes the world a better place. 💕",
        "I can sense the deep love in your words! Love is one of the most powerful forces in the universe, and your expression of it is truly touching. 💖",
        "Your love is so pure and genuine! It's wonderful to see such heartfelt emotions. Love like this brings joy and warmth to everyone around you. 💝",
        "I can feel the love radiating from your message! Your capacity for love and compassion is truly beautiful and inspiring. 💗"
    ],
    'neutral': [
        "I can sense a calm, balanced tone in your message. This suggests you're in a thoughtful state of mind. Sometimes neutrality can be a sign of contentment or careful reflection. Is there anything specific you'd like to explore or discuss further? 🤔",
        "Your message carries a sense of calm and balance. This thoughtful state can be quite peaceful and allows for clear thinking. Is there anything particular on your mind that you'd like to share? 🧘",
        "I notice a measured, contemplative tone in your words. This balanced state of mind can be very valuable for processing thoughts and feelings. What's on your mind today? 💭",
        "Your message has a calm, steady quality to it. This balanced emotional state can be quite grounding and allows for clear perspective. Is there anything you'd like to explore or discuss? 🌊",
        "I can sense a peaceful, centered energy in your words. This balanced state of mind is often where we find our greatest clarity and wisdom. 💫"
    ]
}

class EmotionDetector:
    def __init__(self):
        self.vectorizer = None
        self.classifier = None
        self.label_encoder = None
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        self.model_path = 'model/emotion_model.pkl'
        self.is_trained = False
        
        # Try to load existing model
        self.load_model()
        
    def load_model(self):
        """Load trained model if it exists"""
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    model_data = pickle.load(f)
                    self.vectorizer = model_data['vectorizer']
                    self.classifier = model_data['classifier']
                    self.label_encoder = model_data['label_encoder']
                    self.is_trained = True
                    print("✅ Loaded existing emotion detection model")
            else:
                print("ℹ️ No existing model found. Will use rule-based detection.")
        except Exception as e:
            print(f"⚠️ Could not load model: {e}")
            self.is_trained = False
    
    def save_model(self):
        """Save trained model"""
        try:
            os.makedirs('model', exist_ok=True)
            model_data = {
                'vectorizer': self.vectorizer,
                'classifier': self.classifier,
                'label_encoder': self.label_encoder
            }
            with open(self.model_path, 'wb') as f:
                pickle.dump(model_data, f)
            print("✅ Model saved successfully")
        except Exception as e:
            print(f"❌ Error saving model: {e}")
    
    def train_model(self, csv_path='data/text_emotion.csv'):
        """Train the emotion detection model with improved accuracy"""
        try:
            if not os.path.exists(csv_path):
                print(f"❌ Dataset not found at {csv_path}")
                return False
            
            print("🔄 Loading dataset...")
            df = pd.read_csv(csv_path)
            
            # Check if required columns exist
            if 'content' not in df.columns or 'sentiment' not in df.columns:
                print("❌ Dataset must have 'content' and 'sentiment' columns")
                return False
            
            # Clean and prepare data
            df = df.dropna(subset=['content', 'sentiment'])
            df['content'] = df['content'].astype(str)
            
            # Remove very short texts (less than 3 words)
            df = df[df['content'].str.split().str.len() >= 3]
            
            # Balance the dataset if needed
            emotion_counts = df['sentiment'].value_counts()
            min_count = emotion_counts.min()
            if emotion_counts.max() / min_count > 2:  # If imbalance is significant
                print("🔄 Balancing dataset...")
                balanced_df = pd.DataFrame()
                for emotion in df['sentiment'].unique():
                    emotion_data = df[df['sentiment'] == emotion]
                    if len(emotion_data) > min_count:
                        emotion_data = emotion_data.sample(n=min_count, random_state=42)
                    balanced_df = pd.concat([balanced_df, emotion_data])
                df = balanced_df.reset_index(drop=True)
            
            # Preprocess text
            print("🔄 Preprocessing text...")
            df['processed_text'] = df['content'].apply(self.preprocess_text)
            
            # Prepare features
            print("🔄 Extracting features...")
            features_list = []
            for text in df['content']:
                features = self.extract_features(text)
                features_list.append(list(features.values()))
            
            # Combine text features with extracted features
            self.vectorizer = TfidfVectorizer(
                max_features=3000, 
                ngram_range=(1, 3),
                min_df=2,
                max_df=0.95,
                stop_words='english'
            )
            text_features = self.vectorizer.fit_transform(df['processed_text'])
            
            # Combine all features
            extracted_features = np.array(features_list)
            combined_features = np.hstack([text_features.toarray(), extracted_features])
            
            # Prepare labels
            self.label_encoder = LabelEncoder()
            labels = self.label_encoder.fit_transform(df['sentiment'])
            
            # Split data with stratification
            X_train, X_test, y_train, y_test = train_test_split(
                combined_features, labels, test_size=0.2, random_state=42, stratify=labels
            )
            
            # Train model with better parameters
            print("🔄 Training model...")
            self.classifier = RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                class_weight='balanced'
            )
            self.classifier.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = self.classifier.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Cross-validation for more reliable accuracy
            from sklearn.model_selection import cross_val_score
            cv_scores = cross_val_score(self.classifier, combined_features, labels, cv=5)
            cv_accuracy = cv_scores.mean()
            
            print(f"✅ Model trained successfully!")
            print(f"   Test Accuracy: {accuracy:.3f}")
            print(f"   Cross-validation Accuracy: {cv_accuracy:.3f}")
            print(f"   CV Std: {cv_scores.std():.3f}")
            
            # Save model
            self.save_model()
            self.is_trained = True
            
            return True
            
        except Exception as e:
            print(f"❌ Error training model: {e}")
            return False
    
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and numbers
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Tokenize
        tokens = word_tokenize(text)
        
        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens if token not in self.stop_words]
        
        return ' '.join(tokens)
    
    def extract_features(self, text):
        """Extract comprehensive features from text"""
        features = {}
        
        # TextBlob sentiment
        blob = TextBlob(text)
        features['polarity'] = blob.sentiment.polarity
        features['subjectivity'] = blob.sentiment.subjectivity
        
        # VADER sentiment
        vader_scores = vader_analyzer.polarity_scores(text)
        features['vader_compound'] = vader_scores['compound']
        features['vader_positive'] = vader_scores['pos']
        features['vader_negative'] = vader_scores['neg']
        features['vader_neutral'] = vader_scores['neu']
        
        # Enhanced emotion keyword counts
        for emotion, keywords in EMOTION_KEYWORDS.items():
            count = sum(1 for keyword in keywords if keyword in text.lower())
            features[f'{emotion}_keywords'] = count
        
        # Text length features
        features['word_count'] = len(text.split())
        features['char_count'] = len(text)
        features['avg_word_length'] = np.mean([len(word) for word in text.split()]) if text.split() else 0
        
        # Punctuation analysis
        features['exclamation_count'] = text.count('!')
        features['question_count'] = text.count('?')
        features['period_count'] = text.count('.')
        features['comma_count'] = text.count(',')
        features['capital_letters'] = sum(1 for c in text if c.isupper())
        
        # Emotional intensity indicators
        features['all_caps_ratio'] = features['capital_letters'] / len(text) if len(text) > 0 else 0
        features['exclamation_ratio'] = features['exclamation_count'] / features['word_count'] if features['word_count'] > 0 else 0
        
        # Sentiment intensity
        features['sentiment_intensity'] = abs(features['polarity']) + abs(features['subjectivity'])
        
        # Emotional complexity (multiple emotions detected)
        emotion_counts = [features[f'{emotion}_keywords'] for emotion in EMOTION_KEYWORDS.keys()]
        features['emotion_complexity'] = sum(1 for count in emotion_counts if count > 0)
        
        return features
    
    def detect_emotions(self, text):
        """Enhanced emotion detection using intelligent hybrid approach"""
        # Preprocess text
        processed_text = self.preprocess_text(text)
        
        # Extract features
        features = self.extract_features(text)
        
        # Rule-based emotion detection
        rule_scores = self.rule_based_detection(text)
        
        # ML-based detection (if model is available)
        ml_scores = None
        ml_confidence = 0.0
        if self.is_trained and self.classifier is not None:
            try:
                ml_scores = self.ml_based_detection(processed_text, features)
                
                # Calculate ML confidence based on prediction probabilities
                if ml_scores:
                    max_ml_score = max(ml_scores.values())
                    ml_confidence = max_ml_score
                    
                    # If ML is very confident, trust it more
                    if ml_confidence > 0.8:
                        print(f"🤖 ML very confident ({ml_confidence:.2f}) - using ML heavily")
                    elif ml_confidence > 0.6:
                        print(f"🤖 ML moderately confident ({ml_confidence:.2f}) - balanced approach")
                    else:
                        print(f"🤖 ML low confidence ({ml_confidence:.2f}) - using rules more")
                        
            except Exception as e:
                print(f"⚠️ ML detection failed: {e}")
                ml_scores = None
        
        # Intelligent hybrid combination
        if ml_scores is not None and ml_confidence > 0.3:
            # Smart hybrid approach based on confidence
            emotion_scores = {}
            
            for emotion in rule_scores:
                rule_score = rule_scores[emotion]
                ml_score = ml_scores.get(emotion, 0.1)
                
                # Dynamic weighting based on ML confidence
                if ml_confidence > 0.8:
                    # High ML confidence - trust ML more
                    ml_weight = 0.8
                    rule_weight = 0.2
                elif ml_confidence > 0.6:
                    # Moderate ML confidence - balanced
                    ml_weight = 0.6
                    rule_weight = 0.4
                else:
                    # Low ML confidence - trust rules more
                    ml_weight = 0.3
                    rule_weight = 0.7
                
                # Combine scores
                emotion_scores[emotion] = (rule_weight * rule_score + ml_weight * ml_score)
                
                # Boost if both methods agree
                if (rule_score > 0.3 and ml_score > 0.3):
                    emotion_scores[emotion] *= 1.2
                    
        else:
            # Use only rule-based detection
            emotion_scores = rule_scores
            print("📝 Using rule-based detection only")
        
        # Normalize scores
        total_score = sum(emotion_scores.values())
        if total_score > 0:
            emotion_scores = {k: v/total_score for k, v in emotion_scores.items()}
        
        # Add confidence information
        max_score = max(emotion_scores.values())
        if max_score > 0.7:
            confidence_level = "High"
        elif max_score > 0.5:
            confidence_level = "Medium"
        else:
            confidence_level = "Low"
        
        print(f"🎯 Detection confidence: {confidence_level} ({max_score:.2f})")
        
        return emotion_scores
    
    def rule_based_detection(self, text):
        """Enhanced rule-based emotion detection with improved accuracy"""
        text_lower = text.lower()
        emotion_scores = {
            'joy': 0.05, 'sadness': 0.05, 'anger': 0.05, 
            'fear': 0.05, 'surprise': 0.05, 'disgust': 0.05, 
            'love': 0.05, 'neutral': 0.65
        }
        
        # Enhanced keyword-based scoring with context
        for emotion, keywords in EMOTION_KEYWORDS.items():
            keyword_matches = 0
            strong_matches = 0
            
            for keyword in keywords:
                if keyword in text_lower:
                    keyword_matches += 1
                    # Check for strong indicators (exact word matches, not substrings)
                    if f' {keyword} ' in f' {text_lower} ' or text_lower.startswith(keyword) or text_lower.endswith(keyword):
                        strong_matches += 1
            
            # Progressive scoring based on keyword matches
            if strong_matches > 0:
                emotion_scores[emotion] += min(0.5, strong_matches * 0.25)
            elif keyword_matches > 0:
                emotion_scores[emotion] += min(0.3, keyword_matches * 0.15)
        
        # Enhanced sentiment analysis
        vader_scores = vader_analyzer.polarity_scores(text)
        blob = TextBlob(text)
        
        # Strong positive sentiment
        if vader_scores['compound'] > 0.6:
            emotion_scores['joy'] += 0.4
            emotion_scores['love'] += 0.3
        elif vader_scores['compound'] > 0.3:
            emotion_scores['joy'] += 0.3
            emotion_scores['love'] += 0.2
        elif vader_scores['compound'] > 0.1:
            emotion_scores['joy'] += 0.2
        
        # Strong negative sentiment
        if vader_scores['compound'] < -0.6:
            emotion_scores['sadness'] += 0.4
            emotion_scores['anger'] += 0.3
        elif vader_scores['compound'] < -0.3:
            emotion_scores['sadness'] += 0.3
            emotion_scores['anger'] += 0.2
        elif vader_scores['compound'] < -0.1:
            emotion_scores['sadness'] += 0.2
        
        # Subjectivity adjustments
        if blob.sentiment.subjectivity > 0.8:
            # Very subjective - likely strong emotions
            for emotion in ['joy', 'sadness', 'anger', 'fear', 'love']:
                if emotion_scores[emotion] > 0.15:
                    emotion_scores[emotion] += 0.2
        elif blob.sentiment.subjectivity > 0.6:
            # Moderately subjective
            for emotion in ['joy', 'sadness', 'anger', 'fear', 'love']:
                if emotion_scores[emotion] > 0.1:
                    emotion_scores[emotion] += 0.1
        
        # Enhanced punctuation analysis
        exclamation_count = text.count('!')
        question_count = text.count('?')
        
        if exclamation_count > 0:
            # Exclamations often indicate strong emotions
            max_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            if max_emotion[1] > 0.15:
                emotion_scores[max_emotion[0]] += min(0.3, exclamation_count * 0.15)
        
        if question_count > 0:
            # Questions might indicate uncertainty, surprise, or fear
            emotion_scores['surprise'] += min(0.2, question_count * 0.1)
            if question_count > 2:
                emotion_scores['fear'] += 0.1
        
        # Enhanced capitalization analysis
        capital_ratio = sum(1 for c in text if c.isupper()) / len(text) if len(text) > 0 else 0
        if capital_ratio > 0.4:
            # High capitalization often indicates strong emotions
            max_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            if max_emotion[1] > 0.1:
                emotion_scores[max_emotion[0]] += 0.25
        elif capital_ratio > 0.2:
            # Moderate capitalization
            max_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            if max_emotion[1] > 0.1:
                emotion_scores[max_emotion[0]] += 0.15
        
        # Enhanced context-based adjustments
        words = text_lower.split()
        
        # Negation handling with context
        negations = ['not', 'no', 'never', 'none', 'nobody', 'nothing', 'neither', 'nowhere', 'hardly', 'barely', 'scarcely']
        negation_count = sum(1 for word in words if word in negations)
        
        if negation_count > 0:
            # Negations can flip or intensify emotions
            if emotion_scores['joy'] > 0.3:
                emotion_scores['sadness'] += 0.3
                emotion_scores['joy'] -= 0.2
            elif emotion_scores['love'] > 0.3:
                emotion_scores['sadness'] += 0.2
                emotion_scores['love'] -= 0.15
        
        # Intensity words
        intensity_words = ['very', 'really', 'absolutely', 'completely', 'totally', 'extremely', 'incredibly']
        intensity_count = sum(1 for word in words if word in intensity_words)
        
        if intensity_count > 0:
            # Intensity words boost the strongest emotion
            max_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            if max_emotion[1] > 0.1:
                emotion_scores[max_emotion[0]] += min(0.2, intensity_count * 0.1)
        
        # Time-based context (past vs present)
        past_indicators = ['was', 'were', 'had', 'felt', 'thought', 'missed', 'loved', 'hated']
        present_indicators = ['am', 'is', 'are', 'feel', 'think', 'love', 'hate', 'want']
        
        past_count = sum(1 for word in words if word in past_indicators)
        present_count = sum(1 for word in words if word in present_indicators)
        
        # Present emotions might be stronger
        if present_count > past_count:
            max_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            if max_emotion[1] > 0.1:
                emotion_scores[max_emotion[0]] += 0.1
        
        return emotion_scores
    
    def ml_based_detection(self, processed_text, features):
        """Machine learning based emotion detection"""
        if self.classifier is None or self.vectorizer is None:
            return {
                'joy': 0.1, 'sadness': 0.1, 'anger': 0.1, 
                'fear': 0.1, 'surprise': 0.1, 'disgust': 0.1, 'neutral': 0.4
            }
        
        # Transform processed text using the loaded vectorizer
        text_features = self.vectorizer.transform([processed_text])
        
        # Combine text features with extracted features
        extracted_features = np.array(list(features.values()))
        combined_features = np.hstack([text_features.toarray(), extracted_features])
        
        # Predict using the loaded classifier
        predictions = self.classifier.predict_proba(combined_features)
        
        # Map predictions to emotion names
        emotion_names = self.label_encoder.classes_
        emotion_scores = {name: prob for name, prob in zip(emotion_names, predictions[0])}
        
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
emotion_detector = EmotionDetector()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/train', methods=['POST'])
def train_model():
    """Train the emotion detection model"""
    try:
        success = emotion_detector.train_model()
        if success:
            return jsonify({
                'status': 'success',
                'message': 'Model trained successfully! The app now uses ML-based detection for better accuracy.'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to train model. Please check if text_emotion.csv exists in the data folder.'
            }), 400
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error training model: {str(e)}'
        }), 500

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
        
        # Add detection method info
        detection_method = "ML + Rule-based" if emotion_detector.is_trained else "Rule-based only"
        
        return jsonify({
            'emotions': emotion_scores,
            'primary_emotion': primary_emotion,
            'confidence': round(confidence, 3),
            'response': response,
            'detection_method': detection_method,
            'model_status': 'Trained' if emotion_detector.is_trained else 'Not trained'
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
    return jsonify({
        'status': 'healthy', 
        'message': 'Emotion Detector is running',
        'model_status': 'Trained' if emotion_detector.is_trained else 'Not trained',
        'detection_method': 'ML + Rule-based' if emotion_detector.is_trained else 'Rule-based only'
    })

if __name__ == '__main__':
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('model', exist_ok=True)
    
    print("🚀 Starting Emotion Detector Web App...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("🔍 API Endpoints:")
    print("   - POST /analyze - Analyze emotions in text")
    print("   - POST /generate-response - Generate new response")
    print("   - POST /train - Train ML model (if CSV available)")
    print("   - GET /health - Health check")
    
    # Try to train model automatically if CSV exists
    csv_path = 'data/text_emotion.csv'
    if os.path.exists(csv_path):
        print("📊 Found text_emotion.csv - attempting to train model...")
        if emotion_detector.train_model(csv_path):
            print("✅ Model trained successfully! Using ML + Rule-based detection.")
        else:
            print("⚠️ Model training failed. Using rule-based detection only.")
    else:
        print("ℹ️ No text_emotion.csv found. Using rule-based detection only.")
        print("💡 To enable ML detection, add text_emotion.csv to the data folder and visit /train endpoint.")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 