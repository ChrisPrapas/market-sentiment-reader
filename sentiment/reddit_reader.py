"""Read-only Reddit post collector for financial sentiment analysis."""

import logging
import praw
import pandas as pd
from datetime import datetime, timedelta
from sentiment.config import get_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SUBREDDITS = ["wallstreetbets", "stocks", "investing"]


def create_reddit_client(cfg=None):
    """Create authenticated Reddit client (read-only)."""
    cfg = cfg or get_config()

    if not cfg["reddit_client_id"] or not cfg["reddit_client_secret"]:
        logger.warning("Reddit API credentials not configured")
        return None

    return praw.Reddit(
        client_id=cfg["reddit_client_id"],
        client_secret=cfg["reddit_client_secret"],
        user_agent=cfg["reddit_user_agent"],
    )


def fetch_reddit_posts(symbol, reddit=None, limit=50, days_back=7):
    """Search Reddit for posts mentioning a stock symbol.

    This is strictly READ-ONLY. We only use:
    - subreddit.search() to find posts
    - Read post attributes (title, selftext, score, created_utc)

    We NEVER call .submit(), .reply(), .upvote(), .downvote(),
    or any method that modifies Reddit content.
    """
    if reddit is None:
        reddit = create_reddit_client()
    if reddit is None:
        return pd.DataFrame()

    posts = []
    cutoff = datetime.now() - timedelta(days=days_back)

    for sub_name in SUBREDDITS:
        try:
            subreddit = reddit.subreddit(sub_name)
            # Read-only search — no posting or interaction
            results = subreddit.search(
                f"${symbol} OR {symbol}",
                sort="new",
                time_filter="week",
                limit=limit,
            )

            for post in results:
                created = datetime.fromtimestamp(post.created_utc)
                if created < cutoff:
                    continue

                posts.append({
                    "post_id": post.id,
                    "subreddit": sub_name,
                    "title": post.title,
                    "body": post.selftext[:1000] if post.selftext else "",
                    "score": post.score,
                    "num_comments": post.num_comments,
                    "created": created.isoformat(),
                    "symbol": symbol,
                })

        except Exception as e:
            logger.warning(f"Error reading r/{sub_name} for {symbol}: {e}")

    df = pd.DataFrame(posts)
    if not df.empty:
        df = df.drop_duplicates(subset=["post_id"])
        logger.info(f"Found {len(df)} posts for {symbol} across {len(SUBREDDITS)} subreddits")

    return df
