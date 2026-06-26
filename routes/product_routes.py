from flask import Blueprint, render_template, request
from models.product_model import Product
from models.review_model import Review

product_bp = Blueprint('products', __name__)

@product_bp.route('/')
@product_bp.route('/products')
def list_products():
    search_query = request.args.get('search')
    category_filter = request.args.get('category')
    
    if search_query:
        products = Product.search(search_query)
    else:
        products = Product.get_all()
        
    if category_filter:
        products = [p for p in products if p.category.lower() == category_filter.lower()]
        
    categories = Product.get_categories()
    return render_template('products.html', products=products, categories=categories, search_query=search_query, selected_category=category_filter)

@product_bp.route('/products/<int:product_id>')
def product_detail(product_id):
    product = Product.get_by_id(product_id)
    if not product:
        return "Product not found", 404
        
    # Get reviews for this product
    reviews = Review.get_by_product(product_id)
    
    # Calculate average rating
    if reviews:
        avg_rating = sum(r.rating for r in reviews) / len(reviews)
        avg_rating = round(avg_rating, 1)
    else:
        avg_rating = 0.0
        
    return render_template('review.html', product=product, reviews=reviews, avg_rating=avg_rating)
