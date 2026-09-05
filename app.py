from scanner.sentiment import analyze_sentiment
from scanner.ticker_parser import extract_tickers
from scanner.yahoo_provider import YahooMarketProvider

from utils.database import (
    create_database,
    save_mention,
    save_market_snapshot,
)


sample_posts = [
    "NVDA is going to the moon. Huge upside!",
    "AMD looks weak and overvalued.",
    "RKLB earnings are tomorrow.",
    "I bought SOFI calls because growth looks strong.",
]


def process_posts(posts: list[str]) -> None:
    create_database()
    provider = YahooMarketProvider()
    for post in posts:
        tickers = extract_tickers(post)
        sentiment = analyze_sentiment(post)

        print(f"\nPost: {post}")
        print(f"Tickers: {tickers}")
        print(f"Sentiment: {sentiment['label']}")
        print(f"Score: {sentiment['score']}")
        for ticker in tickers:
            save_mention(
                ticker=ticker,
                sentiment=sentiment["label"],
                score=sentiment["score"],
                subreddit="wallstreetbets",
                title=post,
                author="sample_user",
                upvotes=152,
                comments=34,
            )

            snapshot = provider.get_market_snapshot(ticker)

            save_market_snapshot(
                ticker=snapshot.ticker,
                price=snapshot.price,
                daily_change_percent=snapshot.change_percent,
                market_volume=snapshot.volume,
                average_volume=snapshot.average_volume,
                relative_volume=snapshot.relative_volume,
            )

            print(f"Saved {ticker} to database.")

if __name__ == "__main__":
    process_posts(sample_posts)
    