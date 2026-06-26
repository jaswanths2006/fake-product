from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models.user_model import User
from models.review_model import Review
from database.db_connection import get_db_connection

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('products.list_products'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.get_by_username(username)
        if user and user.check_password(password):
            login_user(user)
            # Log user login
            log_user_activity(user.id, user.username, "LOGGED_IN")
            
            flash('Logged in successfully!', 'success')
            if user.is_admin():
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('products.list_products'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('products.list_products'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'user')  # Allow choosing role for demonstration/testing
        
        if User.get_by_username(username):
            flash('Username already exists.', 'danger')
        elif User.get_by_email(email):
            flash('Email already registered.', 'danger')
        else:
            new_user = User.create(username, email, password, role)
            if new_user:
                log_user_activity(new_user.id, new_user.username, "REGISTERED")
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('auth.login'))
            else:
                flash('An error occurred during registration. Please try again.', 'danger')
                
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    log_user_activity(current_user.id, current_user.username, "LOGGED_OUT")
    logout_user()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/dashboard')
@login_required
def user_dashboard():
    # Fetch reviews submitted by this user
    user_reviews = Review.get_by_user(current_user.id)
    return render_template('user_dashboard.html', reviews=user_reviews)

def log_user_activity(user_id, username, action):
    import datetime
    from config import Config
    now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_msg = f"[{now_str}] USER {action}: {username} (ID: {user_id})\n"
    try:
        with open(Config.ACTIVITY_LOG, 'a') as f:
            f.write(log_msg)
    except Exception as e:
        print(f"Failed to write activity log: {e}")
