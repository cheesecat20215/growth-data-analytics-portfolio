[English](2026-12-22-bigquery-sql-intermediate.md) | **한국어**

# 🔗 BigQuery SQL 중급 — 그로스 분석가 관점 복습 노트 (2026.12.22 · 🌤️ 구름 조금)

> **한 줄 요약:** 어제는 한 테이블을 거르고·고르고·묶었다면, 오늘은 **값을 다듬고(변환) · 의미를 붙이고(조건문) · 테이블을 잇는(JOIN)** 법. 핵심은 **JOIN 뒤에 행이 늘거나 사라지지 않았는지 확인하는 습관**이다.

> 📎 **범위:** 타입 변환 · 문자열 함수와 조건문 · JOIN. 서브쿼리/WITH와 날짜·시간 함수는 다음 노트에서 다룬다.

## 🧭 오늘의 흐름 — 이 한 줄만 외우자

**타입을 맞춘다 → 글자를 정리한다 → 조건으로 분류한다 → 테이블을 잇는다 → 행 수를 검증한다**

| 순서 | 파트 | 한 단어 | 핵심 키워드 |
|---|---|---|---|
| 🟥 1 | 데이터 타입과 변환 | **맞추고** | CAST, SAFE_CAST, NULL vs 빈 문자열 |
| 🟧 2 | 문자열 함수 | **다듬고** | CONCAT, SPLIT, REPLACE, TRIM, UPPER, LPAD |
| 🟨 3 | 조건문과 NULL | **나누고** | CASE WHEN, IF, IFNULL, COALESCE, NULLIF |
| 🟩 4 | JOIN | **잇고** | INNER, LEFT, RIGHT, FULL, CROSS, ON, USING |
| 🟦 5 | 그로스 연결 | **지표로** | 지역별 AOV, 재구매율, 리뷰 미작성 주문 |

---

## 🎯 그로스 분석 취준생에게 오늘 중요한 것 TOP 7

1. **1:N 테이블 두 개를 한꺼번에 JOIN하면 합계가 부풀려진다.** 먼저 집계하고 JOIN한다.
2. **기본은 LEFT JOIN.** 왼쪽에는 빠지면 안 되는 분석 대상을 둔다.
3. **LEFT JOIN에서 오른쪽 테이블 조건은 ON에.** WHERE에 쓰면 INNER JOIN처럼 변한다.
4. **짝이 없는 행 찾기 = LEFT JOIN + IS NULL.** "아직 안 한 고객"을 찾는 기본 패턴.
5. **CASE WHEN은 위에서부터 읽고, 맞으면 멈춘다.** 좁고 구체적인 조건을 먼저 쓴다.
6. **CAST는 멈추고, SAFE_CAST는 NULL을 준다.** NULL이 된 행을 모으면 이상한 값이 보인다.
7. **ID·우편번호·전화번호는 숫자처럼 보여도 STRING.** 계산하지 않는 값이다.

---

## 🗺️ 실습 데이터 — Olist

브라질 이커머스의 실제 주문 약 10만 건(Kaggle 공개 데이터, 2016~2018년). **orders가 중심**이다.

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

## 🟥 PART 1. 데이터 타입과 변환

💡 **쉽게 말해:** 똑같이 1로 보여도 숫자 `1`과 글자 `'1'`은 다르다. 원본은 그대로 두고 **조회 결과만** 바꾼다.

| 헷갈리는 쌍 | 뜻 | 찾는 법 |
|---|---|---|
| `''` | 길이가 0인 값이 **있다** | `WHERE msg = ''` |
| `NULL` | 값 자체가 **없다** | `WHERE msg IS NULL` |

| 함수 | 변환할 수 없는 값을 만나면 |
|---|---|
| `CAST(x AS INT64)` | 쿼리 전체가 에러로 멈춘다 |
| `SAFE_CAST(x AS INT64)` | 그 값만 NULL, 나머지는 정상 |

```sql
-- Find only the values that fail to convert
SELECT price, SAFE_CAST(price AS FLOAT64) AS price_num
FROM olist.raw_items
WHERE SAFE_CAST(price AS FLOAT64) IS NULL
  AND price IS NOT NULL;
```

- 정리 순서: 이상한 값 확인(`'1,200'`, `'R$ 39.9'`, `''`) → `REPLACE`로 기호 제거 → `SAFE_CAST`로 다시 변환.
- ⚠️ CSV 자동 감지는 우편번호 `01310`을 정수 `1310`으로 바꾼다. 복구: `LPAD(CAST(zip AS STRING), 5, '0')`.

