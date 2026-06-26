import pytest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from database.db_connection import init_db
from config import Config

@pytest.fixture
def client():
    Config.DB_PATH = os.path.join(Config.BASE_DIR, 'database', 'test_ecommerce.db')
    init_db()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        yield client
        
    if os.path.exists(Config.DB_PATH):
        try:
            os.remove(Config.DB_PATH)
        except Exception:
            pass

def test_products_list_loads(client):
    response = client.get('/products')
    assert response.status_code == 200
    assert b"Products Catalog" in response.data
    # Check if seeded products display
    assert b"Wireless Headphones" in response.data

def test_product_search(client):
    response = client.get('/products?search=Keyboard')
    assert response.status_code == 200
    assert b"Keyboard" in response.data
    assert b"Headphones" not in response.data

def test_product_detail_loads(client):
    response = client.get('/products/1')
    assert response.status_code == 200
    assert b"Write a Review" in response.data
    assert b"customer reviews" in response.data

def test_cart_operations(client):
    # Add product 1 to cart
    add_resp = client.post('/cart/add/1', data={'quantity': '2'}, follow_redirects=True)
    assert add_resp.status_code == 200
    assert b"Added Xtreme Sound Wireless Headphones to cart" in add_resp.data
    
    # View cart page
    cart_resp = client.get('/cart')
    assert cart_resp.status_code == 200
    assert b"Xtreme Sound Wireless Headphones" in cart_resp.data
    assert b"Quantity: 2" or b"2" in cart_resp.data
