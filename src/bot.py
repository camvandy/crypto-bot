import requests
import os
import logging

def send_telegram_message(message):
    """
    Sends a message to the configured Telegram chat.
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        logging.error("Telegram credentials not found in env variables.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown"
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logging.info("Message sent successfully to Telegram.")
        return True
    except Exception as e:
        logging.error(f"Failed to send Telegram message: {e}")
        if response is not None:
             logging.error(f"Response: {response.text}")
        return False
