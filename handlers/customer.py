# handlers/customer.py — all customer-facing conversation steps
import asyncio
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler

from database import Database
from language import t
from utils.location import filter_cafes_by_distance
from utils.receipt import generate_order_number, build_receipt, build_restaurant_notification
import config

db = Database()

# Conversation states
(
    LANGUAGE, LOCATION, BUDGET, FOOD_TYPE,
    SELECT_CAFE, SELECT_ITEMS, CONFIRM_ORDER,
    SELECT_TABLE, ETA, PAYMENT, RATING, RATING_COMMENT
) = range(12)

# ─────────────────────────────────────────
# START
# ─────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Entry point — shows language selection or handles QR deep link
    await db.connect()
    await db.get_or_create_user(update.effective_chat.id)
    context.user_data.clear()

    args = context.args
    if args:
        param = args[0]
        if param.startswith("cafe") and "_table" in param:
            parts = param.replace("cafe", "").split("_table")
            cafe_id, table_num = int(parts[0]), int(parts[1])
            return await show_table_status(update, context, cafe_id, table_num)

    keyboard = [[
        InlineKeyboardButton("🇺🇿 O'zbek", callback_data="lang_uz"),
        InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")
    ]]
    await update.message.reply_text(
        t('uz', 'welcome'),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return LANGUAGE

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Saves chosen language and asks for location
    query = update.callback_query
    await query.answer()
    lang = query.data.replace("lang_", "")
    await db.set_user_language(update.effective_chat.id, lang)
    context.user_data['lang'] = lang
    await query.edit_message_text(t(lang, 'language_set'))
    await ask_location(update, context)
    return LOCATION

async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Restarts the bot fresh
    query = update.callback_query
    await query.answer()
    await start(update, context)
    return LANGUAGE

async def go_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Clears all data and shows restart button
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.edit_message_text(
        "🏠 Bosh menyu",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Qaytadan boshlash", callback_data="restart")
        ]])
    )
    return ConversationHandler.END

async def handle_global_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Handles text input outside conversation — routes to correct handler
    lang = context.user_data.get('lang', 'uz')

    # If extending time
    if context.user_data.get('extending_order_id'):
        return await receive_extension(update, context)

    # If we have location but no budget yet or retrying budget
    if context.user_data.get('lat') and not context.user_data.get('cafes'):
        return await receive_budget(update, context)

    # Default — ignore
    await update.message.reply_text(
        "Davom etish uchun /start bosing." if lang == 'uz'
        else "Нажмите /start для начала."
    )

# ─────────────────────────────────────────
# LOCATION
# ─────────────────────────────────────────

