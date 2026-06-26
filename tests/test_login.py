import pytest
import sys
import os

# Ensure project path is loaded
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from database.db_connection import init_db
from config import Config

@pytest.fixture
def client():
    # Setup temporary database for testing
    Config.DB_PATH = os.path.join(Config.BASE_DIR, 'database', 'test_ecommerce.db')
    Config.SQLALCHEMY_DATABASE_URI = f'sqlite:///{Config.DB_PATH}'
    
    # Initialize the test DB
    init_db()
    
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_client() as client:
        yield client
        
    # Clean up test DB after test suite
    if os.path.exists(Config.DB_PATH):
        try:
            os.remove(Config.DB_PATH)
        except Exception:
            pass

def test_login_page_loads(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b"Welcome Back" in response.data

def test_register_page_loads(client):
    response = client.get('/register')
    assert response.status_code == 200
    assert b"Create Account" in response.data

def test_registration_flow(client):
    # Register user
    reg_response = client.post('/register', data={
        'username': 'tester',
        'email': 'tester@test.local',
        'password': 'testpassword',
        'confirm_password': 'testpassword',
        'role': 'user'
    }, follow_redirects=True)
    
    assert reg_response.status_code == 200
    assert b"Registration successful" in reg_response.data
    
    # Login user
    login_response = client.post('/login', data={
        'username': 'tester',
        'password': 'testpassword'
    }, follow_redirects=True)
    
    assert login_response.status_code == 200
    assert b"Logged in successfully" in login_response.data
