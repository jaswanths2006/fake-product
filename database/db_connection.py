import sqlite3
import os
from config import Config

def get_db_connection():
    # Ensure database directory exists
    db_dir = os.path.dirname(Config.DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        
    conn = sqlite3.connect(Config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Read and execute schema
    schema_path = os.path.join(os.path.dirname(__file__), 'ecommerce.sql')
    if os.path.exists(schema_path):
        with open(schema_path, 'r') as f:
            conn.executescript(f.read())
            
    # Also ensure log files exist
    log_dir = Config.LOG_DIR
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    for log_file in [Config.SUSPICIOUS_LOG, Config.ACTIVITY_LOG]:
        if not os.path.exists(log_file):
            with open(log_file, 'w') as f:
                f.write('')
                
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
