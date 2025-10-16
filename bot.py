import os
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
DB_PATH = "data/WhatShouldiRead.db"

def dbConnect():
    return sqlite3.connect(DB_PATH)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📚 ژانرها", callback_data="show_genres")],
        [InlineKeyboardButton("ℹ️ راهنما", callback_data="show_help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 سلام بر دوست کتاب‌دوست!\n"
        "من بات «چی بخونم؟📖» هستم.\n"
        "با من می‌تونی بین ژانرهای مختلف بچرخی و کتاب جدید پیدا کنی 😄",
        reply_markup=reply_markup
    )

async def help_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🆘 *راهنما*\n\n"
        "🔹 /start – نمایش منوی اصلی\n"
        "🔹 /genres – فهرست ژانرهای کتاب‌ها\n"
        "🔹 /help – نمایش همین راهنما\n\n"
        "کافیه ژانر مورد نظرت رو انتخاب کنی تا کتاب‌هاش نمایش داده بشن 📚",
        parse_mode="Markdown"
    )

async def genres(update: Update, context: ContextTypes.DEFAULT_TYPE, page=0, query=None):
    conn = dbConnect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM genres WHERE name!='Unknown' AND description!='Unknown' ORDER BY id")
    all_genres = cursor.fetchall()
    conn.close()

    if not all_genres:
        msg = update.message or (query and query.message)
        await msg.reply_text("⚠️ هیچ ژانری پیدا نشد!")
        return

    per_page = 4
    start_idx = page * per_page
    end_idx = start_idx + per_page
    page_genres = all_genres[start_idx:end_idx]

    buttons = []
    for i in range(0, len(page_genres), 2):
        row = []
        for j in range(2):
            if i + j < len(page_genres):
                gid, name = page_genres[i + j]
                row.append(InlineKeyboardButton(name, callback_data=f"genre_{gid}_0"))
        buttons.append(row)

    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton("صفحه قبل ⬅️", callback_data=f"genres_page_{page-1}"))
    if end_idx < len(all_genres):
        nav_row.append(InlineKeyboardButton("➡️ صفحه بعد", callback_data=f"genres_page_{page+1}"))
    if nav_row:
        buttons.append(nav_row)

    keyboard = InlineKeyboardMarkup(buttons)
    msg = update.message or (query and query.message)
    if query:
        await query.edit_message_text("📂 *فهرست ژانرها:*", parse_mode="Markdown", reply_markup=keyboard)
    else:
        await msg.reply_text("📂 *فهرست ژانرها:*", parse_mode="Markdown", reply_markup=keyboard)

async def genre_books(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "show_genres":
        await genres(update, context, query=query)
        return

    if data == "show_help":
        await query.edit_message_text(
            "🆘 *راهنما*\n\n"
            "🔹 /start – نمایش منوی اصلی\n"
            "🔹 /genres – فهرست ژانرهای کتاب‌ها\n"
            "🔹 /help – نمایش همین راهنما\n",
            parse_mode="Markdown"
        )
        return

    if data.startswith("genres_page_"):
        page = int(data.split("_")[-1])
        await genres(update, context, page=page, query=query)
        return

    _, genre_id, book_idx = data.split("_")
    genre_id = int(genre_id)
    book_idx = int(book_idx)

    conn = dbConnect()
    cursor = conn.cursor()
    cursor.execute("SELECT name, description FROM genres WHERE id=?", (genre_id,))
    genre_row = cursor.fetchone()
    cursor.execute(
        "SELECT title, author, summary, rating, link FROM books WHERE genre_id=? AND title!='Unknown'",
        (genre_id,)
    )
    books = cursor.fetchall()
    conn.close()

    if not genre_row or not books:
        await query.edit_message_text("⚠️ کتابی برای این ژانر وجود ندارد.")
        return

    genre_name, genre_desc = genre_row

    title, author, summary, rating, link = books[book_idx]
    short_summary = (summary[:700] + "...") if len(summary) > 700 else summary
    text = (
        f"📚 *{title}*\n"
        f"👤 {author}\n"
        f"⭐ {rating}\n"
        f"🔗 [لینک کتاب]({link})\n\n"
        f"📝 {short_summary}"
    )

    buttons = []
    nav_row = []
    if book_idx > 0:
        nav_row.append(InlineKeyboardButton("📖 کتاب قبلی", callback_data=f"genre_{genre_id}_{book_idx-1}"))
    if book_idx + 1 < len(books):
        nav_row.append(InlineKeyboardButton("📖 کتاب بعدی", callback_data=f"genre_{genre_id}_{book_idx+1}"))
    if nav_row:
        buttons.append(nav_row)
    buttons.append([InlineKeyboardButton("🔙 بازگشت به ژانرها", callback_data="show_genres")])

    keyboard = InlineKeyboardMarkup(buttons)
    await query.edit_message_text(text, reply_markup=keyboard, parse_mode="Markdown")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_message))
app.add_handler(CommandHandler("genres", genres))
app.add_handler(CallbackQueryHandler(genre_books))

print("🤖 Bot is running...")
app.run_polling()
