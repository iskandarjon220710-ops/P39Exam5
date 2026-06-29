import json
import os
from dataclasses import dataclass, asdict
from typing import Optional

DB_FILE = os.path.join(os.path.dirname(__file__), "users.json")


@dataclass
class User:
    tg_id: int
    tg_name: str
    name: str = ""
    phone: str = ""
    lang: str = "uz"
    registered: bool = False


def _load() -> dict:
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict) -> None:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_user(user_id: int) -> Optional[dict]:
    return _load().get(str(user_id))


def save_user(user: User) -> None:
    db = _load()
    db[str(user.tg_id)] = asdict(user)
    _save(db)


def update_user(user_id: int, **kwargs) -> None:
    db = _load()
    key = str(user_id)
    if key in db:
        db[key].update(kwargs)
        _save(db)


def get_all_users() -> list[dict]:
    return list(_load().values())


def get_lang(user_id: int) -> str:
    user = get_user(user_id)
    return user.get("lang", "uz") if user else "uz"