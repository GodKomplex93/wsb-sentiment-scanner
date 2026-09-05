import re
from collections import Counter


# Common uppercase words that are not stock tickers.
BLOCKED_WORDS = {
    # Common words / abbreviations that can also be valid ticker symbols
    "A", "I", "AI", "AS", "BE", "FC", "IMO", "IP",

    # Financial / corporate terminology
    "CEO", "CFO", "DD", "ETF", "FOMO", "GDP", "IPO",
    "NYSE", "SEC", "USD",

    # Reddit / WSB terminology
    "WSB", "YOLO",

    # Geographic / generic abbreviations
    "USA",
}
COMPANY_TICKER_MAP = {
    "NVIDIA": "NVDA",
    "AMD": "AMD",
    "AMAZON": "AMZN",
    "GOOGLE": "GOOGL",
    "ALPHABET": "GOOGL",
    "MICROSOFT": "MSFT",
    "APPLE": "AAPL",
    "TESLA": "TSLA",
    "META": "META",
    "PALANTIR": "PLTR",
    "LOCKHEED MARTIN": "LMT",
    "RAYTHEON": "RTX",
}

def extract_tickers(text: str) -> list[str]:
    """
    Find possible stock ticker symbols in a piece of text.

    Supports:
        NVDA
        RKLB
        $NVDA
        $RKLB
    """

    # Explicit cashtags are strong ticker signals.
    cashtags = re.findall(r"\$([A-Z]{1,5})\b", text)

    # Normal uppercase candidates must be at least 2 characters.
    uppercase_candidates = re.findall(
        r"(?<!\$)\b[A-Z]{2,5}\b",
        text,
    )


    company_tickers = []

    upper_text = text.upper()

    for company_name, ticker in COMPANY_TICKER_MAP.items():
        if re.search(rf"\b{re.escape(company_name)}\b", upper_text):
            company_tickers.append(ticker)

        candidates = cashtags + uppercase_candidates + company_tickers

    return [
        ticker
        for ticker in candidates
        if ticker not in BLOCKED_WORDS
    ]
def extract_ticker_signals(text: str) -> dict[str, list[str]]:
    """
    Separate explicit cashtag mentions from normal uppercase ticker mentions.
    """

    cashtags = re.findall(r"\$([A-Z]{1,5})\b", text)

    uppercase_candidates = re.findall(
        r"(?<!\$)\b[A-Z]{2,5}\b",
        text,
    )

    company_tickers = []

    upper_text = text.upper()

    for company_name, ticker in COMPANY_TICKER_MAP.items():
        if re.search(rf"\b{re.escape(company_name)}\b", upper_text):
            company_tickers.append(ticker)

    return {
        "cashtags": [
            ticker
            for ticker in cashtags
            if ticker not in BLOCKED_WORDS
        ],
        "uppercase": [
            ticker
            for ticker in uppercase_candidates
            if ticker not in BLOCKED_WORDS
        ],
        "company_names": company_tickers,
    }

def count_tickers(posts: list[str]) -> Counter:
    """
    Count ticker mentions across multiple post titles.
    """
    ticker_counts = Counter()

    for post in posts:
        ticker_counts.update(extract_tickers(post))

    return ticker_counts


if __name__ == "__main__":
    sample_posts = [
        "NVDA is going to the moon",
        "Why I bought more RKLB today",
        "AMD earnings could be huge",
        "NVDA or AMD—which one wins?",
        "YOLO into SOFI",
        "The CEO of RKLB is speaking tomorrow",
    ]

    results = count_tickers(sample_posts)

    print("Ticker mentions:")

    for ticker, mentions in results.most_common():
        print(f"{ticker}: {mentions}")
    import re


BULLISH_WORDS = {
    "buy",
    "bought",
    "bullish",
    "calls",
    "breakout",
    "moon",
    "undervalued",
    "rally",
    "rocket",
    "growth",
    "strong",
    "upside",
    "winner",
}

BEARISH_WORDS = {
    "sell",
    "sold",
    "bearish",
    "puts",
    "crash",
    "overvalued",
    "dump",
    "weak",
    "downside",
    "fraud",
    "collapse",
    "loss",
}


def analyze_sentiment(text: str) -> dict:
    """
    Score a piece of text using bullish and bearish keywords.
    """
    words = re.findall(r"[a-zA-Z']+", text.lower())

    bullish_matches = [
        word for word in words
        if word in BULLISH_WORDS
    ]

    bearish_matches = [
        word for word in words
        if word in BEARISH_WORDS
    ]

    score = len(bullish_matches) - len(bearish_matches)

    if score > 0:
        label = "bullish"
    elif score < 0:
        label = "bearish"
    else:
        label = "neutral"

    return {
        "label": label,
        "score": score,
        "bullish_words": bullish_matches,
        "bearish_words": bearish_matches,
    }


if __name__ == "__main__":
    sample_posts = [
        "NVDA is going to the moon. Huge upside!",
        "AMD looks weak and overvalued.",
        "RKLB earnings are tomorrow.",
        "I bought SOFI calls because growth looks strong.",
    ]

    for post in sample_posts:
        result = analyze_sentiment(post)

        print(f"\nPost: {post}")
        print(f"Sentiment: {result['label']}")
        print(f"Score: {result['score']}")
        print(f"Bullish words: {result['bullish_words']}")
        print(f"Bearish words: {result['bearish_words']}")
        