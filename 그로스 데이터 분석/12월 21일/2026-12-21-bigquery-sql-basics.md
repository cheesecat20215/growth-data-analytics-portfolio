**English** | [한국어](2026-12-21-bigquery-sql-basics.ko.md)

# 🗄️ BigQuery SQL Basics — Study Notes from a Growth Analyst's View (2026-12-21 · ☁️ Cloudy)

> **One-line summary:** SQL is "the language for asking the company's data a question." A growth analyst must **pull metrics themselves and verify those numbers are right**. Today is step one — **filter (WHERE) · pick (SELECT) · group (GROUP BY)** within a single table.

## 🧭 Today's flow — remember this one line

**Where is it → what is it → what does it cost → filter, pick, group**

| # | Part | One word | Keywords |
|---|---|---|---|
| 🟥 1 | Why SQL | **Purpose** | extract · metrics · meaning, personal cheat sheet |
| 🟧 2 | Database basics | **Where** | OLTP vs OLAP, DW, tables, PK·FK, ERD, schema |
| 🟨 3 | BigQuery | **Cost** | serverless, columnar storage, **bytes scanned = cost** |
| 🟩 4 | SQL syntax | **Filter·pick·group** | FROM→WHERE→SELECT, GROUP BY, HAVING, ORDER BY |
| 🟦 5 | Growth link | **To metrics** | revenue, orders, customers, AOV, repeat rate in SQL |

```mermaid
flowchart LR
  A["1️⃣ Purpose<br/>what do I want to know"] --> B["2️⃣ Where<br/>ERD · schema"] --> C["3️⃣ Cost<br/>estimated bytes"] --> D["4️⃣ Query<br/>WHERE · SELECT · GROUP BY"] --> E["5️⃣ Verify<br/>does the number make sense"]
  E -. "if odd,<br/>redefine" .-> A
  style A fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style C fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style D fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style E fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

👉 Dashed arrow: when a result looks wrong, revisit **the question (metric definition)** before the syntax.

---

## 🎯 Top 7 for a growth-analyst job seeker

1. **Most metrics are aggregations.** Revenue = `SUM`, orders = `COUNT`, customers = `COUNT(DISTINCT)`. Nearly every growth KPI is a GROUP BY.
2. **Orders ≠ customers.** Mixing up `COUNT(order_id)` and `COUNT(DISTINCT user_id)` breaks repeat rate and ARPU. A classic interview question.
3. **WHERE filters before grouping, HAVING after.** "Orders over ₩10,000" is WHERE; "categories with more than 3 orders" is HAVING.
4. **BigQuery cost = size of the columns read.** No `SELECT *`; `LIMIT` does not reduce cost. Cost awareness is a matter of trust.
5. **ERD and schema before queries.** Without knowing the tables, how they connect (PK·FK) and what columns mean, a correct number can still be misread.
6. **NULL is not 0.** Aggregates skip NULLs → watch the denominator of rates like "coupon usage".
7. **Execution order: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT.** That is why WHERE cannot use a SELECT alias.

---

## 🟥 PART 1. Why SQL — a growth analyst's base fitness

💡 **Put simply:** Excel looks at data someone handed you; SQL lets you **pull the data you want yourself**.

| SQL job | Growth-analyst question |
|---|---|
| **Extract** data | "Give me last month's new sign-ups and their first orders" |
| Compute **metrics** | "Daily revenue, orders and buying customers?" |
| Find **meaning** | "Which category drives growth, and why?" |

- Asking a data engineer each time turns one question into a day → **experiment speed = growth speed**.
- Many Korean companies (SOCAR, Daangn, Kurly, Wanted, MyRealTrip…) use BigQuery; "BigQuery experience preferred" appears often in job posts.

### ✍️ Personal SQL cheat sheet — to fill in every class

| Situation (growth question) | Query | Thought process |
|---|---|---|
| Orders per category | `GROUP BY` + `COUNT` | Group by what? |
| Buying customers | `COUNT(DISTINCT customer_id)` | Did one customer order many times? |
| Orders in last 7 days | `WHERE` date condition | Which reference date? Include today? |
| Only high-order countries | `HAVING` | Filter **after** grouping |
| AOV | `SUM(revenue) / COUNT(DISTINCT order)` | Is the denominator orders or order lines? |
| Top 10 products | `ORDER BY … DESC LIMIT 10` | By revenue or quantity? |

🎤 **Interview line:** "When asked for a metric, I first confirm its definition (numerator, denominator, period), pull it with SQL myself, and verify it against a few raw rows."

---

## 🟧 PART 2. Database basics — where and how the data lives

💡 **Put simply:** Reading the **data map** matters more than writing clever queries.

| | OLTP (transactions) | OLAP (analytics) |
|---|---|---|
| Purpose | run the service (orders, payments, sign-ups) | analysis, reporting, decisions |
| Typical work | INSERT·UPDATE one row at a time | SELECT·aggregate in bulk |
| Volume per query | a few rows | millions to billions |
| Storage | **row**-based | **column**-based |
| Examples | MySQL · PostgreSQL · Oracle | **BigQuery** · Redshift · Snowflake |

- OLTP is **all or nothing** — no "half-done" state where payment exists but the order does not (integrity).
- A **data warehouse** gathers service DBs, app/web logs, APIs and files in one place. BigQuery is both OLAP and DW.

```mermaid
flowchart LR
  S1[("🟪 Service DB<br/>OLTP")] --> DW
  S2[("🟪 App·web logs<br/>GA4·Firebase")] --> DW
  S3[("🟪 APIs·files")] --> DW
  DW["🟧 Data warehouse<br/>BigQuery"] --> Q["🟦 SQL analysis"] --> R["🟩 Dashboards · metrics · experiment results"]
  classDef raw fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class S1,S2,S3 raw
  class DW key
  class Q step
  class R good
  linkStyle default stroke:#495057,stroke-width:2px
