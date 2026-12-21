[English](2026-12-21-bigquery-sql-basics.md) | **한국어**

# 🗄️ BigQuery SQL 기초 — 그로스 분석가 관점 복습 노트 (2026.12.21 · ☁️ 흐림)

> **한 줄 요약:** SQL은 "회사 데이터에게 질문하는 언어"다. 그로스 분석가는 **지표를 내 손으로 뽑고, 그 숫자가 맞는지 스스로 검증**할 수 있어야 한다. 오늘은 그 첫 단계 — **한 테이블에서 거르고(WHERE) · 고르고(SELECT) · 묶는(GROUP BY)** 법.

## 🧭 오늘의 흐름 — 이 한 줄만 외우자

**어디에 있나 → 무엇이 있나 → 얼마짜리인가 → 거르고 고르고 묶는다**

| 순서 | 파트 | 한 단어 | 핵심 키워드 |
|---|---|---|---|
| 🟥 1 | 왜 SQL인가 | **목적** | 추출 · 지표 · 의미, 나만의 Cheat Sheet |
| 🟧 2 | DB 기초 | **어디에** | OLTP vs OLAP, DW, 테이블, PK·FK, ERD, 스키마 |
| 🟨 3 | BigQuery | **얼마짜리** | 서버리스, 열 단위 저장, **스캔 용량 = 비용** |
| 🟩 4 | SQL 기초 문법 | **거르고·고르고·묶고** | FROM→WHERE→SELECT, GROUP BY, HAVING, ORDER BY |
| 🟦 5 | 그로스 연결 | **지표로** | 매출·주문·고객 수·AOV·재구매율을 SQL로 |

