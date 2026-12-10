# SQL, ORM & Interview Learning Plan
> Self-paced roadmap. Your progress is tracked in the checklist at the bottom of this file.

There is no deadline and no daily schedule. Pick up a topic whenever you have
spare time, and tick it off when it is done. Topics are ordered so that later
ones build on earlier ones (indexing before heavy `EXPLAIN ANALYZE` work, window
functions before the interview problems), but jump ahead whenever a topic is
needed for real work.

Each topic can be practised in three layers, and the checklist tracks each one:

```
Raw SQL (PostgreSQL)  →  Django ORM  →  SQLAlchemy (FastAPI app)
```

**Suggested session structure (scale it to the time you have)**
```
  WARM-UP     Redo the hardest problem from your last session from memory.
              No notes. If you can't, that is the first thing to fix.

  CORE TOPIC  Deep dive with Claude SQL Tutor.
              Draw the schema first. SQL before ORM. Always.

  PROBLEMS    2-3 targeted problems on the topic.
              Struggle for 10 minutes before asking for a hint.

  ORM LAYER   Translate the SQL into Django ORM + SQLAlchemy.
              Verify every query with str(qs.query) / echo=True.

  EXPLAIN     Run EXPLAIN ANALYZE on the queries.
              Read the plan. Identify seq scans. Add indexes.
```
The minute counts inside each topic below are rough guides for one full
session. A topic can take several short sessions.

# Part 1 — JOINs, Indexing, Aggregation Mastery
## Topic 1 — JOIN Foundations + 1-to-Many Deep Dive
```
PRIORITY: Your most urgent gap starts here.

Core topic (90 min):
  □ Draw the schema BEFORE every query — this is a hard rule
  □ INNER JOIN — what rows survive, what gets dropped
  □ LEFT JOIN — parent always appears, child NULL when absent
  □ 1-to-Many: users → orders (one user, many orders)
  □ Parent duplication — why does the user row repeat per order?
  □ COUNT(*) vs COUNT(column) in a LEFT JOIN context

Schema used throughout:
  users(id, email, is_active, created_at, dept, salary)
  orders(id, user_id, total, status, created_at)
  products(id, name, category, price, stock)
  order_items(id, order_id, product_id, quantity, unit_price)
  categories(id, name, parent_id)   ← self-referential, used Topic 6

Problems (60 min):
  Easy:   List all users and their order count (include users with 0 orders)
  Medium: Find users who placed orders in January but NOT in February
  Hard:   For each user show: email, total_spent, avg_order_value,
          most_recent_order_date — users with no orders show 0 / NULL

ORM layer (40 min):
  Translate all 3 problems to Django ORM
  Identify which ones need select_related vs prefetch_related

EXPLAIN session (30 min):
  Run the Hard problem with EXPLAIN ANALYZE
  Add index on orders.user_id — re-run — compare plans
  Note: Index Scan vs Seq Scan change
```

## Topic 2 — Many-to-Many + Junction Table Mastery
```
Core topic (90 min):
  □ M-to-M always needs a junction table — why?
  □ Two JOINs to traverse M-to-M — draw the path
  □ Cartesian product explosion — when does it happen?
  □ DISTINCT vs GROUP BY to handle duplication
  □ Filtering on junction table columns

Schema additions:
  tags(id, name)
  order_tags(order_id, tag_id)    ← M-to-M junction

Problems (60 min):
  Easy:   List all orders with their tag names (one row per tag)
  Medium: Find orders that have BOTH tag 'urgent' AND tag 'vip'
  Hard:   Find products that appear in orders from at least 3
          different users, show product name + unique buyer count

ORM layer (40 min):
  □ Django: ManyToManyField queries with filter() traversal
  □ Annotate with Count('tags', distinct=True)
  □ SQLAlchemy: selectinload for M-to-M

EXPLAIN session (30 min):
  □ Add composite index on order_tags(order_id, tag_id)
  □ Compare plan before and after
  □ What does Hash Join look like in the plan?
```

