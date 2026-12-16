import os
from dotenv import load_dotenv
from peewee import SqliteDatabase, PostgresqlDatabase

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    # Default to SQLite for local development fallback
    "sqlite:///./smart_tourist.db",
)

# Create a Peewee database instance based on DATABASE_URL
def _create_database_from_url(url: str):
    if url.startswith("sqlite"):
        # Peewee expects a file path; strip the scheme
        # Accept forms like sqlite:///./smart_tourist.db or sqlite:///:memory:
        path = url.replace("sqlite:///", "").replace("sqlite://", "") or ":memory:"
        return SqliteDatabase(path, pragmas={"journal_mode": "wal", "foreign_keys": 1})
    if url.startswith("postgres") or url.startswith("postgresql"):
        # Expect environment variables for connection if URL form is used
        # Prefer discrete variables if present
        name = os.getenv("POSTGRES_DB")
        user = os.getenv("POSTGRES_USER")
        password = os.getenv("POSTGRES_PASSWORD")
        host = os.getenv("POSTGRES_HOST", "localhost")
        port = int(os.getenv("POSTGRES_PORT", "5432"))
        if name and user is not None:
            return PostgresqlDatabase(name, user=user, password=password, host=host, port=port)
        # Fallback: parse DATABASE_URL minimally (peewee can take a dict)
        # But to keep it simple and robust across environments, prefer sqlite fallback
    # Fallback to sqlite file if URL unrecognized
    return SqliteDatabase("smart_tourist.db", pragmas={"journal_mode": "wal", "foreign_keys": 1})

db = _create_database_from_url(DATABASE_URL)

# FastAPI dependency that provides a Peewee connection context
def get_db():
    try:
        if db.is_closed():
            db.connect(reuse_if_open=True)
        yield db
    finally:
        if not db.is_closed():
            db.close()