```mermaid
flowchart LR
  A["1️⃣ 목적<br/>무엇을 알고 싶나"] --> B["2️⃣ 어디에<br/>ERD·스키마"] --> C["3️⃣ 얼마짜리<br/>예상 스캔 용량"] --> D["4️⃣ 쿼리<br/>WHERE·SELECT·GROUP BY"] --> E["5️⃣ 검증<br/>숫자가 말이 되나"]
  E -. "이상하면<br/>다시 정의" .-> A
  style A fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style C fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style D fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style E fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

👉 점선 화살표: 쿼리 결과가 이상하면 **문법이 아니라 질문(지표 정의)부터 다시** 본다.

> 🎨 색 규칙은 지난 노트와 같다 — 🟨 질문·갈림길 / 🟦 과정 / 🟪 데이터 원본 / 🟩 좋은 결과 / 🟧 핵심 개념 / 🟥 위험·주의

---

## 🎯 그로스 분석 취준생에게 오늘 중요한 것 TOP 7

1. **지표는 대부분 "집계"의 결과다.** 매출 = `SUM`, 주문 수 = `COUNT`, 고객 수 = `COUNT(DISTINCT)`. 그로스 KPI는 거의 전부 GROUP BY로 만든다.
2. **주문 수 ≠ 고객 수.** `COUNT(order_id)`와 `COUNT(DISTINCT user_id)`를 헷갈리면 재구매율·ARPU가 통째로 틀린다. 면접 단골.
3. **WHERE는 묶기 전, HAVING은 묶은 후.** "1만 원 넘는 주문만"은 WHERE, "주문 3건 넘는 카테고리만"은 HAVING.
4. **BigQuery 비용 = 읽은 열의 용량.** `SELECT *` 금지, `LIMIT`은 비용을 줄이지 않는다. 실무에서 비용 감각은 신뢰의 문제다.
5. **쿼리 전에 ERD·스키마부터.** 어떤 테이블이 있고, 무엇으로 연결되고(PK·FK), 컬럼이 무슨 뜻인지 모르면 숫자가 맞아도 해석이 틀린다.
6. **NULL은 0이 아니다.** 집계 함수는 NULL을 빼고 계산한다 → "쿠폰 사용률" 같은 비율의 분모를 조심.
7. **실행 순서: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT.** WHERE에서 SELECT 별칭을 못 쓰는 이유가 이것.

---

## 🟥 PART 1. 왜 SQL인가 — 그로스 분석가의 "기본 체력"

💡 **쉽게 말해:** 엑셀은 누가 뽑아 준 데이터를 보는 도구, SQL은 **내가 원하는 데이터를 직접 꺼내는** 도구다.

| SQL로 할 일 | 그로스 분석가 버전 질문 |
|---|---|
| 데이터 **추출** | "지난달 신규 가입자의 첫 주문 목록 줘" |
| 핵심 **지표** 계산 | "일자별 매출·주문 수·구매 고객 수는?" |
| **의미** 파악 | "어느 카테고리가 성장을 끌고 있나? 왜?" |

**왜 채용공고에 SQL이 빠지지 않나?**
- 데이터 엔지니어에게 매번 부탁하면 질문 1개에 하루가 걸린다 → **실험 속도 = 성장 속도**.
- 쏘카·당근·컬리·원티드·마이리얼트립처럼 BigQuery를 쓰는 회사가 많고, 공고에 "BigQuery 경험 우대"가 자주 보인다.

### ✍️ 나만의 SQL Cheat Sheet — 오늘부터 채워 갈 표

| 상황 (그로스 질문) | 쿼리 | 생각의 흐름 |
|---|---|---|
| 카테고리별 주문 수 | `GROUP BY` + `COUNT` | 무엇을 기준으로 묶을까? |
| 구매 고객 수 | `COUNT(DISTINCT customer_id)` | 한 고객이 여러 번 샀나? |
| 최근 7일 주문 | `WHERE` 날짜 조건 | 기준일은 언제? 오늘 포함? |
| 주문 많은 국가만 | `HAVING` | 묶은 **다음에** 거른다 |
| 객단가(AOV) | `SUM(매출) / COUNT(DISTINCT 주문)` | 분모가 주문인가 주문 라인인가? |
| 상위 10개 상품 | `ORDER BY … DESC LIMIT 10` | 매출 기준? 수량 기준? |

🎤 **면접 한 줄:** "지표를 요청받으면 먼저 정의(분자·분모·기간)를 확인하고, SQL로 직접 뽑은 뒤 원본 몇 건을 대조해 검증합니다."

---

## 🟧 PART 2. 데이터베이스 기초 — 데이터는 "어디에, 어떻게" 있나

💡 **쉽게 말해:** 쿼리를 잘 쓰는 것보다 **데이터 지도를 먼저 읽는 것**이 중요하다.

### OLTP vs OLAP — 분석가는 OLAP에서 일한다

| | OLTP (거래 처리) | OLAP (분석 처리) |
|---|---|---|
| 목적 | 서비스 운영 (주문·결제·가입) | 분석·리포트·의사결정 |
| 주로 하는 일 | INSERT·UPDATE 한 건씩 | SELECT·집계 대량으로 |
| 한 번에 다루는 양 | 몇 건 | 수백만~수십억 건 |
| 저장 방식 | **행** 단위 | **열** 단위 |
| 예 | MySQL · PostgreSQL · Oracle | **BigQuery** · Redshift · Snowflake |

- OLTP는 **All or Nothing** — 결제는 됐는데 주문이 없는 "반쯤 된 상태"가 없어야 한다(무결성).
- 서비스 DB·앱/웹 로그·API·외부 파일을 한곳에 모은 창고가 **데이터 웨어하우스(DW)**. BigQuery는 OLAP 겸 DW다.

```mermaid
flowchart LR
  S1[("🟪 서비스 DB<br/>OLTP")] --> DW
  S2[("🟪 앱·웹 로그<br/>GA4·Firebase")] --> DW
  S3[("🟪 API·파일")] --> DW
  DW["🟧 데이터 웨어하우스<br/>BigQuery"] --> Q["🟦 SQL 분석"] --> R["🟩 대시보드·지표·실험 결과"]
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

### 테이블 · 행 · 열

| 용어 | 다른 이름 | 뜻 | 그로스 예 |
|---|---|---|---|
| 테이블 | — | 데이터가 저장된 표 | `orders` |
| 행 (Row) | 레코드 | 한 건의 데이터 | 주문 1건 |
| 열 (Column) | 필드·컬럼·변수 | 하나의 속성 | 주문 시각, 금액 |

