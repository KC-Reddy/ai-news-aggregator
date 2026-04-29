import feedparser
from datetime import datetime, timezone

CHANNELS = {
    "Anthropic": "UCOIji0UklfggVrY7Ym-IfDQ",
    "AI Explained": "UCNJ1Ymd5yFuUPtn21xtRbbw",
}


def scrape():
    articles = []
    for source, channel_id in CHANNELS.items():
        feed = feedparser.parse(
            f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        )
        for entry in feed.entries:
            published_at = None
            if getattr(entry, "published_parsed", None):
                published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            articles.append(
                {
                    "title": entry.title,
                    "url": entry.link,
                    "source": source,
                    "published_at": published_at,
                }
            )
    return articles
