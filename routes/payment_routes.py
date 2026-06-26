from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from flask_login import login_required
from models.product_model import Product

payment_bp = Blueprint('payment', __name__)

@payment_bp.route('/cart')
def view_cart():
    cart = session.get('cart', {})
    cart_items = []
    total_price = 0.0
    
    for product_id_str, quantity in cart.items():
        try:
            p_id = int(product_id_str)
            product = Product.get_by_id(p_id)
            if product:
                item_total = product.price * quantity
                total_price += item_total
                cart_items.append({
                    'product': product,
                    'quantity': quantity,
                    'total': round(item_total, 2)
                })
        except ValueError:
            continue
            
    return render_template('cart.html', cart_items=cart_items, total_price=round(total_price, 2))

@payment_bp.route('/cart/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    product = Product.get_by_id(product_id)
    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for('products.list_products'))
        
    quantity = int(request.form.get('quantity', '1'))
    cart = session.get('cart', {})
    
    p_id_str = str(product_id)
    if p_id_str in cart:
        cart[p_id_str] += quantity
    else:
        cart[p_id_str] = quantity
        
    session['cart'] = cart
    flash(f"Added {product.name} to cart.", "success")
    return redirect(url_for('payment.view_cart'))

@payment_bp.route('/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart = session.get('cart', {})
    p_id_str = str(product_id)
    
    if p_id_str in cart:
        del cart[p_id_str]
        session['cart'] = cart
        flash("Item removed from cart.", "success")
        
    return redirect(url_for('payment.view_cart'))

@payment_bp.route('/payment', methods=['GET', 'POST'])
@login_required
def payment():
    cart = session.get('cart', {})
    if not cart:
        flash("Your cart is empty.", "warning")
        return redirect(url_for('products.list_products'))
        
    total_price = 0.0
    for product_id_str, quantity in cart.items():
        product = Product.get_by_id(int(product_id_str))
        if product:
            total_price += product.price * quantity
            
    if request.method == 'POST':
        # Simulating payment details processing
        card_name = request.form.get('card_name')
        card_number = request.form.get('card_number')
        
        # Payment successful simulation
        session['cart'] = {} # Clear cart
        flash("Payment successful! Thank you for your purchase.", "success")
        return redirect(url_for('products.list_products'))
        
    return render_template('payment.html', total_price=round(total_price, 2))