⚠️ **"이 테이블에서 행 하나는 무엇인가?"(grain)** 를 먼저 묻는 습관. Online Retail II는 행 하나 = **주문 1건이 아니라 주문 속 상품 1줄**이다. 그래서 주문 수는 `COUNT(*)`가 아니라 `COUNT(DISTINCT Invoice)`.

### 관계형 DB(RDBMS)와 키

| 키 | 역할 | 규칙 | 예 |
|---|---|---|---|
| **PK** (기본 키) | 행을 유일하게 구분 | UNIQUE + NOT NULL, 테이블당 하나 | `customers.customer_id` |
| **FK** (외래 키) | 다른 테이블의 PK를 가리킴 | 중복 가능 | `orders.customer_id` |

- 왜 나눠 저장하나? 주문마다 고객 주소를 반복해 적으면, 주소가 바뀔 때 모든 주문을 고쳐야 한다 → 고객 정보는 고객 테이블에 **한 번만**.
- 이름은 PK가 될 수 없다 — 동명이인이 있으니까.

### 관계(Cardinality)와 ERD

| 관계 | 예 | 메모 |
|---|---|---|
| 1 : 1 | 고객 — 고객 상세 | 드묾 |
| **1 : N** | 고객 — 주문 | 가장 흔함. FK는 **N쪽(주문)** 에 |
| N : M | 주문 — 상품 | **중간 테이블**(`order_items`)로 풀어 1:N + N:1로 |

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

- 실무 예: 브라질 이커머스 **Olist** 데이터는 `orders`를 중심으로 `order_items`·`order_payments`·`order_reviews`·`customers`·`products`·`sellers`가 연결된다 → 다음 시간 **JOIN** 연습 재료로 딱.
- **ERD가 없다면?** ① 분석가·DBA에게 "ERD 있나요?" → ② 없으면 테이블을 하나씩 열어 본다 → ③ 문서로 정리. 이때 네 가지 질문:
  - 🟨 어떤 테이블이 있지? / 어떤 컬럼이 있지? / 무엇으로 연결하지? / 각 값은 무슨 뜻이지?

### 스키마 = 테이블의 설계도 (이름 · 유형 · 모드)

| BigQuery 유형 | 뜻 | 그로스 예 | 주의 |
|---|---|---|---|
| INT64 | 정수 | 주문 수, 수량 | |
| FLOAT64 | 실수 | 평점, 비율 | 금액엔 오차 |
| NUMERIC | 정밀한 소수 | **금액** | |
| STRING | 문자열 | ID, 카테고리 | **숫자가 STRING이면 정렬·합계가 이상해짐** |
| BOOL | 참/거짓 | `is_member` | |
| DATE / DATETIME / TIMESTAMP | 날짜·시간 | 주문 일시 | TIMESTAMP는 **UTC** → 한국 일자 집계 시 시간대 주의 |
| ARRAY / STRUCT | 배열·구조체 | GA4 이벤트 로그 | 고급편 |

| 모드 | 뜻 | 예 |
|---|---|---|
| NULLABLE | 비어도 됨 (기본) | 쿠폰 코드, 리뷰 |
| REQUIRED | 반드시 값 | `order_id`, 주문 일시 |
| REPEATED | 한 행에 값 여러 개(배열) | 주문에 담긴 상품 목록 |

🎤 **면접 한 줄:** "쿼리 전에 ERD로 테이블 관계와 grain을 확인하고, 스키마로 컬럼 유형과 NULL 허용 여부를 봅니다. 숫자가 STRING으로 저장됐거나 TIMESTAMP가 UTC면 집계가 틀어지기 때문입니다."

---

## 🟨 PART 3. BigQuery — "얼마짜리 쿼리인가"를 아는 분석가

💡 **쉽게 말해:** BigQuery는 **읽은 만큼 돈을 내는** 서버리스 데이터 창고다. 결과가 10줄이어도 1TB를 읽으면 1TB 값을 낸다.

