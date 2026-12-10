"""
Pydantic response models: the shape of the JSON. Not database models.

from_attributes=True lets Pydantic read attributes off SQLAlchemy objects.
Note: reading `user.orders` here is an attribute access. If that relationship
was not eager-loaded, the access triggers a lazy SELECT (see main.py).
"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    total: Decimal
    status: str
    created_at: datetime


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    is_active: bool
    dept: str | None


class UserWithOrders(UserOut):
    orders: list[OrderOut]
