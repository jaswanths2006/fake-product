from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database.db_connection import get_db_connection

class User(UserMixin):
    def __init__(self, id, username, email, password_hash, role='user'):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role

    @staticmethod
    def get(user_id):
        conn = get_db_connection()
        row = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        if row:
            return User(row['id'], row['username'], row['email'], row['password_hash'], row['role'])
        return None

    @staticmethod
    def get_by_username(username):
        conn = get_db_connection()
        row = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        if row:
            return User(row['id'], row['username'], row['email'], row['password_hash'], row['role'])
        return None

    @staticmethod
    def get_by_email(email):
        conn = get_db_connection()
        row = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        if row:
            return User(row['id'], row['username'], row['email'], row['password_hash'], row['role'])
        return None

    @staticmethod
    def create(username, email, password, role='user'):
        conn = get_db_connection()
        password_hash = generate_password_hash(password)
        try:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
                (username, email, password_hash, role)
            )
            conn.commit()
            new_id = cursor.lastrowid
            conn.close()
            return User(new_id, username, email, password_hash, role)
        except Exception as e:
            conn.close()
            print(f"Error creating user: {e}")
            return None

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'admin'
