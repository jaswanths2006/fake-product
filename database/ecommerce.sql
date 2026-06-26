-- Create Tables for Ecommerce Fake Review System

-- Drop tables if they exist to start fresh
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS suspicious_ips;

-- User accounts table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user', -- 'user' or 'admin'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products catalog
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    image_url VARCHAR(255),
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product reviews
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    product_id INTEGER,
    review_text TEXT NOT NULL,
    rating INTEGER CHECK(rating >= 1 AND rating <= 5),
    is_fake INTEGER DEFAULT 0, -- 0 = Real, 1 = Fake/Suspicious
    status VARCHAR(20) DEFAULT 'approved', -- 'approved', 'flagged', 'deleted'
    confidence_score REAL DEFAULT 0.0, -- ML prediction confidence
    ip_address VARCHAR(45) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- IP Tracking for spam prevention
CREATE TABLE suspicious_ips (
    ip_address VARCHAR(45) PRIMARY KEY,
    review_count INTEGER DEFAULT 1,
    last_action_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert Mock Products
INSERT INTO products (name, description, price, image_url, category) VALUES
('Xtreme Sound Wireless Headphones', 'Experience high-fidelity audio with active noise cancellation and 40-hour battery life.', 129.99, '/static/images/products/headphones.jpg', 'Electronics'),
('Smart Fitness Band Pro', 'Track your steps, heart rate, sleep quality, and active minutes with built-in GPS.', 59.99, '/static/images/products/fitness_band.jpg', 'Fitness'),
('Ergonomic Mechanical Keyboard', 'Ultra-responsive mechanical switches, customizable RGB backlighting, and comfortable wrist rest.', 89.99, '/static/images/products/keyboard.jpg', 'Accessories'),
('Compact Espresso Maker', 'Brew rich, barista-quality espresso at home with a high-pressure 15-bar pump system.', 149.99, '/static/images/products/espresso.jpg', 'Kitchen'),
('Premium Leather Backpack', 'Water-resistant, spacious compartments with dedicated padded sleeve for up to 15.6" laptops.', 79.99, '/static/images/products/backpack.jpg', 'Fashion');

-- Insert Mock Admin and User
-- Default passwords are encrypted hashes, we will seed them via application script or python
