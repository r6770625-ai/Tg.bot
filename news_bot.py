# api key c83f5de9d7ec4480ad2219c673e94095
# bot token 8434425935:AAGjGGh_OlCCSYhYqGVw3yGoKRZvvvCExR8

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import requests
import feedparser  # нужно установить: pip install feedparser

BOT_TOKEN = "8434425935:AAGjGGh_OlCCSYhYqGVw3yGoKRZvvvCExR8"
NEWS_API_KEY = "c83f5de9d7ec4480ad2219c673e94095"

user_settings = {}

# /start — выбор языка
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["Русский 🇷🇺", "Oʻzbekcha 🇺🇿"]]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    await update.message.reply_text(" Привет! Tanlang tilni / Выбери язык:", reply_markup=reply_markup)

# Основной обработчик сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip()

    # Если язык ещё не выбран
    if user_id not in user_settings:
        if "Русский" in text:
            user_settings[user_id] = {"lang": "ru"}
            keyboard = [["Россия 🇷🇺", "Узбекистан 🇺🇿"]]
            reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
            await update.message.reply_text("🗺 Выбери страну:", reply_markup=reply_markup)
            return

        elif "Oʻzbekcha" in text:
            user_settings[user_id] = {"lang": "uz"}
            keyboard = [["O‘zbekiston 🇺🇿", "Rossiya 🇷🇺"]]
            reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
            await update.message.reply_text("🗺 Mamlakatni tanlang:", reply_markup=reply_markup)
            return

        else:
            await update.message.reply_text(" Пожалуйста, выбери один из предложенных языков.")
            return

    # Если язык уже выбран
    lang = user_settings[user_id]["lang"]
    country_code = country_to_code(text)

    if not country_code:
        if lang == "ru":
            await update.message.reply_text(" Неверный выбор. Попробуй снова.")
        else:
            await update.message.reply_text(" Noto‘g‘ri tanlov. Qayta urinib ko‘ring.")
        return

    if lang == "ru":
        await update.message.reply_text(" Получаю последние новости...")
        articles = await get_news_ru(country_code)
    else:
        await update.message.reply_text(" So‘nggi yangiliklar olinmoqda...")
        articles = await get_news_uz()

    if not articles:
        if lang == "ru":
            await update.message.reply_text(" Сейчас нет свежих новостей.")
        else:
            await update.message.reply_text(" Hozircha yangiliklar yo‘q.")
        return

    for a in articles:
        await update.message.reply_text(f" {a['title']}\n {a['url']}")

# Получение русских новостей через NewsAPI
async def get_news_ru(country_code):
    url = f"https://newsapi.org/v2/top-headlines?country={country_code}&apiKey={NEWS_API_KEY}"
    response = requests.get(url)
    data = response.json()
    articles = data.get("articles", [])[:5]
    return [{"title": a.get("title", ""), "url": a.get("url", "")} for a in articles]

# Получение узбекских новостей через RSS
async def get_news_uz():
    rss_url = "https://dunyo.uz/feed"  # можно заменить на kun.uz/rss
    feed = feedparser.parse(rss_url)
    articles = []
    for entry in feed.entries[:5]:
        articles.append({"title": entry.title, "url": entry.link})
    return articles

# Определяем страну по названию
def country_to_code(name):
    mapping = {
        "Россия 🇷🇺": "ru",
        "Узбекистан 🇺🇿": "ru",  # NewsAPI не поддерживает uz
        "Rossiya 🇷🇺": "ru",
        "O‘zbekiston 🇺🇿": "uz"
    }
    return mapping.get(name)

# Настройка бота
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print(" Start ! ")
app.run_polling()


