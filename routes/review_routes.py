from flask import Blueprint, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.review_model import Review
from models.product_model import Product
from utils.fake_review_detector import predict_review
from utils.duplicate_detector import check_duplicate_review
from utils.ip_tracker import track_ip
from utils.notification import notify_admin_suspicious_activity

review_bp = Blueprint('reviews', __name__)

@review_bp.route('/products/<int:product_id>/review', methods=['POST'])
@login_required
def post_review(product_id):
    product = Product.get_by_id(product_id)
    if not product:
        flash("Product not found.", "danger")
        return redirect(url_for('products.list_products'))
        
    review_text = request.form.get('review_text', '').strip()
    rating_str = request.form.get('rating', '5')
    try:
        rating = int(rating_str)
    except ValueError:
        rating = 5
        
    ip_address = request.remote_addr or '127.0.0.1'
    
    # 1. Track IP for excessive postings
    ip_spam_detected = track_ip(ip_address)
    
    # 2. Check for duplicate content (Cosine Similarity)
    is_duplicate, similarity_score, matched_snippet = check_duplicate_review(review_text, product_id)
    
    # 3. Machine Learning check
    is_fake, ml_confidence = predict_review(review_text)
    
    # Determine the status and flags
    status = 'approved'
    reasons = []
    
    if ip_spam_detected:
        status = 'flagged'
        reasons.append("Spamming IP rate limit exceeded")
        
    if is_duplicate:
        status = 'flagged'
        reasons.append(f"Highly similar to existing review (Score: {similarity_score:.2f})")
        
    if is_fake == 1:
        status = 'flagged'
        reasons.append(f"ML classified as suspicious (Confidence: {ml_confidence:.2f})")
        
    final_is_fake = 1 if (is_fake == 1 or is_duplicate or ip_spam_detected) else 0
    final_confidence = max(ml_confidence, similarity_score if is_duplicate else 0.0)
    
    # Save review to DB
    review_id = Review.create(
        user_id=current_user.id,
        product_id=product_id,
        review_text=review_text,
        rating=rating,
        is_fake=final_is_fake,
        confidence_score=final_confidence,
        ip_address=ip_address,
        status=status
    )
    
    # If flagged, notify admin
    if status == 'flagged':
        notify_admin_suspicious_activity(
            review_id=review_id,
            user_id=current_user.id,
            username=current_user.username,
            product_name=product.name,
            text=review_text,
            reason=", ".join(reasons),
            score=final_confidence
        )
        flash("Your review was posted, but is currently pending administrative approval due to quality flags.", "warning")
    else:
        flash("Your review was successfully posted!", "success")
        
    return redirect(url_for('products.product_detail', product_id=product_id))

@review_bp.route('/check-review-text', methods=['POST'])
def check_review_text_live():
    """
    Live API endpoint for checking text dynamically on keypress.
    """
    data = request.get_json() or {}
    text = data.get('text', '').strip()
    
    if not text or len(text) < 5:
        return jsonify({
            'status': 'neutral',
            'is_fake': 0,
            'confidence': 0.0,
            'message': ''
        })
        
    is_fake, confidence = predict_review(text)
    
    if is_fake == 1:
        return jsonify({
            'status': 'warning',
            'is_fake': 1,
            'confidence': confidence,
            'message': 'Warning: This text patterns match suspicious reviews.'
        })
    else:
        return jsonify({
            'status': 'safe',
            'is_fake': 0,
            'confidence': confidence,
            'message': 'Looks good!'
        })