async def ask_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Offers both GPS and district selection
    lang = context.user_data.get('lang', 'uz')
    chat_id = update.effective_chat.id

    districts = [
        ("Chilonzor", 41.2995, 69.2401),
        ("Yakkasaroy", 41.3111, 69.2798),
        ("Shayxontohur", 41.3210, 69.2550),
        ("Yunusobod", 41.3370, 69.3020),
        ("Mirzo Ulug'bek", 41.3290, 69.3180),
        ("Sergeli", 41.2340, 69.2650),
        ("Uchtepa", 41.2880, 69.2100),
        ("Olmazor", 41.3150, 69.2200),
        ("Bektemir", 41.2760, 69.3540),
        ("Yashnobod", 41.2650, 69.3120),
        ("Zangiota", 41.2180, 69.2340),
        ("Yangihayot", 41.2450, 69.2890),
    ]

    keyboard = []
    for name, lat, lng in districts:
        keyboard.append([InlineKeyboardButton(name, callback_data=f"district_{lat}_{lng}")])

    gps_button = [[KeyboardButton(
        "📍 GPS orqali yuborish" if lang == 'uz' else "📍 Отправить GPS",
        request_location=True
    )]]

    await context.bot.send_message(
        chat_id=chat_id,
        text="📍 Joylashuvingizni yuboring:" if lang == 'uz' else "📍 Отправьте геолокацию:",
        reply_markup=ReplyKeyboardMarkup(gps_button, resize_keyboard=True, one_time_keyboard=True)
    )
    await context.bot.send_message(
        chat_id=chat_id,
        text="🏙 Yoki tumangizni tanlang:" if lang == 'uz' else "🏙 Или выберите район:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def receive_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Stores GPS location and moves to budget
    lang = context.user_data.get('lang', 'uz')
    loc = update.message.location
    context.user_data['lat'] = loc.latitude
    context.user_data['lng'] = loc.longitude
    await update.message.reply_text(t(lang, 'location_received'), reply_markup=ReplyKeyboardRemove())
    await update.message.reply_text(t(lang, 'ask_budget'))
    return BUDGET

async def receive_district(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Stores district coordinates and moves to budget
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    parts = query.data.replace("district_", "").split("_")
    context.user_data['lat'] = float(parts[0])
    context.user_data['lng'] = float(parts[1])
    await query.edit_message_text("✅ Joylashuv qabul qilindi!" if lang == 'uz' else "✅ Локация принята!")
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=t(lang, 'ask_budget'),
        reply_markup=ReplyKeyboardRemove()
    )
    return BUDGET

# ─────────────────────────────────────────
# BUDGET + CATEGORY
# ─────────────────────────────────────────

async def receive_budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Validates budget and shows category options
    lang = context.user_data.get('lang', 'uz')
    text = update.message.text.strip().replace(" ", "").replace(",", "")
    if not text.isdigit():
        await update.message.reply_text(t(lang, 'invalid_budget'))
        return BUDGET
    context.user_data['budget'] = int(text)
    await ask_food_type(update, context)
    return FOOD_TYPE

async def ask_food_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get('lang', 'uz')

    categories = [
        ("🍲 Birinchi taom", "Birinchi taom"),
        ("🍽 Ikkinchi taom", "Ikkinchi taom"),
        ("🥗 Salatlar", "Salatlar"),
        ("🍣 Sushi & Rollar", "Sushi"),
        ("🍔 Fast Food", "Fast Food"),
        ("🍰 Shirinliklar", "Shirinliklar"),
        ("🥟 Snacklar", "Snack"),
        ("☕️ Ichimliklar", "Ichimliklar"),
    ]

    keyboard = []
    row = []

    for label, value in categories:
        row.append(
            InlineKeyboardButton(label, callback_data=f"cat_{value}")
        )

        if len(row) == 2:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    keyboard.append([
        InlineKeyboardButton(
            "🔍 Barchasi" if lang == 'uz' else "🔍 Все",
            callback_data="skip_food"
        )
    ])

    text = (
        "🍽 Qanday taom izlayapsiz?"
        if lang == 'uz'
        else "🍽 Что ищете?"
    )

    target = (
        update.callback_query.message
        if update.callback_query
        else update.message
    )

    await target.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return FOOD_TYPE

async def receive_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Stores category and shows cafe list
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    context.user_data['food_type'] = query.data.replace("cat_", "")
    await query.edit_message_text(t(lang, 'searching'))
    return await show_cafe_list(update, context)

async def skip_food_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Skips category and shows all cafes
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    context.user_data['food_type'] = None
    await query.edit_message_text(t(lang, 'searching'))
    return await show_cafe_list(update, context)

# ─────────────────────────────────────────
# CAFE LIST
# ─────────────────────────────────────────

async def show_cafe_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Filters and shows nearby cafes sorted by distance then rating
    lang = context.user_data.get('lang', 'uz')
    budget = context.user_data.get('budget', 999999)
    food_type = context.user_data.get('food_type')
    user_lat = context.user_data.get('lat')
    user_lng = context.user_data.get('lng')
    chat_id = update.effective_chat.id

    all_cafes = await db.get_all_cafes()
    matching_cafes = []
    for cafe in all_cafes:
        items = await db.search_menu_by_budget(cafe['id'], budget, food_type)
        if items:
            cafe['matching_items'] = items
            matching_cafes.append(cafe)

    if not matching_cafes:
        await context.bot.send_message(chat_id=chat_id, text=t(lang, 'no_results'))
        return BUDGET

    if user_lat and user_lng:
        matching_cafes = filter_cafes_by_distance(matching_cafes, user_lat, user_lng)

    if not matching_cafes:
        await context.bot.send_message(chat_id=chat_id, text=t(lang, 'no_cafes_nearby'))
        return LOCATION

    context.user_data['cafes'] = matching_cafes
    await context.bot.send_message(chat_id=chat_id, text=t(lang, 'results_header'))

    for cafe in matching_cafes:
        name = cafe['name_uz'] if lang == 'uz' else cafe['name_ru']
        badge = f"\n{t(lang, 'cafe_partner')}" if cafe['is_partner'] else ""
        dist = t(lang, 'cafe_distance', distance=cafe.get('distance', '?'))
        rating = t(lang, 'cafe_rating', rating=cafe['rating'], count=cafe['review_count'])
        tables = await db.get_available_tables(cafe['id'])
        table_text = t(lang, 'cafe_tables', count=len(tables)) if tables else t(lang, 'no_tables')
        prices = [i['price'] for i in cafe['matching_items']]
        price_range = f"{min(prices):,} – {max(prices):,} so'm"
        text = f"🏪 {name}{badge}\n{dist}\n{rating}\n{table_text}\n💵 {price_range}"
        keyboard = [[InlineKeyboardButton(t(lang, 'btn_view_cafe'), callback_data=f"cafe_{cafe['id']}")]]
        await context.bot.send_message(
            chat_id=chat_id,
            text=text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    return SELECT_CAFE

async def back_to_cafes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    lang = context.user_data.get('lang', 'uz')

    keyboard = [[
    InlineKeyboardButton(
        "🍽 Kategoriyalarni ko'rish" if lang == 'uz' else "🍽 Категории",
        callback_data="restart_browsing"
    )
]]

    await query.edit_message_text(
        "Nima qilmoqchisiz?" if lang == 'uz' else "Что хотите сделать?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return ConversationHandler.END

async def restart_browsing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data.pop('all_orders', None)
    context.user_data.pop('order_items', None)
    context.user_data.pop('summary_msg_id', None)

    await ask_food_type(update, context)

    return SELECT_CAFE



async def change_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Clears category and restarts from food type selection
    query = update.callback_query
    await query.answer()
    context.user_data['food_type'] = None
    context.user_data['all_orders'] = {}
    context.user_data['order_items'] = {}
    context.user_data.pop('summary_msg_id', None)
    await ask_food_type(update, context)
    return FOOD_TYPE

async def keep_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Keeps category and shows cafe list again
    query = update.callback_query
    await query.answer()
    await show_cafe_list(update, context)
    return SELECT_CAFE
    

# ─────────────────────────────────────────
# CAFE DETAIL + MENU
# ─────────────────────────────────────────

async def show_cafe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Shows cafe with category tabs to browse freely
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    cafe_id = int(query.data.replace("cafe_", ""))
    cafe = await db.get_cafe_by_id(cafe_id)

    if not cafe:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=t(lang, 'cafe_not_found'))
        return SELECT_CAFE

    context.user_data['cafe_id'] = cafe_id
    if 'order_items' not in context.user_data:
        context.user_data['order_items'] = {}
    if 'all_orders' not in context.user_data:
        context.user_data['all_orders'] = {}

    budget = context.user_data.get('budget', 999999999)
    name = cafe['name_uz'] if lang == 'uz' else cafe['name_ru']
    all_menu = await db.search_menu_by_budget(cafe_id, budget, None)

    if not all_menu:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Bu kafeda byudjetga mos taomlar yo'q." if lang == 'uz'
                 else "В этом кафе нет блюд по вашему бюджету."
        )
        return SELECT_CAFE

    context.user_data['current_cafe_menu'] = all_menu
    context.user_data['current_cafe_name'] = name

    await context.bot.send_message(chat_id=update.effective_chat.id, text=f"🏪 {name}")
    await show_cafe_categories(update, context, all_menu, cafe_id)
    return SELECT_ITEMS

async def show_cafe_categories(update, context, menu, cafe_id):
    # Shows all categories of a cafe as buttons
    lang = context.user_data.get('lang', 'uz')
    categories = sorted(set(item['category'] for item in menu))
    keyboard = []
    for cat in categories:
        keyboard.append([InlineKeyboardButton(cat, callback_data=f"cafecat_{cafe_id}_{cat}")])
    
    # Only show "other cafes" if no items ordered yet
    all_orders = context.user_data.get('all_orders', {})
    has_items = any(items for items in all_orders.values())

    if not has_items:
        keyboard.append([InlineKeyboardButton(
            "⬅️ Boshqa kafeler" if lang == 'uz' else "⬅️ Другие кафе",
            callback_data="back_to_cafes"
        )])

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="📋 Kategoriya tanlang:" if lang == 'uz' else "📋 Выберите категорию:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return SELECT_ITEMS

async def show_cafe_category_items(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Shows items of selected category
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    parts = query.data.replace("cafecat_", "").split("_", 1)
    cafe_id = int(parts[0])
    selected_cat = parts[1]
    all_menu = context.user_data.get('current_cafe_menu', [])
    items = [i for i in all_menu if i['category'] == selected_cat]

    if not items:
        await query.edit_message_text(
            "Bu kategoriyada taomlar topilmadi." if lang == 'uz' else "В этой категории ничего нет."
        )
        return SELECT_ITEMS

    await query.edit_message_text(f"📋 {selected_cat}")

    for item in items:
        item_name = item['name_uz'] if lang == 'uz' else item['name_ru']
        qty = context.user_data['order_items'].get(item['id'], 0)
        qty_text = f"  {qty}  " if qty > 0 else "➖"
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"{item_name}\n💵 {item['price']:,} so'm",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("➕", callback_data=f"add_{item['id']}"),
                InlineKeyboardButton(qty_text, callback_data=f"rem_{item['id']}")
            ]])
        )

    await send_or_update_summary(update, context)

    # Bottom buttons — only show other cafes if no items yet
    all_orders = context.user_data.get('all_orders', {})
    has_items = any(items for items in all_orders.values())

    bottom_buttons = [[InlineKeyboardButton(
        "🔄 Boshqa kategoriya" if lang == 'uz' else "🔄 Другая категория",
        callback_data=f"switchcat_{cafe_id}"
    )]]

    if not has_items:
        bottom_buttons.append([InlineKeyboardButton(
            "⬅️ Boshqa kafeler" if lang == 'uz' else "⬅️ Другие кафе",
            callback_data="back_to_cafes"
        )])

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Boshqa kategoriyadan ham tanlashingiz mumkin 👇" if lang == 'uz'
             else "Можете выбрать из другой категории 👇",
        reply_markup=InlineKeyboardMarkup(bottom_buttons)
    )
    return SELECT_ITEMS

