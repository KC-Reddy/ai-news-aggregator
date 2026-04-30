from dotenv import load_dotenv
import anthropic
from database import SessionLocal
from models import Article

load_dotenv()

client = anthropic.Anthropic()

MODEL = "claude-haiku-4-5"
SYSTEM = (
    "You are a concise AI news summarizer. Given an article title and optional content, "
    "write exactly 2-3 sentences capturing the key point and its significance for the AI industry. "
    "Be factual and direct. Do not start with 'This article' or 'The article'."
)


def _summarize_one(title: str, content: str) -> str:
    user_text = f"Title: {title}"
    if content:
        user_text += f"\n\nContent excerpt:\n{content[:2000]}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=200,
        system=SYSTEM,
        messages=[{"role": "user", "content": user_text}],
    )
    return next(b.text for b in response.content if b.type == "text").strip()


def summarize_unsummarized(session) -> int:
    articles = session.query(Article).filter(Article.summary.is_(None)).all()
    total = len(articles)
    if not total:
        return 0

    saved = 0
    for i, article in enumerate(articles, 1):
        try:
            article.summary = _summarize_one(article.title, article.content or "")
            saved += 1
            if saved % 10 == 0:
                session.commit()
                print(f"    {saved}/{total} summarized...")
        except Exception as e:
            print(f"    Skipping '{article.title[:60]}': {e}")

    session.commit()
    return saved


if __name__ == "__main__":
    session = SessionLocal()
    try:
        count = summarize_unsummarized(session)
        print(f"Summarized {count} articles")
    finally:
        session.close()
