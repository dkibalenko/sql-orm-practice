"""
FastAPI + SQLAlchemy practice app. Same sql_course database as django_practice.

Run (from the fastapi_practice folder):
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs and watch the uvicorn console (echo=True).
"""
from enum import Enum

from fastapi import FastAPI, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from .db import DB, query_counter
from .models import Order, User
from .schemas import OrderOut, UserWithOrders

app = FastAPI(title="SQLAlchemy practice")


@app.middleware("http")
async def count_sql_queries(request: Request, call_next):
    counter = [0]
    token = query_counter.set(counter)
    try:
        response = await call_next(request)
    finally:
        query_counter.reset(token)
    response.headers["X-SQL-Query-Count"] = str(counter[0])
    return response


# ── 1-to-Many, simple filter ──────────────────────────────────────────────
# SQL:
#   SELECT o.id, o.user_id, o.total, o.status, o.created_at
#   FROM orders o
#   WHERE o.user_id = %(user_id)s
#   ORDER BY o.created_at DESC;
#
# Django:
#   Order.objects.filter(user_id=user_id).order_by('-created_at')
@app.get("/users/{user_id}/orders", response_model=list[OrderOut])
def user_orders(user_id: int, db: DB):
    stmt = (
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
    )
    # print(stmt)  # ← shows the SQL without running it (like str(qs.query))
    return db.scalars(stmt).all()


# ── N+1 demo: same output, three loading strategies ───────────────────────
class LoadStrategy(str, Enum):
    lazy = "lazy"
    selectin = "selectin"
    joined = "joined"


@app.get("/users-with-orders", response_model=list[UserWithOrders])
def users_with_orders(
    db: DB,
    strategy: LoadStrategy = LoadStrategy.lazy,
    limit: int = Query(10, ge=1, le=100),
):
    """
    Compare the X-SQL-Query-Count response header for each strategy.

    lazy (default, N+1), 1 + N queries:
        SELECT ... FROM users ORDER BY users.id LIMIT 10;
        SELECT ... FROM orders WHERE %(param_1)s = orders.user_id;   ← once PER user
        Django: User.objects.all()[:10], then user.orders.all() in a loop

    selectin, always 2 queries:
        SELECT ... FROM users ORDER BY users.id LIMIT 10;
        SELECT ... FROM orders WHERE orders.user_id IN (1, 2, ..., 10);
        Django: User.objects.prefetch_related('orders')[:10]

    joined, 1 query (LEFT OUTER JOIN, users duplicated once per order):
        SELECT anon_1.*, orders_1.*
        FROM (SELECT ... FROM users ORDER BY users.id LIMIT 10) AS anon_1
        LEFT OUTER JOIN orders AS orders_1 ON anon_1.id = orders_1.user_id
        ORDER BY anon_1.id;
        SQLAlchemy wraps the LIMIT in a subquery so you get 10 USERS,
        not 10 joined rows. Django's select_related can't do this, because it
        only follows FK/OneToOne, not reverse FK.
    """
    stmt = select(User).order_by(User.id).limit(limit)

    if strategy is LoadStrategy.selectin:
        stmt = stmt.options(selectinload(User.orders))
    elif strategy is LoadStrategy.joined:
        stmt = stmt.options(joinedload(User.orders))

    # .unique() is REQUIRED with joinedload on a collection: the JOIN returns
    # one row per order, and unique() collapses them back to one User each.
    users = db.scalars(stmt).unique().all()

    # Serialize HERE, while the session is still open. With strategy=lazy,
    # this line is where the N extra SELECTs fire (each `u.orders` access).
    return [UserWithOrders.model_validate(u) for u in users]
