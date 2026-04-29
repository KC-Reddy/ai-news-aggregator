import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def _scrape_anthropic():
    r = requests.get("https://www.anthropic.com/news", headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    articles = []
    seen = set()
    for a in soup.find_all("a", href=lambda h: h and h.startswith("/news/")):
        href = a["href"]
        if href in seen:
            continue
        seen.add(href)

        title_tag = a.find(["h2", "h4"]) or a.find(
            "span", class_=lambda c: c and any("title" in cls for cls in c)
        )
        if not title_tag:
            continue

        published_at = None
        time_tag = a.find("time")
        if time_tag:
            try:
                published_at = datetime.strptime(
                    time_tag.get_text(strip=True), "%b %d, %Y"
                ).replace(tzinfo=timezone.utc)
            except ValueError:
                pass

        articles.append(
            {
                "title": title_tag.get_text(strip=True),
                "url": f"https://www.anthropic.com{href}",
                "source": "Anthropic Blog",
                "published_at": published_at,
            }
        )
    return articles


def _scrape_openai():
    feed = feedparser.parse("https://openai.com/blog/rss.xml")
    articles = []
    for entry in feed.entries:
        published_at = None
        if getattr(entry, "published_parsed", None):
            published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        articles.append(
            {
                "title": entry.title,
                "url": entry.link,
                "source": "OpenAI Blog",
                "published_at": published_at,
            }
        )
    return articles


def scrape():
    return _scrape_anthropic() + _scrape_openai()
