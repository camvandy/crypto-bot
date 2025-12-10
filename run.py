import os
from dotenv import load_dotenv
import logging
from src.analysis import get_pro_analysis
from src.bot import send_telegram_message

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    # Load environment variables
    load_dotenv()
    
    logging.info("🚀 Starting Daily Crypto Bot...")
    
    # 1. Perform Analysis
    try:
        analysis_message = get_pro_analysis()
        print("\n--- GENERATED MESSAGE ---\n")
        print(analysis_message)
        print("\n-------------------------\n")
    except Exception as e:
        logging.error(f"Critical Error in Analysis: {e}")
        return

    # 2. Send to Telegram
    # Only send if credentials are present to avoid errors during local testing without keys
    if os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"):
        success = send_telegram_message(analysis_message)
        if success:
            logging.info("✅ Daily update sent successfully!")
        else:
            logging.error("❌ Failed to send update.")
    else:
        logging.warning("⚠️  Telegram credentials not found. Skipping send. (This is expected if running locally without .env keys)")

if __name__ == "__main__":
    main()
