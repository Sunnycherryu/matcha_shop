import sqlite3
from flask import Flask, render_template, request, redirect, url_for
import os

app = Flask(__name__)

# ========================================
# ฐานข้อมูล SQLite
# ========================================
DATABASE = 'matcha_shop.db'

def get_db():
    """เชื่อมต่อกับฐานข้อมูล"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # ให้ผลลัพธ์เป็น dict
    return conn

def init_db():
    """สร้างตาราในฐานข้อมูล"""
    if os.path.exists(DATABASE):
        return
    
    conn = get_db()
    cursor = conn.cursor()
    
    # สร้างตาราหมวดหมู่
    cursor.execute('''
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')
    
    # สร้างตารางสินค้า
    cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    ''')
    
    # เพิ่มข้อมูลตัวอย่าง
    cursor.execute("INSERT INTO categories (name) VALUES ('Classic')")
    cursor.execute("INSERT INTO categories (name) VALUES ('Premium')")
    cursor.execute("INSERT INTO categories (name) VALUES ('Special')")
    
    cursor.execute('''
        INSERT INTO products (name, type, price, stock, category_id)
        VALUES ('Matcha Latte', 'Hot', 150.00, 20, 1)
    ''')
    cursor.execute('''
        INSERT INTO products (name, type, price, stock, category_id)
        VALUES ('Iced Matcha', 'Cold', 160.00, 25, 1)
    ''')
    cursor.execute('''
        INSERT INTO products (name, type, price, stock, category_id)
        VALUES ('Matcha Smoothie', 'Blended', 180.00, 15, 2)
    ''')
    
    conn.commit()
    conn.close()

# ========================================
# Routes
# ========================================

@app.route('/')
def index():
    """หน้าแรก - แสดงเมนูทั้งหมด"""
    conn = get_db()
    cursor = conn.cursor()
    
    # JOIN เพื่อแสดงชื่อหมวดหมู่
    cursor.execute('''
        SELECT 
            products.id,
            products.name,
            products.type,
            products.price,
            products.stock,
            categories.name as category_name
        FROM products
        JOIN categories ON products.category_id = categories.id
        ORDER BY products.id
    ''')
    
    products = cursor.fetchall()
    conn.close()
    
    return render_template('index.html', products=products)

@app.route('/add', methods=['GET', 'POST'])
def add_product():
    """เพิ่มเมนูใหม่"""
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form['name']
        product_type = request.form['type']
        price = float(request.form['price'])
        stock = int(request.form['stock'])
        category_id = int(request.form['category_id'])
        
        cursor.execute('''
            INSERT INTO products (name, type, price, stock, category_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, product_type, price, stock, category_id))
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    # ดึงหมวดหมู่ทั้งหมด
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    conn.close()
    
    return render_template('add.html', categories=categories)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    """แก้ไขข้อมูลสินค้า"""
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form['name']
        product_type = request.form['type']
        price = float(request.form['price'])
        stock = int(request.form['stock'])
        category_id = int(request.form['category_id'])
        
        cursor.execute('''
            UPDATE products
            SET name = ?, type = ?, price = ?, stock = ?, category_id = ?
            WHERE id = ?
        ''', (name, product_type, price, stock, category_id, id))
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('index'))
    
    # ดึงข้อมูลสินค้า
    cursor.execute('SELECT * FROM products WHERE id = ?', (id,))
    product = cursor.fetchone()
    
    # ดึงหมวดหมู่ทั้งหมด
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    conn.close()
    
    if product is None:
        return redirect(url_for('index'))
    
    return render_template('edit.html', product=product, categories=categories)

@app.route('/delete/<int:id>')
def delete_product(id):
    """ลบเมนู"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM products WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('index'))

# ========================================
# Main
# ========================================

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
