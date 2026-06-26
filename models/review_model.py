from database.db_connection import get_db_connection

class Review:
    def __init__(self, id, user_id, product_id, review_text, rating, is_fake, status, confidence_score, ip_address, created_at, username=None, product_name=None):
        self.id = id
        self.user_id = user_id
        self.product_id = product_id
        self.review_text = review_text
        self.rating = rating
        self.is_fake = is_fake
        self.status = status
        self.confidence_score = confidence_score
        self.ip_address = ip_address
        self.created_at = created_at
        self.username = username
        self.product_name = product_name

    @staticmethod
    def create(user_id, product_id, review_text, rating, is_fake, confidence_score, ip_address, status='approved'):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO reviews (user_id, product_id, review_text, rating, is_fake, confidence_score, ip_address, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (user_id, product_id, review_text, rating, is_fake, confidence_score, ip_address, status)
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id

    @staticmethod
    def get_by_product(product_id, include_flagged=False):
        conn = get_db_connection()
        query = '''
            SELECT r.*, u.username 
            FROM reviews r 
            JOIN users u ON r.user_id = u.id 
            WHERE r.product_id = ?
        '''
        if not include_flagged:
            query += " AND r.status = 'approved'"
        else:
            query += " AND r.status != 'deleted'"
            
        query += " ORDER BY r.created_at DESC"
        rows = conn.execute(query, (product_id,)).fetchall()
        conn.close()
        return [Review(row['id'], row['user_id'], row['product_id'], row['review_text'], row['rating'], 
                       row['is_fake'], row['status'], row['confidence_score'], row['ip_address'], 
                       row['created_at'], username=row['username']) for row in rows]

    @staticmethod
    def get_by_user(user_id):
        conn = get_db_connection()
        query = '''
            SELECT r.*, p.name as product_name 
            FROM reviews r 
            JOIN products p ON r.product_id = p.id 
            WHERE r.user_id = ? AND r.status != 'deleted'
            ORDER BY r.created_at DESC
        '''
        rows = conn.execute(query, (user_id,)).fetchall()
        conn.close()
        return [Review(row['id'], row['user_id'], row['product_id'], row['review_text'], row['rating'], 
                       row['is_fake'], row['status'], row['confidence_score'], row['ip_address'], 
                       row['created_at'], product_name=row['product_name']) for row in rows]

    @staticmethod
    def get_all(status_filter=None):
        conn = get_db_connection()
        query = '''
            SELECT r.*, u.username, p.name as product_name 
            FROM reviews r 
            JOIN users u ON r.user_id = u.id 
            JOIN products p ON r.product_id = p.id
        '''
        params = []
        if status_filter:
            query += " WHERE r.status = ?"
            params.append(status_filter)
        else:
            query += " WHERE r.status != 'deleted'"
            
        query += " ORDER BY r.created_at DESC"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [Review(row['id'], row['user_id'], row['product_id'], row['review_text'], row['rating'], 
                       row['is_fake'], row['status'], row['confidence_score'], row['ip_address'], 
                       row['created_at'], username=row['username'], product_name=row['product_name']) for row in rows]

    @staticmethod
    def update_status(review_id, status):
        conn = get_db_connection()
        conn.execute('UPDATE reviews SET status = ? WHERE id = ?', (status, review_id))
        conn.commit()
        conn.close()

    @staticmethod
    def update_fake_status(review_id, is_fake, confidence_score):
        conn = get_db_connection()
        conn.execute('UPDATE reviews SET is_fake = ?, confidence_score = ? WHERE id = ?', (is_fake, confidence_score, review_id))
        conn.commit()
        conn.close()

    @staticmethod
    def delete(review_id):
        conn = get_db_connection()
        conn.execute('UPDATE reviews SET status = \'deleted\' WHERE id = ?', (review_id,))
        conn.commit()
        conn.close()
