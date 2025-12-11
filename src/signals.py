import pandas as pd
import requests
import logging
from config.settings import Config

class SignalEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.logger = logging.getLogger(__name__)

    def _get_sentiment(self):
        try:
            self.logger.info("Fetching Fear & Greed Index...")
            resp = requests.get(Config.SENTIMENT_URL, timeout=10).json()
            val = int(resp['data'][0]['value'])
            text = resp['data'][0]['value_classification']
            return val, text
        except Exception as e:
            self.logger.error(f"Sentiment fetch error: {e}")
            return 50, "Neutral"

    def analyze(self):
        latest = self.df.iloc[-1]
        
        # 1. Fetch Sentiment
        sent_val, sent_text = self._get_sentiment()
        
        # 2. Calculate Score
        score = 0
        reasons = []
        
        # Trend (200 SMA)
        if latest['close'] > latest['SMA_200']:
            score += 1
            reasons.append("Price is above 200-day SMA (Bullish Trend)")
            
        # Momentum (RSI)
        if latest['RSI'] < Config.RSI_OVERSOLD:
            score += 1
            reasons.append("RSI is Oversold (Buying Opportunity)")
            
        # Sentiment (Contrarian)
        if sent_val < 25:
            score += 1
            reasons.append("Extreme Fear detected (Contrarian Buy)")
            
        # Volatility (Bollinger Lower)
        bb_lower = [c for c in self.df.columns if 'BBL' in c][0]
        if latest['close'] <= latest[bb_lower] * 1.02:
            score += 1
            reasons.append("Price touching Lower Bollinger Band (Support)")

        # MACD (Line > Signal)
        macd_line_col = [c for c in self.df.columns if 'MACD_' in c and 'h' not in c and 's' not in c][0]
        macd_signal_col = [c for c in self.df.columns if 'MACDs_' in c][0]
        
        if latest[macd_line_col] > latest[macd_signal_col]:
            score += 1
            reasons.append("MACD Line above Signal Line (Momentum Up)")

        # ADX (Trend Strength)
        adx_col = [c for c in self.df.columns if 'ADX_' in c][0]
        adx_val = latest[adx_col]
        
        # 3. Determine Verdict
        if score >= 4:
            verdict = "YES - BUY OPPORTUNITY"
            sizing = "Aggressive (5% allocation)"
            emoji = "🚀"
        elif score == 3:
            verdict = "YES - BUY LEANING"
            sizing = "Moderate (2-3% allocation)"
            emoji = "🟢"
        elif score == 2:
            verdict = "N/A - WATCH ONLY"
            sizing = "Hold existing positions"
            emoji = "🟡"
        else:
            verdict = "NO - DO NOT BUY"
            sizing = "Stay in Cash / Take Profits"
            emoji = "🛑"
            
        return {
            'score': score,
            'verdict': verdict,
            'sizing': sizing,
            'emoji': emoji,
            'reasons': reasons,
            'sentiment_val': sent_val,
            'sentiment_text': sent_text,
            'adx': adx_val
        }
