import os
import sys
import pandas as pd
import pickle

# Ensure the root project directory is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import Config
from utils.preprocess import clean_text

def train_model():
    print("Starting ML Model Training...")
    
    # 1. Check if dataset exists
    if not os.path.exists(Config.DATASET_PATH):
        print(f"Error: Dataset not found at {Config.DATASET_PATH}")
        return False
        
    # 2. Read dataset
    df = pd.read_csv(Config.DATASET_PATH)
    if 'text' not in df.columns or 'label' not in df.columns:
        print("Error: Dataset must contain 'text' and 'label' columns.")
        return False
        
    print(f"Loaded dataset with {len(df)} samples.")
    
    # 3. Clean text reviews
    print("Preprocessing review texts...")
    df['cleaned_text'] = df['text'].apply(clean_text)
    
    # 4. Feature Extraction - TF-IDF Vectorizer
    print("Vectorizing text using TF-IDF...")
    from sklearn.feature_extraction.text import TfidfVectorizer
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(df['cleaned_text'])
    y = df['label']
    
    # 5. Model Training - SVM (or Logistic Regression)
    print("Training SVM Model...")
    from sklearn.svm import SVC
    # SVM with probability estimates enabled
    model = SVC(probability=True, kernel='linear', C=1.0, random_state=42)
    model.fit(X, y)
    
    # 6. Save model and vectorizer to configuration paths
    ml_dir = os.path.dirname(Config.MODEL_PATH)
    if not os.path.exists(ml_dir):
        os.makedirs(ml_dir)
        
    with open(Config.MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    with open(Config.VECTORIZER_PATH, 'wb') as f:
        pickle.dump(vectorizer, f)
        
    # Evaluate basic training accuracy
    train_acc = model.score(X, y) * 100
    print(f"Model trained successfully with {train_acc:.2f}% training accuracy.")
    print(f"Model saved to: {Config.MODEL_PATH}")
    print(f"Vectorizer saved to: {Config.VECTORIZER_PATH}")
    return True

if __name__ == '__main__':
    train_model()
