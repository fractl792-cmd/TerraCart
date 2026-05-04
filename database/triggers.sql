USE terracart_db;
DELIMITER $$

-- ── After order accepted → set lifecycle "In Use" ────────
CREATE TRIGGER IF NOT EXISTS trg_order_accepted
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    IF NEW.status = 'Accepted' AND OLD.status != 'Accepted' THEN
        INSERT INTO product_lifecycle (product_id, order_id, user_id, status, note)
        SELECT oi.product_id, NEW.id, NEW.user_id, 'In Use',
               'Order accepted — product now In Use'
        FROM order_items oi WHERE oi.order_id = NEW.id;
    END IF;
END$$

-- ── After repair order delivered → set lifecycle "Repairing" then "Reused" ──
CREATE TRIGGER IF NOT EXISTS trg_repair_delivered
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    IF NEW.status = 'Delivered' AND NEW.order_type = 'repair' THEN
        INSERT INTO product_lifecycle (product_id, order_id, user_id, status, note)
        SELECT oi.product_id, NEW.id, NEW.user_id, 'Reused',
               'Repair completed — product Reused'
        FROM order_items oi WHERE oi.order_id = NEW.id;

        -- Award eco-points
        INSERT INTO eco_rewards (user_id, action, points, order_id, description)
        VALUES (NEW.user_id, 'repair', 50, NEW.id, 'Eco-points for repair action');

        UPDATE users SET eco_points = eco_points + 50 WHERE id = NEW.user_id;
    END IF;
END$$

-- ── After recycle order delivered → Recycled lifecycle ───
CREATE TRIGGER IF NOT EXISTS trg_recycle_delivered
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    IF NEW.status = 'Delivered' AND NEW.order_type = 'recycle' THEN
        INSERT INTO product_lifecycle (product_id, order_id, user_id, status, note)
        SELECT oi.product_id, NEW.id, NEW.user_id, 'Recycled',
               'Product successfully recycled'
        FROM order_items oi WHERE oi.order_id = NEW.id;

        INSERT INTO eco_rewards (user_id, action, points, order_id, description)
        VALUES (NEW.user_id, 'recycle', 80, NEW.id, 'Eco-points for recycling');

        UPDATE users SET eco_points = eco_points + 80 WHERE id = NEW.user_id;
    END IF;
END$$

-- ── After donate order delivered → Recycled lifecycle ────
CREATE TRIGGER IF NOT EXISTS trg_donate_delivered
AFTER UPDATE ON orders
FOR EACH ROW
BEGIN
    IF NEW.status = 'Delivered' AND NEW.order_type = 'donate' THEN
        INSERT INTO eco_rewards (user_id, action, points, order_id, description)
        VALUES (NEW.user_id, 'donate', 100, NEW.id, 'Eco-points for donation');

        UPDATE users SET eco_points = eco_points + 100 WHERE id = NEW.user_id;
    END IF;
END$$

DELIMITER ;
