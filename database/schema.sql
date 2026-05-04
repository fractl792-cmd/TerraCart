-- ═══════════════════════════════════════════════════════
--  TerraCart  ·  Database Schema
-- ═══════════════════════════════════════════════════════
CREATE DATABASE IF NOT EXISTS terracart_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE terracart_db;

-- ── Users ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(120)        NOT NULL,
    email         VARCHAR(180)        NOT NULL UNIQUE,
    phone         VARCHAR(20),
    password_hash VARCHAR(255)        NOT NULL,
    role          ENUM('user','admin') DEFAULT 'user',
    eco_points    INT                 DEFAULT 0,
    is_active     TINYINT(1)          DEFAULT 1,
    created_at    DATETIME            DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME            DEFAULT CURRENT_TIMESTAMP
                                      ON UPDATE CURRENT_TIMESTAMP
);

-- ── Addresses ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS addresses (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NOT NULL,
    label       VARCHAR(30)  DEFAULT 'Home',
    recipient   VARCHAR(120) NOT NULL,
    phone       VARCHAR(20)  NOT NULL,
    address_line VARCHAR(255) NOT NULL,
    city        VARCHAR(80)  NOT NULL,
    state       VARCHAR(80),
    zip_code    VARCHAR(20),
    country     VARCHAR(80)  DEFAULT 'Bangladesh',
    is_default  TINYINT(1)   DEFAULT 0,
    created_at  DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ── Products ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS products (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(200)  NOT NULL,
    description   TEXT,
    price         DECIMAL(12,2) NOT NULL,
    stock         INT           DEFAULT 0,
    category      VARCHAR(80),
    image_url     VARCHAR(500),
    is_repairable TINYINT(1)   DEFAULT 0,
    is_recyclable TINYINT(1)   DEFAULT 0,
    eco_rating    TINYINT      DEFAULT 0   COMMENT '0-5 star eco rating',
    is_active     TINYINT(1)   DEFAULT 1,
    created_at    DATETIME      DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME      DEFAULT CURRENT_TIMESTAMP
                                ON UPDATE CURRENT_TIMESTAMP
);

-- ── Orders ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT            NOT NULL,
    address_id     INT            NOT NULL,
    order_type     ENUM('purchase','repair','recycle','donate')
                                  DEFAULT 'purchase',
    total_amount   DECIMAL(12,2)  DEFAULT 0,
    status         ENUM('Pending','Accepted','Processing',
                        'Shipped','Delivered','Cancelled')
                                  DEFAULT 'Pending',
    payment_method VARCHAR(50)    DEFAULT 'Cash on Delivery',
    note           TEXT,
    created_at     DATETIME       DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME       DEFAULT CURRENT_TIMESTAMP
                                  ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id),
    FOREIGN KEY (address_id) REFERENCES addresses(id)
);

-- ── Order Items ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS order_items (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    order_id    INT            NOT NULL,
    product_id  INT            NOT NULL,
    quantity    INT            DEFAULT 1,
    unit_price  DECIMAL(12,2)  NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- ── Product Lifecycle ────────────────────────────────────
CREATE TABLE IF NOT EXISTS product_lifecycle (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  INT         NOT NULL,
    order_id    INT,
    user_id     INT,
    status      ENUM('New','In Use','Repairing',
                     'Reused','Recycled','Disposed')
                            DEFAULT 'New',
    note        TEXT,
    changed_at  DATETIME    DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (order_id)   REFERENCES orders(id),
    FOREIGN KEY (user_id)    REFERENCES users(id)
);

-- ── Eco Rewards Log ──────────────────────────────────────
CREATE TABLE IF NOT EXISTS eco_rewards (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT         NOT NULL,
    action      VARCHAR(80) NOT NULL,
    points      INT         DEFAULT 0,
    order_id    INT,
    description TEXT,
    created_at  DATETIME    DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)  REFERENCES users(id),
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- ── User Reviews ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reviews (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT         NOT NULL,
    product_id  INT,
    rating      TINYINT     NOT NULL DEFAULT 0,
    comment     TEXT,
    created_at  DATETIME    DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- ── Cart ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS cart (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    product_id  INT NOT NULL,
    quantity    INT DEFAULT 1,
    added_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)   REFERENCES users(id)   ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_cart (user_id, product_id)
);

-- ── Wishlist ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS wishlist (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    product_id  INT NOT NULL,
    added_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY uniq_wish (user_id, product_id)
);

-- Default admin account (password: admin123)
INSERT IGNORE INTO users (full_name, email, password_hash, role)
VALUES (
    'TerraCart Admin',
    'admin@terracart.com',
    '$2b$12$U6brOWvoI.MUViHKfZOsmO9p4m/vK7v6ad0s6fqatG/pCcJ3owO1C',
    'admin'
);
