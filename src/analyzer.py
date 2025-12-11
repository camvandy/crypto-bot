import logging
from src.data_loader import MarketData
from src.indicators import TechnicalIndicators
from src.signals import SignalEngine
from src.report import ReportGenerator

class Analyzer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def run(self):
        self.logger.info("Starting Analysis Job...")
        
        # 1. Load Data
        loader = MarketData()
        df = loader.get_ohlcv()
        
        # 2. Calculate Indicators
        ta = TechnicalIndicators(df)
        df = ta.calculate_all()
        
        # 3. Analyze Signals
        engine = SignalEngine(df)
        result = engine.analyze()
        
        # 4. Generate Report
        reporter = ReportGenerator(df, result)
        message = reporter.generate()
        
        return message
