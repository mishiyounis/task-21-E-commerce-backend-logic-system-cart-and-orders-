import sqlite3
from datetime import datetime
import random
import string
import hashlib

DB_NAME = "ecommerce.db"

def get_db_connection():
    return sqlite3.connect(DB_NAME, timeout=10)

def init_database():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Users Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                full_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Products Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                category TEXT,
                stock INTEGER NOT NULL CHECK(stock >= 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Cart Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Orders Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT UNIQUE NOT NULL,
                user_id INTEGER,
                customer_name TEXT,
                total_amount REAL NOT NULL,
                status TEXT DEFAULT 'Pending',
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Order Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL
            )
        ''')
        
        # Add sample products if empty
        cursor.execute("SELECT COUNT(*) FROM products")
        if cursor.fetchone()[0] == 0:
            sample_products = [
                ("P001", "Laptop", 75000, "Electronics", 10),
                ("P002", "Mobile Phone", 35000, "Electronics", 15),
                ("P003", "Headphones", 2500, "Electronics", 30),
                ("P004", "Keyboard", 1500, "Electronics", 25),
                ("P005", "Mouse", 800, "Electronics", 40),
                ("P006", "T-Shirt", 1200, "Fashion", 50),
                ("P007", "Jeans", 2500, "Fashion", 30),
                ("P008", "Sneakers", 4500, "Footwear", 20),
                ("P009", "Backpack", 3000, "Accessories", 15),
                ("P010", "Watch", 5500, "Accessories", 12),
            ]
            for p in sample_products:
                cursor.execute('''
                    INSERT INTO products (product_id, name, price, category, stock)
                    VALUES (?, ?, ?, ?, ?)
                ''', p)

# ==================== USER OPERATIONS ====================
def register_user(username, password, email, full_name):
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    with get_db_connection() as conn:
        try:
            conn.execute('''
                INSERT INTO users (username, password_hash, email, full_name)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, email, full_name))
            return True, "Registration successful!"
        except sqlite3.IntegrityError:
            return False, "Username already exists!"

def login_user(username, password):
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password_hash = ?",
            (username, password_hash)
        ).fetchone()
        if user:
            return True, dict(user)
        return False, None

def get_user_by_id(user_id):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        return dict(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone() or {})

# ==================== PRODUCT OPERATIONS ====================
def get_all_products():
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM products ORDER BY product_id")]

def get_product_by_id(product_id):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        return dict(conn.execute("SELECT * FROM products WHERE product_id = ?", (product_id,)).fetchone() or {})

def search_products(keyword):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        keyword = f"%{keyword}%"
        return [dict(row) for row in conn.execute(
            "SELECT * FROM products WHERE product_id LIKE ? OR name LIKE ? OR category LIKE ?",
            (keyword, keyword, keyword)
        )]

def get_products_by_category(category):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(
            "SELECT * FROM products WHERE category = ?", (category,)
        )]

def update_stock(product_id, quantity):
    with get_db_connection() as conn:
        conn.execute("UPDATE products SET stock = stock - ? WHERE product_id = ?", (quantity, product_id))

def get_available_categories():
    with get_db_connection() as conn:
        categories = conn.execute("SELECT DISTINCT category FROM products").fetchall()
        return [c[0] for c in categories]

