import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

    # Market Data
    PAIR = 'BTC/USDT'
    TIMEFRAME = '1d'
    LIMIT = 500  # Candles to fetch
    
    # Analysis Thresholds
    RSI_OVERSOLD = 30
    RSI_OVERBOUGHT = 70
    
    # Sentiment API
    SENTIMENT_URL = "https://api.alternative.me/fng/?limit=1"
    
    # Currency / FX
    DISPLAY_CURRENCY = "CAD"
    FX_API_URL = "https://api.frankfurter.app/latest?from=USD&to=CAD"
    
    # Retry Settings
    MAX_RETRIES = 3
    RETRY_DELAY = 2