async def switch_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    cafe_id = int(query.data.replace("switchcat_", ""))

    all_menu = context.user_data.get('current_cafe_menu', [])

    return await show_cafe_categories(update, context, all_menu, cafe_id)

# ─────────────────────────────────────────
# ORDER ITEMS
# ─────────────────────────────────────────

async def add_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Adds item to current cafe's order and updates summary
    query = update.callback_query
    await query.answer()
    item_id = int(query.data.replace("add_", ""))
    cafe_id = context.user_data.get('cafe_id')

    all_orders = context.user_data.setdefault('all_orders', {})
    cafe_orders = all_orders.setdefault(str(cafe_id), {})
    cafe_orders[str(item_id)] = cafe_orders.get(str(item_id), 0) + 1

    # Keep flat order_items in sync
    context.user_data['order_items'] = {}
    for cid, items in all_orders.items():
        for iid, qty in items.items():
            context.user_data['order_items'][int(iid)] = qty

    qty = cafe_orders[str(item_id)]
    await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup([[
        InlineKeyboardButton("➕", callback_data=f"add_{item_id}"),
        InlineKeyboardButton(f"  {qty}  ", callback_data=f"rem_{item_id}")
    ]]))
    await send_or_update_summary(update, context)
    return SELECT_ITEMS

