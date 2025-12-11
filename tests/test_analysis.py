import pandas as pd
import pytest
from src.signals import SignalEngine
from config.settings import Config

# Mock Data
def create_mock_df():
    data = {
        'close': [100, 101, 102],
        'SMA_200': [90, 90, 90],  # Bullish Trend
        'RSI': [25, 25, 25],      # Oversold (Buy)
        'BBL_20_2.0': [99, 99, 99], # Lower Band
        'MACD_12_26_9': [10, 10, 10], # Line
        'MACDs_12_26_9': [5, 5, 5],   # Signal
        'ADX_14': [30, 30, 30]    # Strong Trend
    }
    df = pd.DataFrame(data)
    # Mock column names for dynamic lookup
    df.columns = ['close', 'SMA_200', 'RSI', 'BBL_20_2.0', 'MACD_12_26_9', 'MACDs_12_26_9', 'ADX_14']
    return df

def test_signal_logic_bullish():
    df = create_mock_df()
    
    # Engine under test
    engine = SignalEngine(df)
    
    # Analyze
    # We mock _get_sentiment to avoid API calls
    engine._get_sentiment = lambda: (20, "Extreme Fear") # +1 Score
    
    result = engine.analyze()
    
    # Expected Score:
    # 1. Trend (Price > SMA) = +1
    # 2. RSI (< 30) = +1
    # 3. Sentiment (< 25) = +1
    # 4. Volatility (High > Lower Band? No logic says Price <= Lower Band * 1.02)
    #    Price 102, Band 99. 99*1.02 = 100.98. Price > Band. No score.
    #    Wait, 102 vs 99. 
    # 5. MACD (Line 10 > Signal 5) = +1
    
    # Total = 4
    
    assert result['score'] >= 4
    assert result['verdict'] == "YES - BUY OPPORTUNITY"

if __name__ == "__main__":
    # fast way to run without pytest installed in env if needed
    test_signal_logic_bullish()
    print("Tests Passed!")
