PAYME_MERCHANT_ID = "YOUR_PAYME_MERCHANT_ID"
CLICK_SERVICE_ID  = "YOUR_CLICK_SERVICE_ID"
CLICK_MERCHANT_ID = "YOUR_CLICK_MERCHANT_ID"

import base64

def get_payme_url(amount_uzs: int, order_id: str, description: str) -> str:
    amount_tiyin = amount_uzs * 100
    params = f"m={PAYME_MERCHANT_ID};ac.order_id={order_id};a={amount_tiyin};c=https://t.me"
    encoded = base64.b64encode(params.encode()).decode()
    return f"https://checkout.paycom.uz/{encoded}"

def get_click_url(amount_uzs: int, order_id: str) -> str:
    return (f"https://my.click.uz/services/pay?service_id={CLICK_SERVICE_ID}"
            f"&merchant_id={CLICK_MERCHANT_ID}&amount={amount_uzs}"
            f"&transaction_param={order_id}&return_url=https://t.me")

SERVICES = {
    "premium": {
        "uz": "⭐ Premium obuna (1 oy)",
        "ru": "⭐ Премиум подписка (1 месяц)",
        "amount": 20000,
        "stars": 50,
        "description": "Premium obuna - 1 oy",
    },
    "notification": {
        "uz": "🔔 Narx eslatmalari (1 oy)",
        "ru": "🔔 Уведомления о ценах (1 месяц)",
        "amount": 10000,
        "stars": 25,
        "description": "Narx eslatmalari - 1 oy",
    },
}

def get_service(service_id: str) -> dict | None:
    return SERVICES.get(service_id)

def format_payment_info(service: dict, lang: str, order_id: str) -> dict:
    name = service["uz"] if lang == "uz" else service["ru"]
    amount = service["amount"]
    stars = service["stars"]
    payme_url = get_payme_url(amount, order_id, service["description"])
    click_url  = get_click_url(amount, order_id)
    if lang == "ru":
        text = f"💳 <b>Оплата: {name}</b>\n\n💰 Сумма: <b>{amount:,} сум</b>\n⭐ или <b>{stars} Telegram Stars</b>\n\nВыберите способ оплаты:".replace(",", " ")
    else:
        text = f"💳 <b>To'lov: {name}</b>\n\n💰 Narx: <b>{amount:,} so'm</b>\n⭐ yoki <b>{stars} Telegram Stars</b>\n\nTo'lov usulini tanlang:".replace(",", " ")
    return {"text": text, "payme_url": payme_url, "click_url": click_url,
            "stars": stars, "amount": amount, "name": name,
            "description": service["description"]}