### 왜 많은 회사가 쓰나
| 장점 | 내용 |
|---|---|
| 쉽다 | 표준 SQL, 브라우저만 있으면 시작 |
| 빠르다 | 열 단위 저장 OLAP → 대량 집계에 강함 |
| 로그 연동 | **GA4(웹)·Firebase(앱)** 이벤트를 바로 내보내기 → 퍼널·리텐션 분석의 원재료 |
| 서버리스 | 서버 준비·운영 부담 없음 |

📌 **그로스 연결:** GA4·Firebase는 "원하는 행동"을 보려면 **이벤트 로깅 설계**가 먼저다. 로그에 없는 행동은 SQL로도 못 뽑는다 → 분석가가 이벤트 설계 회의에 들어가야 하는 이유.

### 비용 구조 (On-demand, US 리전 기준 · 가격은 바뀔 수 있음)

| 항목 | 기준 | 가격 | 무료 |
|---|---|---|---|
| 쿼리(Compute) | **스캔한 데이터 용량** | 1TB당 약 $6.25 | 매월 1TB |
| 저장(Storage) | 보관 용량 | 1GB당 월 약 $0.02 (90일 미수정 시 절반) | 매월 10GB |

- **샌드박스:** 카드 등록 없이 무료 한도로 사용. 단, 테이블 60일 후 자동 삭제·데이터 수정(DML) 제한.
- 감 잡기: 한 행 100B라면 1TB ≈ 100억 행. 1TB 풀스캔 1번 ≈ $6.25, 하루 10번이면 한 달에 상당한 돈.

### 열 단위 저장 → 비용 줄이는 4가지 습관

| 습관 | 이유 |
|---|---|
| ✅ `SELECT *` 대신 필요한 컬럼만 | 고른 열만큼만 읽는다 |
| ✅ 구조 확인은 **미리보기 탭** | 미리보기는 무료 |
| ✅ 실행 전 **예상 처리량** 확인 | 에디터 오른쪽 위 "OO MB 처리됨" |
| ⚠️ `LIMIT`은 비용을 줄이지 않는다 | 보이는 행만 줄일 뿐, 읽는 용량은 그대로 |

👉 중급: 날짜로 나눈 **파티션 테이블**은 `WHERE` 날짜 조건으로 스캔 범위 자체를 줄인다.

