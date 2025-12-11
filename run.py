import logging
import os
from dotenv import load_dotenv
from src.analyzer import Analyzer
from src.bot import send_telegram_message

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    # Load environment variables
    load_dotenv()
    
    logging.info("🚀 Starting Daily Crypto Bot (Optimized)...")
    
    try:
        # 1. Run Analysis
        analyzer = Analyzer()
        message = analyzer.run()
        
        print("\n--- GENERATED MESSAGE ---\n")
        print(message)
        print("\n-------------------------\n")
        
        # 2. Send to Telegram
        if os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"):
            success = send_telegram_message(message)
            if success:
                logging.info("✅ Daily update sent successfully!")
            else:
                logging.error("❌ Failed to send update.")
        else:
            logging.warning("⚠️  Telegram credentials not found. Skipping send.")
            
    except Exception as e:
        logging.error(f"Critical Error: {e}", exc_info=True)

if __name__ == "__main__":
    main()
