"""Sentiment analysis using VADER (lexicon-based, no external API calls)."""

import logging
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_analyzer = None


def get_analyzer():
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentIntensityAnalyzer()
    return _analyzer


def score_text(text):
    """Score a single text using VADER. Returns float in [-1, 1]."""
    if not text or not isinstance(text, str):
        return 0.0
    analyzer = get_analyzer()
    return analyzer.polarity_scores(text)["compound"]


def analyze_posts(posts_df):
    """Analyze sentiment of Reddit posts.

    Args:
        posts_df: DataFrame with 'title' and 'body' columns.

    Returns:
        DataFrame with added 'sentiment_score' column.
    """
    if posts_df.empty:
        return posts_df

    df = posts_df.copy()
    df["text"] = df["title"].fillna("") + " " + df["body"].fillna("")
    df["sentiment_score"] = df["text"].apply(score_text)
    df = df.drop(columns=["text"])

    return df


def compute_daily_sentiment(posts_df):
    """Aggregate post-level sentiment into daily scores.

    Returns:
        DataFrame with columns: date, sentiment_avg, sentiment_std,
        post_count, avg_score (Reddit upvotes).
    """
    if posts_df.empty:
        return pd.DataFrame()

    df = analyze_posts(posts_df)
    df["date"] = pd.to_datetime(df["created"]).dt.date

    daily = df.groupby("date").agg(
        sentiment_avg=("sentiment_score", "mean"),
        sentiment_std=("sentiment_score", "std"),
        post_count=("post_id", "count"),
        avg_score=("score", "mean"),
    ).reset_index()

    daily["sentiment_std"] = daily["sentiment_std"].fillna(0)

    return daily
