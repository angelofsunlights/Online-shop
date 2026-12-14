from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
import sqlite3
import json
import hashlib
import secrets
from pathlib import Path

BASE = Path(__file__).parent
DB = BASE / "shop.db"
TOKENS = {}

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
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
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        products = [
            ("Oversize Hoodie",4500,"Clothing","Heavy cotton hoodie with a relaxed fit.","👕"),
            ("Classic T-Shirt",1800,"Clothing","Everyday basic T-shirt.","👚"),
            ("Wide Leg Jeans",5200,"Clothing","Wide-leg denim for casual looks.","👖"),
            ("Bomber Jacket",7900,"Clothing","Versatile street-style bomber.","🧥"),
            ("White Sneakers",8500,"Shoes","Clean everyday sneakers.","👟"),
            ("Street Sneakers",9200,"Shoes","Chunky sneakers for daily outfits.","👟"),
            ("Leather Bag",6800,"Bags","Compact bag for everyday essentials.","👜"),
            ("Mini Shoulder Bag",4200,"Bags","Small shoulder bag with a clean shape.","👜"),
            ("Classic Belt",2500,"Belts","Simple belt for everyday outfits.","〰️"),
            ("Metal Buckle Belt",3200,"Belts","Statement belt with a metal buckle.","〰️"),
            ("Baseball Cap",1900,"Accessories","Minimal baseball cap.","🧢"),
            ("Classic Watch",5900,"Accessories","Simple everyday watch.","⌚"),
            ("Sunglasses",2800,"Accessories","Modern sunglasses.","🕶️"),
            ("Beanie",1600,"Accessories","Warm beanie for cooler days.","🧶"),
            ("Cargo Pants",6100,"Clothing","Cargo trousers with functional pockets.","👖"),
            ("Long Coat",12500,"Clothing","Long coat for the cold season.","🧥")
        ]
        conn.executemany("INSERT INTO products(name,price,category,description,icon) VALUES(?,?,?,?,?)", products)
    admin = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()
    if not admin:
        conn.execute("INSERT INTO users(username,password_hash,is_admin) VALUES(?,?,1)",
                     ("admin", hash_password("admin123")))
    conn.commit()
    conn.close()

def product_dict(row):
    return dict(row)

def json_body(handler):
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length)
    return json.loads(raw.decode("utf-8") or "{}")

def auth_user(handler):
    auth = handler.headers.get("Authorization","")
    if not auth.startswith("Bearer "):
        return None
    return TOKENS.get(auth[7:])

class ShopHandler(SimpleHTTPRequestHandler):
    def send_json(self, status, data):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/products":
            conn = get_db()
            rows = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
            conn.close()
            return self.send_json(200, [product_dict(r) for r in rows])
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = json_body(self)
        except Exception:
            return self.send_json(400, {"error":"Invalid JSON"})

        if path == "/api/register":
            username = str(body.get("username","")).strip()
            password = str(body.get("password",""))
            if len(username) < 3 or len(password) < 4:
                return self.send_json(400, {"error":"Username must be 3+ characters and password 4+ characters."})
            conn = get_db()
            try:
                conn.execute("INSERT INTO users(username,password_hash,is_admin) VALUES(?,?,0)",
                             (username,hash_password(password)))
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                return self.send_json(409, {"error":"That username already exists."})
            conn.close()
            return self.send_json(201, {"message":"Account created."})

        if path == "/api/login":
            username = str(body.get("username","")).strip()
            password = str(body.get("password",""))
            conn = get_db()
            row = conn.execute("SELECT * FROM users WHERE username=? AND password_hash=?",
                               (username,hash_password(password))).fetchone()
            conn.close()
            if not row:
                return self.send_json(401, {"error":"Invalid username or password."})
            token = secrets.token_hex(24)
            user = dict(row)
            TOKENS[token] = {"id":user["id"],"username":user["username"],"is_admin":bool(user["is_admin"])}
            return self.send_json(200, {"token":token, "username":user["username"], "is_admin":bool(user["is_admin"])})

        user = auth_user(self)
        if path == "/api/products":
            if not user or not user["is_admin"]:
                return self.send_json(403, {"error":"Admin access only."})
            name = str(body.get("name","")).strip()
            category = str(body.get("category","")).strip()
            description = str(body.get("description","")).strip()
            icon = str(body.get("icon","🛍️")).strip() or "🛍️"
            price = int(body.get("price",0))
            if not name or not category or not description or price <= 0:
                return self.send_json(400, {"error":"Complete all product fields."})
            conn = get_db()
            cur = conn.execute("INSERT INTO products(name,price,category,description,icon) VALUES(?,?,?,?,?)",
                               (name,price,category,description,icon))
            conn.commit()
            new_id = cur.lastrowid
            conn.close()
            return self.send_json(201, {"id":new_id})

        if path == "/api/change-password":
            if not user or not user["is_admin"]:
                return self.send_json(403, {"error":"Admin access only."})
            password = str(body.get("password",""))
            if len(password) < 4:
                return self.send_json(400, {"error":"Password must be at least 4 characters."})
            conn=get_db()
            conn.execute("UPDATE users SET password_hash=? WHERE id=?", (hash_password(password),user["id"]))
            conn.commit();conn.close()
            return self.send_json(200, {"message":"Password changed."})

        if path == "/api/orders":
            if not user:
                return self.send_json(401, {"error":"Login required."})
            items = body.get("items",[])
            conn=get_db()
            for item in items:
                conn.execute("INSERT INTO orders(user_id,product_id,quantity) VALUES(?,?,?)",
                             (user["id"],int(item["id"]),int(item["qty"])))
            conn.commit();conn.close()
            return self.send_json(201, {"message":"Order saved."})

        return self.send_json(404, {"error":"Not found"})

    def do_DELETE(self):
        path = urlparse(self.path).path
        if path.startswith("/api/products/"):
            user = auth_user(self)
            if not user or not user["is_admin"]:
                return self.send_json(403, {"error":"Admin access only."})
            try:
                product_id = int(path.rsplit("/",1)[1])
            except ValueError:
                return self.send_json(400, {"error":"Invalid product id."})
            conn=get_db()
            conn.execute("DELETE FROM products WHERE id=?",(product_id,))
            conn.commit();conn.close()
            return self.send_json(200, {"message":"Product deleted."})
        return self.send_json(404, {"error":"Not found"})

if __name__ == "__main__":
    init_db()
    print("VESTA shop running at http://localhost:8000")
    ThreadingHTTPServer(("localhost",8000),ShopHandler).serve_forever()
