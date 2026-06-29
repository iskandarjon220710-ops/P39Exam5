import asyncio
from datetime import datetime

_cache: dict = {}
_last_updated: datetime | None = None
CACHE_TTL_HOURS = 6


async def fetch_fuel_prices() -> dict:
    global _cache, _last_updated

    if _last_updated and _cache:
        diff = (datetime.now() - _last_updated).total_seconds() / 3600
        if diff < CACHE_TTL_HOURS:
            return _cache

    prices = await _fetch_with_httpx()
    if prices:
        _cache = prices
        _last_updated = datetime.now()
    return _cache if _cache else _fallback_prices()


async def _fetch_with_httpx() -> dict:
    try:
        import httpx
        url = "https://uzinfoinvest.uz/page/fuel-prices"
        headers = {"User-Agent": "Mozilla/5.0"}
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                return _parse_prices(resp.text)
    except Exception:
        pass
    return {}


def _parse_prices(html: str) -> dict:
    import re
    prices = {}
    patterns = {
        "AI-80": r"АИ-80[^\d]*([\d\s]{4,6})",
        "AI-91": r"АИ-91[^\d]*([\d\s]{4,6})",
        "AI-92": r"АИ-92[^\d]*([\d\s]{4,6})",
        "AI-95": r"АИ-95[^\d]*([\d\s]{4,6})",
        "Dizel": r"[Дд]изел[ьь]?[^\d]*([\d\s]{4,6})",
        "Gaz":   r"[Гг]аз[^\d]*([\d\s]{4,6})",
    }
    for fuel, pattern in patterns.items():
        match = re.search(pattern, html)
        if match:
            try:
                prices[fuel] = int(match.group(1).replace(" ", "").strip())
            except ValueError:
                pass
    return prices if len(prices) >= 3 else {}


def _fallback_prices() -> dict:
    return {
        "AI-80": 10500,
        "AI-91": 11500,
        "AI-92": 12200,
        "AI-95": 14500,
        "Dizel": 10800,
        "Gaz":    7500,
    }


def format_prices(prices: dict, lang: str = "uz") -> str:
    if not prices:
        return "⚠️ Narxlar vaqtincha mavjud emas." if lang == "uz" else "⚠️ Цены временно недоступны."

    sorted_prices = sorted(prices.items(), key=lambda x: x[1])
    cheapest = sorted_prices[0]
    most_expensive = sorted_prices[-1]

    lines = []
    if lang == "ru":
        lines.append("⛽ <b>Цены на топливо в Узбекистане</b>\n")
    else:
        lines.append("⛽ <b>O'zbekistondagi yoqilg'i narxlari</b>\n")

    for fuel, price in sorted_prices:
        if fuel == cheapest[0]:
            icon = "🟢"
        elif fuel == most_expensive[0]:
            icon = "🔴"
        else:
            icon = "🟡"
        lines.append(f"{icon} <b>{fuel}</b>: {price:,} so'm/l".replace(",", " "))

    lines.append("")
    if lang == "ru":
        lines.append(f"💚 Самое дешёвое: <b>{cheapest[0]}</b> — {cheapest[1]:,} so'm".replace(",", " "))
        lines.append(f"❤️ Самое дорогое: <b>{most_expensive[0]}</b> — {most_expensive[1]:,} so'm".replace(",", " "))
        if _last_updated:
            lines.append(f"\n🕐 Обновлено: {_last_updated.strftime('%d.%m.%Y %H:%M')}")
        else:
            lines.append("\n⚠️ <i>Интернет недоступен — показаны примерные цены</i>")
    else:
        lines.append(f"💚 Eng arzon: <b>{cheapest[0]}</b> — {cheapest[1]:,} so'm".replace(",", " "))
        lines.append(f"❤️ Eng qimmat: <b>{most_expensive[0]}</b> — {most_expensive[1]:,} so'm".replace(",", " "))
        if _last_updated:
            lines.append(f"\n🕐 Yangilangan: {_last_updated.strftime('%d.%m.%Y %H:%M')}")
        else:
            lines.append("\n⚠️ <i>Internet mavjud emas — taxminiy narxlar ko'rsatilmoqda</i>")

    return "\n".join(lines)