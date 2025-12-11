import pandas as pd
import pandas_ta as ta
import logging

class TechnicalIndicators:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.logger = logging.getLogger(__name__)

    def calculate_all(self) -> pd.DataFrame:
        """
        Calculates all configured technical indicators.
        """
        self.logger.info("Calculating technical indicators...")
        
        # Trend
        self.df['SMA_50'] = self.df.ta.sma(length=50)
        self.df['SMA_200'] = self.df.ta.sma(length=200)
        
        # Momentum
        self.df['RSI'] = self.df.ta.rsi(length=14)
        
        # MACD (Moving Average Convergence Divergence)
        # Returns 3 columns: MACD_12_26_9, MACDh_12_26_9 (Histogram), MACDs_12_26_9 (Signal)
        macd = self.df.ta.macd(fast=12, slow=26, signal=9)
        self.df = pd.concat([self.df, macd], axis=1)

        # ADX (Average Directional Index)
        # Returns 3 columns: ADX_14, DMP_14, DMN_14
        adx = self.df.ta.adx(length=14)
        self.df = pd.concat([self.df, adx], axis=1)
        
        # Volatility (Bollinger Bands)
        bbands = self.df.ta.bbands(length=20, std=2)
        self.df = pd.concat([self.df, bbands], axis=1)
        
        return self.df