🎤 **면접 한 줄:** "원본 데이터는 SAFE_CAST로 변환하고, NULL이 된 행을 따로 모아 원인을 확인한 뒤 정제 규칙을 정합니다."

---

## 🟧 PART 2. 문자열 함수

💡 **쉽게 말해:** `'sao paulo'`와 `'SAO PAULO'`를 컴퓨터는 **다른 도시로 센다**. 묶기 전에 글자부터 통일한다.

| 함수 | 하는 일 | 예시 → 결과 |
|---|---|---|
| CONCAT | 붙이기 | `CONCAT('sao paulo', ', ', 'SP')` → sao paulo, SP |
| SPLIT | 배열로 나누기 | `SPLIT('health_beauty', '_')` → [health, beauty] |
| REPLACE | 단어 바꾸기 | `REPLACE('credit_card', '_', ' ')` → credit card |
| TRIM | 양 끝 자르기 | `TRIM(' sao paulo ')` → sao paulo |
| UPPER / LOWER | 대소문자 통일 | `UPPER('delivered')` → DELIVERED |
| SUBSTR | 위치로 자르기(1부터) | `SUBSTR('2026-12-23', 1, 7)` → 2026-12 |
| LPAD | 왼쪽 채우기 | `LPAD('1310', 5, '0')` → 01310 |
| CONTAINS_SUBSTR | 포함 여부(대소문자 무시) | `CONTAINS_SUBSTR('Sao Paulo', 'sao')` → TRUE |

```sql
-- Nested functions run from the inside out: TRIM, then UPPER
SELECT
  UPPER(TRIM(customer_city)) AS city,
  COUNT(*) AS customer_cnt
FROM olist.customers
GROUP BY city;
```

| 함정 | 해결 |
|---|---|
| CONCAT에 NULL이 하나라도 있으면 결과도 NULL | `IFNULL(x, '')`로 먼저 채우기 |
| `[OFFSET(1)]`은 값이 없으면 에러 | `[SAFE_OFFSET(1)]` → NULL |
| `TRIM('olist_orders_dataset', '_dataset')` → `olist_order` (문자 하나하나를 지움) | `REPLACE(x, '_dataset', '')` |

🎤 **면접 한 줄:** "문자열 컬럼으로 집계할 때는 고유값을 먼저 확인하고, TRIM과 UPPER로 표기를 통일한 뒤 묶습니다."

---

## 🟨 PART 3. 조건문과 NULL

💡 **쉽게 말해:** 만약 = **WHEN**, ~라고 부르자 = **THEN**, 다 아니면 = **ELSE**, 끝 = **END**. 결과가 둘이면 `IF`, 셋 이상이면 `CASE WHEN`.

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

- ⚠️ `>= 100`을 `>= 200`보다 먼저 쓰면 239.9도 첫 조건에 걸린다. **순서가 결과를 바꾼다.**
- ⚠️ `LIKE '%art%'`는 p**art**y_supplies도 잡는다 → `IN (...)`으로 정확히 지정.
- ⚠️ ELSE가 없으면 나머지는 NULL. 반대로 NULL 점수는 ELSE로 들어가므로 `IS NULL` 조건을 맨 위에 둔다.

| 함수 | 하는 일 |
|---|---|
| `IFNULL(a, b)` | a가 NULL이면 b |
| `COALESCE(a, b, c)` | 처음으로 NULL이 아닌 값 |
| `NULLIF(a, b)` | a와 b가 같으면 NULL |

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

| 결제 수단 | 건수 | 비중 |
|---|---|---|
| card | 78,324 | 75.4% |
| boleto (무통장 입금형) | 19,784 | 19.0% |
| voucher | 5,775 | 5.6% |
| other | 3 | 0.0% |

🎤 **면접 한 줄:** "CASE WHEN으로 세그먼트를 나눈 뒤 GROUP BY로 비교합니다. 구체적인 조건부터 쓰고, ELSE에 무엇이 들어갔는지 확인합니다."

---

## 🟩 PART 4. JOIN

💡 **쉽게 말해:** 공통 컬럼(key)을 기준으로 **오른쪽에 컬럼을 붙이는 것**. 보통 FK → PK를 따라간다.

