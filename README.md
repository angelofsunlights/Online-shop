# VESTA – My Online Shop

**Student code:** Kanybekova Nurperi  
**My shop sells:** Clothing, shoes and accessories

VESTA is a school project for Grade 10 ENG. It is a fashion shop with a modern frontend, a Python backend and an SQLite database. The project uses 16 of my own product records, registration/login, a shopping cart and an admin dashboard.

---

## 1. My files

| File | Part | What it does |
|---|---|---|
| `index.html` | Frontend | Main shop page, catalog, categories, cart and admin interface |
| `css/style.css` | Frontend | All website layout, colors, cards and responsive design |
| `js/shop-api.js` | Frontend | Sends requests from the frontend to the Python API |
| `register.html` | Frontend | Separate user registration page |
| `server.py` | Backend | Runs the web server, API routes, login, registration and product management |
| `database.sql` | Database | Creates the 3 tables and inserts my VESTA products |
| `shop.db` | Database | SQLite database created when the server starts |
| `images/diagram.png` | Documentation | Frontend → Backend → Database diagram |
| `images/database.png` | Documentation | Database tables and relationships |

---

## 2. Diagram

The diagram shows three parts: Frontend, Backend and Database. The frontend sends requests to `server.py`; the backend makes SQL queries to `shop.db`, receives rows and sends the response back to the frontend.

**My diagram in words:**  
The user works with the frontend in `index.html` and `register.html`. The frontend calls the Python backend through `js/shop-api.js`; the backend reads or changes data in the SQLite database and returns the result.

![Diagram](images/diagram.png)

---

## 3. Database

I designed three tables in the style required by the task:

```text
Table products {
  id integer [primary key]
  name text
  price integer
  category text
  description text
  icon text
}

Table users {
  id integer [primary key]
  username text
  password_hash text
  is_admin integer
}

Table orders {
  id integer [primary key]
  user_id integer [ref: > users.id]
  product_id integer [ref: > products.id]
  quantity integer
}
```

I added two own columns to `products`: `category`, `description` and `icon` (more than the required one).

### What does each table store?

`products` stores the shop's products, including names, prices, categories and descriptions.

`users` stores registered accounts. It also stores whether an account is an administrator.

`orders` stores who bought a product and how many. It connects a user to a product.

![Database diagram](images/database.png)

### What is a primary key?

A primary key is a unique value for each row in a table. For example, `products.id` identifies one specific product and `users.id` identifies one specific user.

### How does the table orders connect users and products?

`orders.user_id` points to `users.id`, while `orders.product_id` points to `products.id`. This means one order row can say which user bought which product and the value in `quantity` tells how many were bought.

---

## 4. SQL queries

| Task | SQL query |
|---|---|
| Show all products | `SELECT * FROM products;` |
| Show products cheaper than 5000 | `SELECT * FROM products WHERE price < 5000;` |
| Show products from cheap to expensive | `SELECT * FROM products ORDER BY price ASC;` |
| Add a new user | `INSERT INTO users (username, password_hash, is_admin) VALUES ('newuser', 'HASH_HERE', 0);` |
| Show all orders of user 1 | `SELECT * FROM orders WHERE user_id = 1;` |

The four required queries are the first four tasks that match the rubric. The last query is also included because the template asks for the orders of user 1.

---

## 5. In my words

### 1. What does the frontend of my shop do?

The frontend is the part the customer sees. In my project it shows the VESTA homepage, categories, product cards, search, sorting, the shopping cart, login and the registration page. It also has an admin dashboard for adding and deleting products.

### 2. What does the backend of my shop do?

The backend is the Python program in `server.py`. It receives requests from the frontend, checks login information, creates accounts, reads products from SQLite, adds or deletes products for the admin and saves demo orders.

### 3. Why does my shop need a database?

The database keeps the important shop information in structured tables. Instead of putting every product and user only inside HTML, the backend can read and change the data in `products`, `users` and `orders`.

### 4. What happens when a user clicks "Register"?

First, the registration page collects the username and password. Then `register.html` sends them to `/api/register` through `shop-api.js`. The backend checks the values and saves the new user in the `users` table. The password is stored as a hash, and the backend returns a success or error message.

### 5. What was the most difficult part? How did I solve it?

The most difficult part was connecting the visual shop to a real database instead of keeping everything only in one HTML file. I solved it by separating the project into frontend files, `shop-api.js`, `server.py` and `shop.db`. Then I tested the API routes for products, registration, login and the admin actions.

---

## How to run

1. Open Terminal in the project folder.
2. Run:

```bash
python3 server.py
```

3. Open `http://localhost:8000` in a browser.

### Demo admin account

- Username: `admin`
- Initial password: `admin123`

After logging in as admin, the dashboard lets me change the admin password.

---

## Extra feature

My extra feature is the **shopping cart + admin product management**. Customers can change quantities in the cart, and the admin can add/delete products and change the admin password. The page also has category filters, search and sorting.

---

## GitHub commits

For the GitHub part I will use at least 5 clear commits, for example:

1. `Create shop frontend`
2. `Add responsive fashion design`
3. `Add Python API and SQLite database`
4. `Add registration, login and admin dashboard`
5. `Complete README and project diagrams`

