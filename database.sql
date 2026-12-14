-- VESTA My Online Shop database
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price INTEGER NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    icon TEXT NOT NULL
);

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO products(id,name,price,category,description,icon) VALUES
(1,'Oversize Hoodie',4500,'Clothing','Heavy cotton hoodie with a relaxed fit.','👕'),
(2,'Classic T-Shirt',1800,'Clothing','Everyday basic T-shirt.','👚'),
(3,'Wide Leg Jeans',5200,'Clothing','Wide-leg denim for casual looks.','👖'),
(4,'Bomber Jacket',7900,'Clothing','Versatile street-style bomber.','🧥'),
(5,'White Sneakers',8500,'Shoes','Clean everyday sneakers.','👟'),
(6,'Street Sneakers',9200,'Shoes','Chunky sneakers for daily outfits.','👟'),
(7,'Leather Bag',6800,'Bags','Compact bag for everyday essentials.','👜'),
(8,'Mini Shoulder Bag',4200,'Bags','Small shoulder bag with a clean shape.','👜'),
(9,'Classic Belt',2500,'Belts','Simple belt for everyday outfits.','〰️'),
(10,'Metal Buckle Belt',3200,'Belts','Statement belt with a metal buckle.','〰️'),
(11,'Baseball Cap',1900,'Accessories','Minimal baseball cap.','🧢'),
(12,'Classic Watch',5900,'Accessories','Simple everyday watch.','⌚'),
(13,'Sunglasses',2800,'Accessories','Modern sunglasses.','🕶️'),
(14,'Beanie',1600,'Accessories','Warm beanie for cooler days.','🧶'),
(15,'Cargo Pants',6100,'Clothing','Cargo trousers with functional pockets.','👖'),
(16,'Long Coat',12500,'Clothing','Long coat for the cold season.','🧥');

-- Demo admin:
-- username: admin
-- password: admin123
INSERT INTO users(id,username,password_hash,is_admin)
VALUES(1,'admin','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9',1);
