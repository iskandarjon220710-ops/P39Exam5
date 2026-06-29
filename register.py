from aiogram import Router, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from bot.DB.manager import is_registered, init_user, register_user, set_lang, get_lang
from bot.DB.modules import get_user
from bot.locales import get_text
from bot.buttons.inline import lang_keyboard
from bot.buttons.reply import phone_keyboard, main_keyboard
from states import RegisterState

router = Router()


# /start
@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    init_user(user_id, message.from_user.full_name)

    if is_registered(user_id):
        lang = get_lang(user_id)
        await message.answer(
            get_text(lang, "already_reg"),
            reply_markup=main_keyboard(lang),
        )
    else:
        await message.answer(get_text("uz", "choose_lang"), reply_markup=lang_keyboard())


# Til tanlash callback
@router.callback_query(F.data.startswith("lang_"))
async def choose_lang(call: types.CallbackQuery, state: FSMContext):
    lang = call.data.split("_")[1]
    user_id = call.from_user.id
    set_lang(user_id, lang)
    await call.message.delete()

    if is_registered(user_id):
        await call.message.answer(
            get_text(lang, "main_menu"),
            reply_markup=main_keyboard(lang),
        )
    else:
        await call.message.answer(get_text(lang, "ask_name"))
        await state.set_state(RegisterState.name)
    await call.answer()


# Ism kiritish
@router.message(RegisterState.name)
async def reg_name(message: types.Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    await state.update_data(name=message.text.strip())
    await message.answer(get_text(lang, "ask_phone"), reply_markup=phone_keyboard(lang))
    await state.set_state(RegisterState.phone)


# Telefon — to'g'ri (contact orqali)
@router.message(RegisterState.phone, F.contact)
async def reg_phone(message: types.Message, state: FSMContext):
    data = await state.get_data()
    name = data.get("name", message.from_user.first_name)
    phone = message.contact.phone_number
    lang = get_lang(message.from_user.id)

    register_user(
        tg_id=message.from_user.id,
        tg_name=message.from_user.full_name,
        name=name,
        phone=phone,
        lang=lang,
    )
    await state.clear()
    await message.answer(
        get_text(lang, "registered", name=name, phone=phone),
        reply_markup=main_keyboard(lang),
    )


# Telefon — noto'g'ri (matn kiritgan)
@router.message(RegisterState.phone)
async def reg_phone_wrong(message: types.Message):
    lang = get_lang(message.from_user.id)
    await message.answer(get_text(lang, "wrong_phone"), reply_markup=phone_keyboard(lang))