import pandas as pd
import requests
from config.settings import Config

class ReportGenerator:
    def __init__(self, df: pd.DataFrame, analysis_result: dict):
        self.df = df
        self.result = analysis_result

    def _get_fx_rate(self):
        try:
            if Config.DISPLAY_CURRENCY == "USD":
                return 1.0
            resp = requests.get(Config.FX_API_URL, timeout=5).json()
            return resp['rates'][Config.DISPLAY_CURRENCY]
        except Exception:
            return 1.40  # Fallback rough estimate for CAD if API fails

    def generate(self):
        latest = self.df.iloc[-1]
        res = self.result
        
        # --- 1. PREPARE DATA ---
        
        # FX Rate
        rate = self._get_fx_rate()
        curr = Config.DISPLAY_CURRENCY
        
        # Price & Change
        price = latest['close'] * rate
        price_str = f"{price:,.2f}"
        
        try:
             prev_close = self.df.iloc[-2]['close'] * rate
             diff = price - prev_close
             pct = (diff / prev_close) * 100
             change_str = f"{pct:+.2f}% ({diff:+,.0f} {curr})"
        except:
             change_str = "N/A"

        # Technical Data
        rsi_val = latest['RSI']
        adx_val = res['adx']
        
        # MACD
        macd_line_col = [c for c in self.df.columns if 'MACD_' in c and 'h' not in c][0]
        macd_signal_col = [c for c in self.df.columns if 'MACDs_' in c][0]
        macd_val = latest[macd_line_col]
        macd_signal_val = latest[macd_signal_col]
        
        # --- 2. GENERATE INTERPRETATIONS ---
        
        # RSI
        if rsi_val < 30: rsi_desc = "OVERSOLD (Rebound likely)"
        elif rsi_val > 70: rsi_desc = "OVERBOUGHT (Cool-off likely)"
        else: rsi_desc = "NEUTRAL"
        
        # ADX
        if adx_val > 25: adx_desc = "STRONG Trend"
        else: adx_desc = "WEAK / Choppy Market"
        
        # MACD
        if macd_val > macd_signal_val:
            macd_desc = "BULLISH Momentum (Line > Signal)"
        else:
            macd_desc = "BEARISH Momentum (Line < Signal)"
            
        # Trend
        is_bullish = latest['close'] > latest['SMA_200']
        trend_desc = "BULLISH (Price > 200D MA)" if is_bullish else "BEARISH (Price < 200D MA)"

        # --- 3. FORMAT MESSAGE (Professional Discord Style) ---
        
        # Determine sentiment insight
        if res['sentiment_val'] < 25:
            sentiment_insight = "⚠️ Contrarian Buy Signal"
        elif res['sentiment_val'] > 75:
            sentiment_insight = "🔴 High Risk / Extreme Greed"
        else:
            sentiment_insight = "⚖️ Market is Balanced"
        
        msg = f"""📅 **DAILY BITCOIN INTELLIGENCE**
*{curr} Market Update*

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚨 **STRATEGY:** {res['verdict']}
💰 **ACTION:** {res['sizing']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**📊 MARKET DATA**
> **Price:** ${price_str} {curr}
> **Change:** {change_str}
> **Trend:** {trend_desc}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**📈 TECHNICAL INDICATORS**

• **RSI:** {rsi_val:.1f} — {rsi_desc}
• **MACD:** {macd_val:.1f} — {macd_desc}
• **ADX:** {adx_val:.1f} — {adx_desc}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**🧠 SENTIMENT ANALYSIS**
> **Fear & Greed Index:** {res['sentiment_val']}/100 ({res['sentiment_text'].upper()})
> **Insight:** {sentiment_insight}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return msg