## Topic 3 — One-to-One + Self-Referential JOINs
```Core topic (90 min):
  □ 1-to-1: users → profiles (UNIQUE FK constraint — why?)
  □ Optional vs mandatory 1-to-1 (INNER vs LEFT JOIN choice)
  □ Self-JOIN: employees reporting to managers (same table, two aliases)
  □ categories.parent_id → categories.id (tree structure in SQL)
  □ When SELECT * is dangerous in self-JOINs (column name collision)

Problems (60 min):
  Easy:   List every employee with their manager's name
          (employees who have no manager still appear)
  Medium: Find all employees who earn more than their direct manager
  Hard:   Find managers who have more than 3 direct reports,
          show manager name + report count + avg report salary

ORM layer (40 min):
  □ Django self-JOIN: filter(manager__salary__lt=F('salary'))
  □ F() expressions for cross-column comparisons
  □ SQLAlchemy: aliased() for self-referential queries

EXPLAIN session (30 min):
  □ Index on employees.manager_id — is it worth it?
  □ What cardinality does manager_id have?
```

## Topic 4 — Aggregation + GROUP BY + HAVING Mastery
```
This is your second stated weak spot. Give it a full session.

Core topic (90 min):
  □ Execution order drill — draw it, recite it, own it
  □ Why alias doesn't work in HAVING (SELECT runs after HAVING)
  □ WHERE filters rows → GROUP BY groups → HAVING filters groups
  □ COUNT(*) vs COUNT(col) vs COUNT(DISTINCT col) — all three differ
  □ FILTER clause (PostgreSQL): COUNT(*) FILTER (WHERE status='paid')
  □ ROLLUP and CUBE for subtotals (bonus — impressive in interview)

Problems (60 min):
  Easy:   Revenue per product category, sorted highest to lowest
  Medium: Categories where average order value > $100
          AND at least 10 orders placed in the last 30 days
  Hard:   For each month in 2024, show:
          - total orders
          - total revenue
          - % of orders that were 'completed' status
          - running total revenue (yes, use what you'll learn Topic 7)

ORM layer (40 min):
  □ annotate() before vs after filter() — HAVING vs WHERE
  □ Django FILTER clause: Count('id', filter=Q(status='paid'))
  □ values() + annotate() combo — column selection matters

EXPLAIN session (30 min):
  □ Partial index: CREATE INDEX ON orders(created_at)
    WHERE status = 'completed';
  □ When does the planner use it? When does it ignore it?
```

## Topic 5 — Indexing Internals Deep Dive
```
Core topic (90 min):
  □ Draw the B-tree from scratch — root, internal, leaf nodes
  □ How a lookup travels root → leaf: O(log n) proof
  □ Dense index: one entry per row (PostgreSQL B-tree)
  □ Sparse index: one entry per page (BRIN behavior)
  □ Clustered: rows physically ordered (CLUSTER command in PG)
  □ Non-clustered: separate structure, heap pointer per entry
  □ Composite index leftmost prefix rule — drill with examples
  □ Covering index → Index Only Scan (no heap access)
  □ Low cardinality trap: why boolean columns resist indexing

Index decision problems (60 min):
  For each query below — should you add an index? Which columns?
  Which type? Justify your answer.

  Q1: SELECT * FROM orders WHERE user_id = 5 ORDER BY created_at DESC
  Q2: SELECT * FROM users WHERE is_active = TRUE
  Q3: SELECT * FROM orders WHERE status = 'pending' AND created_at > NOW() - INTERVAL '7 days'
  Q4: SELECT * FROM products WHERE category = 'electronics' AND price < 500
  Q5: SELECT * FROM users WHERE email = 'alice@example.com'

ORM layer (40 min):
  □ Django: class Meta: indexes = [models.Index(fields=['user_id', 'created_at'])]
  □ Partial index in Django migration: condition=Q(status='pending')
  □ SQLAlchemy: Index('idx_name', col1, col2, postgresql_where=...)

EXPLAIN session (60 min — extended):
  □ Run all 5 queries above with EXPLAIN ANALYZE before indexes
  □ Add the indexes you decided on
  □ Re-run — document what changed (Seq Scan → Index Scan → Index Only Scan)
  □ This session IS the interview prep — you'll be asked exactly this
```

