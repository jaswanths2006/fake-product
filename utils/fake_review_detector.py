import os
import pickle
from config import Config
from utils.preprocess import clean_text

# Global variables for model and vectorizer
_model = None
_vectorizer = None

def load_ml_components():
    global _model, _vectorizer
    if _model is not None and _vectorizer is not None:
        return _model, _vectorizer
        
    if os.path.exists(Config.MODEL_PATH) and os.path.exists(Config.VECTORIZER_PATH):
        try:
            with open(Config.MODEL_PATH, 'rb') as f:
                _model = pickle.load(f)
            with open(Config.VECTORIZER_PATH, 'rb') as f:
                _vectorizer = pickle.load(f)
            return _model, _vectorizer
        except Exception as e:
            print(f"Error loading ML pickes: {e}")
            
    return None, None

def heuristic_predict(text):
    """
    Fallback rule-based prediction if model is not trained yet.
    """
    score = 0.0
    text_upper = text.upper()
    words = text.split()
    
    if not words:
        return 0, 0.0
        
    # Check 1: Excessive capitalized words
    cap_ratio = sum(1 for w in words if w.isupper() and len(w) > 1) / len(words)
    if cap_ratio > 0.3:
        score += 0.4
        
    # Check 2: Exclamation marks frequency
    excl_count = text.count('!')
    if excl_count > 3:
        score += 0.2
        
    # Check 3: Suspicious spam keywords
    spam_keywords = ['BUY NOW', 'CHEAPEST', 'FREE GIFT', 'BEST DEAL', '100% REAL', 'OFFER', 'CLICK HERE', 'DISCOUNT CODE', 'AMAZING PRODUCT!!!', 'SPAM']
    for kw in spam_keywords:
        if kw in text_upper:
            score += 0.3
            
    # Check 4: Extremely short review with generic praise
    if len(words) < 5:
        generic_praise = ['GOOD', 'NICE', 'GREAT', 'OK', 'LOVE IT', 'AWESOME']
        if any(gp in text_upper for gp in generic_praise):
            score += 0.25
            
    score = min(score, 1.0)
    is_fake = 1 if score >= 0.5 else 0
    return is_fake, float(score)

def predict_review(text):
    """
    Predicts if a review text is fake (1) or real (0) and returns (prediction, confidence).
    """
    if not text or len(text.strip()) == 0:
        return 0, 0.0
        
    model, vectorizer = load_ml_components()
    
    if model and vectorizer:
        try:
            cleaned = clean_text(text)
            vectorized = vectorizer.transform([cleaned])
            pred = model.predict(vectorized)[0]
            
            # Extract probability or decision function
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba(vectorized)[0]
                confidence = float(probs[pred])
            elif hasattr(model, "decision_function"):
                dec = model.decision_function(vectorized)[0]
                # Map decision function to a rough 0-1 confidence score
                confidence = float(1 / (1 + os.path.exp(-abs(dec))))
            else:
                confidence = 0.8
                
            return int(pred), confidence
        except Exception as e:
            print(f"ML Prediction failed: {e}. Falling back to heuristic.")
            return heuristic_predict(text)
    else:
        return heuristic_predict(text)
