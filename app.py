import os
import logging
from functools import wraps

import bcrypt
import psycopg2
import psycopg2.extras
from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException

import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
os.makedirs("logs", exist_ok=True)
log = logging.getLogger("tokolab")
_handler = logging.FileHandler("logs/security.log")
_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
log.addHandler(_handler)
log.setLevel(logging.INFO)


def get_db():
    return psycopg2.connect(config.DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


SKEMA = """
DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    nama TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    peran TEXT NOT NULL DEFAULT 'pelanggan'
);
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    nama TEXT NOT NULL,
    harga INTEGER NOT NULL
);
CREATE TABLE invoices (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    produk TEXT NOT NULL,
    qty INTEGER NOT NULL,
    total INTEGER NOT NULL,
    alamat TEXT NOT NULL,
    dibuat TIMESTAMP NOT NULL DEFAULT NOW()
);
"""

PENGGUNA = [
    ("budi@contoh.id", "Budi Santoso", "budi123"),
    ("ani@contoh.id", "Ani Lestari", "ani123"),
]
PRODUK = [
    ("Kopi Lampung 250 g", 45000),
    ("Keripik Pisang 200 g", 25000),
    ("Madu Hutan 500 ml", 120000),
    ("Tas Tapis Lampung", 350000),
    ("Gula Aren 1 kg", 38000),
]
INVOICE_AWAL = [
    (1, "Kopi Lampung 250 g", 2, 90000, "Jl. Merdeka 10, Bandar Lampung"),
    (1, "Madu Hutan 500 ml", 1, 120000, "Jl. Merdeka 10, Bandar Lampung"),
    (2, "Tas Tapis Lampung", 1, 350000, "Jl. Kartini 5, Kalianda"),
    (2, "Gula Aren 1 kg", 3, 114000, "Jl. Kartini 5, Kalianda"),
]


def init_db():
    """Database dibuat ulang setiap aplikasi dijalankan supaya kondisi lab selalu sama."""
    with get_db() as conn, conn.cursor() as cur:
        cur.execute(SKEMA)
        for email, nama, password in PENGGUNA:
            cur.execute(
                "INSERT INTO users (email, nama, password_hash) VALUES (%s, %s, %s)",
                (email, nama, hash_password(password)),
            )
        for nama, harga in PRODUK:
            cur.execute("INSERT INTO products (nama, harga) VALUES (%s, %s)", (nama, harga))
        for row in INVOICE_AWAL:
            cur.execute(
                "INSERT INTO invoices (user_id, produk, qty, total, alamat) VALUES (%s, %s, %s, %s, %s)",
                row,
            )


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


@app.route("/")
def index():
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM products ORDER BY id")
        produk = cur.fetchall()
    return render_template("produk.html", produk=produk)


@app.route("/cari")
def cari():
    q = request.args.get("q", "")
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM products WHERE nama ILIKE %s ORDER BY id", (f"%{q}%",))
        produk = cur.fetchall()
    return render_template("cari.html", q=q, produk=produk)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    try:
        with get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cur.fetchone()
    except psycopg2.Error as exc:
        log.error("login gagal karena database jenis=%s sqlstate=%s",
                  type(exc).__name__, exc.pgcode or "-")
        return render_template("login.html", error="Layanan login sementara terganggu."), 503

    ok = bool(user) and bcrypt.checkpw(password.encode(), user["password_hash"].encode())
    if not ok:
        log.warning("login gagal email=%s ip=%s", email, request.remote_addr)
        return render_template("login.html", error="Email atau password salah."), 401
    log.info("login berhasil email=%s ip=%s", email, request.remote_addr)
    session.clear()
    session["user_id"] = user["id"]
    session["nama"] = user["nama"]
    return redirect(url_for("riwayat"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/pesan/<int:produk_id>", methods=["POST"])
@login_required
def pesan(produk_id):
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM products WHERE id = %s", (produk_id,))
        produk = cur.fetchone()
    if not produk:
        abort(404)
    try:
        qty = request.form.get("qty", "")
        if not qty.isdigit():
            abort(400)
        qty = int(qty)
        if not 1 <= qty <= 100:
            abort(400)
        total = qty * produk["harga"]
        invoice_id = simpan_pesanan(produk, qty, total)
    except HTTPException:
        raise
    except Exception:
        log.exception("order gagal")
        return "Terjadi kesalahan.", 500
    return redirect(url_for("invoice", id=invoice_id))


def simpan_pesanan(produk, qty, total):
    alamat = request.form.get("alamat", "").strip() or "-"
    with get_db() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO invoices (user_id, produk, qty, total, alamat) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (session["user_id"], produk["nama"], qty, total, alamat),
        )
        return cur.fetchone()["id"]


@app.route("/invoice")
@login_required
def riwayat():
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM invoices WHERE user_id = %s ORDER BY id", (session["user_id"],))
        daftar = cur.fetchall()
    return render_template("riwayat.html", daftar=daftar)


@app.route("/invoice/<int:id>")
@login_required
def invoice(id):
    with get_db() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT invoices.*, users.nama, users.email FROM invoices "
            "JOIN users ON users.id = invoices.user_id WHERE invoices.id = %s",
            (id,),
        )
        inv = cur.fetchone()
    if not inv:
        abort(404)
    if inv["user_id"] != session["user_id"]:
        abort(403)
    return render_template("invoice.html", inv=inv)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
