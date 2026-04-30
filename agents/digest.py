from datetime import date
from dotenv import load_dotenv
import anthropic
from database import SessionLocal
from models import Digest

load_dotenv()

client = anthropic.Anthropic()

MODEL = "claude-haiku-4-5"


def compile_digest(ranked_articles: list[dict], session) -> Digest:
    today = date.today()

    stories = "\n\n".join(
        f"## {item['article'].title}\n"
        f"Source: {item['article'].source}\n"
        f"Summary: {item['article'].summary}\n"
        f"Why it matters: {item['reason']}"
        for item in ranked_articles
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Write a professional AI news digest newsletter for {today.strftime('%B %d, %Y')}.\n\n"
                    f"Top stories today:\n\n{stories}\n\n"
                    "Structure:\n"
                    "1. Brief engaging intro (2-3 sentences)\n"
                    "2. Each story: bold title, summary, and a 'Why it matters' line\n"
                    "3. Short closing note\n\n"
                    "Tone: professional, clear, concise. Audience: AI practitioners and enthusiasts."
                ),
            }
        ],
    )

    content = next(b.text for b in response.content if b.type == "text").strip()

    digest = Digest(date=today, content=content, articles_count=len(ranked_articles))
    session.add(digest)
    session.commit()
    session.refresh(digest)
    return digest


if __name__ == "__main__":
    from agents.aggregator import rank_articles
    from models import Article

    session = SessionLocal()
    try:
        articles = (
            session.query(Article)
            .filter(Article.summary.isnot(None))
            .order_by(Article.created_at.desc())
            .limit(50)
            .all()
        )
        from agents.aggregator import rank_articles
        top = rank_articles(articles)
        d = compile_digest(top, session)
        print(f"Digest for {d.date} ({d.articles_count} articles):")
        print(d.content)
    finally:
        session.close()
