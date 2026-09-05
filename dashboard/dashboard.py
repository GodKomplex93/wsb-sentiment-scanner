from scanner.yahoo_provider import YahooMarketProvider
import sqlite3

import pandas as pd
import streamlit as st


DATABASE_NAME = "data/wsb_scanner.db"


def load_mentions() -> pd.DataFrame:
    connection = sqlite3.connect(DATABASE_NAME)

    query = """
        SELECT
            id,
            ticker,
            sentiment,
            score,
            subreddit,
            title,
            author,
            upvotes,
            comments,
            created_at
        FROM mentions
        ORDER BY created_at DESC
    """

    dataframe = pd.read_sql_query(query, connection)
    connection.close()

    return dataframe


st.set_page_config(
    page_title="WSB Market Intelligence",
    page_icon="📈",
    layout="wide",
)

st.title("📈 WSB Market Intelligence")

mentions = load_mentions()
provider = YahooMarketProvider()

if mentions.empty:
    st.warning("No scanner data found.")
    st.stop()


# Overall metrics
total_mentions = len(mentions)
tracked_tickers = mentions["ticker"].nunique()
average_score = mentions["score"].mean()
total_upvotes = mentions["upvotes"].sum()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Mentions", total_mentions)

with col2:
    st.metric("Tracked Tickers", tracked_tickers)

with col3:
    st.metric("Average Sentiment", f"{average_score:.2f}")

with col4:
    st.metric("Total Upvotes", f"{total_upvotes:,}")


# Build ticker leaderboard
mentions["bullish_flag"] = (mentions["sentiment"] == "bullish").astype(int)
mentions["bearish_flag"] = (mentions["sentiment"] == "bearish").astype(int)

ticker_summary = (
    mentions.groupby("ticker")
    .agg(
        mentions=("ticker", "size"),
        average_score=("score", "mean"),
        bullish_posts=("bullish_flag", "sum"),
        bearish_posts=("bearish_flag", "sum"),
        total_upvotes=("upvotes", "sum"),
        total_comments=("comments", "sum"),
    )
    .reset_index()
)

ticker_summary["bullish_percent"] = (
    ticker_summary["bullish_posts"]
    / ticker_summary["mentions"]
    * 100
).round(1)

ticker_summary["average_score"] = ticker_summary["average_score"].round(2)

ticker_summary = ticker_summary.sort_values(
    by=["mentions", "average_score"],
    ascending=[False, False],
)
# Add live market data to each ticker
live_prices = []
daily_changes = [] 
live_volumes = []
relative_volumes = []

for ticker in ticker_summary["ticker"]:
    try:
        snapshot = provider.get_market_snapshot(ticker)

        live_prices.append(round(snapshot.price, 2))
        daily_changes.append(round(snapshot.change_percent, 2))
        live_volumes.append(snapshot.volume)
        relative_volumes.append(round(snapshot.relative_volume, 2))

    except Exception as error:
        live_prices.append(None)
        daily_changes.append(none)
        live_volumes.append(None)
        relative_volumes.append(None)

        print(f"Could not load market data for {ticker}: {error}")

ticker_summary["price"] = live_prices
ticker_summary["daily_change_percent"] = daily_changes
ticker_summary["market_volume"] = live_volumes
ticker_summary["relative_volume"] = relative_volumes

st.subheader("🔥 Trending Tickers")

st.dataframe(
    ticker_summary[
        [
            "ticker",
            "price",
            "daily_change_percent", 
            "mentions",
            "bullish_percent",
            "average_score",
            "market_volume",
            "relative_volume",
            "total_upvotes",
            "total_comments",
        ]
    ],
    width="stretch",
    hide_index=True,
)


st.subheader("📊 Mentions by Ticker")

chart_data = ticker_summary.set_index("ticker")["mentions"]

st.bar_chart(chart_data)


st.subheader("Recent Posts")

st.dataframe(
    mentions[
        [
            "ticker",
            "sentiment",
            "score",
            "title",
            "author",
            "upvotes",
            "comments",
            "created_at",
        ]
    ],
    width="stretch",
    hide_index=True,
)