async def remove_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    item_id = int(query.data.replace("rem_", ""))
    cafe_id = context.user_data.get('cafe_id')

    all_orders = context.user_data.get('all_orders', {})
    cafe_orders = all_orders.get(str(cafe_id), {})

    # Prevent crash if minus pressed before plus
    if str(item_id) not in cafe_orders:
        return SELECT_ITEMS

    cafe_orders[str(item_id)] -= 1

    if cafe_orders[str(item_id)] <= 0:
        del cafe_orders[str(item_id)]

    context.user_data['order_items'] = {}

    for cid, items in all_orders.items():
        for iid, qty in items.items():
            context.user_data['order_items'][int(iid)] = qty

    qty = cafe_orders.get(str(item_id), 0)

    qty_text = f"  {qty}  " if qty > 0 else "➖"

    await query.edit_message_reply_markup(
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("➕", callback_data=f"add_{item_id}"),
            InlineKeyboardButton(qty_text, callback_data=f"rem_{item_id}")
        ]])
    )
    await send_or_update_summary(update, context)

    return SELECT_ITEMS

async def send_or_update_summary(update, context):
    # Shows order summary grouped by cafe — updates single message
    lang = context.user_data.get('lang', 'uz')
    all_orders = context.user_data.get('all_orders', {})

    if not all_orders or all(len(v) == 0 for v in all_orders.values()):
        text = "🧾 Buyurtma: bo'sh" if lang == 'uz' else "🧾 Заказ: пусто"
    else:
        lines = []
        grand_total = 0
        for cafe_id_str, items in all_orders.items():
            if not items:
                continue
            cafe = await db.get_cafe_by_id(int(cafe_id_str))
            cafe_name = cafe['name_uz'] if lang == 'uz' else cafe['name_ru']
            lines.append(f"\n🏪 {cafe_name}:")
            cafe_total = 0
            for item_id_str, qty in items.items():
                item = await db.get_menu_item(int(item_id_str))
                name = item['name_uz'] if lang == 'uz' else item['name_ru']
                subtotal = item['price'] * qty
                cafe_total += subtotal
                lines.append(f"  • {name} x{qty} — {subtotal:,} so'm")
            lines.append(f"  Jami: {cafe_total:,} so'm" if lang == 'uz' else f"  Итого: {cafe_total:,} so'm")
            grand_total += cafe_total
        text = "🧾 Buyurtma:\n" + "\n".join(lines)
        text += f"\n\n💰 Umumiy jami: {grand_total:,} so'm" if lang == 'uz' else f"\n\n💰 Общий итог: {grand_total:,} so'm"
        context.user_data['total_price'] = grand_total

    keyboard = [[InlineKeyboardButton(t(lang, 'btn_confirm_order'), callback_data="confirm_order")]]
    summary_msg_id = context.user_data.get('summary_msg_id')
    chat_id = update.effective_chat.id

    if summary_msg_id:
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=summary_msg_id,
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        except Exception:
            pass

    msg = await context.bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    context.user_data['summary_msg_id'] = msg.message_id

