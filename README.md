# VESTA -- My Online Shop

**Student code:** Kanybekova Nurperi\
**My shop sells:** Clothing, shoes and accessories

VESTA is a Grade 10 ENG school project. It is a fashion shop with a
modern frontend, a Python backend (`server.py`) and an SQLite database.
Instead of using static HTML for backend logic, all server operations
run through `server.py`. The project uses **16 of my own product
records** and includes registration/login (adding new users), a shopping
cart and an admin dashboard where the admin can add, edit and delete
products.

------------------------------------------------------------------------

## 1. My files

  --------------------------------------------------------------------------------
  File                             Part                    What it does
  -------------------------------- ----------------------- -----------------------
  `index.html`                     Frontend                Main shop page,
                                                           catalog, categories,
                                                           cart and admin
                                                           interface

  `css/style.css`                  Frontend                Website layout, colors,
                                                           product cards and
                                                           responsive design

  `js/shop-api.js`                 Frontend                Sends requests from the
                                                           frontend to `server.py`
                                                           (Python API)

  `register.html`                  Frontend                Separate user
                                                           registration page

  `server.py`                      Backend                 Main backend file (used
                                                           instead of HTML for
                                                           backend logic): runs
                                                           the web server, API
                                                           routes, user
                                                           registration/login
                                                           (adding users), and
                                                           admin actions to add,
                                                           edit and delete
                                                           products

  `database.sql`                   Database                Creates the SQLite
                                                           tables and inserts my
                                                           VESTA products

  `shop.db`                        Database                SQLite database used by
                                                           `server.py`

  `images/diagram-5-table.png`     Documentation           Frontend → Backend →
                                                           SQLite architecture
                                                           diagram

  `images/database-5-tables.png`   Documentation           Five-table database
                                                           diagram
  --------------------------------------------------------------------------------

------------------------------------------------------------------------

## 2. Diagram

The project has three main parts: **Frontend, Python Backend (`server.py`)
and SQLite Database**. The frontend sends requests to `server.py`, which
handles all backend logic instead of HTML. `server.py` processes the
request and sends SQL queries to the SQLite database. SQLite returns
rows, and `server.py` sends the response back to the frontend.

[VESTA architecture diagram](images/diagram.png)

### My diagram in words

The user interacts with `index.html` and `register.html`.
`js/shop-api.js` sends requests to `server.py`. The Python backend in
`server.py` reads or changes data in the SQLite database (including
adding users and adding, editing or deleting products) and then returns
the result to the frontend.


------------------------------------------------------------------------

## 3. Database --- 5 tables

For the updated version of my shop database, I use **5 connected
tables**:

1.  `users`
2.  `categories`
3.  `products`
4.  `orders`
5.  `order_items`

The database diagram is stored in the `images` folder so that GitHub can
display it directly in this README.

[VESTA five-table database diagram](images/database.png)


### 1. Users

The `users` table stores registered accounts.

``` text
Table users {
  id integer [primary key]
  username text
  password_hash text
  is_admin integer
}
```

### 2. Categories

The `categories` table stores the product categories used by the shop.

``` text
Table categories {
  id integer [primary key]
  name text
  description text
}
```

### 3. Products

The `products` table stores my VESTA products.

``` text
Table products {
  id integer [primary key]
  name text
  price integer
  category_id integer [ref: > categories.id]
  description text
  icon text
}
```

My own product columns include `category_id`, `description` and `icon`.

### 4. Orders

The `orders` table stores a customer's order.

``` text
Table orders {
  id integer [primary key]
  user_id integer [ref: > users.id]
  order_date text
  status text
  total integer
}
```

### 5. Order items

The `order_items` table stores the individual products inside an order.

``` text
Table order_items {
  id integer [primary key]
  order_id integer [ref: > orders.id]
  product_id integer [ref: > products.id]
  quantity integer
  price integer
}
```

### What does each table store?

-   **`users`** --- registered customers and administrators.
-   **`categories`** --- groups such as clothing, shoes and accessories.
-   **`products`** --- the products sold by VESTA.
-   **`orders`** --- information about each customer's order.
-   **`order_items`** --- the products and quantities included in each
    order.

### What is a primary key?

A primary key is a column that identifies a row in a table. For example,
`users.id` identifies one user, while `products.id` identifies one
product.

### How are the tables connected?

