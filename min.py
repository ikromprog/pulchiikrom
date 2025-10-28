import asyncio
import json
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = "6727394719:AAFmDh44DO1V-EmXSC9k7r7waiWadJsWI3k"  # Tokeningizni ehtiyot qiling
ADMIN_ID = 2013148318  # Admin ID

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

CHANNELS = [
    ("https://t.me/reklama_only24", "🔹1"),
    ("https://t.me/elonchilari", "🔹2"),
    ("https://t.me/test_qiziqarlii", "🔹3"),
    ("https://t.me/gapjoy", "🔹4"),
]

keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text=name, url=url)] for url, name in CHANNELS
    ]
)

REFERRAL_BONUS = 500
MIN_WITHDRAW = 25000
DATA_FILE = "users.json"

bot = Bot(token=TOKEN)
dp = Dispatcher()


def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def subscribe_keyboard():
    kb = InlineKeyboardBuilder()
    for link, title in CHANNELS:
        kb.button(text=title, url=link)
        kb.row()  # Har bir tugmadan keyin yangi qator

    kb.button(text="✅", callback_data="check_subs")
    kb.row()
    return kb.as_markup()


@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    user_id = str(message.from_user.id)
    data = load_data()

    args = message.text.split()
    if len(args) > 1:
        ref_id = args[1]
        if ref_id != user_id:
            if user_id not in data:
                data[user_id] = {"balance": 0, "referrals": [], "invited_by": ref_id}
                if ref_id in data:
                    data[ref_id]["balance"] += REFERRAL_BONUS
                    data[ref_id]["referrals"].append(user_id)
                save_data(data)
    else:
        if user_id not in data:
            data[user_id] = {"balance": 0, "referrals": [], "invited_by": None}
            save_data(data)

    await message.answer(
        text=(
            f"👋 Salom, {message.from_user.first_name}!\n\n"
            "Bu bot orqali do‘stlaringizni chaqirib pul ishlashingiz mumkin 💸\n\n"
            "💰 Har bir do‘st uchun: 500 so‘m\n"
            "💵 Minimal yechish: 25 000 so‘m\n\n"

            "1-KANAL🔹 \n"
            "2-KANAL🔹 \n"
            "3-KANAL🔹 \n"
            "4-KANAL🔹 \n"
             "👇 Davom etishdan oldin barcha kanallarga obuna bo‘ling:\n"
        ),
        reply_markup=subscribe_keyboard(),
    )


# ✅ YANGILANGAN Obuna tekshirish
@dp.callback_query(lambda c: c.data == "check_subs")
async def check_subs(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    all_ok = True
    not_joined = []

    for link, title in CHANNELS:
        try:
            username = link.rstrip("/").split("/")[-1]
            member = await bot.get_chat_member(chat_id=f"@{username}", user_id=user_id)

            if member.status not in ("member", "administrator", "creator"):
                all_ok = False
                not_joined.append(title)

        except Exception as e:
            print(f"[XATO] Kanal: {title} | Sabab: {e}")
            all_ok = False
            not_joined.append(title)

    if all_ok:
        bot_username = (await bot.get_me()).username
        await callback.message.answer(
            "✅ Obuna tasdiqlandi!\n"
            "Endi siz referal dasturda ishtirok etishingiz mumkin 💰\n\n"
            f"🔗 Shaxsiy referal havolangiz:\n"
            f"https://t.me/{bot_username}?start={user_id}\n\n"
            "📊 Statistika  — /nechta"
        )
    else:
        await callback.message.answer(
            "🚫 Quyidagi kanallarga hali obuna bo‘lmagansiz:\n" +
            "\n".join(not_joined) +
            "\n\n❗ Iltimos, to‘liq obuna bo‘lib qayta tekshiring.",
            reply_markup=subscribe_keyboard()
        )


@dp.message(lambda m: m.text.lower() in ["/nechta", "📊 statistika"])
async def stat_cmd(message: types.Message):
    data = load_data()
    user_id = str(message.from_user.id)

    if user_id not in data:
        await message.answer("❌ Siz hali tizimda ro‘yxatdan o‘tmagansiz. /start bosing.")
        return

    balance = data[user_id]["balance"]
    refs = len(data[user_id]["referrals"])
    text = (
        f"📈 Sizning statistikangiz:\n\n"
        f"👥 Chaqirilgan do‘stlar: {refs} ta\n"
        f"💰 Balans: {balance} so‘m\n"
        f"💵 Minimal yechish: {MIN_WITHDRAW} so‘m\n" 
        f"💳Yechish /WITHDRAW \n"
        f"🔗 Sizning referal havolangiz:\n"
        f"https://t.me/{(await bot.get_me()).username}?start={user_id}"
    )

    await message.answer(text)


@dp.message(lambda m: m.text.lower() in ["💸 pulni yechish", "/withdraw"])
async def withdraw_cmd(message: types.Message):
    data = load_data()
    user_id = str(message.from_user.id)

    if user_id not in data:
        await message.answer("❌ Siz hali tizimda yo‘qsiz. /start bosing.")
        return

    balance = data[user_id]["balance"]

    if balance >= MIN_WITHDRAW:
        await message.answer("💸 So‘rov yuborildi! Adminlar 24 soat ichida to‘lovni amalga oshirishadi.")
        await bot.send_message(
            ADMIN_ID,
            f"💰 Pul yechish so‘rovi!\n\n"
            f"Foydalanuvchi: @{message.from_user.username}\n"
            f"ID: {user_id}\n"
            f"Balans: {balance} so‘m",
        )
    else:
        await message.answer(
            f"⚠️ Hozircha balansingiz yetarli emas.\n"
            f"💳Minimal: {MIN_WITHDRAW} so‘m\n"
            f"💰Joriy balans: {balance} so‘m\n"  
            f"📊STATISTIKA /nechta"
        )


# ✅ To‘g‘ri main chaqiruvi
async def main():
    print("🤖 Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