# ─────────────────────────────────────────
# ORDER CONFIRMATION + ETA
# ─────────────────────────────────────────

async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Checks order is not empty then asks for ETA
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    order_items = context.user_data.get('order_items', {})

    if not order_items:
        await query.answer(
            "Hali hech narsa tanlanmagan" if lang == 'uz' else "Ничего не выбрано",
            show_alert=True
        )
        return SELECT_ITEMS

    # Block orders from multiple cafes
    all_orders = context.user_data.get('all_orders', {})
    cafes_with_items = [cid for cid, items in all_orders.items() if items]
    if len(cafes_with_items) > 1:
        cafe_names = []
        for cid in cafes_with_items:
            cafe = await db.get_cafe_by_id(int(cid))
            cafe_names.append(cafe['name_uz'] if lang == 'uz' else cafe['name_ru'])
        await query.answer(
            f"Faqat 1 ta kafeden buyurtma bering!\nHozir tanlangan: {', '.join(cafe_names)}" if lang == 'uz'
            else f"Заказывайте только из 1 кафе!\nВыбрано: {', '.join(cafe_names)}",
            show_alert=True
        )
        return SELECT_ITEMS

    # Clear ETA queue so receive_eta starts fresh
    context.user_data.pop('cafe_eta_queue', None)
    context.user_data.pop('cafe_etas', None)

    await query.answer()
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=t(lang, 'ask_eta')
    )
    return ETA
    

async def receive_eta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Stores ETA and finalizes the order
    lang = context.user_data.get('lang', 'uz')
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(t(lang, 'invalid_eta'))
        return ETA

    context.user_data['eta'] = int(text)
    return await finalize_orders(update, context)

async def handle_eta_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Routes ETA input to correct handler based on context
    if context.user_data.get('extending_order_id'):
        return await receive_extension(update, context)
    else:
        return await receive_eta(update, context)
    
async def finalize_orders(update, context):
    # Creates order in DB, notifies restaurant, starts timeout
    lang = context.user_data.get('lang', 'uz')
    user = await db.get_or_create_user(update.effective_chat.id)
    all_orders = context.user_data.get('all_orders', {})
    eta = context.user_data.get('eta', 30)
    order_ids = []

    for cafe_id_str, items in all_orders.items():
        if not items:
            continue
        cafe_id = int(cafe_id_str)
        order_number = generate_order_number()
        order_id = await db.create_order(user['id'], cafe_id, order_number)
        cafe_total = 0

        for item_id_str, qty in items.items():
            item = await db.get_menu_item(int(item_id_str))
            await db.add_order_item(order_id, int(item_id_str), qty, item['price'])
            cafe_total += item['price'] * qty

        cafe_deposit = int(cafe_total * config.DEPOSIT_PERCENT)
        await db.update_order(order_id,
            total_price=cafe_total,
            deposit_amount=cafe_deposit,
            booking_fee=config.BOOKING_FEE,
            eta_minutes=eta,
            status='pending'
        )
        order_ids.append(order_id)

        # Notify restaurant if group is configured
        cafe = await db.get_cafe_by_id(cafe_id)
        if cafe.get('telegram_group_id'):
            order = await db.get_order(order_id)
            items_data = await db.get_order_items(order_id)
            notif = build_restaurant_notification(order, items_data, cafe)
            keyboard = [[
                InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"rest_confirm_{order_id}"),
                InlineKeyboardButton("❌ Rad etish", callback_data=f"rest_reject_{order_id}")
            ]]
            await context.bot.send_message(
                chat_id=cafe['telegram_group_id'],
                text=notif,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

        # Start timeout task for this order
        asyncio.create_task(order_timeout_task(
            context, order_id, update.effective_chat.id, lang
        ))

    context.user_data['order_ids'] = order_ids

    await update.message.reply_text(
        t(lang, 'order_sent', timeout=config.CONFIRMATION_TIMEOUT_MINS)
    )

    for order_id in order_ids:
        fake_keyboard = [[
            InlineKeyboardButton(
                "💳 To'lov qilish" if lang == 'uz' else "💳 Оплатить",
                callback_data=f"pay_order_{order_id}"
            ),
            InlineKeyboardButton(
                "❌ Bekor qilish" if lang == 'uz' else "❌ Отмена",
                callback_data=f"cancel_order_{order_id}"
            )
        ]]

        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                "✅ Restoran buyurtmani tasdiqladi!\n"
                "Deposit to'lovini amalga oshiring."
            ) if lang == 'uz' else (
                "✅ Ресторан подтвердил заказ!\n"
                "Оплатите депозит."
            ),
            reply_markup=InlineKeyboardMarkup(fake_keyboard)
        )

    return CONFIRM_ORDER


