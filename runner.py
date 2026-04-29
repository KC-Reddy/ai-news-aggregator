from database import SessionLocal
from models import Article
from scrapers import blogs, youtube


def run():
    session = SessionLocal()
    try:
        articles_data = youtube.scrape() + blogs.scrape()

        existing_urls = {url for (url,) in session.query(Article.url).all()}
        new_articles = [Article(**d) for d in articles_data if d["url"] not in existing_urls]

        session.add_all(new_articles)
        session.commit()

        skipped = len(articles_data) - len(new_articles)
        print(f"Saved {len(new_articles)} new articles (skipped {skipped} duplicates)")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    run()
