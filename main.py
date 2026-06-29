from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from bot.DB.manager import is_registered, get_lang, get_stats, init_user, set_lang
from bot.DB.modules import get_all_users, get_user
from bot.locales import get_text
from bot.buttons.inline import lang_keyboard
from bot.buttons.reply import main_keyboard, location_keyboard
from states import FindGasState, BroadcastState
from env_data import ADMIN_IDS

router = Router()


# ─── TIL O'ZGARTIRISH ────────────────────────────────────────
@router.message(F.text.in_(["🌐 Tilni o'zgartirish", "🌐 Сменить язык"]))
async def change_lang(message: types.Message):
    await message.answer(get_text("uz", "choose_lang"), reply_markup=lang_keyboard())


# ─── YORDAM ──────────────────────────────────────────────────
@router.message(F.text.in_(["ℹ️ Yordam", "ℹ️ Помощь"]))
async def help_cmd(message: types.Message):
    lang = get_lang(message.from_user.id)
    await message.answer(get_text(lang, "help_text"))


# ─── ZAPRAVKA TOPISH ─────────────────────────────────────────
@router.message(F.text.in_(["⛽ Yaqin zapravka topish", "⛽ Найти ближайшую заправку"]))
async def find_gas_start(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    if not is_registered(message.from_user.id):
        await message.answer(get_text(lang, "not_registered"))
        return
    await message.answer(get_text(lang, "send_location"), reply_markup=location_keyboard(lang))
    await state.set_state(FindGasState.location)


@router.message(FindGasState.location, F.location)
async def find_gas_location(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    lat = message.location.latitude
    lon = message.location.longitude
    url = f"https://yandex.com/maps/?ll={lon},{lat}&z=14&text=АЗС&around"
    await state.clear()
    await message.answer(
        get_text(lang, "gas_result", url=url),
        reply_markup=main_keyboard(lang),
        disable_web_page_preview=False,
    )


@router.message(FindGasState.location, F.text.in_(["❌ Bekor qilish", "❌ Отмена"]))
async def cancel_gas(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    await state.clear()
    await message.answer(get_text(lang, "cancelled"), reply_markup=main_keyboard(lang))


@router.message(FindGasState.location)
async def find_gas_wrong(message: types.Message):
    lang = get_lang(message.from_user.id)
    await message.answer(get_text(lang, "send_location"), reply_markup=location_keyboard(lang))


# ─── ADMIN PANEL ─────────────────────────────────────────────
@router.message(Command("admin"))
async def admin_panel(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    stats = get_stats()
    text = (
        "👑 <b>Admin Panel</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{stats['total']}</b>\n"
        f"✅ Ro'yxatdan o'tganlar: <b>{stats['registered']}</b>\n\n"
        "<b>Buyruqlar:</b>\n"
        "/users — foydalanuvchilar ro'yxati\n"
        "/broadcast — hammaga xabar yuborish"
    )
    await message.answer(text)


@router.message(Command("users"))
async def list_users(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    users = get_all_users()
    if not users:
        await message.answer("📭 Foydalanuvchilar yo'q.")
        return
    lines = ["👥 <b>Foydalanuvchilar:</b>\n"]
    for i, u in enumerate(users, 1):
        reg = "✅" if u.get("registered") else "❌"
        name = u.get("name") or u.get("tg_name", "—")
        phone = u.get("phone", "—")
        lang = u.get("lang", "uz").upper()
        lines.append(f"{i}. {reg} <b>{name}</b> | {phone} | {lang}")
    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await message.answer(text)


@router.message(Command("broadcast"))
async def broadcast_start(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    await message.answer("📢 Xabar matnini yozing:\n(/cancel — bekor qilish)")
    await state.set_state(BroadcastState.text)


@router.message(Command("cancel"))
async def cancel_cmd(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    await state.clear()
    await message.answer(get_text(lang, "cancelled"), reply_markup=main_keyboard(lang))


@router.message(BroadcastState.text)
async def broadcast_send(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        return
    await state.clear()
    from dispatcher import bot
    users = get_all_users()
    sent, failed = 0, 0
    for u in users:
        try:
            await bot.send_message(u["tg_id"], f"📢 <b>Xabar:</b>\n\n{message.text}")
            sent += 1
        except Exception:
            failed += 1
    await message.answer(f"✅ Yuborildi: <b>{sent}</b>\n❌ Yuborilmadi: <b>{failed}</b>")


# ─── NOMA'LUM XABAR ──────────────────────────────────────────
@router.message()
async def unknown(message: types.Message):
    lang = get_lang(message.from_user.id)
    if is_registered(message.from_user.id):
        await message.answer(get_text(lang, "unknown"), reply_markup=main_keyboard(lang))
    else:
        await message.answer(get_text("uz", "choose_lang"), reply_markup=lang_keyboard())