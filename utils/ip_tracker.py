import datetime
from database.db_connection import get_db_connection
from config import Config

def track_ip(ip_address):
    """
    Tracks review submissions from a given IP address.
    Returns True if the IP address is deemed suspicious (exceeded rate limits), False otherwise.
    """
    if not ip_address:
        return False
        
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if IP exists
    row = cursor.execute('SELECT * FROM suspicious_ips WHERE ip_address = ?', (ip_address,)).fetchone()
    
    now = datetime.datetime.now()
    
    if row:
        count = row['review_count']
        last_time = datetime.datetime.strptime(row['last_action_time'], '%Y-%m-%d %H:%M:%S')
        
        # Check if last action was within the last hour
        time_diff = now - last_time
        if time_diff.total_seconds() < 3600:
            new_count = count + 1
            # Update count and timestamp
            cursor.execute(
                'UPDATE suspicious_ips SET review_count = ?, last_action_time = ? WHERE ip_address = ?',
                (new_count, now.strftime('%Y-%m-%d %H:%M:%S'), ip_address)
            )
            conn.commit()
            
            # Check if count exceeds limit
            is_suspicious = new_count > Config.SUSPICIOUS_IP_LIMIT
        else:
            # More than an hour ago, reset count
            cursor.execute(
                'UPDATE suspicious_ips SET review_count = 1, last_action_time = ? WHERE ip_address = ?',
                (now.strftime('%Y-%m-%d %H:%M:%S'), ip_address)
            )
            conn.commit()
            is_suspicious = False
    else:
        # IP not registered yet, insert
        cursor.execute(
            'INSERT INTO suspicious_ips (ip_address, review_count, last_action_time) VALUES (?, 1, ?)',
            (ip_address, now.strftime('%Y-%m-%d %H:%M:%S'))
        )
        conn.commit()
        is_suspicious = False
        
    conn.close()
    
    if is_suspicious:
        # Log to suspicious activity log
        log_suspicious_ip(ip_address)
        
    return is_suspicious

def log_suspicious_ip(ip_address):
    log_path = Config.SUSPICIOUS_LOG
    now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    try:
        with open(log_path, 'a') as f:
            f.write(f"[{now_str}] SUSPICIOUS IP DETECTED: {ip_address} has exceeded the review posting limit.\n")
    except Exception as e:
        print(f"Failed to write suspicious IP log: {e}")
