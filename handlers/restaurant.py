# handlers/restaurant.py — handles restaurant-side actions: confirm, reject, complete orders
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import Database
from utils.receipt import build_restaurant_notification
from handlers.customer import ask_rating
import config

db = Database()

# ─────────────────────────────────────────
# ORDER CONFIRMATION BY RESTAURANT
# ─────────────────────────────────────────

async def restaurant_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant confirms order — NOW trigger payment from customer
    query = update.callback_query
    await query.answer()
    order_id = int(query.data.replace("rest_confirm_", ""))
    order = await db.get_order(order_id)

    if not order or order['status'] != 'pending':
        await query.edit_message_text("⚠️ Bu buyurtma allaqachon qayta ishlangan.")
        return

    await db.update_order(order_id, status='restaurant_confirmed')
    await query.edit_message_text(
        query.message.text + "\n\n✅ Tasdiqlandi!"
    )

    # Now ask customer to pay deposit
    user = await db.get_or_create_user_by_id(order['user_id'])
    if user:
        lang = await db.get_user_language(user['chat_id'])
        cafe = await db.get_cafe_by_id(order['cafe_id'])
        cafe_name = cafe['name_uz'] if lang == 'uz' else cafe['name_ru']
        total = order['total_price']
        deposit = order['deposit_amount']
        total_now = deposit + order['booking_fee']
        remaining = total - deposit

        if lang == 'uz':
            terms_text = (
                f"🎉 {cafe_name} buyurtmangizni tasdiqladi!\n\n"
                f"💳 To'lov tafsilotlari:\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"💰 Buyurtma jami: {total:,} so'm\n"
                f"✅ Hozir to'lanadigan depozit (30%): {deposit:,} so'm\n"
                f"🎫 Bron to'lovi: {order['booking_fee']:,} so'm\n"
                f"💵 Kelganda to'lanadi: {remaining:,} so'm\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"⚠️ To'lov shartlari:\n"
                f"• Siz kelmasangiz — depozit qaytarilmaydi\n"
                f"• Depozit platforma tomonidan saqlanadi\n"
                f"• Buyurtma yakunlangach kafegа o'tkaziladi\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"Jami hozir: {total_now:,} so'm"
            )
        else:
            terms_text = (
                f"🎉 {cafe_name} подтвердил ваш заказ!\n\n"
                f"💳 Детали оплаты:\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"💰 Итого заказ: {total:,} сум\n"
                f"✅ Депозит сейчас (30%): {deposit:,} сум\n"
                f"🎫 Сбор за бронь: {order['booking_fee']:,} сум\n"
                f"💵 Оплатить при получении: {remaining:,} сум\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"⚠️ Условия:\n"
                f"• Не придёте — депозит не возвращается\n"
                f"• Депозит хранится у платформы\n"
                f"• Переводится кафе после выполнения заказа\n"
                f"━━━━━━━━━━━━━━━━\n"
                f"Итого сейчас: {total_now:,} сум"
            )

        keyboard = [
            [InlineKeyboardButton(
                "✅ Roziman, to'layman" if lang == 'uz' else "✅ Согласен, оплатить",
                callback_data=f"pay_order_{order_id}"
            )],
            [InlineKeyboardButton(
                "❌ Bekor qilish" if lang == 'uz' else "❌ Отмена",
                callback_data=f"cancel_order_{order_id}"
            )]
        ]
        await context.bot.send_message(
            chat_id=user['chat_id'],
            text=terms_text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def restaurant_reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant taps Reject — order cancelled, customer notified
    query = update.callback_query
    await query.answer()
    order_id = int(query.data.replace("rest_reject_", ""))
    order = await db.get_order(order_id)

    if not order or order['status'] != 'pending':
        await query.edit_message_text("⚠️ Bu buyurtma allaqachon qayta ishlangan.")
        return

    # Cancel the timeout job
    jobs = context.job_queue.get_jobs_by_name(f"timeout_{order_id}")
    for job in jobs:
        job.schedule_removal()

    await db.update_order(order_id, status='rejected')

    # Update restaurant group message
    await query.edit_message_text(
        query.message.text + "\n\n❌ Rad etildi."
    )

    # Notify customer
    user = await db.get_or_create_user_by_id(order['user_id'])
    if user:
        lang = await db.get_user_language(user['chat_id'])
        await context.bot.send_message(
            chat_id=user['chat_id'],
            text="😔 Kafe buyurtmangizni qabul qila olmadi. Boshqa kafe tanlang." if lang == 'uz'
                 else "😔 Кафе не может принять ваш заказ. Выберите другое кафе."
        )

# ─────────────────────────────────────────
# ORDER COMPLETION
# ─────────────────────────────────────────

async def restaurant_complete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant marks order as complete — frees table, logs commission, triggers rating
    query = update.callback_query
    await query.answer()
    order_id = int(query.data.replace("rest_complete_", ""))
    order = await db.get_order(order_id)

    if not order:
        await query.edit_message_text("⚠️ Buyurtma topilmadi.")
        return

    if order['status'] == 'completed':
        await query.edit_message_text("✅ Bu buyurtma allaqachon yakunlangan.")
        return

    await db.update_order(order_id, status='completed')

    # Free up the table
    if order['table_id']:
        await db.update_table_status(order['table_id'], 'available', None)

    # Log commission
    cafe = await db.get_cafe_by_id(order['cafe_id'])
    if cafe['is_partner']:
        commission = 0
    else:
        commission = int(order['total_price'] * config.COMMISSION_RATE)
    await db.log_commission(order_id, commission, cafe['is_partner'])

    # Update message in restaurant group
    await query.edit_message_text(
        query.message.text + "\n\n✅ Yakunlandi! Komissiya: {:,} so'm".format(commission)
    )

    # Send rating prompt to customer
    user = await db.get_or_create_user_by_id(order['user_id'])
    if user:
        lang = await db.get_user_language(user['chat_id'])
        await ask_rating(
            context,
            chat_id=user['chat_id'],
            cafe_id=order['cafe_id'],
            order_id=order_id,
            lang=lang
        )

# ─────────────────────────────────────────
# TABLE STATUS VIEW
# ─────────────────────────────────────────

async def show_tables_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant types /tables to see live status of all their tables
    chat_id = str(update.effective_chat.id)
    cafe = await db.get_cafe_by_group_id(chat_id)

    if not cafe:
        await update.message.reply_text("Bu guruh hech qanday kafe bilan bog'liq emas.")
        return

    tables = await db.get_all_tables(cafe['id'])
    now = datetime.now()
    lines = [f"🏪 {cafe['name_uz']} — Stollar holati:\n"]

    for table in tables:
        num = table['table_number']
        cap = table['capacity']
        status = table['status']

        if status == 'available':
            if table['booked_until']:
                booked_time = datetime.fromisoformat(table['booked_until'])
                mins_left = int((booked_time - now).total_seconds() / 60)
                if mins_left > 0:
                    lines.append(
                        f"🟡 Stol {num} ({cap} kishi) — {booked_time.strftime('%H:%M')} gacha bo'sh "
                        f"({mins_left} daq)"
                    )
                else:
                    lines.append(f"🟢 Stol {num} ({cap} kishi) — Bo'sh")
            else:
                lines.append(f"🟢 Stol {num} ({cap} kishi) — Bo'sh")
        else:
            if table['booked_until']:
                booked_time = datetime.fromisoformat(table['booked_until'])
                mins_left = int((booked_time - now).total_seconds() / 60)
                lines.append(
                    f"🔴 Stol {num} ({cap} kishi) — Band "
                    f"({mins_left} daq ichida keladi)"
                )
            else:
                lines.append(f"🔴 Stol {num} ({cap} kishi) — Band")

    await update.message.reply_text("\n".join(lines))

# ─────────────────────────────────────────
# MENU MANAGEMENT COMMANDS
# ─────────────────────────────────────────

async def update_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant updates a menu item price: /updateprice lagman 32000
    chat_id = str(update.effective_chat.id)
    cafe = await db.get_cafe_by_group_id(chat_id)
    if not cafe:
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Ishlatish: /updateprice [taom nomi] [narx]")
        return

    item_name = args[0].lower()
    if not args[1].isdigit():
        await update.message.reply_text("Narx faqat raqam bo'lishi kerak.")
        return

    new_price = int(args[1])
    updated = await db.update_menu_item_price(cafe['id'], item_name, new_price)
    if updated:
        await update.message.reply_text(f"✅ {item_name} narxi {new_price:,} so'mga yangilandi.")
    else:
        await update.message.reply_text(f"❌ '{item_name}' menyuda topilmadi.")

async def add_menu_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant adds a new menu item: /additem lagman laqmon "Birinchi taom" 25000
    chat_id = str(update.effective_chat.id)
    cafe = await db.get_cafe_by_group_id(chat_id)
    if not cafe:
        return

    args = context.args
    if len(args) < 4:
        await update.message.reply_text(
            "Ishlatish: /additem [uz_nomi] [ru_nomi] [kategoriya] [narx]"
        )
        return

    name_uz, name_ru, category, price = args[0], args[1], args[2], args[3]
    if not price.isdigit():
        await update.message.reply_text("Narx faqat raqam bo'lishi kerak.")
        return

    await db.add_menu_item(cafe['id'], name_uz, name_ru, category, int(price))
    await update.message.reply_text(f"✅ {name_uz} menyuga qo'shildi — {int(price):,} so'm")

async def remove_menu_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restaurant removes a menu item: /removeitem lagman
    chat_id = str(update.effective_chat.id)
    cafe = await db.get_cafe_by_group_id(chat_id)
    if not cafe:
        return

    args = context.args
    if not args:
        await update.message.reply_text("Ishlatish: /removeitem [taom nomi]")
        return

    item_name = args[0].lower()
    removed = await db.remove_menu_item(cafe['id'], item_name)
    if removed:
        await update.message.reply_text(f"✅ {item_name} menyudan o'chirildi.")
    else:
        await update.message.reply_text(f"❌ '{item_name}' menyuda topilmadi.")
