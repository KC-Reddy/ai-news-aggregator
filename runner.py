import logging
import sys
import time

from database import SessionLocal
from models import Article
from scrapers import blogs, youtube
from agents import summarizer, aggregator, digest, email_sender

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)
log = logging.getLogger(__name__)


def run():
    start = time.time()
    log.info("=== AI News Aggregator pipeline started ===")

    session = SessionLocal()
    try:
        # 1. Scrape
        log.info("Step 1/5 — Scraping sources")
        t = time.time()
        try:
            articles_data = youtube.scrape() + blogs.scrape()
        except Exception as e:
            log.error("Scraping failed: %s", e, exc_info=True)
            raise

        existing_urls = {url for (url,) in session.query(Article.url).all()}
        new_articles = [Article(**d) for d in articles_data if d["url"] not in existing_urls]
        session.add_all(new_articles)
        session.commit()
        skipped = len(articles_data) - len(new_articles)
        log.info("  Saved %d new articles, skipped %d duplicates (%.1fs)", len(new_articles), skipped, time.time() - t)

        # 2. Summarize
        log.info("Step 2/5 — Summarizing unsummarized articles")
        t = time.time()
        try:
            count = summarizer.summarize_unsummarized(session)
        except Exception as e:
            log.error("Summarization failed: %s", e, exc_info=True)
            raise
        log.info("  Summarized %d articles (%.1fs)", count, time.time() - t)

        # 3. Rank
        log.info("Step 3/5 — Ranking top articles")
        t = time.time()
        try:
            candidates = (
                session.query(Article)
                .filter(Article.summary.isnot(None))
                .order_by(Article.created_at.desc())
                .limit(50)
                .all()
            )
            top = aggregator.rank_articles(candidates)
        except Exception as e:
            log.error("Ranking failed: %s", e, exc_info=True)
            raise
        log.info("  Selected %d top articles (%.1fs)", len(top), time.time() - t)

        # 4. Digest
        log.info("Step 4/5 — Compiling digest")
        t = time.time()
        try:
            daily_digest = digest.compile_digest(top, session)
        except Exception as e:
            log.error("Digest compilation failed: %s", e, exc_info=True)
            raise
        log.info("  Digest created for %s (%.1fs)", daily_digest.date, time.time() - t)

        # 5. Email
        log.info("Step 5/5 — Sending email")
        t = time.time()
        try:
            sent = email_sender.send_digest(daily_digest.content, daily_digest.date)
        except Exception as e:
            log.warning("Email send raised an exception: %s", e, exc_info=True)
            sent = False
        if sent:
            log.info("  Email sent successfully (%.1fs)", time.time() - t)
        else:
            log.warning("  Email not sent — check EMAIL and EMAIL_PASSWORD env vars")

        log.info("=== Pipeline complete in %.1fs ===", time.time() - start)

    except Exception as e:
        session.rollback()
        log.critical("Pipeline failed: %s", e, exc_info=True)
        sys.exit(1)
    finally:
        session.close()


if __name__ == "__main__":
    run()
