



import logging
import json
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.dispatcher import FSMContext

# ------------ Sozlamalar ------------
API_TOKEN = "8188983358:AAEKakzSGdn21ZcTEfXIWXvz6JubwkuqC4w"
ADMINS = [6675459322]
DATA_FILE = "data.json"
ADMIN_NICK = "@Said_savdo_01"


logging.basicConfig(level=logging.INFO)
bot = Bot(API_TOKEN, parse_mode="HTML")
dp = Dispatcher(bot, storage=MemoryStorage())

# ------------ JSON bilan ishlash ------------
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"telefonlar": [], "aksessuarlar": [], "buyurtmalar": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ------------ States ------------
class AdminStates(StatesGroup):
    add_phone = State()
    add_acc = State()

class CancelStates(StatesGroup):
    choosing_order = State()

# ------------ Keyboardlar ------------
def admin_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📱 Telefon qo‘shish", "🛠 Aksessuar qo‘shish")
    kb.add("🛒 Buyurtmalarni ko‘rish", "🗑 Buyum o‘chirish")
    return kb

def user_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📱 Telefonlar", "🛠 Aksessuarlar")
    kb.add("🛒 Zakaz qilish", "🛑 Buyurtmani bekor qilish")
    kb.add(f"👤 Admin: {ADMIN_NICK}")
    return kb

class OrderStates(StatesGroup):
    phone = State()
    location = State()


def cancel_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("◀️ Bekor qilish")
    return kb

@dp.message_handler(commands="start")
async def start(msg: types.Message):
    if msg.from_user.id in ADMINS:
        await msg.answer("👑 Admin paneliga xush kelibsiz!", reply_markup=admin_keyboard())
    else:
        await msg.answer("Xush kelibsiz bizda telefonlar va aksasuarlar zakaz qilshiz mumkun bizda dastavka tekin butun toshkent shahariga!", reply_markup=user_keyboard())

# ===================================================
# ADMIN PANEL
# ===================================================

# -------- Telefon qo‘shish --------
@dp.message_handler(lambda m: m.text == "📱 Telefon qo‘shish")
async def add_phone_start(msg: types.Message):
    if msg.from_user.id not in ADMINS: return
    await msg.answer("📱 Telefonni shu formatda yuboring:\n<b>Model - Narxi</b>", reply_markup=cancel_keyboard())
    await AdminStates.add_phone.set()

@dp.message_handler(state=AdminStates.add_phone)
async def add_phone(msg: types.Message, state: FSMContext):
    if msg.text == "◀️ Bekor qilish":
        await state.finish()
        await msg.answer("❌ Bekor qilindi", reply_markup=admin_keyboard())
        return

    try:
        name, price = msg.text.split(" - ")
        price = int(price.replace("so'm", "").strip())
    except:
        await msg.answer("❌ Format xato!\n<b>Model - Narxi</b>")
        return

    data = load_data()
    data["telefonlar"].append({"name": name, "price": price})
    save_data(data)

    await msg.answer(f"✅ Qo‘shildi: <b>{name}</b>", reply_markup=admin_keyboard())
    await state.finish()

# -------- Aksessuar qo‘shish --------
@dp.message_handler(lambda m: m.text == "🛠 Aksessuar qo‘shish")
async def add_acc_start(msg: types.Message):
    if msg.from_user.id not in ADMINS: return
    await msg.answer("Aksessuarni shu formatda yuboring:\n<b>Nomi - Narxi</b>", reply_markup=cancel_keyboard())
    await AdminStates.add_acc.set()

@dp.message_handler(state=AdminStates.add_acc)
async def add_acc(msg: types.Message, state: FSMContext):
    if msg.text == "◀️ Bekor qilish":
        await state.finish()
        await msg.answer("❌ Bekor qilindi", reply_markup=admin_keyboard())
        return

    try:
        name, price = msg.text.split(" - ")
        price = int(price.replace("so'm", "").strip())
    except:
        await msg.answer("❌ Format xato!")
        return

    data = load_data()
    data["aksessuarlar"].append({"name": name, "price": price})
    save_data(data)

    await msg.answer(f"✅ Qo‘shildi: <b>{name}</b>", reply_markup=admin_keyboard())
    await state.finish()

