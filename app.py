from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "toko_sembako.db"

app = Flask(__name__)
app.secret_key = "ganti-secret-key-untuk-penggunaan-nyata"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_produk TEXT NOT NULL,
            harga INTEGER NOT NULL CHECK(harga > 0),
            stok INTEGER NOT NULL CHECK(stok >= 0)
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            nama_produk TEXT NOT NULL,
            harga INTEGER NOT NULL,
            jumlah INTEGER NOT NULL,
            total INTEGER NOT NULL,
            tanggal DATETIME DEFAULT CURRENT_TIMESTAMP,
            username TEXT NOT NULL
        )""")
        for username, password, role in [
            ("admin", "admin123", "Admin"),
            ("kasir", "kasir123", "Kasir")
        ]:
            exists = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
            if not exists:
                db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                           (username, generate_password_hash(password), role))
        count = db.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"]
        if count == 0:
            db.executemany(
                "INSERT INTO products(nama_produk,harga,stok) VALUES(?,?,?)",
                [("Beras",15000,20),("Gula",17000,15),
                 ("Minyak Goreng",18000,12),("Telur",28000,10)]
            )

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if session.get("role") != "Admin":
            flash("Menu ini hanya dapat digunakan oleh Admin.", "error")
            return redirect(url_for("products"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("Username atau password salah. Silakan coba lagi.", "error")
    return render_template("login.html")

@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        product_count = db.execute("SELECT COUNT(*) n FROM products").fetchone()["n"]
        stock_count = db.execute("SELECT COALESCE(SUM(stok),0) n FROM products").fetchone()["n"]
        sales_total = db.execute("SELECT COALESCE(SUM(total),0) n FROM sales").fetchone()["n"]
        sales_count = db.execute("SELECT COUNT(*) n FROM sales").fetchone()["n"]
        latest = db.execute("SELECT * FROM sales ORDER BY id DESC LIMIT 5").fetchall()
    return render_template("dashboard.html", product_count=product_count,
                           stock_count=stock_count, sales_total=sales_total,
                           sales_count=sales_count, latest=latest)

@app.route("/produk")
@login_required
def products():
    with get_db() as db:
        rows = db.execute("SELECT * FROM products ORDER BY nama_produk").fetchall()
    return render_template("products.html", products=rows)

@app.route("/produk/tambah", methods=["GET", "POST"])
@admin_required
def add_product():
    if request.method == "POST":
        name = request.form.get("nama_produk", "").strip()
        try:
            price = int(request.form.get("harga", ""))
            stock = int(request.form.get("stok", ""))
            if not name or price <= 0 or stock < 0:
                raise ValueError
        except ValueError:
            flash("Isi nama produk, harga lebih dari 0, dan stok 0 atau lebih.", "error")
            return render_template("add_product.html")
        with get_db() as db:
            db.execute("INSERT INTO products(nama_produk,harga,stok) VALUES(?,?,?)",
                       (name, price, stock))
        flash("Produk berhasil ditambahkan.", "success")
        return redirect(url_for("products"))
    return render_template("add_product.html")

@app.route("/transaksi", methods=["GET", "POST"])
@login_required
def transaction():
    with get_db() as db:
        products_list = db.execute("SELECT * FROM products ORDER BY nama_produk").fetchall()
        if request.method == "POST":
            try:
                product_id = int(request.form.get("product_id", ""))
                quantity = int(request.form.get("jumlah", ""))
                product = db.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
                if not product or quantity <= 0 or quantity > product["stok"]:
                    raise ValueError
                total = product["harga"] * quantity
                db.execute("INSERT INTO sales(product_id,nama_produk,harga,jumlah,total,username) VALUES(?,?,?,?,?,?)",
                           (product["id"], product["nama_produk"], product["harga"],
                            quantity, total, session["username"]))
                db.execute("UPDATE products SET stok=stok-? WHERE id=?", (quantity, product_id))
                flash(f"Transaksi berhasil disimpan. Total: Rp{total:,}".replace(",", "."), "success")
                return redirect(url_for("report"))
            except (ValueError, TypeError):
                flash("Transaksi tidak dapat diproses. Periksa produk, jumlah, dan stok.", "error")
    return render_template("transaction.html", products=products_list)

@app.route("/laporan")
@login_required
def report():
    with get_db() as db:
        rows = db.execute("SELECT * FROM sales ORDER BY id DESC").fetchall()
        total = db.execute("SELECT COALESCE(SUM(total),0) n FROM sales").fetchone()["n"]
    return render_template("report.html", sales=rows, total=total)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=False)
