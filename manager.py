from bot.DB.modules import (
    User,
    get_user,
    save_user,
    update_user,
    get_all_users,
    get_lang,
)


def is_registered(user_id: int) -> bool:
    user = get_user(user_id)
    return bool(user and user.get("registered"))


def register_user(tg_id: int, tg_name: str, name: str, phone: str, lang: str) -> None:
    user = User(
        tg_id=tg_id,
        tg_name=tg_name,
        name=name,
        phone=phone,
        lang=lang,
        registered=True,
    )
    save_user(user)


def init_user(tg_id: int, tg_name: str) -> None:
    """Create user entry if not exists (before registration)."""
    if not get_user(tg_id):
        save_user(User(tg_id=tg_id, tg_name=tg_name))


def set_lang(user_id: int, lang: str) -> None:
    update_user(user_id, lang=lang)


def get_stats() -> dict:
    users = get_all_users()
    return {
        "total": len(users),
        "registered": sum(1 for u in users if u.get("registered")),
    }