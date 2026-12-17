from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
from pathlib import Path
import hashlib
import hmac
import json
import os
import secrets
import sqlite3

BASE = Path(__file__).resolve().parent
DB = BASE / "shop.db"
TOKENS = {}
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))


def hash_password(password: str) -> str:
    """Create a salted PBKDF2 password hash."""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 260_000)
    return f"pbkdf2_sha256$260000${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify new PBKDF2 hashes and legacy SHA-256 hashes."""
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            _, iterations, salt_hex, digest_hex = stored_hash.split("$", 3)
            calculated = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
            ).hex()
            return hmac.compare_digest(calculated, digest_hex)
        except (ValueError, TypeError):
            return False

    # Compatibility with accounts created by the original version of server.py.
    legacy_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return hmac.compare_digest(legacy_hash, stored_hash)


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price INTEGER NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        icon TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        is_admin INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """)

    # Add the full-name column to an existing database without deleting accounts.
    user_columns = {row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()}
    if "name" not in user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN name TEXT NOT NULL DEFAULT ''")

    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        products = [
            ("Oversize Hoodie", 4500, "Clothing", "Heavy cotton hoodie with a relaxed fit.", "👕"),
            ("Classic T-Shirt", 1800, "Clothing", "Everyday basic T-shirt.", "👚"),
            ("Wide Leg Jeans", 5200, "Clothing", "Wide-leg denim for casual looks.", "👖"),
            ("Bomber Jacket", 7900, "Clothing", "Versatile street-style bomber.", "🧥"),
            ("White Sneakers", 8500, "Shoes", "Clean everyday sneakers.", "👟"),
            ("Street Sneakers", 9200, "Shoes", "Chunky sneakers for daily outfits.", "👟"),
            ("Leather Bag", 6800, "Bags", "Compact bag for everyday essentials.", "👜"),
            ("Mini Shoulder Bag", 4200, "Bags", "Small shoulder bag with a clean shape.", "👜"),
            ("Classic Belt", 2500, "Belts", "Simple belt for everyday outfits.", "〰️"),
            ("Metal Buckle Belt", 3200, "Belts", "Statement belt with a metal buckle.", "〰️"),
            ("Baseball Cap", 1900, "Accessories", "Minimal baseball cap.", "🧢"),
            ("Classic Watch", 5900, "Accessories", "Simple everyday watch.", "⌚"),
            ("Sunglasses", 2800, "Accessories", "Modern sunglasses.", "🕶️"),
            ("Beanie", 1600, "Accessories", "Warm beanie for cooler days.", "🧶"),
            ("Cargo Pants", 6100, "Clothing", "Cargo trousers with functional pockets.", "👖"),
            ("Long Coat", 12500, "Clothing", "Long coat for the cold season.", "🧥")
        ]
        conn.executemany(
            "INSERT INTO products(name,price,category,description,icon) VALUES(?,?,?,?,?)",
            products
        )

    admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
    if not admin:
        conn.execute(
            "INSERT INTO users(name,username,password_hash,is_admin) VALUES(?,?,?,1)",
            ("Administrator", "admin", hash_password("admin123"))
        )

    conn.commit()
    conn.close()


def product_dict(row):
    return dict(row)


def json_body(handler):
    length = int(handler.headers.get("Content-Length", "0"))
    if length > 1_000_000:
        raise ValueError("Request body is too large.")
    raw = handler.rfile.read(length)
    return json.loads(raw.decode("utf-8") or "{}")


def auth_user(handler):
    auth = handler.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    return TOKENS.get(auth[7:])


class ShopHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # For production, replace * with the exact GitHub Pages origin.
        self.send_header("Access-Control-Allow-Origin", os.environ.get("CORS_ORIGIN", "*"))
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Max-Age", "86400")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def send_json(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/products":
            conn = get_db()
            rows = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
            conn.close()
            return self.send_json(200, [product_dict(row) for row in rows])
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = json_body(self)
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            return self.send_json(400, {"error": f"Invalid JSON: {exc}"})

        if not isinstance(body, dict):
            return self.send_json(400, {"error": "JSON body must be an object."})

        if path == "/api/register":
            name = str(body.get("name", "")).strip()
            username = str(body.get("username", "")).strip()
            password = str(body.get("password", ""))

            if not name or len(name) > 80:
                return self.send_json(400, {"error": "Full name is required (maximum 80 characters)."})
            if not 3 <= len(username) <= 30:
                return self.send_json(400, {"error": "Username must be between 3 and 30 characters."})
            if len(password) < 6:
                return self.send_json(400, {"error": "Password must be at least 6 characters."})

            conn = get_db()
            try:
                conn.execute(
                    "INSERT INTO users(name,username,password_hash,is_admin) VALUES(?,?,?,0)",
                    (name, username, hash_password(password))
                )
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                return self.send_json(409, {"error": "That username already exists."})
            finally:
                # Closing an already closed connection is safe, but avoid double close here.
                pass
            conn.close()
            return self.send_json(201, {"message": "Account created."})

        if path == "/api/login":
            username = str(body.get("username", "")).strip()
            password = str(body.get("password", ""))
            conn = get_db()
            row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            if not row or not verify_password(password, row["password_hash"]):
                conn.close()
                return self.send_json(401, {"error": "Invalid username or password."})

            # Upgrade old SHA-256 password hashes after a successful login.
            if not row["password_hash"].startswith("pbkdf2_sha256$"):
                conn.execute(
                    "UPDATE users SET password_hash=? WHERE id=?",
                    (hash_password(password), row["id"])
                )
                conn.commit()

            user = dict(row)
            conn.close()
            token = secrets.token_hex(24)
            TOKENS[token] = {
                "id": user["id"],
                "username": user["username"],
                "name": user.get("name", ""),
                "is_admin": bool(user["is_admin"])
            }
            return self.send_json(200, {
                "token": token,
                "username": user["username"],
                "name": user.get("name", ""),
                "is_admin": bool(user["is_admin"])
            })

        user = auth_user(self)

        if path == "/api/products":
            if not user or not user["is_admin"]:
                return self.send_json(403, {"error": "Admin access only."})
            name = str(body.get("name", "")).strip()
            category = str(body.get("category", "")).strip()
            description = str(body.get("description", "")).strip()
            icon = str(body.get("icon", "🛍️")).strip() or "🛍️"
            try:
                price = int(body.get("price", 0))
            except (TypeError, ValueError):
                return self.send_json(400, {"error": "Price must be a valid number."})
            if not name or not category or not description or price <= 0:
                return self.send_json(400, {"error": "Complete all product fields and enter a positive price."})
            conn = get_db()
            cur = conn.execute(
                "INSERT INTO products(name,price,category,description,icon) VALUES(?,?,?,?,?)",
                (name, price, category, description, icon)
            )
            conn.commit()
            new_id = cur.lastrowid
            conn.close()
            return self.send_json(201, {"id": new_id})

        if path == "/api/change-password":
            if not user or not user["is_admin"]:
                return self.send_json(403, {"error": "Admin access only."})
            password = str(body.get("password", ""))
            if len(password) < 6:
                return self.send_json(400, {"error": "Password must be at least 6 characters."})
            conn = get_db()
            conn.execute(
                "UPDATE users SET password_hash=? WHERE id=?",
                (hash_password(password), user["id"])
            )
            conn.commit()
            conn.close()
            return self.send_json(200, {"message": "Password changed."})

        if path == "/api/orders":
            if not user:
                return self.send_json(401, {"error": "Login required."})
            items = body.get("items", [])
            if not isinstance(items, list):
                return self.send_json(400, {"error": "Items must be a list."})
            conn = get_db()
            try:
                for item in items:
                    product_id = int(item["id"])
                    quantity = int(item["qty"])
                    if quantity < 1:
                        raise ValueError
                    conn.execute(
                        "INSERT INTO orders(user_id,product_id,quantity) VALUES(?,?,?)",
                        (user["id"], product_id, quantity)
                    )
                conn.commit()
            except (KeyError, TypeError, ValueError, sqlite3.IntegrityError):
                conn.rollback()
                conn.close()
                return self.send_json(400, {"error": "Invalid order items."})
            conn.close()
            return self.send_json(201, {"message": "Order saved."})

        return self.send_json(404, {"error": "Not found"})

    def do_DELETE(self):
        path = urlparse(self.path).path
        if path.startswith("/api/products/"):
            user = auth_user(self)
            if not user or not user["is_admin"]:
                return self.send_json(403, {"error": "Admin access only."})
            try:
                product_id = int(path.rsplit("/", 1)[1])
            except ValueError:
                return self.send_json(400, {"error": "Invalid product id."})
            conn = get_db()
            conn.execute("DELETE FROM products WHERE id=?", (product_id,))
            conn.commit()
            conn.close()
            return self.send_json(200, {"message": "Product deleted."})
        return self.send_json(404, {"error": "Not found"})


if __name__ == "__main__":
    os.chdir(BASE)
    init_db()
    print(f"VESTA shop running at http://127.0.0.1:{PORT}")
    ThreadingHTTPServer((HOST, PORT), ShopHandler).serve_forever()
