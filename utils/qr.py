# utils/qr.py — generates QR code images for each table in a cafe
import qrcode
import os
from io import BytesIO

def generate_table_qr(bot_username, cafe_id, table_number):
    # Creates a QR code that deep-links to the bot with cafe and table info
    deep_link = f"https://t.me/{bot_username}?start=cafe{cafe_id}_table{table_number}"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )
    qr.add_data(deep_link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    # Return image as bytes so it can be sent directly via Telegram
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer

def save_table_qr(bot_username, cafe_id, table_number, output_dir="qr_codes"):
    # Saves QR code as a PNG file to disk (useful for printing)
    os.makedirs(output_dir, exist_ok=True)
    deep_link = f"https://t.me/{bot_username}?start=cafe{cafe_id}_table{table_number}"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )
    qr.add_data(deep_link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    path = os.path.join(output_dir, f"cafe{cafe_id}_table{table_number}.png")
    img.save(path)
    return path
