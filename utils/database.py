import sqlite3


DATABASE_NAME = "data/wsb_scanner.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS mentions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT,
            sentiment TEXT,
            score INTEGER,
            subreddit TEXT,
            title TEXT,
            author TEXT,
            upvotes INTEGER,
            comments INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS market_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            price REAL NOT NULL,
            daily_change_percent REAL,
            market_volume INTEGER,
            average_volume INTEGER,
            relative_volume REAL,
            captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()
    connection.close()


def save_mention(
    ticker,
    sentiment,
    score,
    subreddit,
    title,
    author,
    upvotes,
    comments,
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO mentions (
            ticker,
            sentiment,
            score,
            subreddit,
            title,
            author,
            upvotes,
            comments
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ticker,
            sentiment,
            score,
            subreddit,
            title,
            author,
            upvotes,
            comments,
        ),
    )

    connection.commit()
    connection.close()


def save_market_snapshot(
    ticker,
    price,
    daily_change_percent,
    market_volume,
    average_volume,
    relative_volume,
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO market_snapshots (
            ticker,
            price,
            daily_change_percent,
            market_volume,
            average_volume,
            relative_volume
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            ticker,
            price,
            daily_change_percent,
            market_volume,
            average_volume,
            relative_volume,
        ),
    )

    connection.commit()
    connection.close()


def get_all_mentions():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM mentions
        """
    )

    rows = cursor.fetchall()
    connection.close()

    return rows

def get_market_snapshots():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM market_snapshots
    """)

    rows = cursor.fetchall()

    connection.close()

    return rows
if __name__ == "__main__":
    create_database()

    print("Database tables created successfully.")
    print("\nMarket Snapshots:\n")

    snapshots = get_market_snapshots()

    for snapshot in snapshots:
        print(snapshot)