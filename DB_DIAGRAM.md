# `sql_course` Database Diagram

The tables are defined in `course/1setup.ipynb`, and both apps map to them:
`django_practice/practice/models.py` (`managed = False`) and `fastapi_practice/app/models.py`.

## ER diagram

```
┌──────────────────┐        ┌──────────────────┐        ┌──────────────────┐        ┌──────────────────┐
│ users            │        │ orders           │        │ order_items      │        │ products         │
├──────────────────┤        ├──────────────────┤        ├──────────────────┤        ├──────────────────┤
│ id          PK   │◄──┐    │ id          PK   │◄──┐    │ id          PK   │    ┌──►│ id          PK   │
│ email       UQ   │   └────┤ user_id     FK   │   └────┤ order_id    FK   │    │   │ name             │
│ is_active        │  1   * │ total            │  1   * │ product_id  FK   ├────┘   │ category  (text) │
│ created_at       │        │ status           │        │ quantity         │ *   1  │ price            │
│ dept      (null) │        │ created_at       │        │ unit_price       │        │ stock            │
│ salary    (null) │        └──────────────────┘        └──────────────────┘        └──────────────────┘
└──────────────────┘
                              orders ◄── order_items ──► products  =  M-M via junction table

┌──────────────────┐
│ categories       │
├──────────────────┤
│ id          PK   │◄──┐
│ name             │   │  1 parent : * children
│ parent_id  FK    ├───┘  (self-referential tree → recursive CTE)
└──────────────────┘
```

## Relationships

| FK column                | References      | Type                     | Django accessor                         | SQLAlchemy relationship                  |
|--------------------------|-----------------|--------------------------|-----------------------------------------|------------------------------------------|
| `orders.user_id`         | `users.id`      | 1-M                      | `order.user` / `user.orders`            | `Order.user` / `User.orders`             |
| `order_items.order_id`   | `orders.id`     | 1-M                      | `item.order` / `order.items`            | `OrderItem.order` / `Order.items`        |
| `order_items.product_id` | `products.id`   | 1-M                      | `item.product` / `product.order_items`  | `OrderItem.product` / `Product.order_items` |
| `categories.parent_id`   | `categories.id` | 1-M self (tree)          | `cat.parent` / `cat.children`           | `Category.parent` / `Category.children`  |
| (via `order_items`)      |                 | orders M-M products      | `order.items.select_related('product')` | `selectinload(Order.items).joinedload(OrderItem.product)` |

## Things to notice

- **`products.category` is text, not a foreign key.** `categories` is a separate
  tree that nothing references. Joining them means matching
  `products.category = categories.name`.
- **FK columns have no indexes.** PostgreSQL indexes primary keys and UNIQUE
  columns (`users.email`) automatically, but not foreign keys. The setup DDL creates
  none on `orders.user_id`, `order_items.order_id`, `order_items.product_id` or
  `categories.parent_id`. Check with `\d orders` and compare `EXPLAIN ANALYZE` on a
  join before and after adding one.
- **No `ON DELETE` clauses in the DDL.** The database default is `NO ACTION`, so
  deleting a user who has orders fails. Django's `on_delete=CASCADE` is emulated in
  Python by Django itself, not by PostgreSQL.
