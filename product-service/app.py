import sqlite3
import os
from flask import Flask, jsonify

app = Flask(__name__)
# IMPORTANT: This path must match the volumeMount in your K8s Deployment YAML
DB_FILE = '/mnt/data/product.db' 

def get_db_connection():
    # Attempt to connect to the persistent DB file
    conn = sqlite3.connect(DB_FILE) 
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/products')
def get_products():
    try:
        conn = get_db_connection()
        products = conn.execute('SELECT * FROM products').fetchall()
        conn.close()
        return jsonify([dict(product) for product in products])
    except sqlite3.Error as e:
        return jsonify({"error": f"Database error: {e}"}), 500

if __name__ == '__main__':
    # Initialize DB directory and table on startup
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True) 
    conn = sqlite3.connect(DB_FILE)
    conn.execute('CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price REAL)')
    conn.execute("INSERT OR IGNORE INTO products (id, name, price) VALUES (1, 'K8s T-Shirt', 25.00)")
    conn.commit()
    conn.close()
    
    app.run(host='0.0.0.0', port=5000)