### 구조와 시작 방법
- 계층: **프로젝트 > 데이터셋 > 테이블** → `` FROM `프로젝트ID.데이터셋.테이블` ``
- 이름에 하이픈(-)이 있으면 **백틱(`)** 으로 감싼다. 백틱은 작은따옴표(')와 다르다.
- CSV 업로드: 데이터셋 만들기 → 테이블 만들기(소스: 업로드, 로컬 최대 100MB) → 스키마 자동 감지 → **스키마 탭에서 타입 확인** (우편번호 `01234`가 숫자 `1234`로 바뀌는 사고 주의).

🎤 **면접 한 줄:** "BigQuery는 스캔 용량으로 과금되기 때문에 필요한 컬럼만 고르고, 실행 전 예상 처리량을 확인합니다. LIMIT은 비용을 줄이지 않는다는 점도 압니다."

---

## 🟩 PART 4. SQL 기초 문법 — 거르고 · 고르고 · 묶고

💡 **쉽게 말해:** 쓰는 순서는 SELECT가 먼저지만, **생각은 ① 어디서(FROM) → ② 어떤 조건(WHERE) → ③ 무엇을(SELECT)** 순서로.

### 작성 순서 vs 실행 순서

| 작성 순서 | 실행 순서 | 하는 일 |
|---|---|---|
| SELECT | 1. FROM | 어떤 테이블에서 |
| FROM | 2. WHERE | 행 거르기 |
| WHERE | 3. GROUP BY | 묶기 |
| GROUP BY | 4. HAVING | 그룹 거르기 |
| HAVING | 5. SELECT | 열 고르기·별칭 |
| ORDER BY | 6. ORDER BY | 정렬 |
| LIMIT | 7. LIMIT | 행 수 제한 |

⚠️ WHERE에서는 SELECT 별칭을 못 쓴다(아직 안 만들어졌으니까). ORDER BY에서는 쓸 수 있다. BigQuery는 GROUP BY·HAVING에서도 별칭을 허용한다.

### WHERE 연산자 한눈에

| 종류 | 연산자 | 그로스 예 |
|---|---|---|
| 비교 | `=  !=  >  >=  <  <=` | `amount >= 20000` |
| 범위 | `BETWEEN a AND b` | 프로모션 기간 주문 |
| 목록 | `IN (…)` | 실험군 국가만 |
| 패턴 | `LIKE '%버거%'` | 상품명 검색 |
| 빈 값 | `IS NULL / IS NOT NULL` | 쿠폰 미사용 주문 |
| 여러 조건 | `AND / OR / NOT` | 신규 고객 AND 첫 주문 |

- 문자·날짜는 **작은따옴표**. NULL은 `=`로 비교 못 한다 → `IS NULL`.
- ⚠️ `BETWEEN '2026-12-01' AND '2026-12-07'`을 TIMESTAMP에 쓰면 **12월 7일 0시까지만** 포함된다. 날짜 경계는 `< '2026-12-08'`로 쓰는 게 안전.

### SELECT 꿀팁
- `SELECT * EXCEPT(memo)` — 몇 개만 빼고 전부 (BigQuery 전용)
- `AS` 별칭, 공백이 있으면 `` AS `주문 금액` ``
- `#` 또는 `--` 주석으로 **생각의 흐름을 쿼리 안에 남기기**

### 집계 함수 — 지표의 재료

| 함수 | 뜻 | 그로스 지표 |
|---|---|---|
| `SUM` | 합계 | 매출 |
| `COUNT(*)` | 전체 행 수 (NULL 포함) | 주문 라인 수 |
| `COUNT(col)` | NULL 아닌 행 수 | 쿠폰 사용 주문 수 |
| `COUNT(DISTINCT col)` | 고유 값 수 | **구매 고객 수, 주문 수** |
| `COUNTIF(조건)` | 조건이 참인 행 수 | 1만 원 이상 주문 수 |
| `AVG / MAX / MIN` | 평균·최대·최소 | 평균 주문 금액 |
| `STRING_AGG / ARRAY_AGG` | 문자열·배열로 모으기 | 고객별 구매 카테고리 목록 |

### GROUP BY — 같은 값끼리 모아서 계산
- 기준 컬럼은 **SELECT에도, GROUP BY에도** 쓴다. 빠뜨리면 `…neither grouped nor aggregated` 오류.
- 여러 컬럼을 쓰면 **조합별로** 묶인다 (일자 × 카테고리).

### WHERE vs HAVING

```mermaid
flowchart LR
  R[("🟪 원본 행")] --> W["WHERE<br/>행 하나하나 거르기"] --> G["GROUP BY<br/>묶기"] --> H["HAVING<br/>그룹 결과 거르기"] --> O["🟩 결과"]
  W -. "집계 함수 ❌" .-> X["⚠️ WHERE COUNT(...) 불가"]
  classDef raw fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  classDef risk fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  class R raw
  class W,G step
  class H key
  class O good
  class X risk
  linkStyle default stroke:#495057,stroke-width:2px
```

| 거르는 기준 | 쓰는 곳 |
|---|---|
| 원본 컬럼 값 (금액, 날짜, 국가) | **WHERE** |
| 집계 결과 (COUNT, SUM …) | **HAVING** |

- 같은 결과를 **서브쿼리**로도 낼 수 있다: `SELECT * FROM (GROUP BY 결과) WHERE order_cnt > 3`. 중급에서 `WITH` 절로 더 읽기 쉽게 바꾼다.

### ORDER BY · LIMIT · DISTINCT · 세미콜론
- `ORDER BY x DESC` → TOP N, 여러 기준이면 `ORDER BY order_date ASC, amount DESC`
- `SELECT DISTINCT category` → 어떤 값들이 있나 탐색
- `;`로 쿼리를 나누고, 실행할 쿼리만 드래그해서 **Ctrl + Enter**

🎤 **면접 한 줄:** "원본 값으로 거를 땐 WHERE, 집계 결과로 거를 땐 HAVING을 씁니다. 실행 순서가 FROM→WHERE→GROUP BY→HAVING→SELECT라서 WHERE에는 집계 함수와 SELECT 별칭을 쓸 수 없습니다."

---

## 🟦 PART 5. 그로스 분석으로 연결하기 — 오늘 문법만으로 뽑는 KPI

💡 **쉽게 말해:** JOIN 없이 **한 테이블만으로도** 그로스 대시보드의 절반은 만든다.

아래는 내 **12월 14일 Online Retail II** 데이터를 BigQuery에 올렸다고 가정한 연습 쿼리다.
(테이블: `my-project.retail.transactions`, 컬럼: `Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer_ID, Country` · 행 하나 = 주문 속 상품 1줄)

### ① 월별 핵심 지표 — 매출 · 주문 수 · 구매 고객 수 · AOV
```sql
SELECT
  FORMAT_DATE('%Y-%m', DATE(InvoiceDate))        AS month,
  ROUND(SUM(Quantity * Price), 0)                AS revenue,
  COUNT(DISTINCT Invoice)                        AS orders,      -- 행 수가 아니라 주문 수
  COUNT(DISTINCT Customer_ID)                    AS customers,   -- 주문 수 ≠ 고객 수
  ROUND(SUM(Quantity * Price) / COUNT(DISTINCT Invoice), 1) AS aov
FROM `my-project.retail.transactions`
WHERE NOT STARTS_WITH(Invoice, 'C')   -- 취소 거래 제외
  AND Quantity > 0 AND Price > 0
  AND Customer_ID IS NOT NULL         -- 고객 단위 지표라 비회원 제외
GROUP BY month
ORDER BY month;
```
> `FORMAT_DATE`, `STARTS_WITH`는 다음 시간(변환)의 맛보기. 핵심은 **분모를 무엇으로 두느냐**.

### ② 국가별 매출 TOP 10 (주문 100건 이상 국가만)
```sql
SELECT
  Country,
  ROUND(SUM(Quantity * Price), 0) AS revenue,
  COUNT(DISTINCT Invoice)         AS orders
FROM `my-project.retail.transactions`
WHERE Quantity > 0 AND Price > 0
GROUP BY Country
HAVING orders >= 100                -- 묶은 다음에 거른다
ORDER BY revenue DESC
LIMIT 10;
```

### ③ 재구매 고객 수 — 2번 이상 주문한 고객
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
👉 재구매율 = ③ ÷ 전체 구매 고객 수. 분모를 "가입자"로 두느냐 "구매자"로 두느냐에 따라 숫자가 완전히 달라진다 → **지표 정의를 먼저 합의**.

### ④ 데이터 품질 점검 — 분석 전에 꼭
```sql
SELECT
  COUNT(*)                                   AS line_rows,
  COUNT(DISTINCT Invoice)                    AS invoices,
  COUNTIF(Customer_ID IS NULL)               AS no_customer_rows,   -- 비회원 비중
  COUNTIF(STARTS_WITH(Invoice, 'C'))         AS cancel_rows,         -- 취소
  COUNTIF(Price <= 0)                        AS zero_price_rows
FROM `my-project.retail.transactions`;
```
📌 12월 14일 EDA에서 pandas로 확인했던 것: 전체 1,067,371행 중 **Customer ID 결측 243,007행(약 23%)**. SQL로도 같은 숫자가 나오는지 맞춰 보는 것이 **검증**이다.

> ✅ **실제로 돌려 봤다 (2026-12-21):** 위 쿼리 4개를 BigQuery 문법 검사기(sqlglot)로 확인하고, 같은 데이터에 DuckDB로 옮겨 실행했다.
>
> | 쿼리 | 결과 |
> |---|---|
> | ① 월별 지표 | 25개월 · 예) 2009-12 매출 £686,654 · 주문 1,512 · 고객 955 · AOV £454.1 |
> | ② 국가 TOP 10 | 주문 100건 이상 국가는 **8개**뿐 (1위 영국 £17.9M) |
> | ③ 재구매 고객 | **4,255명** |
> | ④ 품질 점검 | 1,067,371행 · 송장 53,628 · 고객 결측 **243,007** · 취소 19,494 · 가격 0 이하 6,207 → pandas 결과와 일치 ✅ |

