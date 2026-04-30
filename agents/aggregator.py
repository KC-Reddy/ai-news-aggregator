import json
import re
from dotenv import load_dotenv
import anthropic
from database import SessionLocal
from models import Article

load_dotenv()

client = anthropic.Anthropic()

MODEL = "claude-haiku-4-5"


def rank_articles(articles: list) -> list[dict]:
    """Return top 5 articles as list of {'article': Article, 'reason': str}."""
    if not articles:
        return []

    candidates = articles[:50]
    numbered = "\n\n".join(
        f"{i + 1}. [{a.source}] {a.title}\n   Summary: {a.summary or 'No summary'}"
        for i, a in enumerate(candidates)
    )

    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": (
                    "You are an AI news curator. From the articles below, pick the 5 most "
                    "important and impactful for an AI professional audience.\n\n"
                    f"{numbered}\n\n"
                    "Respond with ONLY a JSON array of exactly 5 objects:\n"
                    '[{"index": <1-based int>, "reason": "<one sentence>"}]\n'
                    "No other text."
                ),
            }
        ],
    )

    text = next(b.text for b in response.content if b.type == "text")

    try:
        match = re.search(r"\[.*?\]", text, re.DOTALL)
        rankings = json.loads(match.group()) if match else []
    except (json.JSONDecodeError, AttributeError):
        rankings = []

    results = []
    for item in rankings[:5]:
        idx = int(item.get("index", 1)) - 1
        if 0 <= idx < len(candidates):
            results.append({"article": candidates[idx], "reason": item.get("reason", "")})

    # Fallback: return first 5 if parsing failed
    if not results:
        results = [{"article": a, "reason": "Top article"} for a in candidates[:5]]

    return results


if __name__ == "__main__":
    session = SessionLocal()
    try:
        articles = (
            session.query(Article)
            .filter(Article.summary.isnot(None))
            .order_by(Article.created_at.desc())
            .limit(50)
            .all()
        )
        top = rank_articles(articles)
        print(f"Top {len(top)} articles:")
        for item in top:
            print(f"  - [{item['article'].source}] {item['article'].title}")
            print(f"    Reason: {item['reason']}")
    finally:
        session.close()
