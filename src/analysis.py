import ccxt
import pandas as pd
import pandas_ta as ta
import requests
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_pro_analysis():
    """
    Performs deep technical analysis on BTC/USDT and returns a formatted message.
    """
    logging.info("Starting analysis...")
    
    try:
        # 1. FETCH DATA (Using Binance public API via ccxt)
        # Note: Using 'binance' requires no API key for public market data
        exchange = ccxt.binance()
        
        # Determine strict OHLCV limit (enough for 200 SMA)
        logging.info("Fetching OHLCV data from Binance...")
        bars = exchange.fetch_ohlcv('BTC/USDT', timeframe='1d', limit=500)
        df = pd.DataFrame(bars, columns=['time', 'open', 'high', 'low', 'close', 'volume'])
        df['time'] = pd.to_datetime(df['time'], unit='ms')

        # 2. CALCULATE TECHNICALS (Using pandas-ta)
        logging.info("Calculating technical indicators...")
        
        # Trend Indicators
        df['SMA_50'] = df.ta.sma(length=50)
        df['SMA_200'] = df.ta.sma(length=200)
        
        # Momentum Indicators
        df['RSI'] = df.ta.rsi(length=14)
        
        # Volatility Indicators (Bollinger Bands)
        bbands = df.ta.bbands(length=20, std=2)
        # Join the result to the dataframe
        df = pd.concat([df, bbands], axis=1) 
        # Rename for clarity if needed (pandas_ta usually names them BBL_20_2.0, BBM_20_2.0, BBU_20_2.0)
        
        # Get the latest closed candle (iloc[-1] is often the current *open* candle on some feeds depending on time)
        # However, for daily analysis running at 8am UTC, the previous day close is safest, 
        # but let's use the most recent closed data point or current live price.
        # Fetching -1 gives the latest data point.
        latest = df.iloc[-1]
        
        # 3. FETCH SENTIMENT (Fear & Greed Index)
        logging.info("Fetching Fear & Greed Index...")
        try:
            fng_response = requests.get("https://api.alternative.me/fng/?limit=1", timeout=10)
            fng_data = fng_response.json()
            sentiment_val = int(fng_data['data'][0]['value'])
            sentiment_text = fng_data['data'][0]['value_classification']
        except Exception as e:
            logging.error(f"Error fetching sentiment: {e}")
            sentiment_val = 50 # Default to neutral
            sentiment_text = "Unknown"

        # 4. GENERATE SIGNAL (Confluence Logic)
        score = 0
        reasons = []
        
        # Pillar 1: Trend
        if latest['close'] > latest['SMA_200']:
            score += 1
            trend_signal = "🟢 Bullish (Price > 200D SMA)"
        else:
            trend_signal = "🔴 Bearish (Price < 200D SMA)"
            
        if latest['SMA_50'] > latest['SMA_200']:
            # Gold Cross condition check could act as a booster, 
            # but we stick to the main plan: Price vs 200SMA is the primary trend filter.
            pass

        # Pillar 2: Momentum (RSI)
        rsi = latest['RSI']
        if rsi < 40:
            score += 1
            momentum_signal = "🟢 Oversold / Buy Zone"
            reasons.append("RSI is low, suggesting potential for a bounce.")
        elif rsi > 70:
            # Penalize or just don't add to score?
            # Creating a 'sell' signal logic is different from 'buy' logic.
            # Assuming the user wants a BUY bot.
            momentum_signal = "🔴 Overbought / Take Profit Zone"
        else:
            momentum_signal = "⚪ Neutral"
            
        # Pillar 3: Sentiment (Contrarian)
        if sentiment_val < 25: # Extreme Fear
            score += 1
            sentiment_signal = "🟢 Extreme Fear (Contrarian Buy)"
            reasons.append("Market is in Extreme Fear. Historically a good buying opportunity.")
        elif sentiment_val > 75:
            sentiment_signal = "🔴 Extreme Greed (Risk High)"
        else:
            sentiment_signal = "⚪ Neutral"

        # Pillar 4: Volatility (Bollinger Squeeze)
        # Calculate Bandwidth: (Upper - Lower) / Middle * 100
        # This one is tricky to score as +1 automatically. 
        # Usually squeeze = explosive move coming, but direction is unknown.
        # We will use Price vs Middle Band as a trend confirmation if in doubt.
        bb_upper_col = [c for c in df.columns if 'BBU' in c][0]
        bb_lower_col = [c for c in df.columns if 'BBL' in c][0]
        bb_mid_col = [c for c in df.columns if 'BBM' in c][0]
        
        # Simple Logic: If price is near lower band -> Buy
        # If price is near upper band -> Sell
        if latest['close'] <= latest[bb_lower_col] * 1.02: # Within 2% of lower band
             score += 1
             volatility_signal = "🟢 Price at Lower Band (Support)"
        elif latest['close'] >= latest[bb_upper_col] * 0.98:
             volatility_signal = "🔴 Price at Upper Band (Resistance)"
        else:
             volatility_signal = "⚪ Middle of Channel"

        # 5. DETERMINE VERDICT & SIZING
        # Max score is 4 (Trend + Momentum + Sentiment + Volatility)
        
        verdict = "WAIT / HOLD"
        sizing = "N/A"
        emoji = "🟡"
        
        if score == 4:
            verdict = "YES - BUY OPPORTUNITY"
            sizing = "Aggressive (5% allocation)"
            summary_text = "All green lights. The long-term trend is up, and we have a perfect setup to add exposure."
            emoji = "🚀"
        elif score == 3:
            verdict = "YES - BUY LEANING"
            sizing = "Moderate (2-3% allocation)"
            summary_text = "The market looks healthy. Most indicators suggest further upside."
            emoji = "🟢"
        elif score == 2:
            verdict = "N/A - WATCH ONLY"
            sizing = "Hold existing positions"
            summary_text = "The market is undecided. We have mixed signals today."
            emoji = "🟡"
        else:
            verdict = "NO - DO NOT BUY"
            sizing = "Stay in Cash / Take Profits"
            summary_text = "Conditions are not safe for new entries. Wait for a better setup."
            emoji = "🛑"
            
        # 6. FORMAT MESSAGE (Hybrid Style)
        price_str = f"${latest['close']:,.2f}"
        
        # Comparison to yesterday
        try:
             prev_close = df.iloc[-2]['close']
             diff = latest['close'] - prev_close
             dict_pct = (diff / prev_close) * 100
             if diff > 0:
                 day_comparison = f"📈 We are UP {dict_pct:.1f}% (${diff:,.0f}) from yesterday."
             else:
                 day_comparison = f"📉 We are DOWN {dict_pct:.1f}% (${abs(diff):,.0f}) from yesterday."
        except:
             day_comparison = "N/A"

        market_state = "BULLISH (Up-Trend)" if latest['close'] > latest['SMA_200'] else "BEARISH (Down-Trend)"

        message = f"""
🌅 **Daily Bitcoin Brief**

**Should you buy today?**
# {emoji} {verdict}

**The Big Picture:**
We are currently in a **{market_state}**.
{day_comparison}

---
🤖 **BTC PROFESSIONAL DAILY ANALYSIS**

💰 **Recommended Sizing:** {sizing}

Why? _{summary_text}_

**📊 MARKET DATA**
• Price: {price_str}
• Trend (200D SMA): {trend_signal}

**🧠 DEEP DIVE**
• **Momentum (RSI):** {rsi:.2f} -> {momentum_signal}
• **Sentiment:** {sentiment_val}/100 -> {sentiment_signal}
• **Volatility:** {volatility_signal}

_This is not financial advice. Do your own research._
"""
        return message

    except Exception as e:
        logging.error(f"Analysis Failed: {e}")
        return f"⚠️ **Error:** Analysis failed. Logs: {str(e)}"

if __name__ == "__main__":
    print(get_pro_analysis())
