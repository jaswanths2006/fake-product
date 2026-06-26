import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-fake-review-detection-2026')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database
    DB_PATH = os.path.join(BASE_DIR, 'database', 'ecommerce.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DB_PATH}'
    
    # Machine Learning
    MODEL_PATH = os.path.join(BASE_DIR, 'machine_learning', 'fake_review_model.pkl')
    VECTORIZER_PATH = os.path.join(BASE_DIR, 'machine_learning', 'vectorizer.pkl')
    DATASET_PATH = os.path.join(BASE_DIR, 'machine_learning', 'dataset.csv')
    
    # Uploads & Logs
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    LOG_DIR = os.path.join(BASE_DIR, 'logs')
    SUSPICIOUS_LOG = os.path.join(LOG_DIR, 'suspicious_reviews.log')
    ACTIVITY_LOG = os.path.join(LOG_DIR, 'user_activity.log')

    # Security / Thresholds
    DUPLICATE_THRESHOLD = 0.85  # Cosine similarity threshold for duplicate review detection
    SUSPICIOUS_IP_LIMIT = 5     # Maximum reviews per IP within 1 hour
