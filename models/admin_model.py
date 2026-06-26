from database.db_connection import get_db_connection

class AdminModel:
    @staticmethod
    def get_dashboard_stats():
        conn = get_db_connection()
        stats = {}
        
        # User count
        stats['total_users'] = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'user'").fetchone()[0]
        
        # Product count
        stats['total_products'] = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        
        # Total Reviews (excluding deleted)
        stats['total_reviews'] = conn.execute("SELECT COUNT(*) FROM reviews WHERE status != 'deleted'").fetchone()[0]
        
        # Total Fake / Flagged reviews
        stats['total_fake'] = conn.execute("SELECT COUNT(*) FROM reviews WHERE (is_fake = 1 OR status = 'flagged') AND status != 'deleted'").fetchone()[0]
        
        # Fake percentage
        if stats['total_reviews'] > 0:
            stats['fake_percentage'] = round((stats['total_fake'] / stats['total_reviews']) * 100, 1)
        else:
            stats['fake_percentage'] = 0.0
            
        conn.close()
        return stats

    @staticmethod
    def get_flagged_products_summary():
        conn = get_db_connection()
        query = '''
            SELECT p.id, p.name, p.price, 
                   COUNT(r.id) as total_reviews,
                   SUM(CASE WHEN r.is_fake = 1 OR r.status = 'flagged' THEN 1 ELSE 0 END) as fake_reviews
            FROM products p
            LEFT JOIN reviews r ON p.id = r.product_id AND r.status != 'deleted'
            GROUP BY p.id
            HAVING fake_reviews > 0
            ORDER BY fake_reviews DESC
        '''
        rows = conn.execute(query).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_recent_suspicious_activity(limit=10):
        conn = get_db_connection()
        query = '''
            SELECT r.id, r.review_text, r.rating, r.confidence_score, r.ip_address, r.created_at,
                   u.username, p.name as product_name
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            JOIN products p ON r.product_id = p.id
            WHERE (r.is_fake = 1 OR r.status = 'flagged') AND r.status != 'deleted'
            ORDER BY r.created_at DESC
            LIMIT ?
        '''
        rows = conn.execute(query, (limit,)).fetchall()
        conn.close()
        return [dict(row) for row in rows]