```

### Tables, rows, columns
| Term | Also called | Meaning | Growth example |
|---|---|---|---|
| Table | — | stored data | `orders` |
| Row | record | one data item | one order |
| Column | field · variable | one attribute | order time, amount |

⚠️ Always ask **"what is one row?" (grain)**. In Online Retail II one row is **one product line in an order**, not one order — so orders = `COUNT(DISTINCT Invoice)`, not `COUNT(*)`.

### RDBMS and keys
| Key | Role | Rules | Example |
|---|---|---|---|
| **PK** (primary) | uniquely identifies a row | UNIQUE + NOT NULL, one per table | `customers.customer_id` |
| **FK** (foreign) | points to another table's PK | may repeat | `orders.customer_id` |

- Why split tables? If each order repeats the customer's address, an address change means fixing every order → store customer data **once**.
- A name cannot be a PK — people share names.

### Cardinality and ERD
| Relation | Example | Note |
|---|---|---|
| 1 : 1 | customer — customer details | rare |
| **1 : N** | customer — orders | most common; FK sits on the **N side** |
| N : M | orders — products | resolved by a **bridge table** (`order_items`) |

```mermaid
flowchart LR
  C["customers<br/>🔑 customer_id"] -- "1 : N" --> O["orders<br/>🔑 order_id<br/>🔗 customer_id"]
  O -- "1 : N" --> I["order_items<br/>🔗 order_id<br/>🔗 product_id"]
  P["products<br/>🔑 product_id"] -- "1 : N" --> I
  classDef raw fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  class C,P raw
  class O,I key
  linkStyle default stroke:#495057,stroke-width:2px
