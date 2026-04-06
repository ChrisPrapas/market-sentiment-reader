"""Market Sentiment Reader — collect and analyze Reddit financial sentiment."""

import argparse
import logging
from pathlib import Path
from sentiment.config import get_config
from sentiment.reddit_reader import fetch_reddit_posts
from sentiment.analyzer import compute_daily_sentiment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def collect_sentiment(symbols, data_dir="data"):
    """Collect and analyze sentiment for given symbols."""
    output_dir = Path(data_dir) / "sentiment"
    output_dir.mkdir(parents=True, exist_ok=True)

    for symbol in symbols:
        logger.info(f"Collecting posts for {symbol}...")
        posts = fetch_reddit_posts(symbol)

        if posts.empty:
            logger.info(f"  No posts found for {symbol}")
            continue

        # Save raw posts
        posts_path = output_dir / f"{symbol}_posts.parquet"
        posts.to_parquet(posts_path, index=False)
        logger.info(f"  Saved {len(posts)} posts to {posts_path}")

        # Compute daily sentiment
        daily = compute_daily_sentiment(posts)
        if not daily.empty:
            daily_path = output_dir / f"{symbol}_daily_sentiment.csv"
            daily.to_csv(daily_path, index=False)
            logger.info(f"  Daily sentiment: {daily['sentiment_avg'].mean():.3f} avg "
                        f"({len(daily)} days)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Market Sentiment Reader")
    parser.add_argument("--symbol", type=str, help="Single stock symbol")
    parser.add_argument("--symbols", type=str, help="Comma-separated symbols")
    args = parser.parse_args()

    if args.symbol:
        symbols = [args.symbol.upper()]
    elif args.symbols:
        symbols = [s.strip().upper() for s in args.symbols.split(",")]
    else:
        symbols = ["AAPL", "TSLA", "NVDA", "MSFT", "GOOGL"]

    cfg = get_config()
    collect_sentiment(symbols, data_dir=cfg["data_dir"])
