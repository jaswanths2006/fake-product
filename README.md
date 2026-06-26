# Ecommerce Fake Review Detection System

An end-to-end Python Flask web application integrated with Machine Learning to identify, flag, and filter fraudulent ecommerce reviews using advanced text processing, duplicate detection (Cosine Similarity), and suspicious IP tracking behavior.

## Features

- **User Authentication**: Secure register, login, and user dashboard.
- **Product Store**: Browse products, view ratings, view reviews, add items to cart, and mock payment.
- **Dynamic Review Checker**: Interactive input feedback using Machine Learning text classification (checks if a review looks fake while typing).
- **IP Tracker**: Blocks spam IPs that publish multiple reviews in a short time frame.
- **Similarity Check**: Auto-flags reviews that closely match existing reviews using N-grams / Cosine similarity.
- **Admin Dashboard**: Monitor site metrics, inspect suspicious logs, view fake review graphs, and delete flagged reviews.

## Tech Stack

- **Backend**: Flask, SQLite
- **Machine Learning**: Scikit-Learn (TF-IDF Vectorizer + SVM Classifier)
- **Frontend**: HTML5, Vanilla CSS (Glassmorphism & dark mode UI), Javascript
- **DevOps**: Docker, Nginx, Jenkins CI/CD

## Installation & Setup

1. Clone the repository.
2. Install Python requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize the database and train the initial machine learning model:
   ```bash
   python machine_learning/train_model.py
   ```
4. Run the Flask application:
   ```bash
   python app.py
   ```
5. Access the application at `http://127.0.0.1:5000/`.
