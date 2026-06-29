from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from bot.locales import get_text


def phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=get_text(lang, "share_phone"), request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True,
    )


def main_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=get_text(lang, "btn_gas"))],
            [KeyboardButton(text=get_text(lang, "btn_prices"))],
            [KeyboardButton(text=get_text(lang, "btn_reminder")),
             KeyboardButton(text=get_text(lang, "btn_payment"))],
            [KeyboardButton(text=get_text(lang, "btn_stats")),
             KeyboardButton(text=get_text(lang, "btn_help"))],
            [KeyboardButton(text=get_text(lang, "btn_lang"))],
        ],
        resize_keyboard=True,
    )


def location_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=get_text(lang, "share_location"), request_location=True)],
            [KeyboardButton(text=get_text(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
    )


def reminder_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=get_text(lang, "btn_reminder_set"))],
            [KeyboardButton(text=get_text(lang, "btn_reminder_remove"))],
            [KeyboardButton(text=get_text(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
    )