async def order_timeout_task(context, order_id, chat_id, lang):
    # Cancels order if restaurant doesn't respond in time
    await asyncio.sleep(config.CONFIRMATION_TIMEOUT_MINS * 60)
    order = await db.get_order(order_id)
    # Guard — only fires once, prevents double message
    if not order or order['status'] != 'pending':
        return
    await db.update_order(order_id, status='cancelled')
    await context.bot.send_message(
        chat_id=chat_id,
        text=t(lang, 'order_timeout', timeout=config.CONFIRMATION_TIMEOUT_MINS)
    )
    await context.bot.send_message(
        chat_id=chat_id,
        text="Nima qilmoqchisiz?" if lang == 'uz' else "Что хотите сделать?",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "🔍 Boshqa kafeler" if lang == 'uz' else "🔍 Другие кафе",
                callback_data="back_to_cafes"
            )],
            [InlineKeyboardButton(
                "🏠 Bosh menyu" if lang == 'uz' else "🏠 Главное меню",
                callback_data="main_menu"
            )]
        ])
    )

async def cancel_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Customer cancels after seeing payment terms
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    order_id = int(query.data.replace("cancel_order_", ""))
    await db.update_order(order_id, status='cancelled')
    await query.edit_message_text(
        "❌ Buyurtma bekor qilindi." if lang == 'uz' else "❌ Заказ отменён.",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton(
                "🔍 Boshqa kafeler" if lang == 'uz' else "🔍 Другие кафе",
                callback_data="back_to_cafes"
            )
        ]])
    )
    return CONFIRM_ORDER

# ─────────────────────────────────────────
# PAYMENT — triggered by restaurant_confirm in restaurant.py
# ─────────────────────────────────────────

async def process_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Processes mock payment for a confirmed order
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    order_id = int(query.data.replace("pay_order_", ""))

    # Store order_id so extend/cancel buttons work later
    context.user_data['current_order_id'] = order_id

    await query.edit_message_text(t(lang, 'payment_processing'))
    await asyncio.sleep(2)

    await db.update_order(order_id, status='paid')
    await query.edit_message_text(t(lang, 'payment_success'))

    order = await db.get_order(order_id)
    cafe = await db.get_cafe_by_id(order['cafe_id'])
    cafe_name = cafe['name_uz'] if lang == 'uz' else cafe['name_ru']

    # Ask about table booking
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=(
            f"🪑 {cafe_name} da stol band qilmoqchimisiz? (Ixtiyoriy)" if lang == 'uz'
            else f"🪑 Забронировать стол в {cafe_name}? (Необязательно)"
        ),
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "🪑 Ha" if lang == 'uz' else "🪑 Да",
                callback_data=f"book_table_{order_id}"
            )],
            [InlineKeyboardButton(
                "⏭ Yo'q" if lang == 'uz' else "⏭ Нет",
                callback_data=f"skip_table_{order_id}"
            )]
        ])
    )

async def cancel_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Cancels payment and returns to browsing
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    await query.edit_message_text(
        "❌ To'lov bekor qilindi." if lang == 'uz' else "❌ Оплата отменена.",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton(
                "🔍 Boshqa kafeler" if lang == 'uz' else "🔍 Другие кафе",
                callback_data="back_to_cafes"
            )
        ]])
    )
    return PAYMENT

