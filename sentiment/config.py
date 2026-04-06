import os
from dotenv import load_dotenv

load_dotenv()


def get_config():
    return {
        "reddit_client_id": os.getenv("REDDIT_CLIENT_ID", ""),
        "reddit_client_secret": os.getenv("REDDIT_CLIENT_SECRET", ""),
        "reddit_user_agent": os.getenv("REDDIT_USER_AGENT", "MarketSentimentReader/1.0"),
        "data_dir": os.getenv("DATA_DIR", "data"),
    }
