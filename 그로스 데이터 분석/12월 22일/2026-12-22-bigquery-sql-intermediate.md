**English** | [한국어](2026-12-22-bigquery-sql-intermediate.ko.md)

# 🔗 BigQuery SQL Intermediate — Study Notes from a Growth Analyst's View (2026-12-22 · 🌤️ Partly cloudy)

> **One-line summary:** Yesterday was filter, pick and group within one table. Today is **cleaning values (conversion) · giving them meaning (conditions) · connecting tables (JOIN)**. The key habit: **after every JOIN, check that rows were neither multiplied nor lost**.

> 📎 **Scope:** type conversion · string functions and conditions · JOIN. Subqueries/WITH and date/time functions come in the next note.

## 🧭 Today's flow — remember this one line

**Fix types → clean text → classify by condition → join tables → verify row counts**

| # | Part | One word | Keywords |
|---|---|---|---|
| 🟥 1 | Data types | **Convert** | CAST, SAFE_CAST, NULL vs empty string |
| 🟧 2 | String functions | **Clean** | CONCAT, SPLIT, REPLACE, TRIM, UPPER, LPAD |
| 🟨 3 | Conditions and NULL | **Classify** | CASE WHEN, IF, IFNULL, COALESCE, NULLIF |
| 🟩 4 | JOIN | **Connect** | INNER, LEFT, RIGHT, FULL, CROSS, ON, USING |
| 🟦 5 | Growth link | **To metrics** | AOV by state, repeat rate, orders without reviews |

---

## 🎯 Top 7 for a growth-analyst job seeker

1. **Joining two 1:N tables at once inflates sums.** Aggregate first, then join.
2. **Default to LEFT JOIN.** Put the table you cannot afford to lose rows from on the left.
3. **In a LEFT JOIN, conditions on the right table go in ON.** In WHERE they turn it into an INNER JOIN.
4. **Finding unmatched rows = LEFT JOIN + IS NULL.** The basic pattern for "customers who haven't done X yet".
5. **CASE WHEN reads top-down and stops at the first match.** Write narrow conditions first.
6. **CAST stops, SAFE_CAST returns NULL.** Collect the new NULLs to see the bad values.
7. **IDs, zip codes and phone numbers are STRINGs,** even when they look numeric.

---

## 🗺️ Practice data — Olist

About 100k real orders from a Brazilian e-commerce company (public Kaggle data, 2016–2018). **`orders` is the center.**

```mermaid
flowchart LR
  C["customers<br/>99,441"] -- customer_id --> O["orders<br/>99,441"]
  O -- order_id --> I["order_items<br/>112,650"]
  O -- order_id --> P["order_payments<br/>103,886"]
  O -- order_id --> R["order_reviews<br/>99,224"]
  I -- product_id --> D["products<br/>32,951"]
  I -- seller_id --> S["sellers<br/>3,095"]
  D -- category_name --> T["category_translation<br/>71"]
  style O fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
```

---

## 🟥 PART 1. Data types and conversion

💡 **Put simply:** the number `1` and the text `'1'` look alike but differ. The source stays as is; only **the query result** changes.

| Easily confused | Meaning | How to find it |
|---|---|---|
| `''` | a value **exists**, with length 0 | `WHERE msg = ''` |
| `NULL` | there is **no** value | `WHERE msg IS NULL` |

| Function | When a value can't be converted |
|---|---|
| `CAST(x AS INT64)` | the whole query fails |
| `SAFE_CAST(x AS INT64)` | only that value becomes NULL |

```sql
-- Find only the values that fail to convert
SELECT price, SAFE_CAST(price AS FLOAT64) AS price_num
FROM olist.raw_items
WHERE SAFE_CAST(price AS FLOAT64) IS NULL
  AND price IS NOT NULL;
```

- Cleaning order: inspect odd values (`'1,200'`, `'R$ 39.9'`, `''`) → strip symbols with `REPLACE` → `SAFE_CAST` again.
- ⚠️ CSV auto-detect turns zip code `01310` into the integer `1310`. Repair: `LPAD(CAST(zip AS STRING), 5, '0')`.

🎤 **Interview line:** "I convert raw data with SAFE_CAST, collect the rows that became NULL to find the cause, and then define cleaning rules."

---

## 🟧 PART 2. String functions

💡 **Put simply:** a computer counts `'sao paulo'` and `'SAO PAULO'` as **different cities**. Standardize text before grouping.