### 그로스 질문 → SQL 문법 매핑

| 그로스 질문 | 오늘 문법 | 다음에 필요한 것 |
|---|---|---|
| 일·주·월별 매출 추이는? | GROUP BY + SUM | 날짜 함수 |
| 신규 vs 기존 고객 매출? | GROUP BY + HAVING | 첫 구매일(MIN) + **JOIN** |
| 코호트 리텐션은? | COUNT(DISTINCT) | WITH · JOIN · 날짜 차이 |
| RFM 세분화? | MAX(날짜)·COUNT·SUM by 고객 | CASE WHEN · 윈도 함수 |
| 퍼널 전환율? | COUNTIF by 이벤트 | GA4 이벤트 테이블 · UNNEST |
| A/B 테스트 결과? | GROUP BY 실험군 + AVG | 통계 검정(파이썬) |

🎤 **면접 한 줄:** "한 테이블에서도 월별 매출·주문 수·고객 수·AOV는 GROUP BY와 COUNT(DISTINCT)로 뽑을 수 있습니다. 다만 grain을 확인해 주문 수를 행 수로 세지 않도록 주의합니다."

---

## 🏃 다음에 직접 해 볼 것 (포트폴리오용)

| 할 일 | 결과물 |
|---|---|
| BigQuery 샌드박스에 Online Retail II 업로드 (100MB 넘으면 시트를 나눠 CSV로) | 스키마 캡처 |
| PART 5의 ①~④ 쿼리 실행 → pandas 결과와 숫자 대조 | "SQL vs pandas 검증표" |
| 쿼리마다 예상 처리량 기록 | 비용 감각 증명 |
| Cheat Sheet 표를 매 수업마다 한 줄씩 추가 | 나만의 SQL 노트 |

