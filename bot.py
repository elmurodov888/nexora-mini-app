import asyncio
import json
import os
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton

# 1) @BotFather'dan olgan tokeningizni shu yerga qo'ying
BOT_TOKEN = "8894692810:AAGyx0r29U2ak6XLWZS3E2bt4dT7m2RK3BA"

# 2) index.html joylashgan HTTPS manzil (GitHub Pages, Netlify va h.k.)
WEBAPP_URL = "https://afruzelmurodov6.github.io/nexora-miniapp/"

# 3) Admin bilan bog'lanish uchun username (@ belgisisiz)
ADMIN_USERNAME = "afruzelmurodov"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")
REVIEWS_FILE = os.path.join(BASE_DIR, "reviews.json")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


class ReviewStates(StatesGroup):
    waiting_review = State()


# ---------------- UMUMIY JSON YORDAMCHILARI ----------------
def load_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def save_json(path, data) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------------- FOYDALANUVCHI SAQLASH ----------------
def save_user(user: types.User) -> None:
    users = load_json(USERS_FILE, {})
    uid = str(user.id)
    now = datetime.now(timezone.utc).isoformat()
    if uid in users:
        users[uid]["last_seen"] = now
    else:
        users[uid] = {
            "id": user.id,
            "first_name": user.first_name or "",
            "last_name": user.last_name or "",
            "username": user.username or "",
            "first_seen": now,
            "last_seen": now,
        }
    save_json(USERS_FILE, users)


# ---------------- FIKRLAR (hammaga ko'rinadi) ----------------
def load_reviews() -> list:
    return load_json(REVIEWS_FILE, [])


def add_review(user: types.User, text: str) -> None:
    reviews = load_reviews()
    reviews.append({
        "user_id": user.id,
        "name": user.first_name or "Foydalanuvchi",
        "text": text.strip(),
        "ts": datetime.now(timezone.utc).isoformat(),
    })
    save_json(REVIEWS_FILE, reviews)


# ---------------- KLAVIATURALAR ----------------
def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Nexora Mini App'ni ochish", web_app=WebAppInfo(url=WEBAPP_URL))],
        [
            InlineKeyboardButton(text="🟡 Xizmatlar", callback_data="menu:xizmatlar"),
            InlineKeyboardButton(text="🟡 Portfolio", callback_data="menu:portfolio"),
        ],
        [
            InlineKeyboardButton(text="🟡 Narxlar", callback_data="menu:narxlar"),
            InlineKeyboardButton(text="🟡 Fikrlar", callback_data="menu:fikrlar"),
        ],
        [
            InlineKeyboardButton(text="🟡 Bog'lanish", callback_data="menu:boglanish"),
            InlineKeyboardButton(text="🟡 Sozlamalar", callback_data="menu:sozlamalar"),
        ],
    ])


def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="menu:back")]
    ])


def contact_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Admin", url=f"https://t.me/{ADMIN_USERNAME}")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="menu:back")],
    ])


def reviews_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✍️ Fikr qoldirish", callback_data="review:start")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="menu:back")],
    ])


def cancel_review_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="review:cancel")]
    ])


def welcome_text(name: str) -> str:
    return (
        f"✨ <b>Assalomu alaykum, {name}!</b>\n\n"
        "🟡 <b>NEXORA</b> ga xush kelibsiz — mutaxassislar va mijozlarni "
        "bir joyda birlashtiruvchi xizmatlar platformasi.\n\n"
        "Quyidagi bo'limlardan birini tanlang yoki to'g'ridan-to'g'ri "
        "ilovani oching 👇"
    )


# ---------------- /start: ANIMATSION SALOMLASHUV ----------------
@dp.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    await state.clear()
    save_user(message.from_user)
    name = message.from_user.first_name or "do'stim"

    await bot.send_chat_action(message.chat.id, "typing")
    msg = await message.answer("✨")
    await asyncio.sleep(0.35)
    await msg.edit_text("✨ ✨")
    await asyncio.sleep(0.35)
    await msg.edit_text("✨ ✨ ✨")
    await asyncio.sleep(0.35)
    await msg.edit_text("🟡 <b>NEXORA</b> yuklanmoqda...", parse_mode="HTML")
    await asyncio.sleep(0.5)

    await msg.edit_text(
        welcome_text(name),
        reply_markup=main_menu_keyboard(),
        parse_mode="HTML",
    )


