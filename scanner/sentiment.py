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