"""
Telegram Kino Bot
=================
Ishlatish:
  1. pip install pyTelegramBotAPI
  2. BOT_TOKEN ni o'zgartiring
  3. MOVIES lug'atiga o'z kinolaringizni qo'shing
  4. python main.py

Kino qo'shish tartibi:
  MOVIES lug'atida kalit = kino kodi (masalan "001"),
  qiymat = kino ma'lumotlari dict.
"""

import telebot
from telebot import types

# ──────────────────────────────────────────────
# 1. BOT TOKEN — @BotFather dan olingan tokenni shu yerga yozing
# ──────────────────────────────────────────────
BOT_TOKEN = "8852084208:AAErGaZq5BJPKZ6SGI9mUkTAL6gQWQV--ys"

bot = telebot.TeleBot(BOT_TOKEN)

# ──────────────────────────────────────────────
# 2. KINOLAR MA'LUMOTLAR BAZASI
#    Har bir kino uchun:
#      "kod"  : {"title", "year", "genre", "description", "file_id" yoki "url"}
#
#    file_id — Telegramga bir marta yuborilgan video/hujjat ID si
#    url     — to'g'ridan-to'g'ri yuklab olinadigan havola (ixtiyoriy)
# ──────────────────────────────────────────────
MOVIES = {
    "001": {
        "title": "Avengers: Endgame",
        "year": 2019,
        "genre": "Fantastika / Aksyon",
        "description": (
            "Marvel Koinotining eng epik yakuni. "
            "Qahramonlar Thanos bilan yakuniy jangga kirishadi."
        ),
        "file_id": None,          # Telegramdan olingan file_id shu yerga
        "url": None,              # Yoki to'g'ridan-to'g'ri havola
        "poster": None,           # Poster rasm file_id yoki URL (ixtiyoriy)
    },
    "002": {
        "title": "Inception",
        "year": 2010,
        "genre": "Triller / Fantastika",
        "description": (
            "Dom Cobb tush ichida tush — xayol olamlarida josuslik qiluvchi "
            "mutaxassis. Endi uning vazifasi g'oyani o'g'irlash emas, balki joylashtirish."
        ),
        "file_id": None,
        "url": None,
        "poster": None,
    },
    "003": {
        "title": "Interstellar",
        "year": 2014,
        "genre": "Ilmiy-fantastika / Drama",
        "description": (
            "Yer o'layotgan paytda bir guruh astronavtlar yangi uy sayyorasi "
            "topish uchun qora tuynuk orqali o'tadi."
        ),
        "file_id": None,
        "url": None,
        "poster": None,
    },
}

# ──────────────────────────────────────────────
# 3. YORDAMCHI FUNKSIYALAR
# ──────────────────────────────────────────────

def build_movie_caption(movie: dict) -> str:
    """Kino haqida chiroyli matn shakllantiradi."""
    lines = [
        f"🎬 <b>{movie['title']}</b>",
        f"📅 Yil: {movie['year']}",
        f"🎭 Janr: {movie['genre']}",
        f"\n📝 {movie['description']}",
    ]
    return "\n".join(lines)


def send_movie(chat_id: int, movie: dict):
    """Kinoni foydalanuvchiga yuboradi."""
    caption = build_movie_caption(movie)

    # Agar poster mavjud bo'lsa — poster + matn yuboramiz
    if movie.get("poster"):
        try:
            bot.send_photo(chat_id, movie["poster"], caption=caption, parse_mode="HTML")
        except Exception:
            bot.send_message(chat_id, caption, parse_mode="HTML")
    else:
        bot.send_message(chat_id, caption, parse_mode="HTML")

    # Video / hujjat yuborish
    if movie.get("file_id"):
        try:
            bot.send_video(
                chat_id,
                movie["file_id"],
                caption=f"🎬 {movie['title']}",
                supports_streaming=True,
            )
        except Exception:
            try:
                bot.send_document(chat_id, movie["file_id"])
            except Exception as e:
                bot.send_message(chat_id, f"⚠️ Videoni yuborishda xatolik: {e}")

    elif movie.get("url"):
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton(
                text="📥 Kinoni yuklab olish",
                url=movie["url"],
            )
        )
        bot.send_message(
            chat_id,
            "🔗 Kinoni yuklab olish uchun tugmani bosing:",
            reply_markup=markup,
        )
    else:
        bot.send_message(
            chat_id,
            "⚠️ Bu kino hali bot ga yuklanmagan.\n"
            "Iltimos, keyinroq urinib ko'ring.",
        )


