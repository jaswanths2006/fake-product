from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models.review_model import Review
from models.admin_model import AdminModel
from config import Config
import os

admin_bp = Blueprint('admin', __name__)

def check_admin():
    if not current_user.is_authenticated or current_user.role != 'admin':
        abort(403) # Forbidden

@admin_bp.before_request
@login_required
def before_request():
    check_admin()

@admin_bp.route('/admin/dashboard')
def dashboard():
    stats = AdminModel.get_dashboard_stats()
    flagged_products = AdminModel.get_flagged_products_summary()
    suspicious_reviews = AdminModel.get_recent_suspicious_activity(limit=5)
    return render_template('admin_dashboard.html', stats=stats, flagged_products=flagged_products, suspicious_reviews=suspicious_reviews)

@admin_bp.route('/admin/reviews')
def list_reviews():
    status_filter = request.args.get('status') # approved, flagged, deleted
    reviews = Review.get_all(status_filter=status_filter)
    return render_template('review_history.html', reviews=reviews, current_filter=status_filter)

@admin_bp.route('/admin/fake-reviews')
def list_fake_reviews():
    # Fetch reviews explicitly flagged as fake/suspicious
    all_reviews = Review.get_all()
    fake_reviews = [r for r in all_reviews if r.is_fake == 1 or r.status == 'flagged']
    return render_template('fake_reviews.html', reviews=fake_reviews)

@admin_bp.route('/admin/reviews/<int:review_id>/status', methods=['POST'])
def update_review_status(review_id):
    action = request.form.get('action') # approve, flag, delete
    
    if action == 'approve':
        Review.update_status(review_id, 'approved')
        # Also remove fake flag if admin manually clears it
        Review.update_fake_status(review_id, is_fake=0, confidence_score=0.0)
        flash("Review approved successfully.", "success")
    elif action == 'flag':
        Review.update_status(review_id, 'flagged')
        flash("Review flagged as suspicious.", "warning")
    elif action == 'delete':
        Review.delete(review_id)
        flash("Review has been soft deleted.", "danger")
        
    # Redirect back to where they came from
    referrer = request.referrer or url_for('admin.dashboard')
    return redirect(referrer)

@admin_bp.route('/admin/logs')
def view_logs():
    activity_log_content = ""
    suspicious_log_content = ""
    
    # Read last 100 lines of activity log
    if os.path.exists(Config.ACTIVITY_LOG):
        with open(Config.ACTIVITY_LOG, 'r') as f:
            lines = f.readlines()
            activity_log_content = "".join(lines[-100:])
            
    # Read last 100 lines of suspicious log
    if os.path.exists(Config.SUSPICIOUS_LOG):
        with open(Config.SUSPICIOUS_LOG, 'r') as f:
            lines = f.readlines()
            suspicious_log_content = "".join(lines[-100:])
            
    return render_template('user_dashboard.html', 
                           is_admin_logs=True,
                           activity_log=activity_log_content, 
                           suspicious_log=suspicious_log_content)
