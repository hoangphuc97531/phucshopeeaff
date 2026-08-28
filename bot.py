import re
import urllib.parse
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

TELEGRAM_BOT_TOKEN = "8651492455:AAGqtGH4ixqYgDNRfJIUjy9gM8nNGX2neE0"
AFFILIATE_ID = "17393100635"

def extract_url(text):
    regex = r'(https?://(?:vn\.shp\.ee|shopee\.vn|s\.shopee\.vn)[^\s]+)'
    urls = re.findall(regex, text)
    return urls[0] if urls else None

def get_real_url(short_url):
    try:
        session = requests.Session()
        res = session.get(short_url, allow_redirects=True, timeout=5)
        return res.url
    except Exception:
        return short_url

def create_aff_link(origin_url, affiliate_id, sub_id):
    encoded_origin = urllib.parse.quote(origin_url, safe='')
    return f"https://s.shopee.vn/an_redir?origin_link={encoded_origin}&affiliate_id={affiliate_id}&sub_id={sub_id}&deep_and_deferred=1"

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Chào bạn! Hãy gửi link Shopee vào đây để lấy link hoàn tiền nhé.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    found_url = extract_url(message.text)
    if not found_url:
        return

    user = message.from_user
    username = user.username if user.username else user.first_name
    sub_id = urllib.parse.quote(str(username), safe='')

    target_url = get_real_url(found_url)
    aff_link = create_aff_link(target_url, AFFILIATE_ID, sub_id)

    reply_text = (
        f"@{username}, link hoàn tiền hoa hồng đây ạ:\n\n"
        f"📌 Link đặt hàng: {aff_link}\n\n"
        f"⚠️ Lưu ý: Xoá giỏ hàng cũ -> Bấm link -> Mua ngay -> Áp mã giảm -> Đặt hàng.\n"
        f"❌ Tuyệt đối không vào Live hoặc Shopee Video để tránh mất hoa hồng."
    )

    await message.reply_text(reply_text)

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot đang chạy thành công...")
    app.run_polling()