# ==================== CART OPERATIONS ====================
def add_to_cart(user_id, product_id, quantity):
    product = get_product_by_id(product_id)
    if not product:
        return False, "Product not found!"
    
    if product['stock'] < quantity:
        return False, f"Insufficient stock! Available: {product['stock']}"
    
    with get_db_connection() as conn:
        existing = conn.execute(
            "SELECT * FROM cart WHERE user_id = ? AND product_id = ?",
            (user_id, product_id)
        ).fetchone()
        
        if existing:
            new_qty = existing[5] + quantity
            if product['stock'] < new_qty:
                return False, f"Insufficient stock! Available: {product['stock']}"
            conn.execute(
                "UPDATE cart SET quantity = ? WHERE user_id = ? AND product_id = ?",
                (new_qty, user_id, product_id)
            )
        else:
            conn.execute('''
                INSERT INTO cart (user_id, product_id, product_name, price, quantity)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, product_id, product['name'], product['price'], quantity))
        
        return True, "Item added to cart!"

def get_cart_items(user_id):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(
            "SELECT * FROM cart WHERE user_id = ? ORDER BY added_at", (user_id,)
        )]

def update_cart_quantity(user_id, product_id, quantity):
    if quantity <= 0:
        return remove_from_cart(user_id, product_id)
    
    product = get_product_by_id(product_id)
    if product and product['stock'] < quantity:
        return False, f"Insufficient stock! Available: {product['stock']}"
    
    with get_db_connection() as conn:
        conn.execute(
            "UPDATE cart SET quantity = ? WHERE user_id = ? AND product_id = ?",
            (quantity, user_id, product_id)
        )
        return True, "Quantity updated!"

def remove_from_cart(user_id, product_id):
    with get_db_connection() as conn:
        conn.execute(
            "DELETE FROM cart WHERE user_id = ? AND product_id = ?",
            (user_id, product_id)
        )
        return True, "Item removed from cart!"

def clear_cart(user_id):
    with get_db_connection() as conn:
        conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        return True

def get_cart_total(user_id):
    with get_db_connection() as conn:
        result = conn.execute(
            "SELECT SUM(price * quantity) as total FROM cart WHERE user_id = ?", (user_id,)
        ).fetchone()
        return result[0] or 0

def get_cart_count(user_id):
    with get_db_connection() as conn:
        result = conn.execute(
            "SELECT SUM(quantity) as count FROM cart WHERE user_id = ?", (user_id,)
        ).fetchone()
        return result[0] or 0

# ==================== ORDER OPERATIONS ====================
def generate_order_id():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"ORD{timestamp}{random_str}"

def place_order(user_id, customer_name):
    cart_items = get_cart_items(user_id)
    if not cart_items:
        return False, "Cart is empty!", None
    
    total = get_cart_total(user_id)
    order_id = generate_order_id()
    
    with get_db_connection() as conn:
        try:
            conn.execute('''
                INSERT INTO orders (order_id, user_id, customer_name, total_amount, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (order_id, user_id, customer_name, total, "Completed"))
            
            for item in cart_items:
                conn.execute('''
                    INSERT INTO order_items (order_id, product_id, product_name, price, quantity)
                    VALUES (?, ?, ?, ?, ?)
                ''', (order_id, item['product_id'], item['product_name'], item['price'], item['quantity']))
                
                conn.execute("UPDATE products SET stock = stock - ? WHERE product_id = ?", 
                           (item['quantity'], item['product_id']))
            
            conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
            
            return True, f"Order placed successfully! Order ID: {order_id}", order_id
        except Exception as e:
            return False, f"Error placing order: {str(e)}", None

def get_all_orders(user_id=None):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        if user_id:
            return [dict(row) for row in conn.execute(
                "SELECT * FROM orders WHERE user_id = ? ORDER BY order_date DESC", (user_id,)
            )]
        else:
            return [dict(row) for row in conn.execute("SELECT * FROM orders ORDER BY order_date DESC")]

def get_order_details(order_id):
    with get_db_connection() as conn:
        conn.row_factory = sqlite3.Row
        order = dict(conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone() or {})
        items = [dict(row) for row in conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,))]
        return order, items

def get_order_summary(user_id=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if user_id:
            cursor.execute("SELECT COUNT(*) FROM orders WHERE user_id = ?", (user_id,))
            total_orders = cursor.fetchone()[0]
            cursor.execute("SELECT SUM(total_amount) FROM orders WHERE user_id = ?", (user_id,))
            total_revenue = cursor.fetchone()[0] or 0
        else:
            cursor.execute("SELECT COUNT(*) FROM orders")
            total_orders = cursor.fetchone()[0]
            cursor.execute("SELECT SUM(total_amount) FROM orders")
            total_revenue = cursor.fetchone()[0] or 0
        
        return {
            'total_orders': total_orders,
            'total_revenue': total_revenue
        }