```

- Real example: the Brazilian e-commerce **Olist** dataset centers on `orders`, linked to `order_items`, `order_payments`, `order_reviews`, `customers`, `products`, `sellers` → ideal for next class's **JOIN** practice.
- **No ERD?** ① Ask an analyst/DBA → ② open each table → ③ document it, answering: what tables exist / what columns / what joins them / what each value means.

### Schema = table blueprint (name · type · mode)
| BigQuery type | Meaning | Growth example | Watch out |
|---|---|---|---|
| INT64 | integer | order count, quantity | |
| FLOAT64 | float | rating, ratio | rounding error on money |
| NUMERIC | exact decimal | **money** | |
| STRING | text | IDs, category | **numbers stored as STRING sort and sum wrongly** |
| BOOL | true/false | `is_member` | |
| DATE / DATETIME / TIMESTAMP | date·time | order time | TIMESTAMP is **UTC** → mind time zones for daily KST counts |
| ARRAY / STRUCT | arrays·structs | GA4 event logs | advanced |

| Mode | Meaning | Example |
|---|---|---|
| NULLABLE | may be empty (default) | coupon code, review |
| REQUIRED | must have a value | `order_id`, order time |
| REPEATED | many values in one row | products in an order |

🎤 **Interview line:** "Before querying I check table relations and grain in the ERD, and column types and nullability in the schema — numbers stored as STRING or UTC timestamps silently break aggregates."

---

## 🟨 PART 3. BigQuery — know what your query costs

💡 **Put simply:** BigQuery is a serverless warehouse where **you pay for what you read**. A 10-row result that reads 1 TB costs 1 TB.

| Strength | Detail |
|---|---|
| Easy | standard SQL in a browser |
| Fast | columnar OLAP, strong at bulk aggregation |
| Log integration | export **GA4 (web) · Firebase (app)** events → raw material for funnels and retention |
| Serverless | no servers to run |

📌 **Growth link:** to see a behavior in GA4/Firebase, it must be **logged as an event first**. What isn't logged can't be queried → analysts belong in event-design meetings.

| Item | Basis | Price (on-demand, US; may change) | Free tier |
|---|---|---|---|
| Query (compute) | **bytes scanned** | ~$6.25 per TB | 1 TB / month |
| Storage | bytes stored | ~$0.02 per GB-month (half after 90 days unmodified) | 10 GB / month |

- **Sandbox:** no card needed, same free limits; tables expire after 60 days, DML limited.
- Intuition: at ~100 B per row, 1 TB ≈ 10 billion rows; one full scan ≈ $6.25.

| Habit | Why |
|---|---|
| ✅ Select only needed columns, not `*` | you pay per column read |
| ✅ Use the free **Preview** tab to inspect | preview costs nothing |
| ✅ Check **estimated bytes** before running | top-right of the editor |
| ⚠️ `LIMIT` doesn't cut cost | it trims output rows, not bytes read |

👉 Later: **partitioned tables** + a date `WHERE` shrink the scan itself.

- Hierarchy: **project > dataset > table** → `` FROM `project_id.dataset.table` ``; wrap names with hyphens in **backticks**.
- CSV upload: create dataset → create table (upload, local max 100 MB) → auto-detect schema → **check the Schema tab** (zip code `01234` can become `1234`).

🎤 **Interview line:** "Because BigQuery bills by bytes scanned, I select only needed columns and check the estimate before running. I know LIMIT doesn't lower cost."

---

## 🟩 PART 4. SQL syntax — filter · pick · group

💡 **Put simply:** You write SELECT first, but **think ① where (FROM) → ② which rows (WHERE) → ③ what (SELECT)**.

| Written order | Execution order | Does |
|---|---|---|
| SELECT | 1. FROM | which table |
| FROM | 2. WHERE | filter rows |
| WHERE | 3. GROUP BY | group |
| GROUP BY | 4. HAVING | filter groups |
| HAVING | 5. SELECT | pick columns, aliases |
| ORDER BY | 6. ORDER BY | sort |
| LIMIT | 7. LIMIT | cap rows |

⚠️ WHERE can't use SELECT aliases (they don't exist yet); ORDER BY can. BigQuery also allows them in GROUP BY and HAVING.

| Kind | Operator | Growth example |
|---|---|---|
| compare | `=  !=  >  >=  <  <=` | `amount >= 20000` |
| range | `BETWEEN a AND b` | promo-period orders |
| list | `IN (…)` | treatment-group countries |
| pattern | `LIKE '%burger%'` | product search |
| empty | `IS NULL / IS NOT NULL` | orders without coupons |
| combine | `AND / OR / NOT` | new customer AND first order |

- Quote strings and dates with **single quotes**; NULL needs `IS NULL`, not `=`.
- ⚠️ `BETWEEN '2026-12-01' AND '2026-12-07'` on a TIMESTAMP stops at **Dec 7 00:00**. Use `< '2026-12-08'` for safe date boundaries.

| Function | Meaning | Growth metric |
|---|---|---|
| `SUM` | total | revenue |
| `COUNT(*)` | all rows (incl. NULL) | order lines |
| `COUNT(col)` | non-NULL rows | orders using a coupon |
| `COUNT(DISTINCT col)` | unique values | **buying customers, orders** |
| `COUNTIF(cond)` | rows where true | orders ≥ ₩10,000 |
| `AVG / MAX / MIN` | mean·max·min | average order value |
| `STRING_AGG / ARRAY_AGG` | collect into text/array | categories per customer |

- GROUP BY keys go in **both SELECT and GROUP BY**; otherwise `…neither grouped nor aggregated`.
- Several keys group by **combination** (day × category).
- Filter on raw columns → **WHERE**; on aggregates → **HAVING**. A subquery (`SELECT * FROM (…) WHERE order_cnt > 3`) gives the same result; `WITH` makes it cleaner later.
- `ORDER BY x DESC` for top-N; `SELECT DISTINCT` to explore values; split queries with `;` and run a selection with **Ctrl + Enter**.

🎤 **Interview line:** "WHERE filters raw values, HAVING filters aggregates. Because execution runs FROM→WHERE→GROUP BY→HAVING→SELECT, WHERE can't use aggregates or SELECT aliases."

---

## 🟦 PART 5. Linking to growth analysis — KPIs with today's syntax only

Practice queries assuming my **Dec 14 Online Retail II** data is loaded into BigQuery as `my-project.retail.transactions` (columns `Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country`; one row = one product line).

### ① Monthly core metrics — revenue · orders · customers · AOV
```sql
SELECT
  FORMAT_DATE('%Y-%m', DATE(InvoiceDate))        AS month,
  ROUND(SUM(Quantity * Price), 0)                AS revenue,
  COUNT(DISTINCT Invoice)                        AS orders,      -- orders, not rows
  COUNT(DISTINCT Customer_ID)                    AS customers,   -- orders ≠ customers
  ROUND(SUM(Quantity * Price) / COUNT(DISTINCT Invoice), 1) AS aov