async def skip_table(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Skips table booking and sends receipt
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    order_id = int(query.data.replace("skip_table_", ""))
    order = await db.get_order(order_id)
    order_items = await db.get_order_items(order_id)
    cafe = await db.get_cafe_by_id(order['cafe_id'])
    receipt = build_receipt(order, order_items, cafe, None, lang)
    await query.edit_message_text("✅")
    await context.bot.send_message(chat_id=update.effective_chat.id, text=receipt)
    await send_post_receipt_options(context, update.effective_chat.id, order_id, lang)
    return SELECT_CAFE

async def send_post_receipt_options(context, chat_id, order_id, lang):
    # Sends extend/cancel buttons after receipt is delivered
    await context.bot.send_message(
        chat_id=chat_id,
        text=(
            "Buyurtmangiz holati bilan bog'liq amallar:" if lang == 'uz'
            else "Действия с вашим заказом:"
        ),
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "⏰ Vaqtni uzaytirish" if lang == 'uz' else "⏰ Продлить время",
                callback_data=f"extend_{order_id}"
            )],
            [InlineKeyboardButton(
                "❌ Buyurtmani bekor qilish" if lang == 'uz' else "❌ Отменить заказ",
                callback_data=f"cancel_order_{order_id}"
            )]
        ])
    )


async def extend_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Asks how many extra minutes to add to ETA
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    order_id = int(query.data.replace("extend_", ""))
    context.user_data['extending_order_id'] = order_id
    await query.edit_message_text(
    "⏰ Necha daqiqa qo'shmoqchisiz? (faqat raqam)\nMasalan: 15" if lang == 'uz'
    else "⏰ На сколько минут продлить? (только цифры)\nНапример: 15"
)
    return ETA