# -------- Buyurtmalarni ko‘rish --------
@dp.message_handler(lambda m: m.text == "🛒 Buyurtmalarni ko‘rish")
async def view_orders(msg: types.Message):
    if msg.from_user.id not in ADMINS: return
    data = load_data()

    if not data["buyurtmalar"]:
        await msg.answer("📭 Buyurtmalar yo‘q")
        return

    out = "<b>🛒 Buyurtmalar:</b>\n\n"
    for o in data["buyurtmalar"]:
        out += f"👤 User ID: {o['user_id']}\n📦 {o['item']}\n💰 {o['price']} so'm\n\n"

    await msg.answer(out)

# -------- Buyum o‘chirish --------
@dp.message_handler(lambda m: m.text == "🗑 Buyum o‘chirish")
async def delete_menu(msg: types.Message):
    if msg.from_user.id not in ADMINS: return

    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📱 Telefonlar", callback_data="del:telefonlar"))
    kb.add(types.InlineKeyboardButton("🛠 Aksessuarlar", callback_data="del:aksessuarlar"))

    await msg.answer("Qaysi bo‘limdan o‘chirasiz?", reply_markup=kb)

@dp.callback_query_handler(lambda c: c.data.startswith("del:"))
async def choose_delete_category(c: types.CallbackQuery):
    cat = c.data.split(":")[1]
    data = load_data()[cat]

    kb = types.InlineKeyboardMarkup()
    for i, item in enumerate(data):
        kb.add(types.InlineKeyboardButton(f"{item['name']} - {item['price']}", callback_data=f"remove:{cat}:{i}"))

    await c.message.answer("O‘chirish uchun item tanlang:", reply_markup=kb)
    await c.answer()

@dp.callback_query_handler(lambda c: c.data.startswith("buy:"))
async def buy_item(c: types.CallbackQuery, state: FSMContext):
    _, cat, index = c.data.split(":")
    index = int(index)

    data = load_data()
    item = data[cat][index]

    await state.update_data(item=item)
    await c.message.answer(
        "☎️ Telefon raqamingizni yuboring",
        reply_markup=types.ReplyKeyboardMarkup(
            resize_keyboard=True
        ).add(types.KeyboardButton("📞 Raqam yuborish", request_contact=True))
    )

    await OrderStates.phone.set()
    await c.answer()


@dp.callback_query_handler(lambda c: c.data.startswith("remove:"))
async def remove_item(c: types.CallbackQuery):
    _, cat, index = c.data.split(":")
    index = int(index)

    data = load_data()
    removed = data[cat].pop(index)
    save_data(data)

    await c.message.answer(f"🗑 O‘chirildi: <b>{removed['name']}</b>", reply_markup=admin_keyboard())
    await c.answer()

@dp.message_handler(content_types=types.ContentType.CONTACT, state=OrderStates.phone)
async def get_phone(msg: types.Message, state: FSMContext):
    await state.update_data(phone=msg.contact.phone_number)

    await msg.answer(
        "📍 Lokatsiyangizni yuboring",
        reply_markup=types.ReplyKeyboardMarkup(
            resize_keyboard=True
        ).add(types.KeyboardButton("📍 Lokatsiya yuborish", request_location=True))
    )

    await OrderStates.location.set()


# ===================================================
# USER PANEL
# ===================================================

# -------- Telefonlar --------
@dp.message_handler(lambda m: m.text == "📱 Telefonlar")
async def show_phones(msg: types.Message):
    phones = load_data()["telefonlar"]
    if not phones:
        await msg.answer("📭 Telefonlar yo‘q")
        return

    out = "<b>📱 Telefonlar:</b>\n\n"
    for t in phones:
        out += f"• {t['name']} — {t['price']} so'm\n"

    await msg.answer(out)

