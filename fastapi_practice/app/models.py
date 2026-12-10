"""
SQLAlchemy 2.0 ORM models for the EXISTING tables in sql_course.

These mirror django_practice/practice/models.py. The tables were created by raw SQL
(course/1setup.ipynb), and that raw SQL stays the single source of truth.

    ⚠ Never call Base.metadata.create_all() or run Alembic against these tables.
      This is the SQLAlchemy equivalent of Django's `managed = False`.

Schema:
    users(id) ←── orders(user_id) ←── order_items(order_id) ──→ products(id)
    categories(id) ←── categories(parent_id)          (self-referential)
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id:         Mapped[int]             = mapped_column(Integer, primary_key=True)
    email:      Mapped[str]             = mapped_column(Text, unique=True)
    is_active:  Mapped[bool]            = mapped_column(default=True)
    created_at: Mapped[datetime]        = mapped_column(DateTime(timezone=True))
    dept:       Mapped[str | None]      = mapped_column(Text)
    salary:     Mapped[Decimal | None]  = mapped_column(Numeric(10, 2))

    # Reverse side of orders.user_id (Django: related_name='orders').
    # lazy="select" is the default → accessing user.orders fires a new SELECT.
    orders: Mapped[list["Order"]] = relationship(back_populates="user")


class Order(Base):
    __tablename__ = "orders"

    id:         Mapped[int]      = mapped_column(Integer, primary_key=True)
    user_id:    Mapped[int]      = mapped_column(ForeignKey("users.id"))
    total:      Mapped[Decimal]  = mapped_column(Numeric(10, 2))
    status:     Mapped[str]      = mapped_column(Text, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    user:  Mapped["User"]            = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order")


class Product(Base):
    __tablename__ = "products"

    id:       Mapped[int]     = mapped_column(Integer, primary_key=True)
    name:     Mapped[str]     = mapped_column(Text)
    category: Mapped[str]     = mapped_column(Text)  # plain text, NOT a FK to categories
    price:    Mapped[Decimal] = mapped_column(Numeric(10, 2))
    stock:    Mapped[int]     = mapped_column(default=0)

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="product")


class OrderItem(Base):
    __tablename__ = "order_items"

    id:         Mapped[int]     = mapped_column(Integer, primary_key=True)
    order_id:   Mapped[int]     = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int]     = mapped_column(ForeignKey("products.id"))
    quantity:   Mapped[int]
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    order:   Mapped["Order"]   = relationship(back_populates="items")
    product: Mapped["Product"] = relationship(back_populates="order_items")


class Category(Base):
    __tablename__ = "categories"

    id:        Mapped[int]        = mapped_column(Integer, primary_key=True)
    name:      Mapped[str]        = mapped_column(Text)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))

    # Self-referential: remote_side tells SQLAlchemy which side is the "one"
    # (the parent's id). Django infers this from ForeignKey('self').
    parent:   Mapped["Category | None"] = relationship(
        back_populates="children", remote_side=[id]
    )
    children: Mapped[list["Category"]] = relationship(back_populates="parent")
