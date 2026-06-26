import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import Config
from database.db_connection import init_db, get_db_connection
from models.user_model import User
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Login Manager
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'warning'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.get(int(user_id))

# Create required folders and database before running
def setup_application():
    # Make sure logs directory exists
    if not os.path.exists(Config.LOG_DIR):
        os.makedirs(Config.LOG_DIR)
        
    # Initialize SQLite database if it does not exist
    if not os.path.exists(Config.DB_PATH):
        print("Database not found. Initializing database schema...")
        init_db()
        
        # Seed test admin and user accounts
        conn = get_db_connection()
        cursor = conn.cursor()
        
        admin_pass = generate_password_hash('admin123')
        user_pass = generate_password_hash('user123')
        
        try:
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                ('admin', 'admin@reviewguard.local', admin_pass, 'admin')
            )
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                ('user', 'user@reviewguard.local', user_pass, 'user')
            )
            conn.commit()
            print("Successfully seeded database with 'admin' (pass: admin123) and 'user' (pass: user123) accounts.")
        except Exception as e:
            print(f"Failed to seed accounts: {e}")
        finally:
            conn.close()

# Error Handlers
@app.errorhandler(403)
def forbidden_error(error):
    return render_template('index.html'), 403

@app.errorhandler(404)
def not_found_error(error):
    return render_template('index.html'), 404

# Register Blueprints
from routes.auth_routes import auth_bp
from routes.product_routes import product_bp
from routes.review_routes import review_bp
from routes.admin_routes import admin_bp
from routes.payment_routes import payment_bp

app.register_blueprint(auth_bp)
app.register_blueprint(product_bp)
app.register_blueprint(review_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(payment_bp)

if __name__ == '__main__':
    setup_application()
    app.run(debug=True, port=5000)
