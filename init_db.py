from database import engine, Base
import models  # noqa: F401 — registers models with Base.metadata


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully")


if __name__ == "__main__":
    init_db()
