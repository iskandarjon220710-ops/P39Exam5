import re
from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext

from bot.DB.manager import get_lang, is_registered, get_stats
from bot.DB.modules import get_all_users
from bot.locales import get_text
from bot.buttons.reply import main_keyboard, reminder_keyboard
from bot.services.prices import fetch_fuel_prices, format_prices
from bot.services.reminder import set_reminder, remove_reminder, get_reminder
from states import ReminderState
from env_data import ADMIN_IDS

router = Router()


# ─── BENZIN NARXLARI ─────────────────────────────────────────
@router.message(F.text.in_(["💰 Benzin narxlari", "💰 Цены на бензин"]))
async def show_prices(message: types.Message):
    lang = get_lang(message.from_user.id)
    if not is_registered(message.from_user.id):
        await message.answer(get_text(lang, "not_registered"))
        return

    loading = await message.answer(get_text(lang, "prices_loading"))
    prices = await fetch_fuel_prices()
    text = format_prices(prices, lang)
    await loading.delete()
    await message.answer(text)


# ─── STATISTIKA ──────────────────────────────────────────────
@router.message(F.text.in_(["📊 Statistika", "📊 Статистика"]))
async def show_stats(message: types.Message):
    lang = get_lang(message.from_user.id)
    if not is_registered(message.from_user.id):
        await message.answer(get_text(lang, "not_registered"))
        return

    users = get_all_users()
    total = len(users)
    registered = sum(1 for u in users if u.get("registered"))
    not_reg = total - registered
    uz_count = sum(1 for u in users if u.get("lang") == "uz")
    ru_count = sum(1 for u in users if u.get("lang") == "ru")

    await message.answer(
        get_text(lang, "stats_title",
                 total=total,
                 registered=registered,
                 not_reg=not_reg,
                 uz_count=uz_count,
                 ru_count=ru_count)
    )


# ─── ESLATMA ─────────────────────────────────────────────────
@router.message(F.text.in_(["⏰ Eslatma sozlash", "⏰ Настроить напоминание"]))
async def reminder_menu(message: types.Message):
    lang = get_lang(message.from_user.id)
    if not is_registered(message.from_user.id):
        await message.answer(get_text(lang, "not_registered"))
        return

    reminder = get_reminder(message.from_user.id)
    if reminder:
        text = get_text(lang, "reminder_current",
                        time=reminder["time"],
                        text=reminder["text"])
    else:
        text = get_text(lang, "reminder_none")

    await message.answer(text, reply_markup=reminder_keyboard(lang))


# Yangi eslatma boshlash
@router.message(F.text.in_(["➕ Yangi eslatma", "➕ Новое напоминание"]))
async def reminder_set_start(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    await message.answer(get_text(lang, "reminder_ask_time"))
    await state.set_state(ReminderState.time)


# Vaqt kiritish
@router.message(ReminderState.time)
async def reminder_set_time(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    time_text = message.text.strip()

    # HH:MM formatini tekshirish
    if not re.match(r"^([01]\d|2[0-3]):([0-5]\d)$", time_text):
        await message.answer(get_text(lang, "reminder_wrong_time"))
        return

    await state.update_data(time=time_text)
    await message.answer(get_text(lang, "reminder_ask_text"))
    await state.set_state(ReminderState.text)


# Matn kiritish
@router.message(ReminderState.text)
async def reminder_set_text(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    data = await state.get_data()
    time_str = data.get("time")
    text = message.text.strip()

    set_reminder(message.from_user.id, time_str, text)
    await state.clear()

    await message.answer(
        get_text(lang, "reminder_set", time=time_str, text=text),
        reply_markup=main_keyboard(lang)
    )


# Eslatmani o'chirish
@router.message(F.text.in_(["🗑 Eslatmani o'chirish", "🗑 Удалить напоминание"]))
async def reminder_remove(message: types.Message):
    lang = get_lang(message.from_user.id)
    remove_reminder(message.from_user.id)
    await message.answer(
        get_text(lang, "reminder_removed"),
        reply_markup=main_keyboard(lang)
    )