| Function | Does | Example → result |
|---|---|---|
| CONCAT | join | `CONCAT('sao paulo', ', ', 'SP')` → sao paulo, SP |
| SPLIT | split into an array | `SPLIT('health_beauty', '_')` → [health, beauty] |
| REPLACE | replace text | `REPLACE('credit_card', '_', ' ')` → credit card |
| TRIM | cut both ends | `TRIM(' sao paulo ')` → sao paulo |
| UPPER / LOWER | unify case | `UPPER('delivered')` → DELIVERED |
| SUBSTR | cut by position (from 1) | `SUBSTR('2026-12-23', 1, 7)` → 2026-12 |
| LPAD | pad the left | `LPAD('1310', 5, '0')` → 01310 |
| CONTAINS_SUBSTR | contains (case-insensitive) | `CONTAINS_SUBSTR('Sao Paulo', 'sao')` → TRUE |

```sql
-- Nested functions run from the inside out: TRIM, then UPPER
SELECT
  UPPER(TRIM(customer_city)) AS city,
  COUNT(*) AS customer_cnt
FROM olist.customers
GROUP BY city;
```

| Trap | Fix |
|---|---|
| one NULL makes the whole CONCAT NULL | fill first with `IFNULL(x, '')` |
| `[OFFSET(1)]` errors when there is no such element | `[SAFE_OFFSET(1)]` → NULL |
| `TRIM('olist_orders_dataset', '_dataset')` → `olist_order` (removes single characters) | `REPLACE(x, '_dataset', '')` |

🎤 **Interview line:** "Before grouping by a text column I check its distinct values and standardize them with TRIM and UPPER."

---

## 🟨 PART 3. Conditions and NULL

💡 **Put simply:** if = **WHEN**, call it = **THEN**, otherwise = **ELSE**, done = **END**. Two outcomes: `IF`. Three or more: `CASE WHEN`.

```sql
SELECT
  order_id,
  review_score,
  CASE
    WHEN review_score >= 4 THEN 'positive'
    WHEN review_score = 3 THEN 'neutral'
    ELSE 'negative'
  END AS review_type
FROM olist.order_reviews;
```

- ⚠️ With `>= 100` above `>= 200`, 239.9 stops at the first one. **Order changes the result.**
- ⚠️ `LIKE '%art%'` also matches p**art**y_supplies → list exact values with `IN (...)`.
- ⚠️ Without ELSE the rest is NULL. Conversely a NULL score falls into ELSE, so put an `IS NULL` branch first.

| Function | Does |
|---|---|
| `IFNULL(a, b)` | b when a is NULL |
| `COALESCE(a, b, c)` | the first non-NULL value |
| `NULLIF(a, b)` | NULL when a equals b |

```sql
SELECT
  CASE
    WHEN payment_type IN ('credit_card', 'debit_card') THEN 'card'
    WHEN payment_type = 'boleto' THEN 'boleto'
    WHEN payment_type = 'voucher' THEN 'voucher'
    ELSE 'other'
  END AS pay_group,
  COUNT(*) AS pay_cnt
FROM olist.order_payments
GROUP BY pay_group
ORDER BY pay_cnt DESC;
```

| Payment | Count | Share |
|---|---|---|
| card | 78,324 | 75.4% |
| boleto (bank-slip payment) | 19,784 | 19.0% |
| voucher | 5,775 | 5.6% |
| other | 3 | 0.0% |

🎤 **Interview line:** "I build segments with CASE WHEN and compare them with GROUP BY. I write specific conditions first and check what landed in ELSE."

---

## 🟩 PART 4. JOIN

💡 **Put simply:** a JOIN **adds columns to the right** by matching a shared key, usually FK → PK.

| Type | Rows kept | When |
|---|---|---|
| **LEFT JOIN** ⭐ | all left rows + matches (else NULL) | everyday default |
| **INNER JOIN** (= JOIN) | rows present in both | only orders with reviews |
| RIGHT JOIN | all right rows + matches | usually rewritten as LEFT |
| FULL JOIN | everything from both | checking for missing data |
| CROSS JOIN | every combination (no ON) | date × region grid; never on big tables |

```mermaid
flowchart LR
  A["1️⃣ Inspect tables"] --> B["2️⃣ Base table<br/>= LEFT"] --> C["3️⃣ Find the key<br/>= ON"] --> D["4️⃣ Predict result"] --> E["5️⃣ Write · verify<br/>compare COUNT(*)"]
  E -. "if row counts differ" .-> C
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style E fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
```

