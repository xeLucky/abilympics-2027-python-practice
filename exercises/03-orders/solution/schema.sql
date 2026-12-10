CREATE DATABASE IF NOT EXISTS practice_orders CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE practice_orders;

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(60) NOT NULL UNIQUE,
    unit_price INT NOT NULL CHECK (unit_price BETWEEN 0 AND 1000000),
    stock INT NOT NULL CHECK (stock >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS customer_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    customer VARCHAR(60) NOT NULL CHECK (CHAR_LENGTH(TRIM(customer)) > 0),
    quantity INT NOT NULL CHECK (quantity BETWEEN 1 AND 9999),
    unit_price INT NOT NULL DEFAULT 0 CHECK (unit_price BETWEEN 0 AND 1000000),
    FOREIGN KEY (product_id) REFERENCES products (id)
) ENGINE=InnoDB;

DELIMITER //
CREATE TRIGGER IF NOT EXISTS take_stock_on_order
BEFORE INSERT ON customer_orders FOR EACH ROW
BEGIN
    DECLARE current_price INT;
    -- A conditional UPDATE checks and reserves stock in one statement.
    UPDATE products
    SET stock = stock - NEW.quantity
    WHERE id = NEW.product_id AND stock >= NEW.quantity;
    IF ROW_COUNT() = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'INSUFFICIENT_STOCK';
    END IF;
    SELECT unit_price INTO current_price FROM products WHERE id = NEW.product_id;
    SET NEW.unit_price = current_price;
END//

CREATE TRIGGER IF NOT EXISTS adjust_stock_on_order
BEFORE UPDATE ON customer_orders FOR EACH ROW
BEGIN
    DECLARE delta INT;
    IF NEW.product_id <> OLD.product_id OR NEW.unit_price <> OLD.unit_price THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'ORDER_PRODUCT_OR_PRICE_LOCKED';
    END IF;
    SET delta = NEW.quantity - OLD.quantity;
    IF delta <> 0 THEN
        UPDATE products SET stock = stock - delta
        WHERE id = OLD.product_id AND stock >= delta;
        IF ROW_COUNT() = 0 THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'INSUFFICIENT_STOCK';
        END IF;
    END IF;
END//

CREATE TRIGGER IF NOT EXISTS restore_stock_on_cancel
AFTER DELETE ON customer_orders FOR EACH ROW
BEGIN
    UPDATE products SET stock = stock + OLD.quantity WHERE id = OLD.product_id;
END//
DELIMITER ;
