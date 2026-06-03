import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "database.db")


# --------------------------------------------------
# Database Connection
# --------------------------------------------------

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# --------------------------------------------------
# User Models
# --------------------------------------------------

def create_user(username, email, password, phone=None, address=None):
    """
    Create a new user account.
    Password is stored as a secure hash.
    """
    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute("""
            INSERT INTO users (username, email, password, phone, address, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (username, email, hashed_password, phone, address, created_at))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_user_by_username(username):
    conn = get_connection()
    user = conn.execute("""
        SELECT * FROM users
        WHERE username = ?
    """, (username,)).fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    conn = get_connection()
    user = conn.execute("""
        SELECT * FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()
    conn.close()
    return user


def get_all_users():
    conn = get_connection()
    users = conn.execute("""
        SELECT id, username, email, phone, address, role, vip_points, vip_tier, is_active, created_at
        FROM users
        ORDER BY created_at DESC
    """).fetchall()
    conn.close()
    return users


def get_total_drinks():
    conn = get_connection()
    result = conn.execute("""
        SELECT COUNT(*) AS count
        FROM drinks
    """).fetchone()
    conn.close()
    return result["count"] if result["count"] is not None else 0


def get_pending_orders_count():
    conn = get_connection()
    result = conn.execute("""
        SELECT COUNT(*) AS count
        FROM orders
        WHERE status = 'Pending'
    """).fetchone()
    conn.close()
    return result["count"] if result["count"] is not None else 0


def get_user_count():
    conn = get_connection()
    result = conn.execute("""
        SELECT COUNT(*) AS count
        FROM users
        WHERE COALESCE(role, 'customer') = 'customer'
        AND COALESCE(is_admin, 0) = 0
    """).fetchone()
    conn.close()
    return result["count"] if result["count"] is not None else 0


def get_todays_sales():
    conn = get_connection()
    result = conn.execute("""
        SELECT SUM(final_price) AS revenue
        FROM orders
        WHERE DATE(created_at) = DATE('now', 'localtime')
    """).fetchone()
    conn.close()
    return round(result["revenue"], 2) if result["revenue"] is not None else 0


def get_todays_sales_quantity():
    conn = get_connection()
    result = conn.execute("""
        SELECT SUM(order_items.quantity) AS quantity
        FROM order_items
        JOIN orders ON order_items.order_id = orders.id
        WHERE DATE(orders.created_at) = DATE('now', 'localtime')
    """).fetchone()
    conn.close()
    return result["quantity"] if result["quantity"] is not None else 0


def get_open_tickets_count():
    conn = get_connection()
    result = conn.execute("""
        SELECT COUNT(*) AS count
        FROM tickets
        WHERE status = 'Open'
    """).fetchone()
    conn.close()
    return result["count"] if result["count"] is not None else 0


def toggle_user_active(user_id):
    conn = get_connection()
    conn.execute("""
        UPDATE users
        SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END
        WHERE id = ?
    """, (user_id,))
    conn.commit()
    conn.close()


def verify_user(username, password):
    """
    Check username and password during login.
    """
    user = get_user_by_username(username)

    if user and check_password_hash(user["password"], password):
        if user["is_active"] == 0:
            return None
        return user

    return None


def update_user(user_id, username, email, phone=None, address=None):
    """
    Update the user's profile information.
    Returns True on success, False if username/email already exists.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE users
            SET username = ?, email = ?, phone = ?, address = ?
            WHERE id = ?
        """, (username, email, phone, address, user_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def update_user_by_admin(user_id, username, email, phone=None, address=None, role='customer', vip_points=0, vip_tier='Bronze', is_active=1):
    """
    Update user information by admin.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE users
            SET username = ?, email = ?, phone = ?, address = ?, role = ?, vip_points = ?, vip_tier = ?, is_active = ?
            WHERE id = ?
        """, (username, email, phone, address, role, vip_points, vip_tier, is_active, user_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()
        

def create_user_by_admin(username, email, phone, address, role, vip_points, vip_tier, is_active, password):
    from werkzeug.security import generate_password_hash
    from datetime import datetime
    import sqlite3

    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute("""
            INSERT INTO users
            (username, email, phone, address, role, vip_points, vip_tier, is_active, password, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            username,
            email,
            phone,
            address,
            role,
            vip_points,
            vip_tier,
            is_active,
            hashed_password,
            created_at
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        conn.rollback()
        return False

    finally:
        conn.close()


def toggle_user_active(user_id):
    """
    Toggle a user's active status.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END
        WHERE id = ?
    """, (user_id,))

    conn.commit()
    conn.close()
    return True


def change_user_password(user_id, current_password, new_password):
    """
    Change a user's password after verifying the current password.
    Returns True if changed successfully, False otherwise.
    """
    user = get_user_by_id(user_id)
    if not user or not check_password_hash(user["password"], current_password):
        return False

    conn = get_connection()
    cursor = conn.cursor()
    new_hashed_password = generate_password_hash(new_password)

    cursor.execute("""
        UPDATE users
        SET password = ?
        WHERE id = ?
    """, (new_hashed_password, user_id))
    conn.commit()
    conn.close()
    return True


# --------------------------------------------------
# Category Models
# --------------------------------------------------

def get_all_categories():
    conn = get_connection()
    categories = conn.execute("""
        SELECT * FROM drink_categories
        ORDER BY name
    """).fetchall()
    conn.close()
    return categories


def get_category_by_id(category_id):
    conn = get_connection()
    category = conn.execute("""
        SELECT * FROM drink_categories
        WHERE id = ?
    """, (category_id,)).fetchone()
    conn.close()
    return category


# --------------------------------------------------
# Drink Models
# --------------------------------------------------

def get_all_drinks():
    conn = get_connection()
    drinks = conn.execute("""
        SELECT drinks.*, drink_categories.name AS category_name
        FROM drinks
        LEFT JOIN drink_categories
        ON drinks.category_id = drink_categories.id
        WHERE drinks.is_available = 1
        ORDER BY drinks.name
    """).fetchall()
    conn.close()
    return drinks


def get_drinks_by_category(category_id):
    conn = get_connection()
    drinks = conn.execute("""
        SELECT drinks.*, drink_categories.name AS category_name
        FROM drinks
        LEFT JOIN drink_categories
        ON drinks.category_id = drink_categories.id
        WHERE drinks.category_id = ?
        AND drinks.is_available = 1
        ORDER BY drinks.name
    """, (category_id,)).fetchall()
    conn.close()
    return drinks


def get_drink_by_id(drink_id):
    conn = get_connection()
    drink = conn.execute("""
        SELECT drinks.*, drink_categories.name AS category_name
        FROM drinks
        LEFT JOIN drink_categories
        ON drinks.category_id = drink_categories.id
        WHERE drinks.id = ?
    """, (drink_id,)).fetchone()
    conn.close()
    return drink


def get_all_drinks_admin():
    conn = get_connection()
    drinks = conn.execute("""
        SELECT drinks.*, drink_categories.name AS category_name
        FROM drinks
        LEFT JOIN drink_categories
        ON drinks.category_id = drink_categories.id
        ORDER BY drinks.name
    """).fetchall()
    conn.close()
    return drinks


def create_drink(category_id, name, description, price, image_url, is_available):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO drinks (category_id, name, description, price, image_url, is_available)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (category_id, name, description, price, image_url, is_available))
    conn.commit()
    conn.close()
    return cursor.lastrowid


def update_drink(drink_id, category_id, name, description, price, image_url, is_available):
    conn = get_connection()
    conn.execute("""
        UPDATE drinks
        SET category_id = ?, name = ?, description = ?, price = ?, image_url = ?, is_available = ?
        WHERE id = ?
    """, (category_id, name, description, price, image_url, is_available, drink_id))
    conn.commit()
    conn.close()


def toggle_drink_availability(drink_id):
    conn = get_connection()
    conn.execute("""
        UPDATE drinks
        SET is_available = CASE WHEN is_available = 1 THEN 0 ELSE 1 END
        WHERE id = ?
    """, (drink_id,))
    conn.commit()
    conn.close()


def search_drinks(keyword):
    conn = get_connection()
    drinks = conn.execute("""
        SELECT drinks.*, drink_categories.name AS category_name
        FROM drinks
        LEFT JOIN drink_categories
        ON drinks.category_id = drink_categories.id
        WHERE drinks.name LIKE ?
        OR drinks.description LIKE ?
        ORDER BY drinks.name
    """, (f"%{keyword}%", f"%{keyword}%")).fetchall()
    conn.close()
    return drinks


# --------------------------------------------------
# Drink Option Models
# --------------------------------------------------

def get_options_by_drink(drink_id):
    conn = get_connection()
    options = conn.execute("""
        SELECT * FROM drink_options
        WHERE drink_id = ?
        ORDER BY option_type, option_name
    """, (drink_id,)).fetchall()
    conn.close()
    return options


def create_drink_option(drink_id, option_name, option_type, extra_price=0):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO drink_options (drink_id, option_name, option_type, extra_price)
        VALUES (?, ?, ?, ?)
    """, (drink_id, option_name, option_type, extra_price))
    conn.commit()
    conn.close()


def update_drink_option(option_id, option_name, extra_price=0):
    conn = get_connection()
    conn.execute("""
        UPDATE drink_options
        SET option_name = ?, extra_price = ?
        WHERE id = ?
    """, (option_name, extra_price, option_id))
    conn.commit()
    conn.close()


def delete_drink_option(option_id):
    conn = get_connection()
    conn.execute("""
        DELETE FROM drink_options
        WHERE id = ?
    """, (option_id,))
    conn.commit()
    conn.close()


def delete_drink(drink_id):
    """
    Delete a drink and its related options. Also attempts to remove stored image file under static/images.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # fetch image url to delete file if present
    row = cursor.execute("SELECT image_url FROM drinks WHERE id = ?", (drink_id,)).fetchone()
    image_url = row[0] if row else None

    # delete associated options first
    cursor.execute("DELETE FROM drink_options WHERE drink_id = ?", (drink_id,))

    # delete the drink record
    cursor.execute("DELETE FROM drinks WHERE id = ?", (drink_id,))
    conn.commit()
    conn.close()

    # attempt to remove image file from disk (best-effort)
    if image_url:
        try:
            from pathlib import Path
            base = Path(BASE_DIR) / 'static'
            # image_url expected like 'images/xxx.png' or similar
            img_path = base / image_url
            if img_path.exists() and img_path.is_file():
                img_path.unlink()
        except Exception:
            pass


# --------------------------------------------------
# Cart Models
# --------------------------------------------------

def add_to_cart(user_id, drink_id, quantity, selected_options=""):
    """
    Add drink to user's cart.
    selected_options is stored as text, e.g.
    'Less Sugar, No Ice, Pearls'
    """
    conn = get_connection()
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    existing_item = cursor.execute("""
        SELECT * FROM cart_items
        WHERE user_id = ?
        AND drink_id = ?
        AND selected_options = ?
    """, (user_id, drink_id, selected_options)).fetchone()

    if existing_item:
        new_quantity = existing_item["quantity"] + quantity
        cursor.execute("""
            UPDATE cart_items
            SET quantity = ?
            WHERE id = ?
        """, (new_quantity, existing_item["id"]))
    else:
        cursor.execute("""
            INSERT INTO cart_items
            (user_id, drink_id, quantity, selected_options, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, drink_id, quantity, selected_options, created_at))

    conn.commit()
    conn.close()


def get_cart_items(user_id):
    conn = get_connection()
    cart_items = conn.execute("""
        SELECT 
            cart_items.id AS cart_item_id,
            cart_items.user_id,
            cart_items.drink_id,
            cart_items.quantity,
            cart_items.selected_options,
            drinks.name,
            drinks.price,
            drinks.image_url,
            drinks.description,
            (cart_items.quantity * drinks.price) AS subtotal
        FROM cart_items
        JOIN drinks
        ON cart_items.drink_id = drinks.id
        WHERE cart_items.user_id = ?
        ORDER BY cart_items.created_at DESC
    """, (user_id,)).fetchall()
    conn.close()
    return cart_items


def update_cart_item(cart_item_id, quantity, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    if quantity <= 0:
        cursor.execute("""
            DELETE FROM cart_items
            WHERE id = ?
            AND user_id = ?
        """, (cart_item_id, user_id))
    else:
        cursor.execute("""
            UPDATE cart_items
            SET quantity = ?
            WHERE id = ?
            AND user_id = ?
        """, (quantity, cart_item_id, user_id))

    conn.commit()
    conn.close()


def remove_cart_item(cart_item_id, user_id):
    conn = get_connection()
    conn.execute("""
        DELETE FROM cart_items
        WHERE id = ?
        AND user_id = ?
    """, (cart_item_id, user_id))
    conn.commit()
    conn.close()


def clear_cart(user_id):
    conn = get_connection()
    conn.execute("""
        DELETE FROM cart_items
        WHERE user_id = ?
    """, (user_id,))
    conn.commit()
    conn.close()


def get_cart_total(user_id):
    conn = get_connection()
    result = conn.execute("""
        SELECT SUM(cart_items.quantity * drinks.price) AS total
        FROM cart_items
        JOIN drinks
        ON cart_items.drink_id = drinks.id
        WHERE cart_items.user_id = ?
    """, (user_id,)).fetchone()
    conn.close()

    if result["total"] is None:
        return 0

    return round(result["total"], 2)


def get_cart_count(user_id):
    conn = get_connection()
    result = conn.execute("""
        SELECT SUM(quantity) AS count
        FROM cart_items
        WHERE user_id = ?
    """, (user_id,)).fetchone()
    conn.close()

    if result["count"] is None:
        return 0

    return result["count"]


# --------------------------------------------------
# Order and Checkout Models
# --------------------------------------------------

def calculate_vip_tier(points):
    if points >= 600:
        return "Platinum"
    elif points >= 300:
        return "Gold"
    elif points >= 100:
        return "Silver"
    return "Bronze"


def tier_rank(tier):
    ranks = {
        "Bronze": 1,
        "Silver": 2,
        "Gold": 3,
        "Platinum": 4
    }
    return ranks.get(tier, 1)


def user_can_use_offer(user_tier, required_tier):
    return tier_rank(user_tier) >= tier_rank(required_tier)


def get_active_offers_for_user(user_id):
    conn = get_connection()

    user = conn.execute("""
        SELECT vip_tier
        FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()

    if not user:
        conn.close()
        return []

    user_tier = user["vip_tier"] or "Bronze"

    offers = conn.execute("""
        SELECT *
        FROM special_offers
        WHERE is_active = 1
        ORDER BY discount_value DESC
    """).fetchall()

    conn.close()

    available_offers = [
        offer for offer in offers
        if user_can_use_offer(user_tier, offer["required_tier"])
    ]

    return available_offers


def get_offer_by_code(code):
    conn = get_connection()

    offer = conn.execute("""
        SELECT *
        FROM special_offers
        WHERE UPPER(code) = ?
        AND is_active = 1
    """, (code.upper(),)).fetchone()

    conn.close()
    return offer


def calculate_discount(total, offer):
    if not offer:
        return 0

    if offer["discount_type"] == "percentage":
        discount = total * (offer["discount_value"] / 100)
    elif offer["discount_type"] == "fixed":
        discount = offer["discount_value"]
    else:
        discount = 0

    return round(min(discount, total), 2)


def add_vip_points(user_id, points):
    conn = get_connection()
    conn.execute("""
        UPDATE users
        SET vip_points = COALESCE(vip_points, 0) + ?
        WHERE id = ?
    """, (points, user_id))
    conn.commit()
    conn.close()


def update_vip_tier(user_id):
    conn = get_connection()
    user = conn.execute("""
        SELECT vip_points
        FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()

    if not user:
        conn.close()
        return

    points = user["vip_points"] or 0
    tier = calculate_vip_tier(points)

    conn.execute("""
        UPDATE users
        SET vip_tier = ?
        WHERE id = ?
    """, (tier, user_id))
    conn.commit()
    conn.close()


def get_vip_progress(user_id):
    conn = get_connection()

    user = conn.execute("""
        SELECT vip_points, vip_tier
        FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()

    conn.close()

    if not user:
        return None

    points = user["vip_points"] or 0
    tier = calculate_vip_tier(points)

    if points < 100:
        next_tier = "Silver"
        next_points = 100
    elif points < 300:
        next_tier = "Gold"
        next_points = 300
    elif points < 600:
        next_tier = "Platinum"
        next_points = 600
    else:
        next_tier = "Maximum Tier"
        next_points = points

    progress = 100 if next_points == 0 else min(round((points / next_points) * 100), 100)
    remaining = max(next_points - points, 0)

    return {
        "points": points,
        "tier": tier,
        "next_tier": next_tier,
        "next_points": next_points,
        "progress": progress,
        "remaining": remaining
    }


def create_order_from_cart(
    user_id,
    payment_method="Pay at collection",
    discount_amount=0,
    final_price=None,
    offer_code=None
):
    """
    Convert user's cart into an order.
    Creates:
    - orders row
    - order_items rows
    - payments row
    - clears cart after successful checkout
    - awards VIP points
    """
    conn = get_connection()
    cursor = conn.cursor()

    cart_items = cursor.execute("""
        SELECT 
            cart_items.drink_id,
            cart_items.quantity,
            cart_items.selected_options,
            drinks.name,
            drinks.price
        FROM cart_items
        JOIN drinks
        ON cart_items.drink_id = drinks.id
        WHERE cart_items.user_id = ?
    """, (user_id,)).fetchall()

    if not cart_items:
        conn.close()
        return None

    total_price = sum(item["quantity"] * item["price"] for item in cart_items)
    total_price = round(total_price, 2)
    if final_price is None:
        final_price = total_price

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute("""
            INSERT INTO orders
            (user_id, status, total_price, discount_amount, final_price, offer_code, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            "Pending",
            total_price,
            discount_amount,
            final_price,
            offer_code,
            created_at
        ))

        order_id = cursor.lastrowid

        for item in cart_items:
            subtotal = round(item["quantity"] * item["price"], 2)

            cursor.execute("""
                INSERT INTO order_items
                (order_id, drink_id, drink_name, quantity, unit_price, selected_options, subtotal)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                item["drink_id"],
                item["name"],
                item["quantity"],
                item["price"],
                item["selected_options"],
                subtotal
            ))

        cursor.execute("""
            INSERT INTO payments
            (order_id, payment_method, payment_status, paid_at)
            VALUES (?, ?, ?, ?)
        """, (
            order_id,
            payment_method,
            "Pending",
            None
        ))

        cursor.execute("""
            DELETE FROM cart_items
            WHERE user_id = ?
        """, (user_id,))

        earned_points = int(final_price * 10)
        cursor.execute("""
            UPDATE users
            SET vip_points = COALESCE(vip_points, 0) + ?
            WHERE id = ?
        """, (earned_points, user_id))

        user = cursor.execute("""
            SELECT vip_points
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        new_points = user["vip_points"] or 0
        new_tier = calculate_vip_tier(new_points)
        cursor.execute("""
            UPDATE users
            SET vip_tier = ?
            WHERE id = ?
        """, (new_tier, user_id))

        conn.commit()
        return order_id

    except Exception:
        conn.rollback()
        return None

    finally:
        conn.close()


def get_orders_by_user(user_id):
    conn = get_connection()
    orders = conn.execute("""
        SELECT * FROM orders
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,)).fetchall()
    conn.close()
    return orders


def get_all_orders():
    conn = get_connection()
    orders = conn.execute("""
        SELECT orders.*, users.username
        FROM orders
        JOIN users ON orders.user_id = users.id
        ORDER BY orders.created_at DESC
    """).fetchall()
    conn.close()
    return orders


def get_order_by_id(order_id, user_id=None):
    conn = get_connection()

    if user_id:
        order = conn.execute("""
            SELECT * FROM orders
            WHERE id = ?
            AND user_id = ?
        """, (order_id, user_id)).fetchone()
    else:
        order = conn.execute("""
            SELECT * FROM orders
            WHERE id = ?
        """, (order_id,)).fetchone()

    conn.close()
    return order


def get_order_items(order_id):
    conn = get_connection()
    items = conn.execute("""
        SELECT * FROM order_items
        WHERE order_id = ?
    """, (order_id,)).fetchall()
    conn.close()
    return items


def get_order_payment(order_id):
    conn = get_connection()
    payment = conn.execute("""
        SELECT * FROM payments
        WHERE order_id = ?
    """, (order_id,)).fetchone()
    conn.close()
    return payment


def create_user_note(user_id, title, content):
    conn = get_connection()
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO user_notes (user_id, title, content, created_at)
        VALUES (?, ?, ?, ?)
    """, (user_id, title, content, created_at))
    conn.commit()
    conn.close()
    return cursor.lastrowid


def get_user_notes(user_id):
    conn = get_connection()
    notes = conn.execute("""
        SELECT * FROM user_notes
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,)).fetchall()
    conn.close()
    return notes


def update_order_status(order_id, status):
    conn = get_connection()
    conn.execute("""
        UPDATE orders
        SET status = ?
        WHERE id = ?
    """, (status, order_id))
    conn.commit()
    conn.close()


# --------------------------------------------------
# Payment Models
# --------------------------------------------------

def mark_payment_as_paid(order_id):
    conn = get_connection()
    paid_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn.execute("""
        UPDATE payments
        SET payment_status = ?,
            paid_at = ?
        WHERE order_id = ?
    """, ("Paid", paid_at, order_id))

    conn.commit()
    conn.close()


# --------------------------------------------------
# Review Models
# --------------------------------------------------

def create_review(user_id, drink_id, rating, comment):
    conn = get_connection()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn.execute("""
        INSERT INTO reviews
        (user_id, drink_id, rating, comment, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, drink_id, rating, comment, created_at))

    conn.commit()
    conn.close()


def get_reviews_by_drink(drink_id):
    conn = get_connection()
    reviews = conn.execute("""
        SELECT 
            reviews.*,
            users.username
        FROM reviews
        JOIN users
        ON reviews.user_id = users.id
        WHERE reviews.drink_id = ?
        ORDER BY reviews.created_at DESC
    """, (drink_id,)).fetchall()
    conn.close()
    return reviews


def get_average_rating(drink_id):
    conn = get_connection()
    result = conn.execute("""
        SELECT AVG(rating) AS average_rating
        FROM reviews
        WHERE drink_id = ?
    """, (drink_id,)).fetchone()
    conn.close()

    if result["average_rating"] is None:
        return None

    return round(result["average_rating"], 1)