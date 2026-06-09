# bot.py — entry point, registers all handlers and starts the bot
import asyncio
import sys
import logging

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ConversationHandler, filters
)

import config
from database import Database
from handlers.customer import (
    start, set_language, receive_location, receive_district,
    receive_budget, receive_category, skip_food_type,
    show_cafe, show_cafe_categories, show_cafe_category_items,
    change_category, keep_category, switch_category,
    restart, cancel_payment, skip_table, handle_global_text,
    back_to_cafes, go_main_menu, add_item, remove_item,
    confirm_order, select_table, show_tables, handle_eta_input,
    process_payment, cancel_order, extend_time, restart_browsing,
    receive_rating, receive_comment, skip_comment, cancel,
    LANGUAGE, LOCATION, BUDGET, FOOD_TYPE,
    SELECT_CAFE, SELECT_ITEMS, CONFIRM_ORDER,
    SELECT_TABLE, ETA, PAYMENT, RATING, RATING_COMMENT
)
from handlers.restaurant import (
    restaurant_confirm, restaurant_reject,
    restaurant_complete, show_tables_status,
    update_price, add_menu_item, remove_menu_item
)
from handlers.admin import (
    stats, blast, add_cafe, set_partner, generate_qr_codes, stop_bot
)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def main():
    app = ApplicationBuilder()\
        .token(config.BOT_TOKEN)\
        .build()

    # ─────────────────────────────────────────
    # CUSTOMER CONVERSATION
    # Everything customer-side lives here
    # ─────────────────────────────────────────
    customer_conv = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            LANGUAGE: [
                CallbackQueryHandler(set_language, pattern='^lang_')
            ],
            LOCATION: [
                MessageHandler(filters.LOCATION, receive_location),
                CallbackQueryHandler(receive_district, pattern='^district_')
            ],
            BUDGET: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_budget)
            ],
            FOOD_TYPE: [
                CallbackQueryHandler(receive_category, pattern='^cat_'),
                CallbackQueryHandler(skip_food_type, pattern='^skip_food$')
            ],
            SELECT_CAFE: [
                CallbackQueryHandler(show_cafe, pattern='^cafe_'),
                CallbackQueryHandler(change_category, pattern='^change_category$'),
                CallbackQueryHandler(keep_category, pattern='^keep_category$'),
                CallbackQueryHandler(receive_category, pattern='^cat_'),
                CallbackQueryHandler(skip_food_type, pattern='^skip_food$'),
            ],
            SELECT_ITEMS: [
                CallbackQueryHandler(add_item, pattern='^add_'),
                CallbackQueryHandler(remove_item, pattern='^rem_'),
                CallbackQueryHandler(confirm_order, pattern='^confirm_order$'),
                CallbackQueryHandler(back_to_cafes, pattern='^back_to_cafes$'),
                CallbackQueryHandler(change_category, pattern='^change_category$'),
                CallbackQueryHandler(keep_category, pattern='^keep_category$'),
                CallbackQueryHandler(show_cafe_category_items, pattern='^cafecat_'),
                CallbackQueryHandler(switch_category, pattern='^switchcat_'),
                CallbackQueryHandler(receive_category, pattern='^cat_'),
                CallbackQueryHandler(skip_food_type, pattern='^skip_food$'),
            ],
            CONFIRM_ORDER: [
                CallbackQueryHandler(show_tables, pattern='^book_table_'),
                CallbackQueryHandler(back_to_cafes, pattern='^back_to_cafes$'),
                CallbackQueryHandler(go_main_menu, pattern='^main_menu$'),
                CallbackQueryHandler(skip_table, pattern='^skip_table_'),
                CallbackQueryHandler(change_category, pattern='^change_category$'),
                CallbackQueryHandler(keep_category, pattern='^keep_category$'),
                CallbackQueryHandler(receive_category, pattern='^cat_'),
                CallbackQueryHandler(cancel_order, pattern='^cancel_order_'),
            ],
            SELECT_TABLE: [
                CallbackQueryHandler(select_table, pattern='^table_')
            ],
            ETA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_eta_input)
            ],
            PAYMENT: [
                CallbackQueryHandler(process_payment, pattern='^pay_order_'),
                CallbackQueryHandler(cancel_payment, pattern='^cancel_payment$')
            ],
            RATING: [
                CallbackQueryHandler(receive_rating, pattern='^rate_')
            ],
            RATING_COMMENT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_comment),
                CallbackQueryHandler(skip_comment, pattern='^skip_comment$')
            ],
        },
        fallbacks=[
            CommandHandler('cancel', cancel),
            CommandHandler('start', start),
        ],
        allow_reentry=True,
        per_message=False,
    )

    # Conversation first
    app.add_handler(customer_conv)

    # ─────────────────────────────────────────
    # OUTSIDE CONVERSATION HANDLERS
    # Only things triggered from restaurant/admin side
    # or after conversation ends
    # ─────────────────────────────────────────

    # Payment triggered by restaurant confirm
    app.add_handler(CallbackQueryHandler(process_payment, pattern='^pay_order_'))
    app.add_handler(CallbackQueryHandler(skip_table, pattern='^skip_table_'))
    app.add_handler(CallbackQueryHandler(extend_time, pattern='^extend_'))

    # Restart and main menu — work after conversation ends
    app.add_handler(CallbackQueryHandler(restart, pattern='^restart$'))
    app.add_handler(CallbackQueryHandler(go_main_menu, pattern='^main_menu$'))
    

    
    
    # Rating — triggered after order complete from restaurant side
    app.add_handler(CallbackQueryHandler(receive_rating, pattern='^rate_'))

    # Restaurant handlers
    app.add_handler(CallbackQueryHandler(restaurant_confirm, pattern='^rest_confirm_'))
    app.add_handler(CallbackQueryHandler(restaurant_reject, pattern='^rest_reject_'))
    app.add_handler(CallbackQueryHandler(restaurant_complete, pattern='^rest_complete_'))

    # Restaurant commands
    app.add_handler(CommandHandler('tables', show_tables_status))
    app.add_handler(CommandHandler('updateprice', update_price))
    app.add_handler(CommandHandler('additem', add_menu_item))
    app.add_handler(CommandHandler('removeitem', remove_menu_item))

    # Admin commands
    app.add_handler(CommandHandler('stats', stats))
    app.add_handler(CommandHandler('blast', blast))
    app.add_handler(CommandHandler('addcafe', add_cafe))
    app.add_handler(CommandHandler('setpartner', set_partner))
    app.add_handler(CommandHandler('qr', generate_qr_codes))
    app.add_handler(CommandHandler('stop', stop_bot))
    
    return app


if __name__ == '__main__':

    async def run():
        db = Database()
        await db.connect()
        logger.info("Database ready.")
        app = main()
        logger.info("Narx Bot ishga tushdi!")
        async with app:
            await app.start()
            await app.updater.start_polling(drop_pending_updates=True)
            await asyncio.Event().wait()
            await app.updater.stop()
            await app.stop()

    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(run())