`products.category_id` connects products to `categories.id`.
`orders.user_id` connects an order to a user. `order_items.order_id`
connects products in an order to `orders.id`, and
`order_items.product_id` connects each order item to `products.id`.

SQLite's official documentation describes primary keys and foreign-key
constraints as part of table definitions and relationships.

------------------------------------------------------------------------

## Backend (`server.py`)

I used **`server.py`** (Python) for the backend instead of HTML. HTML files (`index.html`, `register.html`) are only used for the frontend interface that the user sees, while `server.py` runs the web server, handles all logic, and connects to the SQLite database (`shop.db`).

### What `server.py` does

* **Runs the web server and API routes:** Receives requests from `js/shop-api.js`, processes them, and sends JSON responses back to the frontend.
* **User registration and login (adding users):** Handles the `/api/register` and login routes, checks user data, hashes passwords before saving them, and adds new users to the `users` table in SQLite.
* **Admin product management:** Allows the admin to **add, edit, and delete** products directly in the `products` table.
* **Database connection:** Sends SQL queries to `shop.db` to read products, manage users, update inventory, and save customer orders.
* **Security and validation:** Verifies login credentials and checks admin permissions before allowing changes to products or the admin password.

### How it works in the project

1. The user clicks a button on `index.html` or `register.html`.
2. `js/shop-api.js` sends a request to `server.py`.
3. `server.py` runs the required SQL query on `shop.db`.
4. `server.py` returns the result (success, error, or data) back to the frontend.

## 4. SQL queries

  ---------------------------------------------------------------------------------------------------------------------------------
  Task                                SQL query
  ----------------------------------- ---------------------------------------------------------------------------------------------
  Show all products                   `SELECT * FROM products;`

  Show products cheaper than 5000     `SELECT * FROM products WHERE price < 5000;`

  Show products from cheap to         `SELECT * FROM products ORDER BY price ASC;`
  expensive                           

  Add a new user                      `INSERT INTO users (username, password_hash, is_admin) VALUES ('newuser', 'HASH_HERE', 0);`

  Show all orders of user 1           `SELECT * FROM orders WHERE user_id = 1;`
  ---------------------------------------------------------------------------------------------------------------------------------

The first four queries cover the required basic SQL tasks. The last
query shows how the `orders` table can be filtered for one user.

------------------------------------------------------------------------

## 5. In my words

### 1. What does the frontend of my shop do?

The frontend is the part the customer sees and uses. In my project it
shows the VESTA homepage, categories, product cards, search, sorting,
the shopping cart, login and registration. It also contains an admin
dashboard for product management (add, edit and delete).

### 2. What does the backend of my shop do?

The backend is the Python program in `server.py` (I used `server.py`,
not HTML, for the backend). It receives requests from the frontend,
checks login information, adds new user accounts, reads products from
SQLite, lets the admin add, edit and delete products, and saves order
information.

### 3. Why does my shop need a database?

The database stores important shop information in structured tables.
`server.py` can read and change users, categories, products and orders
instead of keeping everything only inside HTML.

### 4. What happens when a user clicks "Register"?

First, the registration page collects the username and password. Then
`register.html` sends the information to `/api/register` through
`shop-api.js`. `server.py` checks the values and adds the new user to
the `users` table. The password is stored as a hash, and `server.py`
returns a success or error message.

### 5. What was the most difficult part? How did I solve it?

The most difficult part was connecting the visual shop to a real SQLite
database. I solved this by separating the project into frontend files,
`shop-api.js`, `server.py` (for the backend logic instead of HTML) and
the database. I then tested the API routes in `server.py` for products,
adding users/registration, login and admin actions (add, edit and delete
products).

------------------------------------------------------------------------

## How to run

1.  Open Terminal in the project folder.
2.  Run:

``` bash
python3 server.py
```

3.  Open `http://localhost:8000` in a browser.

### Demo admin account

-   **Username:** `admin`
-   **Initial password:** `admin123`

After logging in as admin, the dashboard allows me to add, edit and
delete products, as well as change the admin password.

------------------------------------------------------------------------

## Extra feature

My extra feature is the **shopping cart + admin product management +
adding users**. Customers can register new user accounts and change
quantities in the cart, while the admin (powered by `server.py`) can
add, edit and delete products and change the admin password. The shop
also has category filters, search and sorting.

------------------------------------------------------------------------