## Topic 6 — Subqueries, EXISTS, CTEs
```
Core topic (90 min):
  □ Correlated vs non-correlated subqueries — execution difference
  □ EXISTS vs IN — when does EXISTS win? (large subquery sets)
  □ NOT EXISTS vs LEFT JOIN IS NULL — same result, different plan
  □ CTE (WITH clause) — readability + reuse
  □ Recursive CTE — categories tree, org chart traversal

Problems (60 min):
  Easy:   Find users who have never placed an order
          Solve it THREE ways: NOT IN, NOT EXISTS, LEFT JOIN IS NULL
  Medium: Find products that have never been ordered
          AND whose stock > 100
  Hard:   Using the categories(id, name, parent_id) table,
          list every category with its full path:
          "Electronics > Laptops > Gaming Laptops"
          (requires recursive CTE)

ORM layer (40 min):
  □ Django: filter(orders__isnull=True) — which SQL does it generate?
  □ Django Subquery() and OuterRef() for correlated subqueries
  □ Django has no recursive CTE support → raw SQL + connection.cursor()
  □ SQLAlchemy: recursive CTE with cte(recursive=True)

EXPLAIN session (30 min):
  □ Compare NOT IN vs NOT EXISTS vs LEFT JOIN IS NULL plans
  □ Which does PostgreSQL optimize best and why?
```

## Topic 7 — Part 1 Review + Mixed Problems
```
No new concepts in this topic. Consolidation only.

Warm-up (30 min):
  Without notes, write from memory:
  □ All JOIN types and what rows they produce
  □ The B-tree structure diagram
  □ SQL execution order
  □ When to use CTE vs subquery vs JOIN

Mixed problem set (120 min — timed):
  Set a 25-minute timer per problem. No hints until timer ends.

  Problem 1:
  "Find the top 3 customers by total spend in each product category.
   Show: category, customer email, total_spent, rank."
  (Hint after 25 min if needed: requires JOIN + GROUP BY + subquery)

  Problem 2:
  "Find pairs of products frequently bought together
   (in the same order). Show product pair + co-occurrence count,
   sorted by most frequent."
  (Hint: self-join on order_items)

  Problem 3:
  "For each week in 2024, show new users registered AND
   their average first order value (NULL if they never ordered)."
  (Hint: DATE_TRUNC + LEFT JOIN + GROUP BY)

ORM layer (60 min):
  Translate all 3 problems to Django ORM
  Note which ones require raw SQL and why

Debrief (30 min):
  For each problem — name the pattern, name the index strategy,
  name the ORM approach. Say it out loud.
```

# Part 2 — Advanced SQL + ORM Mastery + Interview Simulation
## Topic 8 — Window Functions
```
Core topic (90 min):
  □ OVER() clause anatomy: PARTITION BY + ORDER BY + frame
  □ ROW_NUMBER vs RANK vs DENSE_RANK — when each one matters
  □ LAG / LEAD — access adjacent rows without self-join
  □ SUM/AVG OVER — running totals, moving averages
  □ ROWS vs RANGE frame specification

Problems (60 min):
  Easy:   Rank customers by total spend within each country
  Medium: For each order, show the previous order's total for that
          customer and the % change from previous to current
  Hard:   Find customers whose last order was a decrease of > 20%
          compared to their second-to-last order

ORM layer (40 min):
  □ Django Window() function with RowNumber(), Rank()
  □ SQLAlchemy func.*().over(partition_by=..., order_by=...)
  □ Which window queries require raw SQL in Django?
```