# -------- Aksessuarlar --------
@dp.message_handler(lambda m: m.text == "🛠 Aksessuarlar")
async def show_acc(msg: types.Message):
    acc = load_data()["aksessuarlar"]
    if not acc:
        await msg.answer("📭 Aksessuarlar yo‘q")
        return

    out = "<b>🛠 Aksessuarlar:</b>\n\n"
    for a in acc:
        out += f"• {a['name']} — {a['price']} so'm\n"

    await msg.answer(out)

# -------- Zakaz qilish --------
@dp.message_handler(lambda m: m.text == "🛒 Zakaz qilish")
async def make_order(msg: types.Message):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📱 Telefonlar", callback_data="order:telefonlar"))
    kb.add(types.InlineKeyboardButton("🛠 Aksessuarlar", callback_data="order:aksessuarlar"))
    await msg.answer("Nima zakaz qilasiz?", reply_markup=kb)

@dp.callback_query_handler(lambda c: c.data.startswith("order:"))
async def choose_order_category(c: types.CallbackQuery):
    cat = c.data.split(":")[1]
    items = load_data()[cat]

    kb = types.InlineKeyboardMarkup()
    for i, item in enumerate(items):
        kb.add(types.InlineKeyboardButton(f"{item['name']} - {item['price']}",
                                          callback_data=f"buy:{cat}:{i}"))
    await c.message.answer("Model tanlang:", reply_markup=kb)
    await c.answer()

@dp.callback_query_handler(lambda c: c.data.startswith("buy:"))
async def buy_item(c: types.CallbackQuery):
    _, cat, index = c.data.split(":")
    index = int(index)

    data = load_data()
    item = data[cat][index]

    order = {
        "user_id": c.from_user.id,
        "item": item["name"],
        "price": item["price"]
    }
    data["buyurtmalar"].append(order)
    save_data(data)

    await c.message.answer(f"✅ Buyurtma qabul qilindi:\n<b>{item['name']}</b>")

    for admin in ADMINS:
        try:
            await bot.send_message(admin,
                                   f"🆕 <b>Yangi buyurtma</b>\n"
                                   f"👤 User ID: {c.from_user.id}\n"
                                   f"📦 {item['name']}\n"
                                   f"💰 {item['price']} so'm")
        except:
            pass

    await c.answer()

# ===================================================
# USER BUYURTMA BEKOR QILISH
# ===================================================
@dp.message_handler(lambda m: m.text == "🛑 Buyurtmani bekor qilish")
async def user_cancel_start(msg: types.Message):
    data = load_data()
    orders = [o for o in data["buyurtmalar"] if o["user_id"] == msg.from_user.id]

    if not orders:
        await msg.answer("📭 Sizda buyurtmalar yo‘q")
        return

    kb = types.InlineKeyboardMarkup()

    for i, o in enumerate(orders):
        kb.add(types.InlineKeyboardButton(f"{o['item']} — {o['price']} so'm",
                                          callback_data=f"user_cancel:{i}"))

    await msg.answer("Qaysi buyurtmani bekor qilmoqchisiz?", reply_markup=kb)
    await CancelStates.choosing_order.set()

@dp.message_handler(content_types=types.ContentType.LOCATION, state=OrderStates.location)
async def get_location(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    item = data["item"]
    phone = data["phone"]
    location = msg.location

    order = {
        "user_id": msg.from_user.id,
        "item": item["name"],
        "price": item["price"],
        "phone": phone,
        "location": {
            "lat": location.latitude,
            "lon": location.longitude
        }
    }

    all_data = load_data()
    all_data["buyurtmalar"].append(order)
    save_data(all_data)

    await msg.answer("✅ Buyurtma qabul qilindi!", reply_markup=user_keyboard())

    for admin in ADMINS:
        await bot.send_message(
            admin,
            f"🆕 <b>Yangi buyurtma</b>\n"
            f"👤 User ID: {msg.from_user.id}\n"
            f"📦 {item['name']}\n"
            f"💰 {item['price']} so'm\n"
            f"☎️ {phone}"
        )
        await bot.send_location(admin, location.latitude, location.longitude)

    await state.finish()

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
