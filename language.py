# languages.py — all bot text strings in Uzbek and Russian
# Never hardcode text anywhere else — always use STRINGS[lang]['key']

STRINGS = {
    'uz': {
        # --- GENERAL ---
        'welcome': (
            "Assalomu alaykum! 👋\n"
            "Narx botiga xush kelibsiz!\n"
            "Byudjetingizga mos ovqat toping va joyni band qiling.\n\n"
            "Tilni tanlang:"
        ),
        'language_set': "Til o'zgartirildi: O'zbek 🇺🇿",
        'main_menu': "Asosiy menyu. Nima qilmoqchisiz?",
        'btn_search': "🔍 Ovqat qidirish",
        'btn_my_orders': "📋 Mening buyurtmalarim",
        'btn_help': "ℹ️ Yordam",
        'btn_change_lang': "🌐 Tilni o'zgartirish",
        'error': "Xatolik yuz berdi. Iltimos qaytadan urinib ko'ring.",
        'cancel': "❌ Bekor qilish",
        'back': "⬅️ Orqaga",
        'confirm': "✅ Tasdiqlash",
        'skip': "⏭ O'tkazib yuborish",

        # --- LOCATION ---
        'ask_location': (
            "📍 Joylashuvingizni yuboring\n"
            "Siz yaqinidagi kafe va oshxonalarni ko'rsatamiz."
        ),
        'btn_share_location': "📍 Joylashuvni yuborish",
        'location_received': "Joylashuv qabul qilindi! Kafe qidirilmoqda...",
        'no_cafes_nearby': "Yaqin atrofda kafe topilmadi 😔 Boshqa joylashuvni sinab ko'ring.",

        # --- SEARCH ---
        'ask_budget': "💰 Maksimal byudjetingizni kiriting (so'mda):\nMasalan: 30000",
        'invalid_budget': "Iltimos faqat raqam kiriting. Masalan: 30000",
        'ask_food_type': (
            "🍽 Qanday ovqat izlayapsiz?\n"
            "Masalan: lagman, shashlik, osh\n"
            "Yoki o'tkazib yuboring."
        ),
        'searching': "Qidirilmoqda... 🔍",
        'no_results': "Byudjetingizga mos ovqat topilmadi 😔\nByudjetni oshirib ko'ring.",
        'results_header': "📍 Sizga yaqin kafeler:",

        # --- CAFE CARD ---
        'cafe_distance': "📍 {distance} km uzoqlikda",
        'cafe_rating': "⭐️ {rating} ({count} izoh)",
        'cafe_tables': "🪑 {count} ta joy mavjud",
        'cafe_partner': "📌 Hamkor kafe",
        'btn_view_cafe': "🏪 Ko'rish",
        'no_tables': "Hozircha bo'sh joy yo'q 😔",

        # --- MENU ---
        'menu_header': "📋 {cafe_name} menyusi:",
        'menu_item': "{name} — {price:,} so'm",
        'btn_add_item': "➕ Qo'shish",
        'btn_remove_item': "➖ Olib tashlash",
        'order_summary': "🧾 Buyurtma:\n{items}\n\nJami: {total:,} so'm",
        'btn_confirm_order': "✅ Buyurtmani tasdiqlash",
        'empty_order': "Hali hech narsa tanlanmagan.",

        # --- PRE-ORDER ---
        'order_sent': (
            "✅ Buyurtmangiz yuborildi!\n"
            "Kafe {timeout} daqiqa ichida tasdiqlashi kerak.\n"
            "Kutib turing..."
        ),
        'order_confirmed_by_restaurant': (
            "🎉 Buyurtmangiz tasdiqlandi!\n"
            "Endi stol band qilishingiz mumkin."
        ),
        'order_rejected': (
            "😔 Kafe buyurtmangizni qabul qila olmadi.\n"
            "Boshqa kafe tanlang."
        ),
        'order_timeout': (
            "⏰ Kafe {timeout} daqiqa ichida javob bermadi.\n"
            "Buyurtma bekor qilindi."
        ),

        # --- TABLE BOOKING ---
        'ask_table': "🪑 Stol tanlang:",
        'table_option': "Stol {num} — {capacity} kishilik",
        'ask_eta': (
            "🕐 Qancha vaqtdan keyin yetib kelasiz? (daqiqada)\n"
            "Masalan: 20"
        ),
        'invalid_eta': "Iltimos faqat raqam kiriting. Masalan: 20",
        'table_booked': "✅ Stol band qilindi! Buyurtma raqami: #{order_num}",

        # --- RECEIPT ---
        'receipt': (
            "🧾 Chek\n"
            "━━━━━━━━━━━━━━━━\n"
            "📦 Buyurtma: #{order_num}\n"
            "🏪 Kafe: {cafe_name}\n"
            "🪑 Stol: {table_num} ({capacity} kishilik)\n"
            "🕐 Yetib kelish: {eta} daqiqada\n"
            "━━━━━━━━━━━━━━━━\n"
            "{items}"
            "━━━━━━━━━━━━━━━━\n"
            "💰 Jami: {total:,} so'm\n"
            "✅ Oldindan to'lov: {deposit:,} so'm\n"
            "🎫 Bron to'lovi: {booking_fee:,} so'm\n"
            "💵 Kelganda to'lanadi: {remaining:,} so'm\n"
            "━━━━━━━━━━━━━━━━\n"
            "Rahmat! Xush kelibsiz 🙏"
        ),

        # --- PAYMENT ---
        'payment_info': (
            "💳 To'lov ma'lumotlari:\n"
            "Oldindan to'lov (30%): {deposit:,} so'm\n"
            "Bron to'lovi: {booking_fee:,} so'm\n"
            "Hozir to'lanadigan jami: {total_now:,} so'm"
        ),
        'btn_pay': "💳 To'lash",
        'payment_processing': "To'lov amalga oshirilmoqda... ⏳",
        'payment_success': "✅ To'lov muvaffaqiyatli amalga oshirildi!",

        # --- RATING ---
        'ask_rating': (
            "⭐️ {cafe_name} xizmatini baholang:\n"
            "1 — Yomon | 5 — A'lo"
        ),
        'ask_comment': "💬 Izoh qoldiring (ixtiyoriy):",
        'btn_skip_comment': "O'tkazib yuborish",
        'rating_saved': "✅ Bahoyingiz saqlandi. Rahmat!",
        'btn_rate': lambda i: f"{'⭐️' * i} {i}",

        # --- TABLE STATUS (QR) ---
        'table_status_available': (
            "🟢 Stol {num} — Bo'sh\n"
            "Hozir o'tirishingiz mumkin!"
        ),
        'table_status_soon': (
            "🟡 Stol {num} — {time} gacha bo'sh\n"
            "({mins} daqiqadan keyin band bo'ladi)"
        ),
        'table_status_reserved': (
            "🔴 Stol {num} — Band\n"
            "Iltimos boshqa stol tanlang."
        ),

        # --- ERRORS ---
        'session_expired': "Sessiya tugadi. /start bosing.",
        'cafe_not_found': "Kafe topilmadi.",
    },

    'ru': {
        # --- GENERAL ---
        'welcome': (
            "Добро пожаловать! 👋\n"
            "Добро пожаловать в Narx бот!\n"
            "Найдите еду по вашему бюджету и забронируйте место.\n\n"
            "Выберите язык:"
        ),
        'language_set': "Язык изменён: Русский 🇷🇺",
        'main_menu': "Главное меню. Что хотите сделать?",
        'btn_search': "🔍 Найти еду",
        'btn_my_orders': "📋 Мои заказы",
        'btn_help': "ℹ️ Помощь",
        'btn_change_lang': "🌐 Сменить язык",
        'error': "Произошла ошибка. Попробуйте ещё раз.",
        'cancel': "❌ Отмена",
        'back': "⬅️ Назад",
        'confirm': "✅ Подтвердить",
        'skip': "⏭ Пропустить",

        # --- LOCATION ---
        'ask_location': (
            "📍 Отправьте вашу геолокацию\n"
            "Покажем кафе и столовые рядом с вами."
        ),
        'btn_share_location': "📍 Отправить геолокацию",
        'location_received': "Локация получена! Ищем кафе...",
        'no_cafes_nearby': "Рядом не найдено кафе 😔 Попробуйте другое место.",

        # --- SEARCH ---
        'ask_budget': "💰 Введите максимальный бюджет (в сумах):\nНапример: 30000",
        'invalid_budget': "Пожалуйста, введите только цифры. Например: 30000",
        'ask_food_type': (
            "🍽 Что ищете?\n"
            "Например: лагман, шашлык, плов\n"
            "Или пропустите."
        ),
        'searching': "Идёт поиск... 🔍",
        'no_results': "По вашему бюджету ничего не найдено 😔\nПопробуйте увеличить бюджет.",
        'results_header': "📍 Кафе рядом с вами:",

        # --- CAFE CARD ---
        'cafe_distance': "📍 {distance} км от вас",
        'cafe_rating': "⭐️ {rating} ({count} отзывов)",
        'cafe_tables': "🪑 {count} мест свободно",
        'cafe_partner': "📌 Партнёрское кафе",
        'btn_view_cafe': "🏪 Посмотреть",
        'no_tables': "Свободных мест нет 😔",

        # --- MENU ---
        'menu_header': "📋 Меню {cafe_name}:",
        'menu_item': "{name} — {price:,} сум",
        'btn_add_item': "➕ Добавить",
        'btn_remove_item': "➖ Убрать",
        'order_summary': "🧾 Заказ:\n{items}\n\nИтого: {total:,} сум",
        'btn_confirm_order': "✅ Подтвердить заказ",
        'empty_order': "Ничего не выбрано.",

        # --- PRE-ORDER ---
        'order_sent': (
            "✅ Заказ отправлен!\n"
            "Кафе должно подтвердить в течение {timeout} минут.\n"
            "Ожидайте..."
        ),
        'order_confirmed_by_restaurant': (
            "🎉 Ваш заказ подтверждён!\n"
            "Теперь можете забронировать стол."
        ),
        'order_rejected': (
            "😔 Кафе не может принять ваш заказ.\n"
            "Выберите другое кафе."
        ),
        'order_timeout': (
            "⏰ Кафе не ответило за {timeout} минут.\n"
            "Заказ отменён."
        ),

        # --- TABLE BOOKING ---
        'ask_table': "🪑 Выберите стол:",
        'table_option': "Стол {num} — на {capacity} человек",
        'ask_eta': (
            "🕐 Через сколько минут прибудете?\n"
            "Например: 20"
        ),
        'invalid_eta': "Пожалуйста, введите только цифры. Например: 20",
        'table_booked': "✅ Стол забронирован! Номер заказа: #{order_num}",

        # --- RECEIPT ---
        'receipt': (
            "🧾 Чек\n"
            "━━━━━━━━━━━━━━━━\n"
            "📦 Заказ: #{order_num}\n"
            "🏪 Кафе: {cafe_name}\n"
            "🪑 Стол: {table_num} (на {capacity} человек)\n"
            "🕐 Прибытие через: {eta} мин\n"
            "━━━━━━━━━━━━━━━━\n"
            "{items}"
            "━━━━━━━━━━━━━━━━\n"
            "💰 Итого: {total:,} сум\n"
            "✅ Предоплата: {deposit:,} сум\n"
            "🎫 Сбор за бронь: {booking_fee:,} сум\n"
            "💵 Оплатить при получении: {remaining:,} сум\n"
            "━━━━━━━━━━━━━━━━\n"
            "Спасибо! Добро пожаловать 🙏"
        ),

        # --- PAYMENT ---
        'payment_info': (
            "💳 Детали оплаты:\n"
            "Предоплата (30%): {deposit:,} сум\n"
            "Сбор за бронь: {booking_fee:,} сум\n"
            "Итого сейчас: {total_now:,} сум"
        ),
        'btn_pay': "💳 Оплатить",
        'payment_processing': "Обработка платежа... ⏳",
        'payment_success': "✅ Оплата прошла успешно!",

        # --- RATING ---
        'ask_rating': (
            "⭐️ Оцените {cafe_name}:\n"
            "1 — Плохо | 5 — Отлично"
        ),
        'ask_comment': "💬 Оставьте комментарий (необязательно):",
        'btn_skip_comment': "Пропустить",
        'rating_saved': "✅ Оценка сохранена. Спасибо!",
        'btn_rate': lambda i: f"{'⭐️' * i} {i}",

        # --- TABLE STATUS (QR) ---
        'table_status_available': (
            "🟢 Стол {num} — Свободен\n"
            "Можете садиться!"
        ),
        'table_status_soon': (
            "🟡 Стол {num} — Свободен до {time}\n"
            "(через {mins} мин будет занят)"
        ),
        'table_status_reserved': (
            "🔴 Стол {num} — Занят\n"
            "Пожалуйста, выберите другой стол."
        ),

        # --- ERRORS ---
        'session_expired': "Сессия истекла. Нажмите /start.",
        'cafe_not_found': "Кафе не найдено.",
    }
}

def t(lang, key, **kwargs):
    # Helper function — gets string in correct language and fills in variables
    text = STRINGS.get(lang, STRINGS['uz']).get(key, f'[{key}]')
    if callable(text):
        return text
    if kwargs:
        return text.format(**kwargs)
    return text