## Topic 9 — Django ORM Deep Dive
```
Core topic (90 min):
  □ QuerySet lazy evaluation — when does the SQL fire?
  □ select_related vs prefetch_related — draw the query count
  □ N+1 detection with Django Debug Toolbar / logging
  □ annotate() + aggregate() — full difference
  □ Prefetch() object with custom querysets
  □ only() and defer() — column-level optimization
  □ transaction.atomic() + savepoints

Problems (60 min):
  Build these querysets — verify SQL each time:
  Easy:   Top 10 users by order count this month,
          with their most recent order date
  Medium: For each category, the best-selling product
          (by quantity sold) — one product per category
  Hard:   Users who placed orders every month for
          the last 6 consecutive months

EXPLAIN session (60 min):
  □ Find an N+1 in your own Django project (or simulate one)
  □ Fix it with select_related / prefetch_related
  □ Before/after query count comparison
```

## Topic 10 — SQLAlchemy Deep Dive
```
Core topic (90 min):
  □ Core vs ORM — when to use each
  □ Session lifecycle: begin, commit, rollback, close
  □ lazy vs joinedload vs selectinload — query count comparison
  □ Relationship loading strategies for M-to-M
  □ SQLAlchemy Core: text(), select(), join()
  □ Alembic migrations basics (bonus)

Problems (60 min):
  Rebuild Topic 9 Django problems in SQLAlchemy ORM
  Compare the APIs — note where Django ORM is more concise
  Note where SQLAlchemy gives more control

EXPLAIN session (30 min):
  □ echo=True output for all problems
  □ Identify any N+1 in SQLAlchemy lazy loading
```

## Topic 11 — Transactions, Views, psycopg2 Cursor
```
Core topic (90 min):
  □ psycopg2: connection → cursor → execute → fetch → commit
  □ Parameterized queries vs f-strings — SQL injection demo
  □ RealDictCursor vs default cursor
  □ Server-side cursor for large result sets
  □ Isolation levels: READ COMMITTED vs REPEATABLE READ vs SERIALIZABLE
  □ Materialized views: when, why, refresh strategy

Problems (60 min):
  □ Write a psycopg2 function that safely transfers balance
    between two accounts with full transaction handling
  □ Create a materialized view for monthly revenue report
  □ Write the REFRESH strategy for it (when, how often)

Interview Q drill (60 min):
  Answer these out loud as if in an interview:
  "What is a dirty read? When does it happen?"
  "Why would you use a server-side cursor?"
  "How do you prevent SQL injection in psycopg2?"
  "When would you use a materialized view over a regular view?"
```

## Topic 12 — Full Interview Problem Session
```
Full simulation — timed, no hints until time is up.

Rules:
  □ 30 minutes per problem (hard cutoff)
  □ Write SQL first, then ORM
  □ State complexity and index strategy after each solution
  □ Explain your thinking out loud (practice this — interviewers watch process)

Problem 1 (30 min):
  "Design a query to find the median order value per category."
  (PERCENTILE_CONT window function)

Problem 2 (30 min):
  "Find all users who have placed orders in every category
   that exists in the products table."
  (relational division problem — classic interview trap)

Problem 3 (30 min):
  "Given an orders table with status changes tracked in
   order_history(order_id, status, changed_at), find the average
   time each order spends in 'processing' status."
  (LAG + timestamp arithmetic)

Problem 4 (30 min):
  "Find product pairs that are always bought together
   (whenever product A is in an order, product B is too).
   Show only pairs with this property in both directions."
  (self-join + HAVING + subquery)

Debrief (60 min):
  For every problem you needed a hint on → redo it from scratch in your next session.
```

## Topic 13 — Weak Spot Reassessment + Gap Closing
```
Session A (90 min):
  Go back to every problem from Topics 1-12 that needed a hint.
  Reattempt from scratch. No notes.

Session B (90 min):
  Pick the 3 topics that still feel shakiest.
  One focused deep-dive session per topic with Claude SQL Tutor.
  Use the CLAUDE.md hint ladder — struggle first.

Session C (60 min):
  Speed drill — easy and medium problems only.
  Target: easy in under 5 min, medium in under 15 min.
  This builds the fluency that impresses in real interviews.
```

