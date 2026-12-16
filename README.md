# VESTA -- My Online Shop

**Student code:** Kanybekova Nurperi\
**My shop sells:** Clothing, shoes and accessories

VESTA is a Grade 10 ENG school project. It is a fashion shop with a
modern frontend, a Python backend and an SQLite database. The project
uses **16 of my own product records** and includes registration/login, a
shopping cart and an admin dashboard.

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
                                                           frontend to the Python
                                                           API

  `register.html`                  Frontend                Separate user
                                                           registration page

  `server.py`                      Backend                 Runs the web server,
                                                           API routes,
                                                           registration, login and
                                                           product management

  `database.sql`                   Database                Creates the SQLite
                                                           tables and inserts my
                                                           VESTA products

  `shop.db`                        Database                SQLite database used by
                                                           the server

  `images/diagram-5-table.png`     Documentation           Frontend → Backend →
                                                           SQLite architecture
                                                           diagram

  `images/database-5-tables.png`   Documentation           Five-table database
                                                           diagram
  --------------------------------------------------------------------------------

------------------------------------------------------------------------

## 2. Diagram

The project has three main parts: **Frontend, Python Backend and SQLite
Database**. The frontend sends requests to `server.py`. The backend
processes the request and sends SQL queries to the SQLite database.
SQLite returns rows, and the backend sends the response back to the
frontend.

![VESTA architecture diagram](images/diagram-5-table.png)

### My diagram in words

The user interacts with `index.html` and `register.html`.
`js/shop-api.js` sends requests to `server.py`. The Python backend reads
or changes data in the SQLite database and then returns the result to
the frontend.

### SQLite official documentation

-   [SQLite official website](https://sqlite.org/)
-   [SQLite official documentation](https://www.sqlite.org/docs.html)
-   [SQLite CREATE TABLE
    documentation](https://www.sqlite.org/lang_createtable.html)
-   [SQLite Foreign Key
    documentation](https://www.sqlite.org/foreignkeys.html)
-   [SQLite Schema Table
    documentation](https://sqlite.org/schematab.html)

These are official SQLite pages. SQLite documentation explains that
`CREATE TABLE` defines table names, columns, types, primary keys and
constraints, while foreign keys are used to enforce relationships
between tables.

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

![VESTA five-table database diagram](images/database-5-tables.png)

### Links to each table

-   [Users table](#users)
-   [Categories table](#categories)
-   [Products table](#products)
-   [Orders table](#orders)
-   [Order items table](#order-items)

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
dashboard for product management.

### 2. What does the backend of my shop do?

The backend is the Python program in `server.py`. It receives requests
from the frontend, checks login information, creates accounts, reads
products from SQLite, manages products for the admin and saves order
information.

### 3. Why does my shop need a database?

The database stores important shop information in structured tables. The
backend can read and change users, categories, products and orders
instead of keeping everything only inside HTML.

### 4. What happens when a user clicks "Register"?

First, the registration page collects the username and password. Then
`register.html` sends the information to `/api/register` through
`shop-api.js`. The backend checks the values and saves the new user in
the `users` table. The password is stored as a hash, and the backend
returns a success or error message.

### 5. What was the most difficult part? How did I solve it?

The most difficult part was connecting the visual shop to a real SQLite
database. I solved this by separating the project into frontend files,
`shop-api.js`, `server.py` and the database. I then tested the API
routes for products, registration, login and admin actions.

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

After logging in as admin, the dashboard allows me to change the admin
password.

------------------------------------------------------------------------

## Extra feature

My extra feature is the **shopping cart + admin product management**.
Customers can change quantities in the cart, while the admin can
add/delete products and change the admin password. The shop also has
category filters, search and sorting.

------------------------------------------------------------------------

## GitHub commits

I will use at least 5 clear commits:

1.  `Create shop frontend`
2.  `Add responsive fashion design`
3.  `Add Python API and SQLite database`
4.  `Add registration, login and admin dashboard`
5.  `Complete README and project diagrams`
