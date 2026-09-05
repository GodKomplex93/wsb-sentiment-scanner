import requests
import feedparser

WSB_RSS_URL = "https://www.reddit.com/r/wallstreetbets/new/.rss"


def fetch_wsb_posts():
    feed = feedparser.parse(WSB_RSS_URL)

    posts = []

    for entry in feed.entries:
        posts.append({
            "title": entry.get("title", ""),
            "link": entry.get("link", ""),
            "published": entry.get("published", ""),
            "summary": entry.get("summary", ""),
        })

    return posts
