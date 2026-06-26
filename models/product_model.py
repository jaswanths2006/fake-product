from database.db_connection import get_db_connection

class Product:
    def __init__(self, id, name, description, price, image_url, category):
        self.id = id
        self.name = name
        self.description = description
        self.price = price
        self.image_url = image_url
        self.category = category

    @staticmethod
    def get_all():
        conn = get_db_connection()
        rows = conn.execute('SELECT * FROM products').fetchall()
        conn.close()
        return [Product(row['id'], row['name'], row['description'], row['price'], row['image_url'], row['category']) for row in rows]

    @staticmethod
    def get_by_id(product_id):
        conn = get_db_connection()
        row = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
        conn.close()
        if row:
            return Product(row['id'], row['name'], row['description'], row['price'], row['image_url'], row['category'])
        return None

    @staticmethod
    def search(query):
        conn = get_db_connection()
        rows = conn.execute('SELECT * FROM products WHERE name LIKE ? OR description LIKE ?', (f'%{query}%', f'%{query}%')).fetchall()
        conn.close()
        return [Product(row['id'], row['name'], row['description'], row['price'], row['image_url'], row['category']) for row in rows]

    @staticmethod
    def get_categories():
        conn = get_db_connection()
        rows = conn.execute('SELECT DISTINCT category FROM products').fetchall()
        conn.close()
        return [row['category'] for row in rows if row['category']]
