from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

from bot.DB.manager import get_lang, is_registered
from bot.DB.stations import (
    get_nearest_stations, get_cities, get_stations_by_city,
    get_station_by_id, format_station
)
from bot.locales import get_text
from bot.buttons.reply import main_keyboard, location_keyboard
from states import StationState

router = Router()


# ── Inline klaviatura ────────────────────────────────────────
def cities_keyboard(cities: list[str]) -> InlineKeyboardMarkup:
    buttons = [[InlineKeyboardButton(text=f"🏙 {city}", callback_data=f"city_{city}")]
               for city in cities]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def station_keyboard(stations: list[dict], lang: str) -> InlineKeyboardMarkup:
    buttons = []
    for s in stations:
        dist = f" ({s['distance']:.1f} km)" if "distance" in s else ""
        buttons.append([InlineKeyboardButton(
            text=f"⛽ {s['name']}{dist}",
            callback_data=f"station_{s['id']}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def station_detail_keyboard(s: dict, lang: str) -> InlineKeyboardMarkup:
    lat, lon = s["lat"], s["lon"]
    yandex_url = f"https://yandex.com/maps/?pt={lon},{lat}&z=16&l=map"
    google_url = f"https://maps.google.com/?q={lat},{lon}"
    buttons = [
        [InlineKeyboardButton(text="🗺 Yandex Maps", url=yandex_url),
         InlineKeyboardButton(text="🗺 Google Maps", url=google_url)],
        [InlineKeyboardButton(text="📞 Qo'ng'iroq", url=f"tel:{s['call_center'].replace(' ', '').replace('-', '')}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ── Zapravka qidirish menyusi ────────────────────────────────
@router.message(F.text.in_(["⛽ Zapravka topish", "⛽ Найти заправку"]))
async def station_menu(message: types.Message):
    lang = get_lang(message.from_user.id)
    if not is_registered(message.from_user.id):
        await message.answer(get_text(lang, "not_registered"))
        return

    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📍 Yaqin zapravka" if lang == "uz" else "📍 Ближайшая заправка",
                        request_location=True)],
        [KeyboardButton(text="🏙 Shahar bo'yicha" if lang == "uz" else "🏙 По городу")],
        [KeyboardButton(text=get_text(lang, "btn_cancel"))],
    ], resize_keyboard=True)

    title = "⛽ Zapravka qidirish usulini tanlang:" if lang == "uz" else "⛽ Выберите способ поиска:"
    await message.answer(title, reply_markup=kb)


# ── Joylashuv bo'yicha yaqin zapravkalar ────────────────────
@router.message(F.location)
async def nearest_stations(message: types.Message):
    lang = get_lang(message.from_user.id)
    lat = message.location.latitude
    lon = message.location.longitude

    stations = get_nearest_stations(lat, lon, limit=5)

    if not stations:
        title = "😔 Yaqin atrofda zapravka topilmadi." if lang == "uz" else "😔 Заправок поблизости не найдено."
        await message.answer(title, reply_markup=main_keyboard(lang))
        return

    title = "📍 <b>Eng yaqin 5 ta zapravka:</b>" if lang == "uz" else "📍 <b>Ближайшие 5 заправок:</b>"
    await message.answer(title, reply_markup=station_keyboard(stations, lang))

    # Har bir zapravka uchun location pin yuborish
    for s in stations[:3]:
        await message.answer_venue(
            latitude=s["lat"],
            longitude=s["lon"],
            title=s["name"],
            address=s["address"],
        )


# ── Shahar bo'yicha ──────────────────────────────────────────
@router.message(F.text.in_(["🏙 Shahar bo'yicha", "🏙 По городу"]))
async def by_city(message: types.Message):
    lang = get_lang(message.from_user.id)
    cities = get_cities()

    if not cities:
        text = "😔 Hozircha zapravkalar qo'shilmagan." if lang == "uz" else "😔 Заправки пока не добавлены."
        await message.answer(text)
        return

    title = "🏙 Shaharni tanlang:" if lang == "uz" else "🏙 Выберите город:"
    await message.answer(title, reply_markup=cities_keyboard(cities))


@router.callback_query(F.data.startswith("city_"))
async def city_selected(call: types.CallbackQuery):
    lang = get_lang(call.from_user.id)
    city = call.data.split("_", 1)[1]
    stations = get_stations_by_city(city)

    if not stations:
        text = f"😔 {city} shahrida zapravka topilmadi." if lang == "uz" else f"😔 В городе {city} заправок не найдено."
        await call.answer(text)
        return

    title = f"⛽ <b>{city} shahridagi zapravkalar:</b>" if lang == "uz" else f"⛽ <b>Заправки в городе {city}:</b>"
    await call.message.edit_text(title, reply_markup=station_keyboard(stations, lang))
    await call.answer()


# ── Zapravka tafsilotlari ────────────────────────────────────
@router.callback_query(F.data.startswith("station_"))
async def station_detail(call: types.CallbackQuery):
    lang = get_lang(call.from_user.id)
    station_id = int(call.data.split("_")[1])
    s = get_station_by_id(station_id)

    if not s:
        await call.answer("Topilmadi!" if lang == "uz" else "Не найдено!")
        return

    text = format_station(s, lang, show_distance="distance" in s)
    await call.message.answer(text, reply_markup=station_detail_keyboard(s, lang))

    # Xaritada ko'rsatish (venue pin)
    await call.message.answer_venue(
        latitude=s["lat"],
        longitude=s["lon"],
        title=s["name"],
        address=s["address"],
    )
    await call.answer()