# config.py — all settings in one place, change anything from here

# Your bot token from BotFather — paste it here
BOT_TOKEN = '7637722779:AAEf2lV1y-8Mi-yEw2pyAxZ1ClwTTLDNNBg'

# Your personal Telegram chat ID — get it from @userinfobot
ADMIN_CHAT_ID = "5800103260"

# Database file name
DB_NAME = "narx_bot.db"

# How much of the order total customer pays upfront (30%)
DEPOSIT_PERCENT = 0.30

# Flat booking fee in soum charged per reservation
BOOKING_FEE = 2000

# Commission taken from non-partner cafes per completed order (7%)
COMMISSION_RATE = 0.07

# Minutes restaurant has to confirm an order before auto-cancel
CONFIRMATION_TIMEOUT_MINS = 1

# Minutes before booked arrival time to mark table as reserved
TABLE_HOLD_BUFFER_MINS = 15

# Max distance in km to show cafes to user
MAX_DISTANCE_KM = 50


"""
config.py — Narx Bot Central Configuration
All settings live here. Never hardcode these values elsewhere.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ─── Telegram ────────────────────────────────────────────────────────────────

BOT_TOKEN = os.getenv("BOT_TOKEN", '7637722779:AAEf2lV1y-8Mi-yEw2pyAxZ1ClwTTLDNNBg')

# Your personal Telegram user ID — receives admin commands
ADMIN_ID = int(os.getenv("ADMIN_ID", "5800103260"))

# ─── Database ────────────────────────────────────────────────────────────────

DB_PATH = os.getenv("DB_PATH", "narx_bot.db")

# ─── Business Logic ──────────────────────────────────────────────────────────

# How long (seconds) the restaurant has to confirm/reject an order
ORDER_CONFIRM_TIMEOUT = 1 * 60  # 5 minutes

# How many minutes before ETA the table switches from 🟡 to 🔴
TABLE_LOCK_BEFORE_ARRIVAL = 15  # minutes

# Platform commission rate on non-partner cafes (0.07 = 7%)
COMMISSION_RATE = 0.07

# Flat booking fee charged to the customer every reservation (so'm)
BOOKING_FEE = 2_000

# Deposit percentage the customer pays upfront (0.30 = 30%)
DEPOSIT_RATE = 0.30

# ─── Search & Discovery ───────────────────────────────────────────────────────

# Maximum distance (km) to show cafes in search results
MAX_SEARCH_RADIUS_KM = 5.0

# Maximum number of cafes returned in one search
MAX_CAFE_RESULTS = 10

# ─── Supported Languages ─────────────────────────────────────────────────────

SUPPORTED_LANGUAGES = ["uz", "ru"]
DEFAULT_LANGUAGE = "uz"

# ─── Payment (mocked for demo) ────────────────────────────────────────────────

# Set to True when real Payme/Click integration is ready
PAYMENT_ENABLED = False
PAYME_MERCHANT_ID = os.getenv("PAYME_MERCHANT_ID", "")
CLICK_SERVICE_ID = os.getenv("CLICK_SERVICE_ID", "")

# ─── QR Codes ────────────────────────────────────────────────────────────────

# Deep-link base for table QR codes — resolves to t.me/YourBot?start=table_<id>
BOT_USERNAME = os.getenv("BOT_USERNAME", "narx_tashkent_bot")
QR_OUTPUT_DIR = "qr_codes"

# ─── Misc ────────────────────────────────────────────────────────────────────

# Minimum rating to display the star (cosmetic threshold)
MIN_DISPLAY_RATING = 1.0

# After this many ratings, the cafe rating is considered reliable
RATING_RELIABLE_THRESHOLD = 5