# ---------------- MENYU BO'LIMLARI ----------------
MENU_CONTENT = {
    "xizmatlar": (
        "💼 <b>Xizmatlarimiz</b>\n\n"
        "🤖 Telegram Bot\n"
        "🌐 Veb-sayt\n"
        "📱 Mobil ilova\n"
        "🎨 Dizayn\n"
        "📣 SMM\n"
        "🧩 Boshqa (loyihaga qarab)\n\n"
        "Buyurtma berish uchun ilovani oching."
    ),
    "portfolio": (
        "📂 <b>Bajarilgan ishlarimiz</b>\n\n"
        "🤖 <b>SavdoBot</b> — onlayn do'kon uchun buyurtma qabul qiluvchi Telegram bot\n"
        "🌐 <b>ElitaHome</b> — ko'chmas mulk kompaniyasi uchun korporativ veb-sayt\n"
        "📱 <b>FitTrack</b> — mashg'ulotlarni kuzatuvchi mobil ilova\n"
        "🎨 <b>Zarafshon Cafe</b> — restoran uchun brend dizayni va menyu\n"
        "📣 <b>Glow Cosmetics</b> — Instagram sahifasini 3 baravar o'stirish (SMM)\n"
        "🤖 <b>TaxiGo Bot</b> — geolokatsiya bilan ishlaydigan taksi buyurtma boti\n\n"
        "<i>To'liq portfolio va skrinshotlar uchun admin bilan bog'laning.</i>"
    ),
    "narxlar": (
        "💰 <b>Taxminiy narxlar</b>\n\n"
        "🤖 Telegram Bot — 300 000 – 1 000 000 so'm\n"
        "🌐 Veb-sayt — 500 000 – 2 000 000 so'm\n"
        "📱 Mobil ilova — 1 000 000 – 3 000 000 so'm\n"
        "🎨 Dizayn — 100 000 – 400 000 so'm\n"
        "📣 SMM — 200 000 – 600 000 so'm\n\n"
        "<i>Aniq narx loyiha murakkabligiga qarab belgilanadi.</i>"
    ),
    "sozlamalar": (
        "⚙️ <b>Sozlamalar</b>\n\n"
        "🌐 Til: O'zbekcha\n"
        "🔔 Bildirishnomalar: yoqilgan\n\n"
        "<i>Qo'shimcha sozlamalar tez orada qo'shiladi.</i>"
    ),
}


def build_reviews_text() -> str:
    reviews = load_reviews()
    if not reviews:
        return (
            "⭐ <b>Mijozlar fikri</b>\n\n"
            "Hozircha fikrlar yo'q. Birinchi bo'lib fikr qoldiring 👇"
        )
    last = list(reversed(reviews))[:10]
    lines = ["⭐ <b>Mijozlar fikri</b>\n"]
    for r in last:
        lines.append(f"👤 <b>{r['name']}</b>\n{r['text']}\n")
    return "\n".join(lines)


@dp.callback_query(F.data.startswith("menu:"))
async def menu_callback(callback: types.CallbackQuery, state: FSMContext):
    key = callback.data.split(":", 1)[1]

    if key == "back":
        await state.clear()
        name = callback.from_user.first_name or "do'stim"
        await callback.message.edit_text(
            welcome_text(name),
            reply_markup=main_menu_keyboard(),
            parse_mode="HTML",
        )
        await callback.answer()
        return

    if key == "boglanish":
        await callback.message.edit_text(
            "📞 <b>Bog'lanish</b>\n\nSavol yoki taklifingiz bo'lsa, quyidagi tugma orqali "
            "adminga to'g'ridan-to'g'ri yozing:",
            reply_markup=contact_keyboard(),
            parse_mode="HTML",
        )
        await callback.answer()
        return

    if key == "fikrlar":
        await callback.message.edit_text(
            build_reviews_text(),
            reply_markup=reviews_keyboard(),
            parse_mode="HTML",
        )
        await callback.answer()
        return

    text = MENU_CONTENT.get(key)
    if text:
        await callback.message.edit_text(
            text,
            reply_markup=back_keyboard(),
            parse_mode="HTML",
        )
    await callback.answer()


# ---------------- FIKR QOLDIRISH ----------------
@dp.callback_query(F.data == "review:start")
async def review_start(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(ReviewStates.waiting_review)
    await callback.message.edit_text(
        "✍️ <b>Fikringizni yozing</b>\n\nXizmatimiz haqidagi fikringizni shu yerga yozib yuboring:",
        reply_markup=cancel_review_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer()


@dp.callback_query(F.data == "review:cancel")
async def review_cancel(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        build_reviews_text(),
        reply_markup=reviews_keyboard(),
        parse_mode="HTML",
    )
    await callback.answer("Bekor qilindi")


@dp.message(StateFilter(ReviewStates.waiting_review))
async def review_receive(message: types.Message, state: FSMContext):
    text = (message.text or "").strip()
    if not text:
        await message.answer("Iltimos, matn ko'rinishida fikr yuboring.")
        return

    add_review(message.from_user, text)
    await state.clear()

    await message.answer(
        "✅ Rahmat! Fikringiz qabul qilindi va endi barcha foydalanuvchilarga ko'rinadi.",
        reply_markup=reviews_keyboard(),
    )


async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())