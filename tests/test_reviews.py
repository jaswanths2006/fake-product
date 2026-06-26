import pytest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from database.db_connection import init_db
from config import Config
from utils.fake_review_detector import predict_review
from utils.duplicate_detector import check_duplicate_review

@pytest.fixture
def client():
    Config.DB_PATH = os.path.join(Config.BASE_DIR, 'database', 'test_ecommerce.db')
    init_db()
    app.config['TESTING'] = True
    
    # Pre-register user and log them in
    with app.test_client() as client:
        client.post('/register', data={
            'username': 'reviewer',
            'email': 'reviewer@test.local',
            'password': 'password123',
            'confirm_password': 'password123',
            'role': 'user'
        })
        client.post('/login', data={
            'username': 'reviewer',
            'password': 'password123'
        })
        yield client
        
    if os.path.exists(Config.DB_PATH):
        try:
            os.remove(Config.DB_PATH)
        except Exception:
            pass

def test_heuristic_predict():
    # Test safe review
    is_fake, score = predict_review("This smart band has a nice battery life, fits well.")
    assert is_fake == 0
    
    # Test suspicious review triggering heuristics (lots of capitals, exclamation marks, spam keywords)
    is_fake_suspicious, score_suspicious = predict_review("BUY NOW CHEAPEST FREE GIFT AMAZING DEALS CLICK HERE!!!")
    assert is_fake_suspicious == 1

def test_review_posting(client):
    # Post review on product 1
    response = client.post('/products/1/review', data={
        'rating': '5',
        'review_text': 'This is a genuine feedback review detailing functional design aspect.'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Your review was successfully posted" in response.data
    
    # Test Duplicate reviews on same product
    dup_detected, similarity, snippet = check_duplicate_review('This is a genuine feedback review detailing functional design aspect.', 1)
    assert dup_detected is True
    assert similarity >= Config.DUPLICATE_THRESHOLD