async def receive_extension(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Adds extra minutes to order ETA and notifies restaurant
    lang = context.user_data.get('lang', 'uz')
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(
            "Faqat raqam kiriting. Masalan: 15" if lang == 'uz'
            else "Введите только цифры. Например: 15"
        )
        return ConversationHandler.END


    extra = int(text)
    order_id = context.user_data.get('extending_order_id')

    if not order_id:
        await update.message.reply_text(
            "Buyurtma topilmadi." if lang == 'uz' else "Заказ не найден."
        )
        return ConversationHandler.END

    order = await db.get_order(order_id)
    new_eta = order['eta_minutes'] + extra
    await db.update_order(order_id, eta_minutes=new_eta)

    await update.message.reply_text(
    f"✅ Vaqt uzaytirildi!\nYangi ETA: {new_eta} daqiqa." if lang == 'uz'
    else f"✅ Время продлено!\nНовое ETA: {new_eta} минут."
)

    # Notify restaurant about the extension
    cafe = await db.get_cafe_by_id(order['cafe_id'])
    if cafe.get('telegram_group_id'):
        await context.bot.send_message(
            chat_id=cafe['telegram_group_id'],
            text=(
                f"⏰ Mijoz vaqtni uzaytirdi!\n"
                f"Buyurtma #{order['order_number']}\n"
                f"Yangi ETA: {new_eta} daqiqa"
            )
        )

    # Show options again after extending
    await send_post_receipt_options(
        context, update.effective_chat.id, order_id, lang
    )
    return SELECT_CAFE

# ─────────────────────────────────────────
# TABLE BOOKING
# ─────────────────────────────────────────

async def show_tables(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Shows available tables for the cafe of the confirmed order
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    order_id = int(query.data.replace("book_table_", ""))
    context.user_data['booking_order_id'] = order_id

    order = await db.get_order(order_id)
    tables = await db.get_available_tables(order['cafe_id'])
    chat_id = update.effective_chat.id

    if not tables:
        await context.bot.send_message(chat_id=chat_id, text=t(lang, 'no_tables'))
        # Send receipt anyway
        order_items = await db.get_order_items(order_id)
        cafe = await db.get_cafe_by_id(order['cafe_id'])
        receipt = build_receipt(order, order_items, cafe, None, lang)
        await context.bot.send_message(chat_id=chat_id, text=receipt)
        return ConversationHandler.END

    keyboard = []
    for table in tables:
        label = t(lang, 'table_option', num=table['table_number'], capacity=table['capacity'])
        keyboard.append([InlineKeyboardButton(label, callback_data=f"table_{table['id']}")])

    await context.bot.send_message(
        chat_id=chat_id,
        text=t(lang, 'ask_table'),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return SELECT_TABLE

async def select_table(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Reserves selected table and sends receipt
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    table_id = int(query.data.replace("table_", ""))
    order_id = context.user_data.get('booking_order_id')
    eta = context.user_data.get('eta', 30)

    booked_until = datetime.now() + timedelta(minutes=eta)
    await db.update_table_status(table_id, 'reserved', booked_until.isoformat())
    await db.update_order(order_id, table_id=table_id)

    await query.edit_message_text(t(lang, 'table_booked', order_num=context.user_data.get('order_ids', ['?'])[0]))

    # Send receipt
    order = await db.get_order(order_id)
    order_items = await db.get_order_items(order_id)
    cafe = await db.get_cafe_by_id(order['cafe_id'])
    tables = await db.get_all_tables(order['cafe_id'])
    table = next((t for t in tables if t['id'] == table_id), None)
    receipt = build_receipt(order, order_items, cafe, table, lang)
    await context.bot.send_message(chat_id=update.effective_chat.id, text=receipt)
    await send_post_receipt_options(context, update.effective_chat.id, order_id, lang)
    return SELECT_CAFE

# ─────────────────────────────────────────
# RATING
# ─────────────────────────────────────────

async def ask_rating(context: ContextTypes.DEFAULT_TYPE, chat_id, cafe_id, order_id, lang):
    # Sends star rating buttons to customer after order complete
    cafe = await db.get_cafe_by_id(cafe_id)
    name = cafe['name_uz'] if lang == 'uz' else cafe['name_ru']
    keyboard = [[
        InlineKeyboardButton(f"{'⭐️' * i} {i}", callback_data=f"rate_{cafe_id}_{order_id}_{i}")
        for i in range(1, 6)
    ]]
    await context.bot.send_message(
        chat_id=chat_id,
        text=t(lang, 'ask_rating', cafe_name=name),
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def receive_rating(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Saves star rating and asks for optional comment
    query = update.callback_query
    await query.answer()
    parts = query.data.split("_")
    # format: rate_{cafe_id}_{order_id}_{score}
    cafe_id = int(parts[1])
    order_id = int(parts[2])
    score = int(parts[3])
    context.user_data['rating_cafe_id'] = cafe_id
    context.user_data['rating_order_id'] = order_id
    context.user_data['rating_score'] = score
    lang = context.user_data.get('lang', 'uz')
    keyboard = [[InlineKeyboardButton(t(lang, 'btn_skip_comment'), callback_data="skip_comment")]]
    await query.edit_message_text(t(lang, 'ask_comment'), reply_markup=InlineKeyboardMarkup(keyboard))
    return RATING_COMMENT

async def receive_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Saves rating with comment
    lang = context.user_data.get('lang', 'uz')
    await save_rating_to_db(update, context, update.message.text.strip())
    await update.message.reply_text(t(lang, 'rating_saved'))
    return ConversationHandler.END

async def skip_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Saves rating without comment
    query = update.callback_query
    await query.answer()
    lang = context.user_data.get('lang', 'uz')
    await save_rating_to_db(update, context, None)
    await query.edit_message_text(t(lang, 'rating_saved'))
    return ConversationHandler.END

async def save_rating_to_db(update, context, comment):
    # Writes rating and updates cafe average
    user = await db.get_or_create_user(update.effective_chat.id)
    await db.save_rating(
        user_id=user['id'],
        cafe_id=context.user_data['rating_cafe_id'],
        order_id=context.user_data['rating_order_id'],
        score=context.user_data['rating_score'],
        comment=comment
    )

# ─────────────────────────────────────────
# QR TABLE STATUS
# ─────────────────────────────────────────

async def show_table_status(update: Update, context: ContextTypes.DEFAULT_TYPE, cafe_id, table_num):
    # Shows live table status when customer scans QR code
    lang = await db.get_user_language(update.effective_chat.id)
    tables = await db.get_all_tables(cafe_id)
    table = next((tb for tb in tables if tb['table_number'] == table_num), None)

    if not table:
        await update.message.reply_text(t(lang, 'error'))
        return ConversationHandler.END

    status = table['status']
    num = table['table_number']

    if status == 'available':
        if table['booked_until']:
            booked_time = datetime.fromisoformat(table['booked_until'])
            mins_left = max(0, int((booked_time - datetime.now()).total_seconds() / 60))
            time_str = booked_time.strftime('%H:%M')
            text = t(lang, 'table_status_soon', num=num, time=time_str, mins=mins_left)
        else:
            text = t(lang, 'table_status_available', num=num)
    else:
        text = t(lang, 'table_status_reserved', num=num)

    keyboard = [[InlineKeyboardButton(t(lang, 'btn_search'), callback_data="start_order")]]
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Cancels conversation and clears state
    lang = context.user_data.get('lang', 'uz')
    context.user_data.clear()
    await update.message.reply_text(t(lang, 'main_menu'))
    return ConversationHandler.END