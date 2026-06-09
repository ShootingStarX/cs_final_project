# data/seed.py — full demo data with all food categories
import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import aiosqlite
import config

async def seed():
    # First create all tables via Database class
    from database import Database
    db_instance = Database()
    await db_instance.connect()

    async with aiosqlite.connect(config.DB_NAME) as db:

        cursor = await db.execute("SELECT COUNT(*) FROM cafes")
        count = (await cursor.fetchone())[0]
        if count > 0:
            print("Already seeded. Skipping.")
            return

        print("Seeding database...")

        # ─────────────────────────────────────────
        # CAFE 1 — Choyxona Bahor (Partner)
        # Traditional Uzbek food + salads + drinks
        # ─────────────────────────────────────────
        await db.execute("""
            INSERT INTO cafes (name_uz, name_ru, address, lat, lng,
                rating, review_count, table_count,
                telegram_group_id, is_partner, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Choyxona Bahor", "Чойхона Бахор",
            "Chilonzor tumani, Bunyodkor ko'chasi 12",
            41.2995, 69.2401,
            4.7, 143, 6, None, 1, 1
        ))
        cafe1_id = (await db.execute("SELECT last_insert_rowid()")).lastrowid

        cafe1_menu = [
            # Birinchi taom (Soups)
            ("Lagman", "Лагман", "Birinchi taom", 25000),
            ("Mastava", "Мастава", "Birinchi taom", 18000),
            ("Sho'rva", "Шурпа", "Birinchi taom", 20000),
            ("Ugra", "Угра", "Birinchi taom", 18000),
            # Ikkinchi taom (Mains)
            ("Osh", "Плов", "Ikkinchi taom", 28000),
            ("Shashlik", "Шашлык", "Ikkinchi taom", 35000),
            ("Manti", "Манты", "Ikkinchi taom", 22000),
            ("Dimlama", "Димлама", "Ikkinchi taom", 24000),
            ("Qozon kabob", "Казан кебаб", "Ikkinchi taom", 40000),
            # Salatlar (Salads)
            ("Toshkent salati", "Ташкентский салат", "Salatlar", 15000),
            ("Achichuk", "Ачичук", "Salatlar", 12000),
            ("Vinegret", "Винегрет", "Salatlar", 13000),
            ("Cezar salat", "Салат Цезарь", "Salatlar", 22000),
            # Snacklar
            ("Somsa", "Самса", "Snacklar", 8000),
            ("Non", "Лепёшка", "Snacklar", 3000),
            # Shirinliklar (Sweets)
            ("Halva", "Халва", "Shirinliklar", 10000),
            ("Pishiriq", "Пирожное", "Shirinliklar", 12000),
            # Ichimliklar (Drinks)
            ("Choy", "Чай", "Ichimliklar", 5000),
            ("Ayron", "Айран", "Ichimliklar", 6000),
            ("Coca-Cola", "Кока-Кола", "Ichimliklar", 7000),
            ("Limonad", "Лимонад", "Ichimliklar", 8000),
        ]
        for name_uz, name_ru, category, price in cafe1_menu:
            await db.execute("""
                INSERT INTO menu_items (cafe_id, name_uz, name_ru, category, price, is_available)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (cafe1_id, name_uz, name_ru, category, price))

        for num, cap in [(1,2),(2,2),(3,4),(4,4),(5,2),(6,4)]:
            await db.execute("""
                INSERT INTO tables (cafe_id, table_number, capacity, status)
                VALUES (?, ?, ?, 'available')
            """, (cafe1_id, num, cap))

        # ─────────────────────────────────────────
        # CAFE 2 — Milliy Taomlar (Partner)
        # Traditional + salads + sweets
        # ─────────────────────────────────────────
        await db.execute("""
            INSERT INTO cafes (name_uz, name_ru, address, lat, lng,
                rating, review_count, table_count,
                telegram_group_id, is_partner, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Milliy Taomlar", "Миллий Таомлар",
            "Yakkasaroy tumani, Amir Temur shoh ko'chasi 45",
            41.3111, 69.2798,
            4.4, 89, 4, None, 1, 1
        ))
        cafe2_id = (await db.execute("SELECT last_insert_rowid()")).lastrowid

        cafe2_menu = [
            # Birinchi taom
            ("Naryn", "Нарын", "Birinchi taom", 18000),
            ("Mastava", "Мастава", "Birinchi taom", 16000),
            ("Mosxo'rda", "Машхурда", "Birinchi taom", 17000),
            # Ikkinchi taom
            ("Dimlama", "Димлама", "Ikkinchi taom", 22000),
            ("Manti", "Манты", "Ikkinchi taom", 20000),
            ("Kovurma lag'mon", "Жареный лагман", "Ikkinchi taom", 27000),
            # Salatlar
            ("Toshkent salati", "Ташкентский салат", "Salatlar", 14000),
            ("Achichuk", "Ачичук", "Salatlar", 11000),
            ("Ko'k salat", "Зелёный салат", "Salatlar", 10000),
            # Shirinliklar
            ("Tiramisu", "Тирамису", "Shirinliklar", 25000),
            ("Tort", "Торт", "Shirinliklar", 18000),
            ("Muzqaymoq", "Мороженое", "Shirinliklar", 12000),
            # Snacklar
            ("Somsa", "Самса", "Snacklar", 7000),
            # Ichimliklar
            ("Ayron", "Айран", "Ichimliklar", 6000),
            ("Limonad", "Лимонад", "Ichimliklar", 8000),
            ("Choy", "Чай", "Ichimliklar", 5000),
            ("Pepsi", "Пепси", "Ichimliklar", 7000),
        ]
        for name_uz, name_ru, category, price in cafe2_menu:
            await db.execute("""
                INSERT INTO menu_items (cafe_id, name_uz, name_ru, category, price, is_available)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (cafe2_id, name_uz, name_ru, category, price))

        for num, cap in [(1,2),(2,4),(3,2),(4,4)]:
            await db.execute("""
                INSERT INTO tables (cafe_id, table_number, capacity, status)
                VALUES (?, ?, ?, 'available')
            """, (cafe2_id, num, cap))

        # ─────────────────────────────────────────
        # CAFE 3 — Do'stlik Oshxonasi (Not partner)
        # Traditional only
        # ─────────────────────────────────────────
        await db.execute("""
            INSERT INTO cafes (name_uz, name_ru, address, lat, lng,
                rating, review_count, table_count,
                telegram_group_id, is_partner, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Do'stlik Oshxonasi", "Дустлик Ошхонаси",
            "Shayxontohur tumani, Furqat ko'chasi 7",
            41.3210, 69.2550,
            4.1, 56, 5, None, 0, 1
        ))
        cafe3_id = (await db.execute("SELECT last_insert_rowid()")).lastrowid

        cafe3_menu = [
            ("Kovurma lag'mon", "Жареный лагман", "Ikkinchi taom", 27000),
            ("Ugra", "Угра", "Birinchi taom", 20000),
            ("Qozon kabob", "Казан кебаб", "Ikkinchi taom", 40000),
            ("Osh", "Плов", "Ikkinchi taom", 26000),
            ("Achichuk", "Ачичук", "Salatlar", 10000),
            ("Non", "Лепёшка", "Snacklar", 3000),
            ("Choy", "Чай", "Ichimliklar", 5000),
        ]
        for name_uz, name_ru, category, price in cafe3_menu:
            await db.execute("""
                INSERT INTO menu_items (cafe_id, name_uz, name_ru, category, price, is_available)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (cafe3_id, name_uz, name_ru, category, price))

        for num, cap in [(1,2),(2,4),(3,2),(4,4),(5,2)]:
            await db.execute("""
                INSERT INTO tables (cafe_id, table_number, capacity, status)
                VALUES (?, ?, ?, 'available')
            """, (cafe3_id, num, cap))

        # ─────────────────────────────────────────
        # CAFE 4 — Tokyo Sushi (Partner)
        # Sushi + fast food + sweets
        # ─────────────────────────────────────────
        await db.execute("""
            INSERT INTO cafes (name_uz, name_ru, address, lat, lng,
                rating, review_count, table_count,
                telegram_group_id, is_partner, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Tokyo Sushi", "Токио Суши",
            "Yunusobod tumani, Amir Temur ko'chasi 108",
            41.3370, 69.3020,
            4.5, 210, 8, None, 1, 1
        ))
        cafe4_id = (await db.execute("SELECT last_insert_rowid()")).lastrowid

        cafe4_menu = [
            # Sushi
            ("Filadelfiya roll", "Ролл Филадельфия", "Sushi", 45000),
            ("Drakon roll", "Ролл Дракон", "Sushi", 48000),
            ("Losos roll", "Ролл с лососем", "Sushi", 42000),
            ("Tempura roll", "Темпура ролл", "Sushi", 44000),
            ("Sushi set (12 dona)", "Суши сет (12 шт)", "Sushi", 55000),
            ("Miso sho'rva", "Мисо суп", "Birinchi taom", 18000),
            # Salatlar
            ("Cezar salat", "Салат Цезарь", "Salatlar", 25000),
            ("Yapon salati", "Японский салат", "Salatlar", 22000),
            # Shirinliklar
            ("Mochi", "Мочи", "Shirinliklar", 15000),
            ("Tiramisu", "Тирамису", "Shirinliklar", 22000),
            # Ichimliklar
            ("Yapon choy", "Японский чай", "Ichimliklar", 12000),
            ("Limonad", "Лимонад", "Ichimliklar", 9000),
            ("Coca-Cola", "Кока-Кола", "Ichimliklar", 7000),
        ]
        for name_uz, name_ru, category, price in cafe4_menu:
            await db.execute("""
                INSERT INTO menu_items (cafe_id, name_uz, name_ru, category, price, is_available)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (cafe4_id, name_uz, name_ru, category, price))

        for num, cap in [(1,2),(2,2),(3,4),(4,4),(5,2),(6,4),(7,2),(8,6)]:
            await db.execute("""
                INSERT INTO tables (cafe_id, table_number, capacity, status)
                VALUES (?, ?, ?, 'available')
            """, (cafe4_id, num, cap))

        # ─────────────────────────────────────────
        # CAFE 5 — Burger House (Partner)
        # Fast food focused
        # ─────────────────────────────────────────
        await db.execute("""
            INSERT INTO cafes (name_uz, name_ru, address, lat, lng,
                rating, review_count, table_count,
                telegram_group_id, is_partner, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Burger House", "Бургер Хаус",
            "Mirzo Ulug'bek tumani, Sharaf Rashidov ko'chasi 3",
            41.3290, 69.3180,
            4.2, 178, 6, None, 1, 1
        ))
        cafe5_id = (await db.execute("SELECT last_insert_rowid()")).lastrowid

        cafe5_menu = [
            # Fast Food
            ("Classic Burger", "Классический бургер", "Fast Food", 28000),
            ("Double Burger", "Двойной бургер", "Fast Food", 38000),
            ("Chicken Burger", "Куриный бургер", "Fast Food", 32000),
            ("Hot Dog", "Хот-дог", "Fast Food", 18000),
            ("French Fries", "Картофель фри", "Fast Food", 12000),
            ("Nuggets (6 dona)", "Наггетсы (6 шт)", "Fast Food", 22000),
            ("Pizza (4 bo'lak)", "Пицца (4 куска)", "Fast Food", 35000),
            # Salatlar
            ("Coleslaw", "Колслоу", "Salatlar", 10000),
            ("Cezar salat", "Салат Цезарь", "Salatlar", 20000),
            # Shirinliklar
            ("Milkshake", "Молочный коктейль", "Shirinliklar", 18000),
            ("Donut", "Пончик", "Shirinliklar", 8000),
            ("Muzqaymoq", "Мороженое", "Shirinliklar", 10000),
            # Ichimliklar
            ("Coca-Cola", "Кока-Кола", "Ichimliklar", 7000),
            ("Pepsi", "Пепси", "Ichimliklar", 7000),
            ("Limonad", "Лимонад", "Ichimliklar", 9000),
            ("Suv", "Вода", "Ichimliklar", 4000),
        ]
        for name_uz, name_ru, category, price in cafe5_menu:
            await db.execute("""
                INSERT INTO menu_items (cafe_id, name_uz, name_ru, category, price, is_available)
                VALUES (?, ?, ?, ?, ?, 1)
            """, (cafe5_id, name_uz, name_ru, category, price))

        for num, cap in [(1,2),(2,2),(3,4),(4,4),(5,2),(6,6)]:
            await db.execute("""
                INSERT INTO tables (cafe_id, table_number, capacity, status)
                VALUES (?, ?, ?, 'available')
            """, (cafe5_id, num, cap))

        await db.commit()
        print("✅ Done! 5 cafes seeded with full menu categories.")
        print(f"   Cafe 1: Choyxona Bahor (partner) — traditional + salads")
        print(f"   Cafe 2: Milliy Taomlar (partner) — traditional + sweets")
        print(f"   Cafe 3: Do'stlik Oshxonasi — traditional")
        print(f"   Cafe 4: Tokyo Sushi (partner) — sushi + salads")
        print(f"   Cafe 5: Burger House (partner) — fast food + sweets")

if __name__ == "__main__":
    asyncio.run(seed())
