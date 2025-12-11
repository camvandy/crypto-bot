import ccxt
import pandas as pd
import logging
import time
from config.settings import Config

class MarketData:
    def __init__(self):
        self.exchange = ccxt.binance()
        self.logger = logging.getLogger(__name__)

    def get_ohlcv(self, pair: str = Config.PAIR, timeframe: str = Config.TIMEFRAME, limit: int = Config.LIMIT) -> pd.DataFrame:
        """
        Fetches OHLCV data with retry logic.
        """
        for attempt in range(Config.MAX_RETRIES):
            try:
                self.logger.info(f"Fetching data for {pair} (Attempt {attempt + 1})...")
                bars = self.exchange.fetch_ohlcv(pair, timeframe=timeframe, limit=limit)
                df = pd.DataFrame(bars, columns=['time', 'open', 'high', 'low', 'close', 'volume'])
                df['time'] = pd.to_datetime(df['time'], unit='ms')
                return df
            except Exception as e:
                self.logger.warning(f"Fetch failed: {e}. Retrying in {Config.RETRY_DELAY}s...")
                time.sleep(Config.RETRY_DELAY)
        
        self.logger.error("Max retries reached. Could not fetch data.")
        raise ConnectionError("Failed to fetch market data after multiple retries.")
