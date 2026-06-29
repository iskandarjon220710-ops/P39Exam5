from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from bot.DB.stations import (
    Station, add_station, get_all_stations,
    delete_station, get_station_by_id, format_station
)
from env_data import ADMIN_IDS

router = Router()


class AddStationState(StatesGroup):
    name       = State()
    city       = State()
    address    = State()
    location   = State()   # lat,lon
    work_hours = State()
    call_center= State()
    fuels      = State()


def admin_stations_keyboard(stations: list) -> InlineKeyboardMarkup:
    buttons = []
    for s in stations:
        buttons.append([
            InlineKeyboardButton(text=f"⛽ {s['name']} ({s['city']})", callback_data=f"adm_view_{s['id']}"),
        ])
    buttons.append([InlineKeyboardButton(text="➕ Yangi zapravka qo'shish", callback_data="adm_add")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def station_admin_actions(station_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"adm_del_{station_id}")],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="adm_list")],
    ])


# ── /stations — admin zapravkalar ro'yxati ───────────────────
@router.message(Command("stations"))
async def admin_stations(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    stations = get_all_stations()
    text = f"⛽ <b>Zapravkalar ro'yxati ({len(stations)} ta)</b>"
    await message.answer(text, reply_markup=admin_stations_keyboard(stations))


@router.callback_query(F.data == "adm_list")
async def adm_list(call: types.CallbackQuery):
    if call.from_user.id not in ADMIN_IDS:
        return
    stations = get_all_stations()
    text = f"⛽ <b>Zapravkalar ro'yxati ({len(stations)} ta)</b>"
    await call.message.edit_text(text, reply_markup=admin_stations_keyboard(stations))
    await call.answer()


@router.callback_query(F.data.startswith("adm_view_"))
async def adm_view(call: types.CallbackQuery):
    if call.from_user.id not in ADMIN_IDS:
        return
    sid = int(call.data.split("_")[2])
    s = get_station_by_id(sid)
    if not s:
        await call.answer("Topilmadi!")
        return
    await call.message.edit_text(format_station(s), reply_markup=station_admin_actions(sid))
    await call.answer()


@router.callback_query(F.data.startswith("adm_del_"))
async def adm_delete(call: types.CallbackQuery):
    if call.from_user.id not in ADMIN_IDS:
        return
    sid = int(call.data.split("_")[2])
    delete_station(sid)
    await call.answer("✅ O'chirildi!")
    stations = get_all_stations()
    await call.message.edit_text(
        f"⛽ <b>Zapravkalar ro'yxati ({len(stations)} ta)</b>",
        reply_markup=admin_stations_keyboard(stations)
    )


# ── Yangi zapravka qo'shish ──────────────────────────────────
@router.callback_query(F.data == "adm_add")
async def adm_add_start(call: types.CallbackQuery, state: FSMContext):
    if call.from_user.id not in ADMIN_IDS:
        return
    await call.message.answer("📝 Zapravka nomini kiriting:\n\nMasalan: <b>UzGazOil № 5</b>")
    await state.set_state(AddStationState.name)
    await call.answer()


@router.message(AddStationState.name)
async def adm_add_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer("🏙 Shaharni kiriting:\n\nMasalan: <b>Toshkent</b>")
    await state.set_state(AddStationState.city)


@router.message(AddStationState.city)
async def adm_add_city(message: types.Message, state: FSMContext):
    await state.update_data(city=message.text.strip())
    await message.answer("📍 Manzilni kiriting:\n\nMasalan: <b>Chilonzor tumani, 7-mavze</b>")
    await state.set_state(AddStationState.address)


@router.message(AddStationState.address)
async def adm_add_address(message: types.Message, state: FSMContext):
    await state.update_data(address=message.text.strip())
    await message.answer(
        "🗺 Zapravka joylashuvini yuboring:\n\n"
        "Telegram da <b>Joylashuv yuborish</b> tugmasini bosing yoki\n"
        "koordinatlarni yozing: <b>41.299496, 69.240073</b>"
    )
    await state.set_state(AddStationState.location)


@router.message(AddStationState.location, F.location)
async def adm_add_location_geo(message: types.Message, state: FSMContext):
    await state.update_data(lat=message.location.latitude, lon=message.location.longitude)
    await message.answer("⏰ Ish vaqtini kiriting:\n\nMasalan: <b>07:00 - 23:00</b> yoki <b>24/7</b>")
    await state.set_state(AddStationState.work_hours)


@router.message(AddStationState.location)
async def adm_add_location_text(message: types.Message, state: FSMContext):
    try:
        parts = message.text.replace(" ", "").split(",")
        lat, lon = float(parts[0]), float(parts[1])
        await state.update_data(lat=lat, lon=lon)
        await message.answer("⏰ Ish vaqtini kiriting:\n\nMasalan: <b>07:00 - 23:00</b> yoki <b>24/7</b>")
        await state.set_state(AddStationState.work_hours)
    except Exception:
        await message.answer("⚠️ Noto'g'ri format! Qayta yuboring:\nMasalan: <b>41.299496, 69.240073</b>")


@router.message(AddStationState.work_hours)
async def adm_add_hours(message: types.Message, state: FSMContext):
    await state.update_data(work_hours=message.text.strip())
    await message.answer("📞 Call-center raqamini kiriting:\n\nMasalan: <b>+998 71 123 45 67</b>")
    await state.set_state(AddStationState.call_center)


@router.message(AddStationState.call_center)
async def adm_add_callcenter(message: types.Message, state: FSMContext):
    await state.update_data(call_center=message.text.strip())
    await message.answer(
        "🔥 Yoqilg'i turlarini kiriting (vergul bilan):\n\n"
        "Masalan: <b>AI-92, AI-95, Dizel, Gaz</b>"
    )
    await state.set_state(AddStationState.fuels)


@router.message(AddStationState.fuels)
async def adm_add_fuels(message: types.Message, state: FSMContext):
    fuels = [f.strip() for f in message.text.split(",")]
    await state.update_data(fuels=fuels)
    data = await state.get_data()
    await state.clear()

    station = Station(
        id=0,
        name=data["name"],
        city=data["city"],
        address=data["address"],
        lat=data["lat"],
        lon=data["lon"],
        work_hours=data["work_hours"],
        call_center=data["call_center"],
        fuels=data["fuels"],
    )
    new_id = add_station(station)

    await message.answer(
        f"✅ <b>Zapravka qo'shildi!</b> (ID: {new_id})\n\n"
        + format_station({"id": new_id, **data})
    )