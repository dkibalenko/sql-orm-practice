"""
Engine, session factory, the get_db dependency, and a per-request SQL query counter.

Layers (compare with psycopg2's connection → cursor → fetch):
    engine   → owns a connection POOL (psycopg2 connections underneath)
    Session  → unit of work: checks out a connection, tracks loaded objects,
               wraps everything in a transaction
    get_db   → FastAPI dependency: one Session per request, always closed
"""
import os
from contextvars import ContextVar
from pathlib import Path
from typing import Annotated, Iterator

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

engine = create_engine(
    os.environ["DATABASE_URL"],
    echo=True,  # ← prints every SQL statement + parameters to the uvicorn console
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,  # keep attribute values readable after commit
)


def get_db() -> Iterator[Session]:
    # Django equivalent: Django opens/closes the connection per request for you.
    # Here it is explicit. A transaction starts on the first query (autobegin)
    # and is rolled back on close unless you call session.commit().
    with SessionLocal() as session:
        yield session


DB = Annotated[Session, Depends(get_db)]


# ── Query counter ─────────────────────────────────────────────────────────
# Counts every statement sent to PostgreSQL during one HTTP request.
# main.py puts the total in the X-SQL-Query-Count response header,
# so you can SEE the N+1 problem: 11 queries vs 2 vs 1.
# Django equivalent: len(connection.queries) with DEBUG=True / Debug Toolbar.
query_counter: ContextVar[list[int] | None] = ContextVar("query_counter", default=None)


@event.listens_for(engine, "before_cursor_execute")
def _count_query(conn, cursor, statement, parameters, context, executemany):
    counter = query_counter.get()
    if counter is not None:
        counter[0] += 1