| 종류 | 남는 행 | 언제 |
|---|---|---|
| **LEFT JOIN** ⭐ | 왼쪽 전체 + 짝(없으면 NULL) | 실무 기본 |
| **INNER JOIN** (= JOIN) | 양쪽에 모두 있는 것 | 리뷰 있는 주문만 |
| RIGHT JOIN | 오른쪽 전체 + 짝 | LEFT로 바꿔 쓰는 편 |
| FULL JOIN | 양쪽 전체 | 누락 점검 |
| CROSS JOIN | 모든 조합 (ON 없음) | 날짜 × 지역 빈 틀, 큰 테이블 금지 |

```mermaid
flowchart LR
  A["1️⃣ 테이블 확인"] --> B["2️⃣ 기준 테이블<br/>= LEFT"] --> C["3️⃣ key 찾기<br/>= ON"] --> D["4️⃣ 결과 예상"] --> E["5️⃣ 작성·검증<br/>COUNT(*) 비교"]
  E -. "행 수가 다르면" .-> C
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style E fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
```

### 패턴 ① 짝이 없는 행 — 리뷰 없는 주문 768건 / 99,441건
```sql
SELECT COUNT(*) AS no_review_cnt
FROM olist.orders AS o
LEFT JOIN olist.order_reviews AS r
  ON o.order_id = r.order_id
WHERE r.order_id IS NULL;
```

### 패턴 ② 지역별 주문 수 — SP 41,746 (약 42%) · RJ 12,852 · MG 11,635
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

### 패턴 ③ 테이블 3개 — 카테고리별 매출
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

### 🚨 꼭 확인할 두 가지
| 문제 | 왜 | 해결 |
|---|---|---|
| **합계가 부풀려진다** | 상품 2개 × 결제 2번 = 4행 → 결제액 150이 300으로 | 주문별로 먼저 집계하고 JOIN, 전후 `COUNT(*)` 비교 |
| **LEFT가 INNER처럼 변한다** | `WHERE r.review_score = 5`가 NULL 행을 지운다 | 조건을 `ON ... AND r.review_score = 5`로 |

🎤 **면접 한 줄:** "JOIN 전에 grain과 관계를 확인하고 전후 행 수를 비교합니다. 1:N이 겹치면 먼저 집계한 뒤 연결합니다."

---

## 🟦 PART 5. 그로스 분석으로 연결 (강의 밖 응용)

### ① 지역별 주문 수 · 결제액 · AOV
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

### ② 재구매율 (배송 완료 주문 기준)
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

⚠️ Olist의 `customer_id`는 **주문마다 새로 발급**된다. 사람을 구분하는 키는 `customer_unique_id`다.

> 🧪 **검증 범위:** PART 5 쿼리와 JOIN 함정 두 가지는 작은 가상 데이터(주문 4건)로 DuckDB에서 로직만 확인했다. 실제 Olist 데이터로는 아직 실행하지 않았다. 본문의 건수는 강의자료의 값이다.

| 그로스 질문 | 오늘 문법 | 실험 아이디어 → KPI |
|---|---|---|
| 어느 지역의 AOV가 높나? | orders + customers + payments | 지역별 무료배송 기준 → AOV |
| 리뷰를 안 남긴 주문은? | LEFT JOIN + IS NULL | 리뷰 요청 메시지 → 리뷰 작성률 |
| 배송비가 부담인가? | CASE WHEN 배송비 등급 | 무료배송 쿠폰 → 재구매율 |

---

## 🏃 다음 할 일

- [ ] Olist CSV를 BigQuery에 업로드하고 우편번호 타입 확인
- [ ] 768건 · 41,746건 재현하기
- [ ] PART 5 쿼리를 실제 데이터로 실행하고 JOIN 전후 행 수 기록

---

## 🃏 셀프 테스트 카드

| 질문 | 답 |
|---|---|
| CAST와 SAFE_CAST의 차이? | 에러로 멈춤 vs 그 값만 NULL |
| 빈 문자열과 NULL의 차이? | 값이 있음(길이 0) vs 값이 없음 |
| CASE WHEN 조건 순서는? | 좁고 구체적인 것부터 |
| 리뷰 없는 주문 찾기? | LEFT JOIN + `IS NULL` |
| LEFT JOIN인데 행이 사라졌다면? | 오른쪽 조건을 WHERE에 썼다 → ON으로 |
| items와 payments를 함께 JOIN해 SUM하면? | 행이 늘어 합계가 부풀려진다 |
