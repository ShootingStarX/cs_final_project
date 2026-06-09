# database.py — one Database class that handles all data storage and retrieval
import aiosqlite
import config

class Database:

    def __init__(self):
        # Path to the SQLite database file
        self.db_name = config.DB_NAME

    async def connect(self):
        # Create all tables if they don't exist yet
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id TEXT UNIQUE,
                    language TEXT DEFAULT 'uz',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS cafes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name_uz TEXT,
                    name_ru TEXT,
                    address TEXT,
                    lat REAL,
                    lng REAL,
                    rating REAL DEFAULT 0,
                    review_count INTEGER DEFAULT 0,
                    table_count INTEGER DEFAULT 0,
                    telegram_group_id TEXT,
                    is_partner INTEGER DEFAULT 0,
                    is_active INTEGER DEFAULT 1
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS tables (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cafe_id INTEGER,
                    table_number INTEGER,
                    capacity INTEGER,
                    status TEXT DEFAULT 'available',
                    booked_until TIMESTAMP,
                    FOREIGN KEY (cafe_id) REFERENCES cafes(id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS menu_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cafe_id INTEGER,
                    name_uz TEXT,
                    name_ru TEXT,
                    category TEXT,
                    price INTEGER,
                    is_available INTEGER DEFAULT 1,
                    FOREIGN KEY (cafe_id) REFERENCES cafes(id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    cafe_id INTEGER,
                    table_id INTEGER,
                    status TEXT DEFAULT 'pending',
                    total_price INTEGER DEFAULT 0,
                    deposit_amount INTEGER DEFAULT 0,
                    booking_fee INTEGER DEFAULT 0,
                    eta_minutes INTEGER DEFAULT 0,
                    order_number TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (cafe_id) REFERENCES cafes(id),
                    FOREIGN KEY (table_id) REFERENCES tables(id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER,
                    menu_item_id INTEGER,
                    quantity INTEGER DEFAULT 1,
                    price INTEGER,
                    FOREIGN KEY (order_id) REFERENCES orders(id),
                    FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS ratings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    cafe_id INTEGER,
                    order_id INTEGER,
                    score INTEGER,
                    comment TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (cafe_id) REFERENCES cafes(id),
                    FOREIGN KEY (order_id) REFERENCES orders(id)
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS commissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER,
                    amount INTEGER,
                    is_partner INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (order_id) REFERENCES orders(id)
                )
            """)
            await db.commit()

    # --- USER METHODS ---

    async def get_or_create_user(self, chat_id):
        # Returns existing user or creates a new one
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM users WHERE chat_id = ?", (str(chat_id),)
            )
            user = await cursor.fetchone()
            if not user:
                await db.execute(
                    "INSERT INTO users (chat_id) VALUES (?)", (str(chat_id),)
                )
                await db.commit()
                cursor = await db.execute(
                    "SELECT * FROM users WHERE chat_id = ?", (str(chat_id),)
                )
                user = await cursor.fetchone()
            return dict(user)

    async def set_user_language(self, chat_id, language):
        # Saves chosen language (uz or ru) for a user
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE users SET language = ? WHERE chat_id = ?",
                (language, str(chat_id))
            )
            await db.commit()

    async def get_user_language(self, chat_id):
        # Returns the saved language for a user, defaults to uz
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "SELECT language FROM users WHERE chat_id = ?", (str(chat_id),)
            )
            row = await cursor.fetchone()
            return row[0] if row else 'uz'

    # --- CAFE METHODS ---

    async def get_all_cafes(self):
        # Returns all active cafes
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM cafes WHERE is_active = 1"
            )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def get_cafe_by_id(self, cafe_id):
        # Returns a single cafe by its ID
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM cafes WHERE id = ?", (cafe_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_available_tables(self, cafe_id):
        # Returns tables that are currently available in a cafe
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM tables WHERE cafe_id = ? AND status = 'available'",
                (cafe_id,)
            )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def get_all_tables(self, cafe_id):
        # Returns all tables for a cafe including reserved ones
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM tables WHERE cafe_id = ?", (cafe_id,)
            )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def update_table_status(self, table_id, status, booked_until=None):
        # Updates the status of a specific table
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE tables SET status = ?, booked_until = ? WHERE id = ?",
                (status, booked_until, table_id)
            )
            await db.commit()

    # --- MENU METHODS ---

    async def get_menu(self, cafe_id):
        # Returns all available menu items for a cafe
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM menu_items WHERE cafe_id = ? AND is_available = 1",
                (cafe_id,)
            )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def get_menu_item(self, item_id):
        # Returns a single menu item by its ID
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM menu_items WHERE id = ?", (item_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def search_menu_by_budget(self, cafe_id, budget, food_type=None):
        # Returns menu items within budget, optionally filtered by food type
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            if food_type:
                cursor = await db.execute(
                    """SELECT * FROM menu_items
                       WHERE cafe_id = ? AND price <= ? AND is_available = 1
                       AND (name_uz LIKE ? OR name_ru LIKE ? OR category LIKE ?)""",
                    (cafe_id, budget, f'%{food_type}%', f'%{food_type}%', f'%{food_type}%')
                )
            else:
                cursor = await db.execute(
                    "SELECT * FROM menu_items WHERE cafe_id = ? AND price <= ? AND is_available = 1",
                    (cafe_id, budget)
                )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    # --- ORDER METHODS ---

    async def create_order(self, user_id, cafe_id, order_number):
        # Creates a new empty order and returns its ID
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                """INSERT INTO orders (user_id, cafe_id, order_number, status)
                   VALUES (?, ?, ?, 'pending')""",
                (user_id, cafe_id, order_number)
            )
            await db.commit()
            return cursor.lastrowid

    async def add_order_item(self, order_id, menu_item_id, quantity, price):
        # Adds a menu item to an existing order
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "INSERT INTO order_items (order_id, menu_item_id, quantity, price) VALUES (?, ?, ?, ?)",
                (order_id, menu_item_id, quantity, price)
            )
            await db.commit()

    async def update_order(self, order_id, **kwargs):
        # Updates any fields on an order dynamically
        async with aiosqlite.connect(self.db_name) as db:
            for key, value in kwargs.items():
                await db.execute(
                    f"UPDATE orders SET {key} = ? WHERE id = ?", (value, order_id)
                )
            await db.commit()

    async def get_order(self, order_id):
        # Returns a single order by ID
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM orders WHERE id = ?", (order_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_order_items(self, order_id):
        # Returns all items in an order with their menu details
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """SELECT oi.*, mi.name_uz, mi.name_ru
                   FROM order_items oi
                   JOIN menu_items mi ON oi.menu_item_id = mi.id
                   WHERE oi.order_id = ?""",
                (order_id,)
            )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    # --- RATING METHODS ---

    async def save_rating(self, user_id, cafe_id, order_id, score, comment):
        # Saves a customer rating and updates the cafe's average score
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "INSERT INTO ratings (user_id, cafe_id, order_id, score, comment) VALUES (?, ?, ?, ?, ?)",
                (user_id, cafe_id, order_id, score, comment)
            )
            # Recalculate and update cafe average rating
            cursor = await db.execute(
                "SELECT AVG(score), COUNT(*) FROM ratings WHERE cafe_id = ?", (cafe_id,)
            )
            avg, count = await cursor.fetchone()
            await db.execute(
                "UPDATE cafes SET rating = ?, review_count = ? WHERE id = ?",
                (round(avg, 1), count, cafe_id)
            )
            await db.commit()

    # --- COMMISSION METHODS ---

    async def log_commission(self, order_id, amount, is_partner):
        # Logs platform commission earned from a completed order
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "INSERT INTO commissions (order_id, amount, is_partner) VALUES (?, ?, ?)",
                (order_id, amount, is_partner)
            )
            await db.commit()

    # --- ADMIN METHODS ---

    async def get_all_users(self):
        # Returns all registered users (used for broadcast messages)
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM users")
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def get_stats(self):
        # Returns today's order count, revenue, and total users
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM orders WHERE DATE(created_at) = DATE('now')"
            )
            orders_today = (await cursor.fetchone())[0]
            cursor = await db.execute(
                "SELECT SUM(total_price) FROM orders WHERE DATE(created_at) = DATE('now') AND status = 'completed'"
            )
            revenue_today = (await cursor.fetchone())[0] or 0
            cursor = await db.execute("SELECT COUNT(*) FROM users")
            total_users = (await cursor.fetchone())[0]
            return {
                'orders_today': orders_today,
                'revenue_today': revenue_today,
                'total_users': total_users
            }
    async def get_or_create_user_by_id(self, user_id):
        # Returns user record by internal DB id (used by restaurant side)
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_cafe_by_group_id(self, telegram_group_id):
        # Returns cafe that matches a given Telegram group chat ID
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM cafes WHERE telegram_group_id = ?",
                (str(telegram_group_id),)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def update_menu_item_price(self, cafe_id, item_name, new_price):
        # Updates price of a menu item matched by name (case-insensitive)
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                """UPDATE menu_items SET price = ?
                   WHERE cafe_id = ? AND (LOWER(name_uz) = ? OR LOWER(name_ru) = ?)""",
                (new_price, cafe_id, item_name.lower(), item_name.lower())
            )
            await db.commit()
            return cursor.rowcount > 0

    async def add_menu_item(self, cafe_id, name_uz, name_ru, category, price):
        # Adds a brand new item to a cafe's menu
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                """INSERT INTO menu_items (cafe_id, name_uz, name_ru, category, price, is_available)
                   VALUES (?, ?, ?, ?, ?, 1)""",
                (cafe_id, name_uz, name_ru, category, price)
            )
            await db.commit()

    async def remove_menu_item(self, cafe_id, item_name):
        # Marks a menu item as unavailable (soft delete)
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                """UPDATE menu_items SET is_available = 0
                   WHERE cafe_id = ? AND (LOWER(name_uz) = ? OR LOWER(name_ru) = ?)""",
                (cafe_id, item_name.lower(), item_name.lower())
            )
            await db.commit()
            return cursor.rowcount > 0
