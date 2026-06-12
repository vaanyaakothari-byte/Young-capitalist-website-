import yfinance as yf
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

def fetch_market_data_for_investment(investment):
    """
    Fetches real market data from yfinance for a given Investment model.
    It expects the 'symbol' to be a valid Yahoo Finance ticker (e.g. 'RELIANCE.NS').
    """
    if investment.investment_type in ['GOVERNMENT_SCHEME', 'BOND']:
        # Cannot fetch yfinance data for these natively via simple tickers usually
        logger.info(f"Skipping yfinance fetch for non-market asset: {investment.name}")
        investment.market_status = 'N/A'
        investment.last_updated = timezone.now()
        investment.save()
        return True

    if not investment.symbol:
        logger.warning(f"No symbol provided for {investment.name}")
        return False
        
    try:
        ticker = yf.Ticker(investment.symbol)
        info = ticker.info
        
        # Fetch 5 days to ensure we get valid previous close
        hist = ticker.history(period="5d")
        
        if hist.empty:
            logger.warning(f"No history found for {investment.symbol}")
            return False
            
        current_data = hist.iloc[-1]
        
        if len(hist) > 1:
            prev_data = hist.iloc[-2]
            prev_close = prev_data['Close']
        else:
            prev_close = current_data['Close'] # Fallback
            
        current_price = current_data['Close']
        change = current_price - prev_close
        change_percent = (change / prev_close) * 100 if prev_close else 0
        
        import math
        def clean_val(val):
            return None if val is None or math.isnan(val) else float(val)
            
        investment.current_price = clean_val(current_data['Close'])
        investment.open_price = clean_val(current_data['Open'])
        investment.high_price = clean_val(current_data['High'])
        investment.low_price = clean_val(current_data['Low'])
        investment.previous_close = clean_val(prev_close)
        investment.close_price = clean_val(current_data['Close'])
        investment.change = clean_val(change)
        investment.change_percent = clean_val(change_percent)
        
        # Add new fields
        investment.day_range = info.get('regularMarketDayRange', '') or f"{investment.low_price} - {investment.high_price}"
        investment.week_range = info.get('fiftyTwoWeekRange', '')
        
        # Naive market status logic
        market_state = info.get('marketState', 'CLOSED')
        investment.market_status = market_state
        
        investment.last_updated = timezone.now()
        
        investment.save()
        return True
    except Exception as e:
        logger.exception(f"Error fetching data for {investment.symbol}: {e}")
        return False
