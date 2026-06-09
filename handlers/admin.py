# handlers/admin.py — admin-only commands, only work from your chat ID
from telegram import Update
from telegram.ext import ContextTypes
from database import Database
import config

db = Database()

def is_admin(update: Update) -> bool:
    # Checks if the message came from the admin chat ID
    return str(update.effective_chat.id) == str(config.ADMIN_CHAT_ID)

# ─────────────────────────────────────────
# STATS
# ─────────────────────────────────────────

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Shows today's orders, revenue, and total user count
    if not is_admin(update):
        return
    data = await db.get_stats()
    text = (
        f"📊 Bugungi statistika\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"👥 Jami foydalanuvchilar: {data['total_users']}\n"
        f"📦 Bugungi buyurtmalar: {data['orders_today']}\n"
        f"💰 Bugungi daromad: {data['revenue_today']:,} so'm\n"
    )
    await update.message.reply_text(text)

# ─────────────────────────────────────────
# BROADCAST
# ─────────────────────────────────────────

async def blast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Sends a message to all registered users: /blast Your message here
    if not is_admin(update):
        return
    if not context.args:
        await update.message.reply_text("Ishlatish: /blast [xabar matni]")
        return

    message = " ".join(context.args)
    users = await db.get_all_users()
    sent = 0
    failed = 0

    for user in users:
        try:
            await context.bot.send_message(
                chat_id=user['chat_id'],
                text=f"📢 {message}"
            )
            sent += 1
        except Exception:
            # User may have blocked the bot
            failed += 1

    await update.message.reply_text(
        f"✅ Yuborildi: {sent} ta\n❌ Yuborilmadi: {failed} ta"
    )

# ─────────────────────────────────────────
# ADD CAFE
# ─────────────────────────────────────────

async def add_cafe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Adds a new cafe to the database
    # Usage: /addcafe name_uz|name_ru|address|lat|lng|group_id|is_partner
    # Example: /addcafe Bahor|Бахор|Chilonzor 12|41.299|69.240|-100123456|1
    if not is_admin(update):
        return
    if not context.args:
        await update.message.reply_text(
            "Ishlatish:\n"
            "/addcafe uz_nomi|ru_nomi|manzil|lat|lng|group_id|hamkor(1/0)\n\n"
            "Misol:\n"
            "/addcafe Bahor|Бахор|Chilonzor 12|41.299|69.240|-100123456|1"
        )
        return

    try:
        parts = " ".join(context.args).split("|")
        if len(parts) < 7:
            await update.message.reply_text("Yetarli ma'lumot yo'q. 7 ta qism kerak.")
            return

        name_uz, name_ru, address, lat, lng, group_id, is_partner = parts
        async with __import__('aiosqlite').connect(config.DB_NAME) as db_conn:
            cursor = await db_conn.execute(
                """INSERT INTO cafes
                   (name_uz, name_ru, address, lat, lng,
                    telegram_group_id, is_partner, is_active, table_count)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0)""",
                (name_uz.strip(), name_ru.strip(), address.strip(),
                 float(lat), float(lng),
                 group_id.strip(), int(is_partner))
            )
            await db_conn.commit()
            cafe_id = cursor.lastrowid

        await update.message.reply_text(
            f"✅ Kafe qo'shildi!\n"
            f"ID: {cafe_id}\n"
            f"Nomi: {name_uz}\n"
            f"Hamkor: {'Ha' if int(is_partner) else 'Yoq'}"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Xatolik: {e}")

# ─────────────────────────────────────────
# SET PARTNER STATUS
# ─────────────────────────────────────────

async def set_partner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Toggles partner status for a cafe: /setpartner 1
    if not is_admin(update):
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Ishlatish: /setpartner [kafe_id]")
        return

    cafe_id = int(context.args[0])
    async with __import__('aiosqlite').connect(config.DB_NAME) as db_conn:
        db_conn.row_factory = __import__('aiosqlite').Row
        cursor = await db_conn.execute(
            "SELECT * FROM cafes WHERE id = ?", (cafe_id,)
        )
        cafe = await cursor.fetchone()
        if not cafe:
            await update.message.reply_text("Kafe topilmadi.")
            return
        new_status = 0 if cafe['is_partner'] else 1
        await db_conn.execute(
            "UPDATE cafes SET is_partner = ? WHERE id = ?",
            (new_status, cafe_id)
        )
        await db_conn.commit()

    status_text = "Hamkor ✅" if new_status else "Oddiy kafe"
    await update.message.reply_text(
        f"Kafe {cafe_id} holati: {status_text}"
    )

# ─────────────────────────────────────────
# GENERATE QR CODES
# ─────────────────────────────────────────

async def generate_qr_codes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Generates and sends QR code images for all tables of a cafe: /qr [cafe_id]
    if not is_admin(update):
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Ishlatish: /qr [kafe_id]")
        return

    cafe_id = int(context.args[0])
    cafe = await db.get_cafe_by_id(cafe_id)
    if not cafe:
        await update.message.reply_text("Kafe topilmadi.")
        return

    tables = await db.get_all_tables(cafe_id)
    if not tables:
        await update.message.reply_text("Bu kafeda stollar yo'q.")
        return

    bot_info = await context.bot.get_me()
    bot_username = bot_info.username

    from utils.qr import generate_table_qr
    await update.message.reply_text(
        f"📷 {cafe['name_uz']} uchun QR kodlar generatsiya qilinmoqda..."
    )

    for table in tables:
        qr_buffer = generate_table_qr(bot_username, cafe_id, table['table_number'])
        caption = (
            f"Stol {table['table_number']} — {table['capacity']} kishilik\n"
            f"{cafe['name_uz']}"
        )
        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=qr_buffer,
            caption=caption
        )

    await update.message.reply_text(
        f"✅ {len(tables)} ta QR kod yuborildi. Chop etib storlarga qo'ying!"
    )

# ─────────────────────────────────────────
# STOPPING THE BOT
# ─────────────────────────────────────────

async def stop_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Stops the bot gracefully — admin only
    if not is_admin(update):
        await update.message.reply_text("Bu buyruq faqat admin uchun.")
        return
    await update.message.reply_text("Bot to'xtatilmoqda... 👋")
    await context.application.stop()