# ──────────────────────────────────────────────
# 4. HANDLER LER
# ──────────────────────────────────────────────

@bot.message_handler(commands=["start"])
def cmd_start(message: types.Message):
    """Foydalanuvchi /start bosganida chiqadigan xabar."""
    user_name = message.from_user.first_name or "Foydalanuvchi"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
    markup.add(types.KeyboardButton("📋 Barcha kinolar ro'yxati"))
    markup.add(types.KeyboardButton("ℹ️ Yordam"))

    bot.send_message(
        message.chat.id,
        f"👋 Salom, <b>{user_name}</b>!\n\n"
        "🎬 <b>Kino Botga xush kelibsiz!</b>\n\n"
        "Kinoni olish uchun <b>kino kodini</b> yuboring.\n"
        "Masalan: <code>001</code>, <code>002</code>, <code>003</code>\n\n"
        "📋 Barcha kinolar ro'yxatini ko'rish uchun pastdagi "
        "tugmani bosing yoki /list buyrug'ini yozing.",
        parse_mode="HTML",
        reply_markup=markup,
    )


@bot.message_handler(commands=["list"])
def cmd_list(message: types.Message):
    """Barcha mavjud kinolar ro'yxatini ko'rsatadi."""
    if not MOVIES:
        bot.send_message(message.chat.id, "❌ Hozircha kinolar yo'q.")
        return

    lines = ["🎬 <b>Mavjud kinolar ro'yxati:</b>\n"]
    for code, movie in MOVIES.items():
        lines.append(
            f"🔹 Kod: <code>{code}</code> — {movie['title']} ({movie['year']})"
        )
    lines.append("\n✏️ Kinoni olish uchun kodini yuboring.")

    bot.send_message(message.chat.id, "\n".join(lines), parse_mode="HTML")


@bot.message_handler(commands=["help"])
def cmd_help(message: types.Message):
    """Yordam xabari."""
    bot.send_message(
        message.chat.id,
        "ℹ️ <b>Bot haqida:</b>\n\n"
        "• Kino kodini yuboring → kino ma'lumotlari va video chiqadi\n"
        "• /list — barcha kinolar ro'yxati\n"
        "• /start — bosh menyu\n\n"
        "❓ Muammo bo'lsa admin bilan bog'laning.",
        parse_mode="HTML",
    )


@bot.message_handler(
    func=lambda m: m.text in ("📋 Barcha kinolar ro'yxati", "/list")
)
def btn_list(message: types.Message):
    cmd_list(message)


@bot.message_handler(func=lambda m: m.text in ("ℹ️ Yordam", "/help"))
def btn_help(message: types.Message):
    cmd_help(message)


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_movie_code(message: types.Message):
    """
    Foydalanuvchi matn yuborganida:
      - kino kodi bo'lsa → kinoni yuboradi
      - bo'lmasa → xato xabari
    """
    code = message.text.strip().lower()

    # Katta-kichik harfdan qat'i nazar qidirish
    movie = MOVIES.get(code) or MOVIES.get(code.upper()) or MOVIES.get(code.zfill(3))

    if movie:
        bot.send_chat_action(message.chat.id, "typing")
        bot.send_message(
            message.chat.id,
            f"✅ <b>{movie['title']}</b> topildi! Tayyorlanmoqda...",
            parse_mode="HTML",
        )
        send_movie(message.chat.id, movie)
    else:
        bot.send_message(
            message.chat.id,
            f"❌ <b>{message.text}</b> kodi bo'yicha kino topilmadi.\n\n"
            "📋 Mavjud kinolar ro'yxati uchun /list yozing.",
            parse_mode="HTML",
        )


# ──────────────────────────────────────────────
# 5. BOTNI ISHGA TUSHIRISH
# ──────────────────────────────────────────────

if __name__ == "__main__":
    print("🤖 Kino Bot ishga tushdi...")
    print(f"📦 Jami kinolar: {len(MOVIES)} ta")
    print("Toxtatish uchun Ctrl+C bosing.\n")

    bot.infinity_polling(timeout=20, long_polling_timeout=20)

# get_file_id.py — faqat file_id olish uchun
import telebot

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(content_types=["video", "document"])
def get_id(message):
    if message.video:
        fid = message.video.file_id
    else:
        fid = message.document.file_id
    bot.reply_to(message, f"file_id:\n`{fid}`", parse_mode="Markdown")

print("Video yuboring...")
bot.polling()