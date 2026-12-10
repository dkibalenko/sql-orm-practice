
## SQL Execution Order

Video [Explanation]([Secret To Optimizing SQL Queries - Understand The SQL Execution Order - YouTube](https://www.youtube.com/watch?v=BHwzDmr6d7s&t=16s))

- `FROM`
- `JOIN`
- `ON`
- `WHERE`
- `GROUP BY`
- `HAVING`
- `SELECT` (User **Covering Indexes** - they include all the columns needed for the query, for `SELECT`, `WHERE`, `JOIN` clauses. This enables the DB Engine to retrieve data directly from the index.)
- `ORDER BY` (Avoid sorting the entire dataset - leads to high memory usage)
- `LIMIT
## 1. SQL `Statement Fundamentals 

**PostgreSQL 17 [Docs](https://www.postgresql.org/docs/17/index.html)**
**PostgreSQL 17 [Commands](https://www.postgresql.org/docs/17/sql-commands.html)**

### SQL for Data Modeling

Data modeling is about structuring your data logically and efficiently. SQL helps you:

- **Define tables and relationships** using `CREATE TABLE`, `FOREIGN KEY`, and `PRIMARY KEY`.
- **Normalize data** to reduce redundancy and improve integrity.
- **Design schemas** (like star or snowflake) for analytical workloads.

A well-modeled database makes queries faster and easier to write—and scales better as your data grows.

### SQL for Query Optimization

Query optimization is the art of making your SQL queries run faster and use fewer resources. This includes:

- **Using indexes** on frequently filtered or joined columns to speed up lookups.
- **Writing efficient queries** (e.g., using `WHERE` instead of `HAVING`, avoiding `SELECT *`).
- **Understanding execution plans** with tools like `EXPLAIN ANALYZE` to see how the database processes your query.
- **Reducing joins and subqueries** when possible, or rewriting them for better performance.

Together, these practices ensure your database is both well-structured and lightning-fast.

- **SQL Cheat Sheet is [here](<file:///D:/EDUCATION/SQL COURSE MATERIALS/SQL Fundametals.png>)**

### ==`SELECT`==
`SELECT column_name1, [column_name2..] FROM table_name`

### ==`DISTINCT`== 
works on a column. `SELECT DISTINCT column FROM table;`

To clarify which column `DISTINCT` is being applied to, you can also use parenthesis:
`SELECT DISTINCT(column) FROM table`

`SELECT COUNT(name) FROM table;`: returns the number of rows in the table (actually regardless of the column since each column has the same number of rows).

`SELECT COUNT(*) FROM table;`: says, select the count of *all the rows* for *all the columns* in the table.

### ==`WHERE`== 
allows us to **specify conditions** on columns for the rows to be returned.`WHERE` allows us to specify conditions on columns for the rows to be returned:
```sql
SELECT column_name1, column_name2, ...
FROM table 
WHERE conditions;
```
- `WHERE` clause appears immediately after the `FROM` clause of the `SELECT` statement.
- The `conditions` are used to filter  the rows returned  from the `SELECT` statement.

**Comparison Operators**:

|   Operator   | Description              |
| :----------: | ------------------------ |
|     $=$      | Equal to                 |
|     $>$      | Greater than             |
|     $<$      | Less than                |
|     $>=$     | Greater than or Equal to |
|     $<=$     | Less than or Equal to    |
| $<>$ or $!=$ | Not equal to             |

**Logical Operators**: ==`AND`, `OR`, `NOT`==

### ==`ORDER BY`==
is used to ***sort rows based on a column value***, in either ascending or descending order (alphabetical for strings and numeric order for integers). 
```sql
SELECT column_name1, column_name2
FROM table
ORDER BY column_name1 (ASC)/DESC
```
- It is used after selection and filtering first, then sorting is applied.
- Can sort with multiple columns. This make sense when one column has a duplicate entries.

### ==`LIMIT`==
allows to limit the number of rows returned for a query.

- Useful for not wanting to return every single in a table, but only view the top few rows to get an idea of the table layout.
- Useful in combination with `ORDER BY`
- It goes at  the very end of a query request  an is the last command to be executed.
```sql
SELECT column_name1, column_name2
FROM table
ORDER BY column_name1 (ASC)/DESC
LIMIT 5
```
### ==`BETWEEN`==
can be used to match a value against a range of values:

`value BETWEEN low AND high`

it is the same as:

`value >= low AND value <= high` == `value BETWEEN low AND high`

`value NOT BETWEEN low AND high` == `value < low OR value > hight`

`date BETWEEN '2007-01-01' AND '2007-02-01'`

### ==`IN`==
is used to create a condition that checks to see if a value is included in a list of multiple options.

`value IN (option1, option2...optionN)`

### ==`LIKE`== and ==`ILIKE`==
allows to perform pattern matching against string data with the use of wildcard characters: 
- `%` matches any sequence of characters, 
- `_` matches any single character

`WHERE name LIKE 'A%'` all names that begin with an 'A'
`WHERE name LIKE '%a'` all names that end  with an 'a'

`LIKE` is case-sensetive, `ILIKE` is used for case-insensetive

### **==`GROUP BY`==**

Allows us to **aggregate columns per some category**

- **Aggregate** function calls happen **only** in `SELECT` clause or the `HAVING` clause.

- `AVG()` returns a **floating point value**. You can use ==`ROUND()`== to specify precision after the decimal.
- ==`COUNT()`== simply returns **the number of rows**, which means by convention we just use `COUNT(*)`

```sql
SELECT MAX(replacement_cost), film_id  /* this will cause an error */
FROM film;
```
Output:
```
ERROR: column "film.film_id" must appear in the GROUP BY clause or be used in an aggregate function
```
==***We can not select a column after aggregate function, since it returns a single value.***==
**Mixing non-aggregated and aggregated columns without** `GROUP BY`
- `MAX(replacement_cost)` is an **aggregate function**.
- `film_id` is a **regular column**.
- SQL requires that if you select both, you must specify how rows are grouped. Otherwise, the database doesn’t know _which_ `film_id` to show alongside the maximum replacement cost.

**We can call other ==aggregate functions==**:
```sql
SELECT MAX(replacement_cost), MAX(replacement_cost)
FROM film;
```

**Or `film_id` must be used in `GROUP BY` clause**:
```sql
SELECT film_id, MAX(replacement_cost) AS max_cost
FROM film
GROUP BY film_id
ORDER BY film_id;
```

```SQL
SELECT AVG(replacement_cost)
FROM film;
```
Output:
```
19.9840000000000000
```
Use ==`ROUND()`==
```sql
SELECT ROUND(AVG(replacement_cost), 2)
FROM film;
```
Output:
```
19.98
```

==`SUM()`==
```sql
SELECT SUM(replacement_cost)
FROM film;
```
#### Rules ==`GROUP BY`==:

- We need to chose a **categorical**(*is for those aspects of your data where you make a distinction between different groups, and where you typically can list a small number of categories. This includes product type, gender, age group, etc*.) column to `GROUP BY`
- Categorical columns **are non-quantitative**(e.g. *weight, price, profits, counts, etc. Basically, anything you can measure or count is quantitative*.)
- Categorical columns can still be numerical, such as cabin class categories on a ship (e.g. Class 1, Class 2, Class 3)

```sql
SELECT category_col, AGG(data_col)
FROM table_name
GROUP BY category_col
```

- `GROUP BY` ***must appear right after a `FROM` or `WHERE` statement***

```sql
SELECT category_col, AGG(data_col)
FROM table_name
WHERE category_col != 'A' /* ignoring all A categories before group by */
GROUP BY category_col
```

- ***In the `SELECT` statement, columns must either have an aggregate function or be in the `GROUP BY` call.***
- If we select `category_col` column then it **must** appear in the `GROUP BY` statement or an aggregate function should be called on `category_col` column, like with `AGG(data_col)`.

```sql
SELECT company, division, SUM(sales)
FROM finance_table
WHERE division IN ('markenting', 'transport')
GROUP BY company, division
```
- ***`WHERE` statements should not refer to the aggregation result, there' s `HAVING` clause for filtering on those results.***

```sql
SELECT company, SUM(sales)
FROM finance_table
GROUP BY company
ORDER BY SUM(sales)
```
- If you want to sort results based on the aggregate, make sure to reference the **entire** function. Whatever we ordering by that entire statement should exist in `SELECT` clause.

```sql
SELECT customer_id, SUM(amount)  /* sum of amount per customer id group */
FROM payment
GROUP BY customer_id /* group by customer id */
ORDER BY SUM(amount);
```
```sql
SELECT customer_id, staff_id, SUM(amount) /* total amount per.. */
FROM payment
GROUP BY staff_id, customer_id; /* ...staff id per customer id */
```
### ==`HAVING`==
allows to filter **after** an aggregation has already taken place.

```sql
SELECT company, SUM(sales)  /* SUM(sales) aggregates after GROUP BY DONE */
FROM finance_table
WHERE company != 'Goggle'  /* therefore we cannot use WHERE to filter based on aggregate results since it happens before GROUP BY */
GROUP BY company
```

```sql
SELECT company, SUM(sales)
FROM finance_table
WHERE company != 'Goggle'
GROUP BY company
HAVING SUM(sales) > 1000 /* allows*/
```

```sql
SELECT customer_id, SUM(amount)
FROM payment
WHERE customer_id NOT IN (184, 87, 477)/* filter ids(cannot filter by SUM()) */
GROUP BY customer_id;  /* group by customer id, then SUM() is done */
```
in this case we use `HAVING` clause:
```sql
SELECT customer_id, SUM(amount)
FROM payment
GROUP BY customer_id
HAVING SUM(amount) > 100; /* filter based on aggregated results */
```

```sql
SELECT store_id, COUNT(customer_id)
FROM customer
GROUP BY store_id
HAVING COUNT(customer_id) > 300;
```

```sql
SELECT customer_id, COUNT(customer_id) AS "Number of transactions"
FROM payment
GROUP BY customer_id
HAVING COUNT(customer_id) >= 40
ORDER BY "Number of transactions";  /* ordering goes after gruping */
```

```sql
SELECT customer_id, SUM(amount) AS "Sum of transactions"
FROM payment
WHERE staff_id = 2  /* filter selection first */
GROUP BY customer_id  /* grouping by a column and trigger aggregation */
HAVING SUM(amount) > 100;  /* filter aggregated results */
```

get the name by the highest customer id. the trick is using `DESC` and `LIMIT`
```sql
SELECT customer_id, first_name, last_name
FROM customer
WHERE first_name LIKE 'E%' AND address_id < 500
ORDER BY customer_id DESC
LIMIT 1;
```

---

## 2. JOINS, `AS`, `UNION`

[**SQL JOINS Explained with Venn Diagrams**](http://blog.codinghorror.com/a-visual-explanation-of-sql-joins/)
[**Wikipedia Page on SQL JOINS**](https://en.wikipedia.org/wiki/Join_\(SQL\))

Joins allow us to combine data from multiple tables.

### ==`AS`==

`AS` operator gets executed at the very end of a query, meaning that we can not use the alias inside a `WHERE` operator or `GROUP BY column`.

```sql
SELECT customer_id, SUM(amount) AS total_spent  /* give descriptive alias */
FROM payment
GROUP BY customer_id
HAVING SUM(amount) > 100;  /* alias still does not exist even here, so it can not be used with operators */
```

```sql
SELECT customer_id, amount AS "spent amount" /* use double quotes is ok */
FROM payment
WHERE amount > 2;  /* alis is not possible here */
```

---

### ==`JOINS`==

The main reason for the different `JOIN` types is to decide **how to deal with** information only **present in one** of the joined tables.

#### ==`INNER JOIN`==:

- Results with the set of records that **match in both** tables
- It's a **symmetrical join** therefore it doesn't matter to join table A to B or B to A. **It's only possible with `INNER JOIN`**.

```sql
SELECT *  /* will brings all columns from both tables, duplicate name possible */
FROM Registraions
INNER JOIN Logins
ON Registration.name = Login.name
```

```sql
SELECT req_id, Logins.name, log_id  /* get rid of duplicate column names */
FROM Registraions
INNER JOIN Logins
ON Registration.name = Login.name
```

```sql
SELECT req_id, Logins.name, log_id
FROM Registraions
JOIN Logins  /* by default JOIN is treated as INNER JOIN */
ON Registration.name = Login.name
```

#### ==`OUTER JOIN`==:

allow to specify how to **deal with values only present in one of the tables** being joined. 

##### ==`FULL OUTER JOIN`==

- Produces the set of **all records** in the left and right tables, with matching records from **both sides** where available
- If there is no match, the missing side will contain `null`.
```sql
SELECT *
FROM TableA
FULL OUTER JOIN TableB  /* selects all rows of 2 tables, if no matches fills with null */
ON TableA.col_match = TableB.col_match
```
```sql
SELECT *
FROM TableA
FULL OUTER JOIN TableB
ON TableA.col_match = TableB.col_match
WHERE TableA.id IS null OR TableB.id IS null
/* get items unique either to TableA or TableB (opposit to INNER JOIN, can be switched the order from TableA to TableB since it's symetrical one) */
```
```sql
SELECT *
FROM customer
LEFT OUTER JOIN payment  /* join all rows including with nulls in both tables*/
ON customer.customer_id = payment.customer_id;
```

Find out, if after joining two tables, we have rows that are unique to any of tables:
```sql
SELECT *
FROM customer
FULL OUTER JOIN payment
ON customer.customer_id = payment.customer_id
WHERE customer.customer_id IS null  /* filter rows that are unique to table */
OR payment.payment_id IS null;
```
to verify if we have correct result by a number of rows from both tables:
```sql
SELECT COUNT(DISTINCT customer_id)
FROM payment;

SELECT COUNT(DISTINCT customer_id)
FROM customer;  /* should be the same if there is no unique rows to tables */
/* ...or if there are unique rows to any of the tables there should be difference*/
```

##### ==`LEFT (OUTER) JOIN`==:

- Results in the set of records that are in the **left table**
- If there is **no match** with the **right table**, the results will be `null`.

```sql
SELECT *
FROM TableA
LEFT (OUTER) JOIN TableB
ON TableA.col_match = TableB.col_match
```

- Records that are unique to `TableB` will not be included into selection.


To only get **unique** records to `TableA`, the rows found only in this table and not in `TableB`:
```sql
SELECT *
FROM TableA
LEFT OUTER JOIN TableB
ON TableA.col_match = TableB.col_match
WHERE TableB.id IS null  /* to filter rows that are unique to TableA */
```


### ==M2M JOINS== (Cartesian Product) - Parent Duplication

When you join `Performance` with `Actor` through the join table:
```sql
SELECT p.id, a.name
FROM performance p
JOIN performance_actors pa ON p.id = pa.performance_id
JOIN actor a ON pa.actor_id = a.id;
```
Output:
```shell
p.id | a.name
-----+--------
1    | Alice
1    | Bob
2    | Carol
2    | Dave
2    | Eve
```
Here, each `Performance` row is **multiplied** by the number of related `Actor` rows. That multiplication is the **Cartesian product** effect:

> one **parent row** $×$ many **child rows** $=$ **==duplicates of the parent==**.

---

### ==`UNION`==

`UNION` is used to combine the result-set of two or more `SELECT` statements. It concatenate results together and **exclude duplicate rows**.

```sql
SELECT column_name(s)
FROM table1

UNION

SELECT column_name(s)
FROM table2;
```

---



## 3. Advanced SQL Commands

### 1. `SHOW`: [show](https://www.postgresql.org/docs/17/sql-show.html) the value of a run-time parameter.

```sql
SHOW SERVER_VERSION --17rc1
SHOW "application_name" --"pgAdmin 4 - CONN:6251050"
SHOW TIMEZONE --"Europe/Budapest"
```

### 2. Select some datetime data:

```sql
SELECT NOW() --"2025-04-01 11:40:53.819759+02"
SELECT TIMEOFDAY() --"Tue Apr 01 11:42:09.727249 2025 CEST"
```

```sql
SELECT CURRENT_DATE  --"2025-04-01"
```

### 3. `EXTRACT()`: allows to **extract** or obtain a sub-component of a **date** value (year, month, day..).

```sql
EXTRACT(YEAR FROM date_col)
```

```sql
SELECT EXTRACT(YEAR FROM payment_date)
FROM payment;
```

### 4. `AGE()`:  calculates and returns the current **age** given a timestamp.

```sql
AGE(date_col)  -- 13 years 1 mon 5 days...
```

```sql
SELECT AGE(payment_date)  -- "18 years 1 mon 13 days 01:34:13.003423"
FROM payment; -- age of a timestamp
```

### 5. `TO_CHAR()`: convert date types to **text**. Useful for timestamp formatting

```slq
TO_CHAR(date_col, 'mm-dd-yyyy')
```

```sql
SELECT TO_CHAR(payment_date, 'dd-mm-yyyy') -- "15-02-2007"
FROM payment;
```

```sql
SELECT TO_CHAR(payment_date, 'MONTH-YYYY') -- "FEBRUARY -2007"
FROM payment;
```

```sql
SELECT TO_CHAR(payment_date, 'dd/mm/yyyy') -- "15/02/2007"
FROM payment;
```

Count payment made on Mondays:
```sql
SELECT COUNT(*)
FROM payment
WHERE EXTRACT(DOW FROM payment_date) = 1;
```

**[Mathematical Functions](https://www.postgresql.org/docs/17/functions-math.html)**

**[String Functions](https://www.postgresql.org/docs/17/functions-string.html)**

### 6. Subquery, `EXISTS`

1. A subquery allows to construct complex queries, essentially performing a query on the results of **another query**.

```sql
SELECT student, grade
FROM test_scores
WHERE grade > (SELECT AVG(grade) FROM test_scores)
```

- ==subquery `(SELECT AVG(grade) FROM test_scores)` is run first.==
- ==the result of the subquery is used in the main query==

1. A subquery can operate on a **separate table**.

```sql
SELECT student, grade
FROM test_scores
WHERE student IN (SELECT student FROM honor_roll_table) -- (('Zach', 'Chris'))
```

- ==The `EXISTS` operator is used to test for **existence of rows** in a subquery.==
- Typically a subquery is passed in the `EXISTS()` function to check if any rows are returned with the subquery

```sql
SELECT comumn_name
FROM table_name
WHERE EXISTS(SELECT column_name FROM table_name WHERE condition)
```

```sql
SELECT title, rental_rate
FROM film
WHERE rental_rate > (SELECT AVG(rental_rate) FROM film);
-- subquery returns a single value, it's ok to use comparison operators
```

```sql
SELECT inventory.film_id
FROM rental
INNER JOIN inventory ON inventory.inventory_id = rental.inventory_id
WHERE rental.return_date BETWEEN '2005-05-29' AND '2005-05-30';
-- returns a list of dates
```

Use the last query as subquery:
```sql
SELECT film_id, title
FROM film
WHERE film_id IN
(SELECT inventory.film_id
FROM rental
INNER JOIN inventory ON inventory.inventory_id = rental.inventory_id
WHERE rental.return_date BETWEEN '2005-05-29' AND '2005-05-30');
```

```sql
SELECT first_name, last_name
FROM customer AS c
WHERE EXISTS
(SELECT *
FROM payment AS p
WHERE p.customer_id = c.customer_id
AND amount > 11);
```

### Self-Join

- A self-join is a query in which a table is joined to itself.
- It is useful for comparing values in a column of rows within the same table.
- It can be viewed as a join of **two copies** of the same table.
- There is **no** special keyword for a self-join, its simply standard `JOIN` syntax with the same table in both parts.
- It is necessary to use alias for the table, otherwise the tables names would be ambiguous.

```sql
SELECT tableA.col, tableB.col
FROM table AS tableA
JOIN table AS tableB ON tableA.some_col = tableB.other_col
```

---
## 4. Creating Databases & Tables

### Data Types

- Boolean
- Character (char, varchar, text)
- Numeric (integer and floating-point number)
- Temporal (data, time, timestamp, interval)
- UUID (Universally Unique Identifiers)
- Array (array of strings, numbers, etc.)
- JSON
- Hstore key-value pair
- Special types such as network address and geometric data.
### Primary and Foreign Keys

**Primary Key**: 
- A **column** or a **group of columns** in a table used to **identify a row uniquely** in a table.
- Primary keys are important since they **allow distinguish what columns** should be used **for joining tables** together.

**Foreign Key**: 
- A **column** or a **group of columns** in a table that uniquely **identifies a row** in **other table**. 
- A foreign key is defined in a table that **references to the primary key** of the other table.
- A table can have multiple foreign keys depending on its relationships with other tables.

### Constraints

Constraints are the rules enforced on data columns on table.
They are used to prevent invalid data from being entered into the database.
This ensures the accuracy and reliability of the data in the database.

**There are two categories of constraints:**

1. **Column Constraints.** Constraints the data in a column to adhere to certain conditions.
2. **Table Constraints**. Applied to the entire table rather than to an individual column.

**Most Common Column Constraints**:

1. **NOT NULL**. Ensures that a column cannot have `NULL` value.
2. **UNIQUE**. Ensures that all values in a column are different.
3. **PRIMARY KEY**. Uniquely identifies each row/record in a database.
4. **FOREIGN KEY**. Constraints data based on columns in other tables.
5. **CHECK**. Ensures that all values in a column satisfy certain conditions.
6. **EXCLUSION**. Ensures that if any two rows are compared on the specified column or expression using the specified operator, not all of these comparisons will return `TRUE`.

**Table Constraints**

1. **CHECK (condition)**. To **check a condition** when **inserting** or **updating** data.
2. **REFERENCES**. To constraint the value stored in the column that must exist in a column in another column.
3. **UNIQUE (`column_list`)**. Forces the values stored in the columns listed inside the parentheses to be unique.
4. **PRIMARY KEY (`column_list`)**. Allows you to define the primary key that consists of multiple columns.

### Create Table

**SERIAL**

- In PostgreSQL, a **sequence** is a **special kind of database object** that generates a **sequence of integers**.
- A sequence is **often used as the primary key** column in a table.
- It will create a sequence object and set the next value generated by the sequence as the default value for the column.
- This is perfect for a primary key, because it logs unique integer entries for you automatically upon insertion.
- If a row is later removed, the column with the `SERIAL` data type will **not** adjust, marking the fact that a row was removed from the sequence, for example:
	1, 2, 3, 5, 6, 7 (row 4 was removed at some point)

**Create Table**
```sql
CREATE TABLE account(
	user_id SERIAL PRIMARY KEY,
	username VARCHAR(50) UNIQUE NOT NULL,
	password VARCHAR(50) NOT NULL,
	email VARCHAR(250) UNIQUE NOT NULL,
	created_at TIMESTAMP NOT NULL,
	last_login TIMESTAMP

CREATE TABLE job(
	job_id SERIAL PRIMARY KEY,
	job_name VARCHAR(200) UNIQUE NOT NULL
)
)
```
Table creation query is run one time only
```sql
CREATE TABLE account_job(
	user_id INTEGER REFERENCES account(user_id),
	job_id INTEGER REFERENCES job(job_id),
	hire_date TIMESTAMP
)
```

### Insert Values

- `INSERT` allows to **add in rows to a table**.
- General Syntax
```sql
INSERT INTO table(column1, column2,...)
VALUES
(value1, value2,...)
(value1, value2,...),...;
```
Or inserting values from another table:
```sql
INSERT INTO table(column1, column2,...)
SELECT column1, column2,...
FROM another_table
WHERE condition;
```

- The inserted row values must match up for the table, including constraints.
- SERIAL columns do not need to be provided a value.

```sql
INSERT INTO account(username, password, email, created_at)
VALUES
('Dennie', 'password', 'dennie@mail.com', CURRENT_TIMESTAMP)

INSERT INTO job(job_name)
VALUES
('Diver')

INSERT INTO account_job(user_id, job_id, hire_date)
VALUES
(1, 1, CURRENT_TIMESTAMP)  # we must use existing ids otherwise constraint error

INSERT INTO account_job(user_id, job_id, hire_date)
VALUES
(10, 10, CURRENT_TIMESTAMP)  # this results in error below...
```
```plaintext
ERROR: Key (user_id)=(10) is not present in table "account".insert or update on table "account_job" violates foreign key constraint "account_job_user_id_fkey" 

ERROR: insert or update on table "account_job" violates foreign key constraint "account_job_user_id_fkey" SQL state: 23503 Detail: Key (user_id)=(10) is not present in table "account".
```

### Update Values

- `UPDATE` keyword allows for the **changing** of values of the columns in a table.
- General syntax
```sql
UPDATE table
SET column1 = value1, column2 = value2,...
WHERE condition;
```

Reset everything without `WHERE` condition
```sql
UPDATE account
SET last_login = CURRENT_TIMESTAMP
```

Set based on another column
```sql
UPDATE account
SET last_login = created_at
(WHERE)
```

Set based on another table's values (**`UPDATE` join**)
```sql
UPDATE tableA
SET original_col = tableB.new_col
FROM tableB
WHERE tableA.id = tableB.id
```

Return affected rows
```sql
UPDATE account
SET last_login = created_at
RETURNING account_id, last_login
```

```sql
UPDATE account
SET last_login = CURRENT_TIMESTAMP  /* set value */
WHERE last_login is NULL;

UPDATE account
SET last_login = created_at;  /* set value to another column value */

UPDATE account_job
SET hire_date = account.created_at
FROM account
WHERE account_job.user_id = account.user_id;

UPDATE account
SET last_login = CURRENT_TIMESTAMP
RETURNING email, created_at, last_login;
```

### Delete Values

`DELETE` operator to remove rows from a table.

```sql
DELETE FROM table
WHERE row_id = 1;
```

We can delete rows based on their presence in other tables
```sql
DELETE FROM tableA
USING tableB
WHERE tableA.id = tableB.id;
```

We can delete all rows from a table
```sql
DELETE FROM table
```

We can add `RETURNING` command to return rows that were removed.

```sql
DELETE FROM job
WHERE job_name = 'Cowboy'
RETURNING job_id, job_name;
```

### Alter Table

The `ALTER` clause allows for changes to an existing table structure, such as:
- Adding, dropping or renaming columns;
- Changing a column's data type;
- Set DEFAULT values for a column;
- Add CHECK constraints;
- Rename table.

**Adding Columns**
```sql
ALTER TABLE table_name
ADD COLUMN new_col TYPE
```

**Remove Columns**
```sql
ALTER TABLE table_name
DROP COLUMN col_name
```

**Alter Constraints**
```sql
ALTER TABLE table_name
ALTER COLUMN col_name
SET DEFAULT value /* DROP DEFAULT, SET NOT NULL, DROP NOT NULL, ADD CONSTRAINT constraint name etc. */
```

```SQL
CREATE TABLE information(
	info_id SERIAL PRIMARY KEY,
	title VARCHAR(500) NOT NULL,
	person VARCHAR(50) NOT NULL UNIQUE
);

ALTER TABLE information
RENAME TO new_info;

ALTER TABLE new_info
RENAME COLUMN person TO people;
```

Violate a constraint
```sql
INSERT INTO new_info(title)
VALUES
('some new title');
```
```text
ERROR: Failing row contains (1, some new title, null).null value in column "people" of relation "new_info" violates not-null constraint 

ERROR: null value in column "people" of relation "new_info" violates not-null constraint SQL state: 23502 

Detail: Failing row contains (1, some new title, null).
```

We want to remove `NOT NULL` constraint for `people` column
```sql
ALTER TABLE new_info
ALTER COLUMN people DROP NOT NULL /* SET is used instead of DROP to set constr */
```

Try again insert a value without specifying value for `people` column
```sql
INSERT INTO new_info(title)
VALUES
('some new title');
```

### Drop Table

- `DROP` allows for the complete removal of a column in a table.
- In PostreSQL this will also automatically remove all of its indexes and constraints involving the column
- However, it will not remove columns used in views, triggers, or stored procedures without the additional CASCADE clause.

```sql
ALTER TABLE table_name
DROP COLUMN col_name
```

Remove all dependencies
```sql
ALTER TABLE table_name
DROP COLUMN col_name CASCADE
```

Check for existence to avoid error
```sql
ALTER TABLE table_name
DROP COLUMN IF EXISTS col_name;
```

Drop multiple columns
```sql
ALTER TABLE table_name
DROP COLUMN col_one
DROP COLUMN col_two;
```

Drop column `people`
```sql
ALTER TABLE new_info
DROP COLUMN people;
```

If we run this drop query again it will raise an error, therefore we need to added `IF EXISTS` clause
```sql
ALTER TABLE new_info
DROP COLUMN people; 
/* ERROR: column "people" of relation "new_info" does not exist */

ALTER TABLE new_info
DROP COLUMN IF EXISTS people;
```
This will give a message:
```text
NOTICE: column "people" of relation "new_info" does not exist, skipping ALTER TABLE
```

### Check Constraint

- The `CHECK` constraint allows us to create more customized constraints that adhere to a certain condition.
- Such as making sure all inserted integer values fall below a certain threshold.

```sql
CREATE TABLE example(
	ex_id SERIAL PRIMARY KEY,
	age SMALLINT CHECK (age > 21),
	parent_age SMALLINT CHECK (parent_age > age)
)
```

Create a table with `CHECK` constraint
```sql
CREATE TABLE employees(
	emp_id SERIAL PRIMARY KEY,
	first_name VARCHAR(50) NOT NULL,
	last_name VARCHAR(50) NOT NULL,
	birthday DATE CHECK (birthday > '1900-01-01'),
	hire_date DATE CHECK (hire_date > birthday),
	salary INTEGER CHECK (salary > 0)
)
```

If we try to insert invalid values that break the constraint it will raise an error
```sql
INSERT INTO employees(
	first_name,
	last_name,
	birthday,
	hire_date,
	salary
)
VALUES(
	'Dennie',
	'Bright',
	'1887-01-01',  /* invalid input */
	'2010-01-01',
	1000
)
```
Error:
```text
ERROR: Failing row contains (1, Dennie, Bright, 1887-01-01, 2010-01-01, 1000).new row for relation "employees" violates check constraint "employees_birthday_check" 

ERROR: new row for relation "employees" violates check constraint "employees_birthday_check"
```

Insert another invalid data
```sql
INSERT INTO employees(
	first_name,
	last_name,
	birthday,
	hire_date,
	salary
)
VALUES(
	'Dennie',
	'Bright',
	'1987-01-01',
	'2010-01-01',
	-1000  /* invalid dat */
)
```

## Assessment

Create tables
```sql
CREATE TABLE students(
	student_id SERIAL PRIMARY KEY,
	first_name VARCHAR(50) NOT NULL,
	last_name VARCHAR(50) NOT NULL,
	homeroom_number SMALLINT CHECK (homeroom_number > 0),
	phone VARCHAR(255) UNIQUE NOT NULL,
	email VARCHAR(255) UNIQUE,
	graduation_year INTEGER CHECK (graduation_year > 1900)
)

CREATE TABLE teachers(
	teacher_id SERIAL PRIMARY KEY,
	first_name VARCHAR(50) NOT NULL,
	last_name VARCHAR(50) NOT NULL
)
```

Insert data for a student
```sql
INSERT INTO students(
	first_name,
	last_name,
	homeroom_number,
	phone,
	graduation_year
)
VALUES(
	'Mark',
	'Watney',
	5,
	'777-555-1234',
	2035  /* this is future data, that is invalid */
)
```

Let's change constraint for `graduation_year` to make it not possible for future dates. Since we still have one `CHECK` constraint set for this field, we need to drop it first
```sql
ALTER TABLE students
DROP CONSTRAINT students_graduation_year_check;
```
And also delete a row which already exists and **violates** a constraint that is being set now
```sql
DELETE FROM students
WHERE student_id = 1;
```

Now, we can freely set a new constraint
```sql
ALTER TABLE students
ADD CHECK (graduation_year <= EXTRACT(YEAR FROM CURRENT_DATE) AND graduation_year > 1900);
```
OR, with explicitly defined constraint's name
```sql
ALTER TABLE students
  ADD CONSTRAINT chk_graduation_year
  CHECK (
    graduation_year <= EXTRACT(YEAR FROM CURRENT_DATE)
  );
```

Trying to insert invalid data will fail
```sql
INSERT INTO students(
	first_name,
	last_name,
	homeroom_number,
	phone,
	graduation_year
)
VALUES(
	'Mark',
	'Watney',
	5,
	'777-555-1234',
	2035
)
```
- Output
	```text
	ERROR: Failing row contains (2, Mark, Watney, 5, 777-555-1234, null, 2035).new row for relation "students" violates check constraint "students_graduation_year_check" 
	
	ERROR: new row for relation "students" violates check constraint "students_graduation_year_check" SQL state: 23514 Detail: Failing row contains (2, Mark, Watney, 5, 777-555-1234, null, 2035).
	```

The valid data is inserted
```sql
INSERT INTO students(
	first_name,
	last_name,
	homeroom_number,
	phone,
	graduation_year
)
VALUES(
	'Mark',
	'Watney',
	5,
	'777-555-1234',
	1901
)
```

We missed some columns to add to `teachers` table, let's do that
```sql
ALTER TABLE teachers
	ADD COLUMN homeroom_number SMALLINT CHECK (homeroom_number > 0),
	ADD COLUMN department VARCHAR(255) NOT NULL,
	ADD COLUMN email VARCHAR(255) UNIQUE,
	ADD COLUMN phone VARCHAR(255) UNIQUE NOT NULL;
```

Now insert data to `teachers` table
```sql
INSERT INTO teachers(
	first_name,
	last_name,
	homeroom_number,
	department,
	email,
	phone
)
VALUES(
	'Jonas',
	'Salk',
	5,
	'Biology',
	'jsalk@school.org',
	'777-555-4321'
)
```

## `NULLIF`

The **common use case** is to check against something and specifically with the way databases are often designed to check against something being equal to zero.

The `NULLIF` function takes in two inputs and returns **`NULL` if** both are equal otherwise it returns the 1st argument passed.
- `NULLIF(arg1, arg2`

Example
- `NULLIF(10, 10)` returns `NULL`
- `NULLIF(10, 12)` returns `10`

This becomes very useful in cases where a `NULL` value would cause an error or unwanted result.

```sql
SELECT(
	SUM(CASE WHEN department = 'A' THEN 1 ELSE 0 END)/
	SUM(CASE WHEN department = 'B' THEN 1 ELSE 0 END)
) AS department_ration
FROM depts;
```

|     | department_ration |
| --- | ----------------- |
| 1   | 2                 |
```sql
DELETE FROM depts
WHERE department = 'B';
```

```sql
SELECT * FROM depts;
```


|     | full_name | department |
| --- | --------- | ---------- |
| 1   | Vinton    | A          |
| 2   | Lauren    | A          |
Now, if we run the same CASE statement we will get Zero division error:
```sql
SELECT(
	SUM(CASE WHEN department = 'A' THEN 1 ELSE 0 END)/
	SUM(CASE WHEN department = 'B' THEN 1 ELSE 0 END)
) AS department_ration
FROM depts;
```

It make sense, since we don't have 'B' in the table.

**How could we use `NULLIF` functionality in order to make sure that instead of error we just get back a `NULL` value**

```sql
SELECT(
	SUM(CASE WHEN department = 'A' THEN 1 ELSE 0 END)/
	/* return NULL if entire sum is 0, otherwise return first argument (sum) */
	NULLIF(SUM(CASE WHEN department = 'B' THEN 1 ELSE 0 END), 0)
) AS department_ration
FROM depts;
```


|     | department_ration |
| --- | ----------------- |
| 1   | null              |