---

## 🃏 셀프 테스트 카드 (오른쪽 칸 가리고 풀기)

| 질문 | 정답 |
|---|---|
| 분석가가 주로 쓰는 DB 유형은? | OLAP (BigQuery·Redshift·Snowflake) |
| OLTP의 최우선 가치는? | 무결성 (All or Nothing) |
| PK의 두 조건은? | UNIQUE + NOT NULL |
| FK는 1:N 관계에서 어느 쪽에? | N쪽 (주문 테이블) |
| N:M 관계는 어떻게 푸나? | 중간 테이블 (order_items) |
| 스키마의 세 요소는? | 이름 · 유형 · 모드 |
| BigQuery 쿼리 비용 기준은? | 스캔한(읽은) 데이터 용량 |
| LIMIT 10을 붙이면 비용이 줄까? | 아니다. 읽는 용량은 그대로 |
| 구매 고객 수를 세는 함수는? | COUNT(DISTINCT customer_id) |
| 집계 결과로 거를 때 쓰는 절은? | HAVING |
| WHERE에서 SELECT 별칭을 못 쓰는 이유는? | WHERE가 SELECT보다 먼저 실행 |
| NULL을 찾는 조건은? | IS NULL (= NULL 아님) |
| 하이픈 들어간 테이블 이름은? | 백틱(`)으로 감싼다 |
| Online Retail II에서 주문 수는? | COUNT(DISTINCT Invoice) — 행 = 상품 1줄 |

---

## 🧰 SQL 치트시트

```sql
-- 0. 구조 확인은 미리보기 탭 (무료). SELECT * 는 피하기

-- 1. 거르고 고르기
SELECT order_id, amount AS 결제금액
FROM `project.dataset.orders`
WHERE amount >= 20000
  AND category IN ('치킨', '피자')
  AND coupon_code IS NULL
LIMIT 100;

-- 2. 묶어서 지표 만들기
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

-- 3. 값 종류 탐색
SELECT DISTINCT category FROM `project.dataset.orders`;
```
