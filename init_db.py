import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "database.db")


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # -----------------------------
    # Users
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            password TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            role TEXT DEFAULT 'customer',
            vip_points INTEGER DEFAULT 0,
            vip_tier TEXT DEFAULT 'Bronze',
            is_active INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        )
    """)

    # If the users table already exists, ensure new columns exist.
    cursor.execute("PRAGMA table_info(users)")
    existing_columns = [row[1] for row in cursor.fetchall()]
    new_columns = [
        ("phone", "TEXT"),
        ("address", "TEXT"),
        ("role", "TEXT DEFAULT 'customer'"),
        ("vip_points", "INTEGER DEFAULT 0"),
        ("vip_tier", "TEXT DEFAULT 'Bronze'"),
        ("is_active", "INTEGER DEFAULT 1")
    ]
    for col_name, col_def in new_columns:
        if col_name not in existing_columns:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")

    # -----------------------------
    # Drink Categories
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drink_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)

    # -----------------------------
    # Drinks
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drinks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image_url TEXT,
            is_available INTEGER DEFAULT 1,
            FOREIGN KEY (category_id) REFERENCES drink_categories (id)
        )
    """)

    # -----------------------------
    # Drink Options (customisation)
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drink_options (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drink_id INTEGER,
            option_name TEXT NOT NULL,
            option_type TEXT NOT NULL,
            extra_price REAL DEFAULT 0,
            FOREIGN KEY (drink_id) REFERENCES drinks (id)
        )
    """)

    # -----------------------------
    # Cart Items (persistent cart)
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            drink_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            selected_options TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (drink_id) REFERENCES drinks (id)
        )
    """)

    # -----------------------------
    # Orders
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            total_price REAL NOT NULL,
            discount_amount REAL DEFAULT 0,
            final_price REAL,
            offer_code TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    cursor.execute("PRAGMA table_info(orders)")
    existing_order_columns = [row[1] for row in cursor.fetchall()]
    order_columns_to_add = [
        ("discount_amount", "REAL DEFAULT 0"),
        ("final_price", "REAL"),
        ("offer_code", "TEXT")
    ]
    for col_name, col_def in order_columns_to_add:
        if col_name not in existing_order_columns:
            cursor.execute(f"ALTER TABLE orders ADD COLUMN {col_name} {col_def}")

    # -----------------------------
    # Special Offers
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS special_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            code TEXT UNIQUE NOT NULL,
            discount_type TEXT NOT NULL,
            discount_value REAL NOT NULL,
            required_tier TEXT NOT NULL DEFAULT 'Bronze',
            is_active INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM special_offers")
    if cursor.fetchone()[0] == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.executemany("""
            INSERT INTO special_offers
            (title, description, code, discount_type, discount_value, required_tier, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                "Welcome Offer",
                "Bronze members get 5% off any order.",
                "BRONZE5",
                "percentage",
                5,
                "Bronze",
                1,
                now
            ),
            (
                "Silver Sip Deal",
                "Silver members get 10% off any order.",
                "SILVER10",
                "percentage",
                10,
                "Silver",
                1,
                now
            ),
            (
                "Gold Boba Reward",
                "Gold members get £2 off their order.",
                "GOLD2",
                "fixed",
                2.00,
                "Gold",
                1,
                now
            ),
            (
                "Platinum Premium Reward",
                "Platinum members get 20% off any order.",
                "PLATINUM20",
                "percentage",
                20,
                "Platinum",
                1,
                now
            )
        ])

    # -----------------------------
    # Order Items
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            drink_id INTEGER NOT NULL,
            drink_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            selected_options TEXT,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (drink_id) REFERENCES drinks (id)
        )
    """)

    # -----------------------------
    # Payments (simulated)
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            paid_at TEXT,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        )
    """)

    # -----------------------------
    # Support Tickets
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL,
            updated_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # -----------------------------
    # Reviews (optional enhancement)
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            drink_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (drink_id) REFERENCES drinks (id)
        )
    """)

    # -----------------------------
    # User Notes (personalized records)
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # -----------------------------
    # Seed Initial Data
    # -----------------------------
    cursor.execute("SELECT COUNT(*) FROM drink_categories")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO drink_categories (name, description)
            VALUES (?, ?)
        """, [
            ("Milk Tea", "Classic milk-based bubble teas"),
            ("Fruit Tea", "Refreshing fruit teas"),
            ("Specials", "House special drinks")
        ])

    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
    if cursor.fetchone()[0] == 0:
        admin_password_value = os.getenv("ADMIN_PASSWORD", "admin123")
        admin_password = generate_password_hash(admin_password_value)
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            cursor.execute("""
                INSERT INTO users (username, email, password, phone, address, role, vip_points, vip_tier, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                "admin",
                "admin@example.com",
                admin_password,
                "+44 123 456 7890",
                "Warwick University, Coventry CV4 7AL, UK",
                "admin",
                0,
                "Bronze",
                1,
                created_at
            ))
        except sqlite3.IntegrityError:
            pass

    cursor.execute("SELECT COUNT(*) FROM drinks")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO drinks (category_id, name, description, price, image_url)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (1, "Classic Milk Tea", "Black tea with milk and pearls", 3.50, "images/Taro Milk Tea.png"),
            (1, "Taro Milk Tea", "Sweet taro flavour with milk", 3.80, "images/Taro Milk Tea.png"),
            (2, "Mango Fruit Tea", "Mango tea with real fruit", 3.60, "images/Mango Fruit Tea.png"),
            (3, "Brown Sugar Boba", "Brown sugar syrup with milk", 4.20, "images/brown_sugar.png")
        ])

    cursor.execute("SELECT COUNT(*) FROM drink_options")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO drink_options (drink_id, option_name, option_type, extra_price)
            VALUES (?, ?, ?, ?)
        """, [
            # Drink 1: Classic Milk Tea
            (1, "Zero Sugar", "sugar", 0),
            (1, "Less Sugar", "sugar", 0),
            (1, "Half Sugar", "sugar", 0),
            (1, "Regular Sugar", "sugar", 0),
            (1, "Extra Sugar", "sugar", 0),
            (1, "Ice Free", "ice", 0),
            (1, "Less Ice", "ice", 0),
            (1, "Half Ice", "ice", 0),
            (1, "Regular Ice", "ice", 0),
            (1, "Extra Ice", "ice", 0),
            (1, "Hot", "ice", 0),
            (1, "Pearls", "topping", 0.50),

            # Drink 2: Taro Milk Tea
            (2, "Zero Sugar", "sugar", 0),
            (2, "Less Sugar", "sugar", 0),
            (2, "Half Sugar", "sugar", 0),
            (2, "Regular Sugar", "sugar", 0),
            (2, "Extra Sugar", "sugar", 0),
            (2, "Ice Free", "ice", 0),
            (2, "Less Ice", "ice", 0),
            (2, "Half Ice", "ice", 0),
            (2, "Regular Ice", "ice", 0),
            (2, "Extra Ice", "ice", 0),
            (2, "Hot", "ice", 0),
            (2, "Large Size", "size", 0.80),

            # Drink 3: Mango Fruit Tea
            (3, "Zero Sugar", "sugar", 0),
            (3, "Less Sugar", "sugar", 0),
            (3, "Half Sugar", "sugar", 0),
            (3, "Regular Sugar", "sugar", 0),
            (3, "Extra Sugar", "sugar", 0),
            (3, "Ice Free", "ice", 0),
            (3, "Less Ice", "ice", 0),
            (3, "Half Ice", "ice", 0),
            (3, "Regular Ice", "ice", 0),
            (3, "Extra Ice", "ice", 0),
            (3, "Hot", "ice", 0),

            # Drink 4: Brown Sugar Boba
            (4, "Zero Sugar", "sugar", 0),
            (4, "Less Sugar", "sugar", 0),
            (4, "Half Sugar", "sugar", 0),
            (4, "Regular Sugar", "sugar", 0),
            (4, "Extra Sugar", "sugar", 0),
            (4, "Ice Free", "ice", 0),
            (4, "Less Ice", "ice", 0),
            (4, "Half Ice", "ice", 0),
            (4, "Regular Ice", "ice", 0),
            (4, "Extra Ice", "ice", 0),
            (4, "Hot", "ice", 0),
        ])

    conn.commit()
    conn.close()
    print("✅ Database initialised successfully")


if __name__ == "__main__":
    init_db()
