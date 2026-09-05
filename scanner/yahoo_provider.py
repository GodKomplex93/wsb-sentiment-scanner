import yfinance as yf
from scanner.market_data import MarketSnapshot

class YahooMarketProvider:
        def __init__(self):
            self._ticker_validation_cache = {}

        def get_market_snapshot(self, ticker: str) -> MarketSnapshot:
            stock = yf.Ticker(ticker)
            info = stock.fast_info

            last_price = float(info["lastPrice"])
            previous_close = float(info["previousClose"])

            if previous_close == 0:
                change_percent = 0.0
            else:
                change_percent = (
                    (last_price - previous_close) / previous_close
                ) * 100

            return MarketSnapshot(
                ticker=ticker.upper(),
                price=last_price,
                change_percent=change_percent,
                volume=int(info["lastVolume"]),
                average_volume=int(info["tenDayAverageVolume"]),
            )
        def is_valid_ticker(self, ticker: str) -> bool:
            ticker = ticker.upper()

            if ticker in self._ticker_validation_cache:
                return self._ticker_validation_cache[ticker]

            try:
                stock = yf.Ticker(ticker)
                info = stock.info

                quote_type = info.get("quoteType")
                price = info.get("regularMarketPrice")

                is_valid = (
                    quote_type == "EQUITY"
                    and price is not None
                    and float(price) > 0
                )

                self._ticker_validation_cache[ticker] = is_valid
                return is_valid

            except Exception:
                self._ticker_validation_cache[ticker] = False
                return False


 
if __name__ == "__main__":
    provider = YahooMarketProvider()
    snapshot = provider.get_market_snapshot("NVDA")
    print(snapshot)