### Pattern ① Unmatched rows — 768 of 99,441 orders have no review
```sql
SELECT COUNT(*) AS no_review_cnt
FROM olist.orders AS o
LEFT JOIN olist.order_reviews AS r
  ON o.order_id = r.order_id
WHERE r.order_id IS NULL;
```

### Pattern ② Orders by state — SP 41,746 (~42%) · RJ 12,852 · MG 11,635
```sql
SELECT
  c.customer_state,
  COUNT(DISTINCT o.order_id) AS order_cnt
FROM olist.orders AS o
LEFT JOIN olist.customers AS c
  ON o.customer_id = c.customer_id
GROUP BY c.customer_state
ORDER BY order_cnt DESC
LIMIT 3;
```

### Pattern ③ Three tables — revenue by category
```sql
SELECT
  t.product_category_name_english AS category,
  ROUND(SUM(i.price), 0) AS revenue
FROM olist.order_items AS i
LEFT JOIN olist.products AS p
  ON i.product_id = p.product_id
LEFT JOIN olist.category_translation AS t
  ON p.product_category_name = t.product_category_name
GROUP BY category
ORDER BY revenue DESC;
```

### 🚨 Two things to always check
| Problem | Why | Fix |
|---|---|---|
| **Inflated sums** | 2 items × 2 payments = 4 rows → a 150 payment becomes 300 | aggregate per order before joining; compare `COUNT(*)` before and after |
| **LEFT acts like INNER** | `WHERE r.review_score = 5` drops the NULL rows | move it to `ON ... AND r.review_score = 5` |

🎤 **Interview line:** "I check grain and relationships before a JOIN and compare row counts after it. When 1:N relations stack up, I aggregate first and then connect."

---

## 🟦 PART 5. Linking to growth analysis (my extension beyond the class)

### ① Orders, payment value and AOV by state
```sql
SELECT
  c.customer_state,
  COUNT(DISTINCT o.order_id) AS orders,
  ROUND(SUM(p.order_payment), 0) AS revenue,
  ROUND(SUM(p.order_payment) / COUNT(DISTINCT o.order_id), 1) AS aov
FROM olist.orders AS o
LEFT JOIN olist.customers AS c
  ON o.customer_id = c.customer_id
LEFT JOIN (
  -- one row per order, so payments are not double counted
  SELECT order_id, SUM(payment_value) AS order_payment
  FROM olist.order_payments
  GROUP BY order_id
) AS p
  ON o.order_id = p.order_id
GROUP BY c.customer_state
ORDER BY revenue DESC;
```

### ② Repeat purchase rate (delivered orders)
```sql
SELECT
  COUNT(*) AS customers,
  COUNTIF(order_cnt >= 2) AS repeat_customers,
  ROUND(COUNTIF(order_cnt >= 2) / COUNT(*) * 100, 1) AS repeat_rate_pct
FROM (
  SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_cnt
  FROM olist.orders AS o
  INNER JOIN olist.customers AS c
    ON o.customer_id = c.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY c.customer_unique_id
);
```

⚠️ In Olist, `customer_id` is **issued anew for every order**. The key that identifies a person is `customer_unique_id`.

> 🧪 **What was verified:** the Part 5 queries and both JOIN traps were run in DuckDB on a tiny made-up dataset (4 orders) to check the logic only. They have not been run on the real Olist data yet. Counts quoted in this note come from the class material.

| Growth question | Today's syntax | Experiment idea → KPI |
|---|---|---|
| Which states have a high AOV? | orders + customers + payments | free-shipping threshold by state → AOV |
| Which orders have no review? | LEFT JOIN + IS NULL | review-request message → review rate |
| Is shipping cost a burden? | CASE WHEN shipping tiers | free-shipping coupon → repeat rate |

---

## 🏃 Next steps

- [ ] Upload the Olist CSVs to BigQuery and check the zip code type
- [ ] Reproduce the 768 and 41,746 counts
- [ ] Run the Part 5 queries on real data and log row counts before and after each JOIN

---

## 🃏 Self-test cards

| Question | Answer |
|---|---|
| CAST vs SAFE_CAST? | query fails vs only that value is NULL |
| Empty string vs NULL? | a value of length 0 vs no value |
| Order of CASE WHEN conditions? | narrow and specific first |
| Find orders without a review? | LEFT JOIN + `IS NULL` |
| Rows vanished from a LEFT JOIN? | the right-table condition is in WHERE → move it to ON |
| SUM after joining items and payments? | inflated, because rows multiply |
