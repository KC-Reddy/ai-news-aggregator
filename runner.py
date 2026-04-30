from database import SessionLocal
from models import Article
from scrapers import blogs, youtube
from agents import summarizer, aggregator, digest, email_sender


def run():
    session = SessionLocal()
    try:
        # 1. Scrape
        print("Scraping articles...")
        articles_data = youtube.scrape() + blogs.scrape()
        existing_urls = {url for (url,) in session.query(Article.url).all()}
        new_articles = [Article(**d) for d in articles_data if d["url"] not in existing_urls]
        session.add_all(new_articles)
        session.commit()
        skipped = len(articles_data) - len(new_articles)
        print(f"  Saved {len(new_articles)} new articles (skipped {skipped} duplicates)")

        # 2. Summarize (only articles with no summary)
        print("Summarizing unsummarized articles...")
        count = summarizer.summarize_unsummarized(session)
        print(f"  Summarized {count} articles")

        # 3. Rank top 5
        print("Ranking top articles...")
        candidates = (
            session.query(Article)
            .filter(Article.summary.isnot(None))
            .order_by(Article.created_at.desc())
            .limit(50)
            .all()
        )
        top = aggregator.rank_articles(candidates)
        print(f"  Selected {len(top)} top articles")

        # 4. Compile digest
        print("Compiling digest...")
        daily_digest = digest.compile_digest(top, session)
        print(f"  Digest created for {daily_digest.date}")

        # 5. Send email
        print("Sending email...")
        sent = email_sender.send_digest(daily_digest.content, daily_digest.date)
        print("  Email sent" if sent else "  Email skipped (set EMAIL + EMAIL_PASSWORD in .env)")

    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    run()