## Topic 14 — Final Mock Interview
```
Treat this as the real thing.

Session A (60 min):
  Review your personal weak spot notes from the whole course.
  Write down the 5 most important things you learned.
  Say them out loud — teaching it = owning it.

Mock Interview Block 1 (60 min):
  Ask Claude SQL Tutor to interview you.
  Prompt: "Act as a senior engineer interviewing me for a
  Python backend role. Ask me 5 SQL questions of increasing
  difficulty. Give no hints. Evaluate my answers critically."

Mock Interview Block 2 (60 min):
  Django/SQLAlchemy ORM version:
  "Ask me 5 ORM questions where I must also explain the SQL
  being generated under the hood."

Final EXPLAIN session (30 min):
  Take your slowest query from the course.
  Optimize it fully. Show before/after EXPLAIN ANALYZE.
  Write a 3-sentence explanation of what you changed and why.
  This is a common final interview question.
```

## The Readiness Signals
```
You're ready for interviews when:

  □ You draw the schema before touching the keyboard — every time
  □ JOIN type selection is instant — no hesitation
  □ You can read an EXPLAIN ANALYZE plan and name the bottleneck
  □ You spot N+1 before running the code
  □ Index decisions come with justification, not guessing
  □ SQL is written before ORM — and you verify they match
  □ Window functions feel like a tool, not a trick
  □ You can explain isolation levels in plain English
  □ Medium SQL problems solved in under 20 minutes independently

The interview question you will definitely get:
  "Show me a slow query and how you optimized it."
  That's what Topics 5 + 11 EXPLAIN sessions are preparing you for.
  Have one ready.
```

---


# Progress Tracker

## Current Status
Last updated: 2026-12-10
Last topic worked on: Topic 1 — JOIN Foundations + 1-to-Many Deep Dive
Next up: Topic 2 — Many-to-Many + Junction Table Mastery

## Topic Checklist
Tick a layer when you have solved the topic's problems in it, verified against the generated SQL.
Status: ⬜ not started · 🔄 in progress · ✅ done

| #  | Topic                                              | Status | Raw SQL | Django | SQLAlchemy | EXPLAIN |
| -- | -------------------------------------------------- | ------ | ------- | ------ | ---------- | ------- |
| 1  | JOIN foundations + 1-to-Many                       | ✅     | [x]     | [ ]    | [ ]        | [ ]     |
| 2  | Many-to-Many + junction tables                     | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 3  | One-to-One + self-referential JOINs                | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 4  | Aggregation, GROUP BY, HAVING                      | 🔄     | [x]     | [x]    | [ ]        | [ ]     |
| 5  | Indexing internals                                 | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 6  | Subqueries, EXISTS, CTEs                           | 🔄     | [x]     | [ ]    | [ ]        | [ ]     |
| 7  | Part 1 review + mixed problems                     | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 8  | Window functions                                   | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 9  | Django ORM deep dive                               | ⬜     | n/a     | [ ]    | n/a        | [ ]     |
| 10 | SQLAlchemy deep dive                               | 🔄     | n/a     | n/a    | [ ]        | [ ]     |
| 11 | Transactions, views, psycopg2 cursor               | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 12 | Full interview problem session                     | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 13 | Weak-spot reassessment                             | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |
| 14 | Final mock interview                               | ⬜     | [ ]     | [ ]    | [ ]        | [ ]     |

Where the work lives:
- Topic 4 (GROUP BY, execution order): `course/2query_exec_order.ipynb`
- Topic 6 (recursive CTEs): `recursive_cte.ipynb`
- Topic 10 (loading strategies, N+1): `fastapi_practice/`

## Session Log
Add one entry per study session, newest first. Copy this template:

```
### YYYY-MM-DD — Topic N: <name>
Layers: raw SQL / Django / SQLAlchemy
Solid:
Shaky:
Hard problem:
Index finding:
```

### Earlier entries (topic not recorded)
Solid:
Shaky:
Hard problem:
Index finding:

Solid:
Shaky:
Hard problem:
ORM:

## Recurring Weak Spots (update as they appear)
-
-

## Problems That Need Retry (no-hint reattempt)
-
-

## Skipped / Adjusted
- None yet
