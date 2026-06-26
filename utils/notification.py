import datetime
from config import Config

def notify_admin_suspicious_activity(review_id, user_id, username, product_name, text, reason, score):
    """
    Simulates sending email/slack alert to administrators regarding highly suspicious review posts.
    """
    now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_msg = (
        f"[{now_str}] ADMIN ALERT - SUSPICIOUS REVIEW DETECTED\n"
        f"Review ID: {review_id}\n"
        f"Submitted by: {username} (User ID: {user_id})\n"
        f"Product: {product_name}\n"
        f"Reason: {reason}\n"
        f"Score/Similarity: {score:.2f}\n"
        f"Text Snippet: \"{text[:100]}\"\n"
        f"--------------------------------------------------\n"
    )
    
    # 1. Log to the suspicious reviews log file
    try:
        log_path = Config.SUSPICIOUS_LOG
        with open(log_path, 'a') as f:
            f.write(log_msg)
    except Exception as e:
        print(f"Error logging to suspicious activity log: {e}")
        
    # 2. Print mock console email alert
    print("\n" + "=" * 50)
    print(">>> SIMULATED EMAIL NOTIFICATION SENT TO ADMINS <<<")
    print(log_msg.strip())
    print("=" * 50 + "\n")
