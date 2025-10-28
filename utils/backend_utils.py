import os
import requests
from config.settings import FUNCTIONS_KEY, BACKEND_URL

def call_backend_verify_invoice(order_no, store_id, date):
    """Call backend API and return parsed + raw response."""
    try:
        from datetime import datetime
        try:
            formatted_date = datetime.strptime(date, "%d-%m-%Y").strftime("%Y-%m-%d")
        except Exception:
            formatted_date = date

        api_url = f"{BACKEND_URL}?date={formatted_date}&Store={store_id}&OrderNum={order_no}"
        headers = {"x-functions-key": FUNCTIONS_KEY}

        response = requests.get(api_url, headers=headers, timeout=30)
        raw_text = response.text
        parsed = response.json() if response.status_code == 200 else {"status": "error", "items": []}

        return {"parsed": parsed, "raw": raw_text}

    except Exception as e:
        return {"parsed": {"status": "error", "items": []}, "raw": str(e)}


def call_backend_missing_items(order_no, missing_items):
    """Simulate refund calculation."""
    return {
        "eligible_items": missing_items,
        "refund_amount": len(missing_items) * 50,
        "currency": "INR"
    }
