import requests
from config.settings import API_KEY, API_URL

def call_openai_invoice_extractor(image_b64):
    """Send image to GPT-4o just to extract JSON data."""
    payload = {
        "model": "gpt-4o",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an expert invoice analyzer.\n\n"
                            "Extract the following fields exactly as shown on the invoice:\n"
                            "1. order_no\n2. store_id\n3. date (YYYY-MM-DD)\n\n"
                            "Output only a valid JSON block inside triple backticks like this:\n"
                            "```json\n"
                            "{\n"
                            "  \"order_no\": \"...\",\n"
                            "  \"store_id\": \"...\",\n"
                            "  \"date\": \"...\"\n"
                            "}\n"
                            "```\n"
                            "Do not add explanations, suggestions, or comments."
                        )
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
                    }
                ]
            }
        ]
    }

    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    response = requests.post(API_URL, headers=headers, json=payload, timeout=120)
    if response.status_code != 200:
        raise Exception(f"API Error {response.status_code}: {response.text}")

    # Extract only JSON block, no extra message
    content = response.json()["choices"][0]["message"]["content"].strip()
    return content

# def call_openai_message_generator(user_input, context="greeting"):
#     """Generate friendly messages."""
#     prompt = (
#         f"You are a polite support assistant. Based on '{user_input}', "
#         f"generate a short, friendly message for context '{context}'."
#     )
#     payload = {
#         "model": "gpt-4o",
#         "messages": [
#             {"role": "system", "content": "You generate professional and user-friendly responses."},
#             {"role": "user", "content": prompt}
#         ],
#         "temperature": 0.7
#     }
#     headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
#     response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
#     if response.status_code != 200:
#         return "Hi! How can I assist you today?"
#     return response.json()["choices"][0]["message"]["content"].strip()

def call_openai_message_generator(user_input, context="greeting"):
    """Generate friendly messages."""
    if context == "greeting":
        prompt = (
            "You are a friendly refund assistant for a store called Polo. "
            "Generate a short and crisp welcoming greeting message that helps customers "
            "report missing items or wrong orders. Keep it polite, warm, and direct but friendly."
            "Avoid sounding like customer care; keep it simple and direct."
        )
    else:
        prompt = (
            f"You are a polite support assistant. Based on '{user_input}', "
            f"generate a short, friendly message for context '{context}'."
        )

    payload = {
        "model": "gpt-4o",
        "messages": [
            {"role": "system", "content": "You generate professional and user-friendly responses."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    response = requests.post(API_URL, headers=headers, json=payload, timeout=30)

    if response.status_code != 200:
        # Fallback message in case API fails
        return (
            "Hello! I’m Polo Refund Assistant 🤖<br>"
            "I can help you with missing or wrong items from your recent purchase. "
            "Please tell me what issue you’re facing."
        )

    return response.json()["choices"][0]["message"]["content"].strip()
# def call_openai_message_generator(user_input, context="greeting"):
#     """Generate short, refund-focused assistant messages mentioning Polo."""
#     if context == "greeting":
#         prompt = (
#             "You are a friendly refund assistant from Polo. "
#             "Write a short, warm greeting (1–2 lines) to help customers start "
#             "their refund process for missing or wrong items. "
#             "Avoid sounding like customer care; keep it simple and direct."
#         )
#     else:
#         prompt = (
#             f"You are a helpful refund assistant from Polo. Based on the user message '{user_input}', "
#             f"generate a short, polite response (1–2 lines) for the context '{context}'. "
#             "Keep it natural, warm, and focused on assisting with refund steps."
#         )

#     payload = {
#         "model": "gpt-4o",
#         "messages": [
#             {
#                 "role": "system",
#                 "content": "You generate short, friendly, and refund-focused responses for Polo’s refund assistant."
#             },
#             {"role": "user", "content": prompt}
#         ],
#         "temperature": 0.6
#     }

#     headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
#     response = requests.post(API_URL, headers=headers, json=payload, timeout=30)

#     if response.status_code != 200:
#         return (
#             "Hi there! 👋 I’m your Polo Refund Assistant. "
#             "Let’s get your refund started for missing or wrong items."
#         )

#     return response.json()["choices"][0]["message"]["content"].strip()