FROM `my-project.retail.transactions`
WHERE NOT STARTS_WITH(Invoice, 'C')   -- drop cancellations
  AND Quantity > 0 AND Price > 0
  AND Customer_ID IS NOT NULL         -- customer-level metrics
GROUP BY month
ORDER BY month;
```

### ② Top 10 countries by revenue (100+ orders only)
```sql
SELECT
  Country,
  ROUND(SUM(Quantity * Price), 0) AS revenue,
  COUNT(DISTINCT Invoice)         AS orders
FROM `my-project.retail.transactions`
WHERE Quantity > 0 AND Price > 0
GROUP BY Country
HAVING orders >= 100
ORDER BY revenue DESC
LIMIT 10;
```

### ③ Repeat customers — 2+ orders
```sql
SELECT COUNT(*) AS repeat_customers
FROM (
  SELECT Customer_ID, COUNT(DISTINCT Invoice) AS order_cnt
  FROM `my-project.retail.transactions`
  WHERE Customer_ID IS NOT NULL AND Quantity > 0
  GROUP BY Customer_ID
  HAVING order_cnt >= 2
);
```
👉 Repeat rate = ③ ÷ all buying customers. Using "sign-ups" vs "buyers" as the denominator changes the number completely → **agree on the definition first**.

### ④ Data-quality check — before any analysis
```sql
SELECT
  COUNT(*)                           AS line_rows,
  COUNT(DISTINCT Invoice)            AS invoices,
  COUNTIF(Customer_ID IS NULL)       AS no_customer_rows,
  COUNTIF(STARTS_WITH(Invoice, 'C')) AS cancel_rows,
  COUNTIF(Price <= 0)                AS zero_price_rows
