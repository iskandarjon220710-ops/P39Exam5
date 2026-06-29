import asyncio
import json
import os
from typing import Callable

REMINDERS_FILE = os.path.join(os.path.dirname(__file__), "..", "DB", "reminders.json")


def _load() -> dict:
    if not os.path.exists(REMINDERS_FILE):
        return {}
    with open(REMINDERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict) -> None:
    os.makedirs(os.path.dirname(REMINDERS_FILE), exist_ok=True)
    with open(REMINDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def set_reminder(user_id: int, time_str: str, text: str) -> None:
    data = _load()
    data[str(user_id)] = {"time": time_str, "text": text, "active": True}
    _save(data)


def remove_reminder(user_id: int) -> None:
    data = _load()
    data.pop(str(user_id), None)
    _save(data)


def get_reminder(user_id: int) -> dict | None:
    return _load().get(str(user_id))


def get_all_reminders() -> dict:
    return _load()


async def reminder_scheduler(send_func: Callable) -> None:
    """Har daqiqada tekshiradi — vaqti kelgan eslatmalarni yuboradi."""
    from datetime import datetime
    while True:
        now = datetime.now().strftime("%H:%M")
        try:
            reminders = get_all_reminders()
            for user_id, reminder in reminders.items():
                if reminder.get("active") and reminder.get("time") == now:
                    try:
                        await send_func(int(user_id), reminder["text"])
                    except Exception:
                        pass
        except Exception:
            pass
        await asyncio.sleep(60)