from collections import Counter

from scanner.reddit_rss_provider import fetch_wsb_posts
from scanner.ticker_parser import extract_tickers, extract_ticker_signals
from scanner.sentiment import analyze_sentiment
from scanner.yahoo_provider import YahooMarketProvider


def scan_reddit():
    posts = fetch_wsb_posts()
    provider = YahooMarketProvider()

    title_counts = Counter()
    body_counts = Counter()
    cashtag_counts = Counter()
    company_name_counts = Counter()
    post_counts = Counter()

    bullish_counts = Counter()
    bearish_counts = Counter()
    sentiment_scores = Counter()
    market_snapshots = {}
    print(f"Fetched {len(posts)} WSB posts")

    print("\nWSB posts with valid stock tickers:")
    print("-" * 60)

    for post in posts:
        title = post["title"]
        summary = post["summary"]

        combined_text = f"{title} {summary}"
        sentiment = analyze_sentiment(combined_text)

        title_tickers = extract_tickers(title)
        body_tickers = extract_tickers(summary)

        title_signals = extract_ticker_signals(title)
        body_signals = extract_ticker_signals(summary)

        candidates = title_tickers + body_tickers

        valid_tickers = []

        for ticker in candidates:
            if ticker not in valid_tickers and provider.is_valid_ticker(ticker):
                valid_tickers.append(ticker)

        valid_title_tickers = [
            ticker
            for ticker in title_tickers
            if ticker in valid_tickers
        ]

        valid_body_tickers = [
            ticker
            for ticker in body_tickers
            if ticker in valid_tickers
        ]

        valid_cashtags = [
            ticker
            for ticker in (
                title_signals["cashtags"]
                + body_signals["cashtags"]
            )
            if ticker in valid_tickers
        ]

        valid_company_names = [
            ticker
            for ticker in (
                title_signals["company_names"]
                + body_signals["company_names"]
            )
            if provider.is_valid_ticker(ticker)
        ]

        cashtag_counts.update(valid_cashtags)
        company_name_counts.update(valid_company_names)
        post_counts.update(set(valid_tickers))

        title_counts.update(valid_title_tickers)
        body_counts.update(valid_body_tickers)

        for ticker in set(valid_tickers):
            if sentiment["label"] == "bullish":
                sentiment_scores[ticker] += 1
                bullish_counts[ticker] += 1

            elif sentiment["label"] == "bearish":
                sentiment_scores[ticker] -= 1
                bearish_counts[ticker] += 1

        if valid_tickers:
            print(f"\nTitle: {title}")
            print(f"Tickers: {', '.join(valid_tickers)}")
            print(f"Link: {post['link']}")
    print("\nTitle ticker counts:")
    for ticker, count in title_counts.most_common():
        print(f"{ticker}: {count}")

    print("\nBody ticker counts:")
    for ticker, count in body_counts.most_common():
        print(f"{ticker}: {count}")
    print("\nIndependent post counts:")
    for ticker, count in post_counts.most_common():
        print(f"{ticker}: {count}")

    print("\nCashtag counts:")
    for ticker, count in cashtag_counts.most_common():
        print(f"{ticker}: {count}")

    print("\nCompany-name counts:")
    for ticker, count in company_name_counts.most_common():
        print(f"{ticker}: {count}")

    all_tickers = set(title_counts) | set(body_counts) | set(cashtag_counts) | set(company_name_counts) | set(post_counts)
    confidence_scores = {}

    for ticker in all_tickers:
        score = (
    title_counts[ticker] * 3
    + body_counts[ticker]
    + cashtag_counts[ticker] * 2
    + company_name_counts[ticker] * 2
    + post_counts[ticker] * 2
)

        confidence_scores[ticker] = score
    qualified_tickers = {
        ticker
        for ticker in all_tickers
        if (
        confidence_scores[ticker] >= 5
        or cashtag_counts[ticker] > 0
        or company_name_counts[ticker] > 0
        or title_counts[ticker] > 0
        )
        }
    print("\nQualified tickers:")
    for ticker in sorted(
        qualified_tickers,
        key=lambda ticker: confidence_scores[ticker],
        reverse=True,
    ):
        print(f"{ticker}: {confidence_scores[ticker]}")

    print("\nCandidate report:")
    print("-" * 72)

    for ticker in sorted(
        qualified_tickers,
        key=lambda ticker: confidence_scores[ticker],
        reverse=True,
    ):
        sentiment_volume = (
            bullish_counts[ticker]
            + bearish_counts[ticker]
        )

        if sentiment_scores[ticker] > 0:
            direction = "BULLISH"
        elif sentiment_scores[ticker] < 0:
            direction = "BEARISH"
        else:
            direction = "NEUTRAL"

        if sentiment_volume >= 3:
            sentiment_quality = "STRONG"
        elif sentiment_volume >= 2:
            sentiment_quality = "MODERATE"
        elif sentiment_volume == 1:
            sentiment_quality = "WEAK"
        else:
            sentiment_quality = "NONE"
        try:
            snapshot = provider.get_market_snapshot(ticker)
            market_snapshots[ticker] = snapshot
        except Exception:
            snapshot = None
        if snapshot and snapshot.change_percent > 0:
            market_direction = "BULLISH"
        elif snapshot and snapshot.change_percent < 0:
            market_direction = "BEARISH"
        else:
            market_direction = "NEUTRAL"
        if direction == "NEUTRAL" or market_direction == "NEUTRAL":
            confirmation = "NEUTRAL"
        elif direction == market_direction:
            confirmation = "CONFIRMED"
        else:
            confirmation = "CONTRADICTED"
        if snapshot:
            absolute_change = abs(snapshot.change_percent)

            if absolute_change >= 5 and snapshot.relative_volume >= 1.5:
                market_strength = "STRONG"
            elif absolute_change >= 2 and snapshot.relative_volume >= 1.0:
                market_strength = "MODERATE"
            else:
                market_strength = "WEAK"
        else:
            market_strength = "NONE"
    
        if snapshot:
            price_text = f"price=${snapshot.price:.2f} | "
            change_text = f"change={snapshot.change_percent:+.2f}% | "
            rvol_text = f"RVOL={snapshot.relative_volume:.2f}x | "
        else:
            price_text = "price=N/A | "
            change_text = "change=N/A | "
            rvol_text = "RVOL=N/A | "
        print(
            f"{ticker:6} "
            f"confidence={confidence_scores[ticker]:>3} | "
            f"direction={direction:<7} | "
            f"sentiment={sentiment_scores[ticker]:>3} | "
            f"votes={sentiment_volume:<2} | "
            f"{price_text}"
            f"{change_text}"
            f"{rvol_text}"
            f"market={market_direction:<7} | "
            f"strength={market_strength:<8} | "
            f"confirmation={confirmation:<12} | "
            f"quality={sentiment_quality}"
        )
    print("\nTicker confidence scores:")

    for ticker, score in sorted(
        confidence_scores.items(),
        key=lambda item: item[1],
        reverse=True,
    ):
        print(f"{ticker}: {score}")
if __name__ == "__main__":
    scan_reddit()