FROM `my-project.retail.transactions`;
```
📌 In the Dec 14 EDA (pandas) I found **243,007 of 1,067,371 rows (~23%) missing Customer ID**. Getting the same number in SQL is **verification**.

> ✅ **Actually run (2026-12-21):** all four queries were checked with a BigQuery-dialect parser (sqlglot) and executed on the same data via DuckDB.
>
> | Query | Result |
> |---|---|
> | ① monthly metrics | 25 months · e.g. 2009-12 revenue £686,654 · 1,512 orders · 955 customers · AOV £454.1 |
> | ② top-10 countries | only **8** countries have 100+ orders (UK first, £17.9M) |
> | ③ repeat customers | **4,255** |
> | ④ quality check | 1,067,371 rows · 53,628 invoices · **243,007** missing Customer ID · 19,494 cancellations · 6,207 non-positive prices → matches pandas ✅ |

| Growth question | Today's syntax | Needed next |
|---|---|---|
| Daily/weekly/monthly revenue trend | GROUP BY + SUM | date functions |
| New vs returning revenue | GROUP BY + HAVING | first purchase (MIN) + **JOIN** |
| Cohort retention | COUNT(DISTINCT) | WITH · JOIN · date diff |
| RFM segments | MAX(date)·COUNT·SUM per customer | CASE WHEN · window functions |
| Funnel conversion | COUNTIF per event | GA4 event tables · UNNEST |
| A/B test readout | GROUP BY variant + AVG | statistical test (Python) |

🎤 **Interview line:** "Even from one table, GROUP BY and COUNT(DISTINCT) give monthly revenue, orders, customers and AOV — as long as I check the grain so I don't count rows as orders."

---

## 🏃 Next steps (portfolio)

| Task | Output |
|---|---|
| Upload Online Retail II to the BigQuery sandbox (split into CSVs if over 100 MB) | schema screenshot |
| Run queries ①–④ and compare with pandas | "SQL vs pandas" check table |
| Log estimated bytes per query | proof of cost awareness |
| Add one cheat-sheet row each class | personal SQL notebook |

---

## 🃏 Self-test cards

| Question | Answer |
|---|---|
| DB type analysts mostly use? | OLAP (BigQuery · Redshift · Snowflake) |
| OLTP's top priority? | integrity (all or nothing) |
| Two rules of a PK? | UNIQUE + NOT NULL |
| Where does the FK sit in 1:N? | the N side (orders) |
| How to resolve N:M? | bridge table (order_items) |
| Three parts of a schema? | name · type · mode |
| BigQuery query cost basis? | bytes scanned |
| Does LIMIT 10 cut cost? | no — bytes read stay the same |
| Count buying customers with? | COUNT(DISTINCT customer_id) |
| Filter on aggregates with? | HAVING |
| Why no SELECT alias in WHERE? | WHERE runs before SELECT |
| Find NULLs with? | IS NULL (not = NULL) |
| Table name with a hyphen? | wrap in backticks |
| Orders in Online Retail II? | COUNT(DISTINCT Invoice) — one row = one line |

---

## 🧰 SQL cheat sheet

```sql
-- 0. Inspect structure with the free Preview tab; avoid SELECT *

-- 1. Filter and pick
SELECT order_id, amount AS paid_amount
FROM `project.dataset.orders`
WHERE amount >= 20000
  AND category IN ('chicken', 'pizza')
  AND coupon_code IS NULL
LIMIT 100;

-- 2. Group into metrics
SELECT
  category,
  COUNT(DISTINCT order_id) AS orders,
  COUNT(DISTINCT user_id)  AS customers,
  SUM(amount)              AS revenue,
  COUNTIF(amount >= 20000) AS big_orders
FROM `project.dataset.orders`
WHERE order_date >= '2026-12-01' AND order_date < '2026-12-08'
GROUP BY category
HAVING orders > 3
ORDER BY revenue DESC;

-- 3. Explore values
SELECT DISTINCT category FROM `project.dataset.orders`;
```
