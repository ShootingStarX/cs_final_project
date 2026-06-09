# utils/receipt.py — generates formatted receipt message for customer
import random
import string
import config

def generate_order_number():
    # Creates a unique 6-character alphanumeric order number
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def build_items_text(order_items, lang):
    # Formats list of order items into readable text lines
    lines = []
    for item in order_items:
        name = item['name_uz'] if lang == 'uz' else item['name_ru']
        line = f"  • {name} x{item['quantity']} — {item['price'] * item['quantity']:,} so'm"
        lines.append(line)
    return "\n".join(lines) + "\n"

def build_receipt(order, order_items, cafe, table, lang):
    # Handles case where no table was booked
    items_text = build_items_text(order_items, lang)
    total = order['total_price']
    deposit = order['deposit_amount']
    booking_fee = order['booking_fee']
    remaining = total - deposit

    table_line = ""
    if table:
        table_line = (
            f"🪑 Stol: {table['table_number']} ({table['capacity']} kishilik)\n"
            if lang == 'uz'
            else f"🪑 Стол: {table['table_number']} (на {table['capacity']} человек)\n"
        )

    if lang == 'uz':
        return (
            f"🧾 Chek\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📦 Buyurtma: #{order['order_number']}\n"
            f"🏪 Kafe: {cafe['name_uz']}\n"
            f"{table_line}"
            f"🕐 Yetib kelish: {order['eta_minutes']} daqiqada\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"{items_text}"
            f"━━━━━━━━━━━━━━━━\n"
            f"💰 Jami: {total:,} so'm\n"
            f"✅ Depozit to'landi: {deposit:,} so'm\n"
            f"🎫 Bron to'lovi: {booking_fee:,} so'm\n"
            f"💵 Kelganda to'lanadi: {remaining:,} so'm\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"Rahmat! Xush kelibsiz 🙏"
        )
    else:
        return (
            f"🧾 Чек\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📦 Заказ: #{order['order_number']}\n"
            f"🏪 Кафе: {cafe['name_ru']}\n"
            f"{table_line}"
            f"🕐 Прибытие через: {order['eta_minutes']} мин\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"{items_text}"
            f"━━━━━━━━━━━━━━━━\n"
            f"💰 Итого: {total:,} сум\n"
            f"✅ Депозит оплачен: {deposit:,} сум\n"
            f"🎫 Сбор за бронь: {booking_fee:,} сум\n"
            f"💵 Оплатить при получении: {remaining:,} сум\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"Спасибо! Добро пожаловать 🙏"
        )
    
def build_restaurant_notification(order, order_items, cafe):
    # Builds notification sent to restaurant showing their slice of deposit
    items_text = build_items_text(order_items, 'uz')
    remaining = order['total_price'] - order['deposit_amount']
    return (
        f"🔔 Yangi buyurtma #{order['order_number']}\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"{items_text}"
        f"━━━━━━━━━━━━━━━━\n"
        f"🕐 Yetib kelish: {order['eta_minutes']} daqiqada\n"
        f"💰 Buyurtma jami: {order['total_price']:,} so'm\n"
        f"✅ Depozit to'landi: {order['deposit_amount']:,} so'm\n"
        f"💵 Kelganda to'lanadi: {remaining:,} so'm\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"⚠️ Depozit platforma tomonidan saqlanadi.\n"
        f"Buyurtma yakunlangach sizga o'tkaziladi."
    )
