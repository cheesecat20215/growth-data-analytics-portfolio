[English](2026-12-09-ml-techniques.md) | **한국어**

# 📘 심층분석을 위한 통계·머신러닝 기법 — 복습 노트 (2026.12.09)

> **한 줄 요약:** 데이터에서 **규칙(모델)을 배우고**, 그 규칙이 **처음 보는 데이터에서도 믿을 만한지 검증**하는 날.

## 🧭 오늘의 흐름 — 이 한 줄만 외우자

**정하고 → 나누고 → 숫자 맞히고 → 범주 맞혀 채점하고 → 처음 보는 데이터로 검증한다**

| 순서 | 파트 | 한 단어 | 핵심 키워드 |
|---|---|---|---|
| 🟥 1 | 모델링과 변수 | **정하고** | X(독립변수)·y(종속변수), 클래스 불균형, SMOTE |
| 🟧 2 | 머신러닝 이해 | **나누고** | 지도(회귀·분류) vs 비지도(군집·연관), K-means, 지지도·신뢰도·향상도 |
| 🟨 3 | 회귀 모델 | **숫자 맞히고** | 선형회귀, 최소자승법(OLS), MAE·MSE·RMSE |
| 🟩 4 | 분류 모델과 평가 | **범주 맞혀 채점** | 로지스틱, 의사결정나무, 앙상블, KNN, SVM, 혼동행렬, ROC·AUC |
| 🟦 5 | 과적합과 검증 | **검증한다** | 과대·과소적합, Train/Valid/Test, 층화추출, K-Fold |

```mermaid
flowchart LR
  A["1️⃣ 정하고<br/>X·y 나누기"] --> B["2️⃣ 나누고<br/>지도 vs 비지도"] --> C["3️⃣ 숫자 맞히고<br/>회귀·RMSE"] --> D["4️⃣ 범주 맞혀 채점<br/>분류·혼동행렬·AUC"] --> E["5️⃣ 검증한다<br/>Test 봉인·K-Fold"]
  style A fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style C fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style D fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style E fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

### 🎨 색 규칙 — 모든 노트에서 같은 뜻으로 씁니다

💡 **쉽게 말해:** 색을 **신호등처럼 정해진 뜻으로만** 쓰면, 글을 읽기 전에 색만 봐도 "아, 이건 주의할 것"이 먼저 떠오른다.

| 색 | 뜻 | 예시 |
|---|---|---|
| 🟨 노랑 | **질문·갈림길** (여기서 판단) | "정답 y가 있나?" |
| 🟦 하늘 | **과정·단계**, 지도학습 | K-means ①②③ |
| 🟪 보라 | **비지도학습**, 데이터 원본 | 군집, 연관, 원본 데이터 |
| 🟩 초록 | **좋은 결과·정답** ✅ | 유지 고객, 적정적합, 최종 예측 |
| 🟧 주황 | **핵심 개념·꼭 기억** | 정밀도, 부스팅 |
| 🟥 빨강 | **위험·주의·놓치면 안 되는 것** | 이탈, 재현율(FN), Test 봉인, 과대적합 |

🌈 **PART 번호 색**은 무지개 순서(🟥1 🟧2 🟨3 🟩4 🟦5)라서 "몇 번째 파트였지?"를 색으로 떠올릴 수 있다.

> 📚 근거: 학습 자료의 색은 **중요한 곳을 가리키는 신호**로, **일관되게** 쓸 때 주의·기억에 도움이 되고, 노랑·주황처럼 밝고 채도 높은 색은 학습 동기와 기억에 긍정적이라는 연구가 있다. 반대로 뜻 없이 장식으로만 쓴 색은 오히려 주의를 흐트러뜨린다. ([Frontiers in Psychology 2024](https://frontiersin.org/articles/10.3389/fpsyg.2024.1393113/full), [Color education, Heliyon 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9674548/))

---

## 🔥 시험·면접 전에 이것만은 꼭 — TOP 7

1. **y의 형태가 문제를 정한다.** 숫자 → **회귀**, 범주 → **분류**, y 없음 → **비지도학습**
2. **불균형 데이터에서 정확도(Accuracy)는 함정.** 사기 5% 데이터에서 "전부 정상"이라고만 해도 정확도 95%, 재현율 0%.
3. **정밀도 = 내가 "이탈"이라고 한 것 중 진짜 이탈 / 재현율 = 진짜 이탈 중 내가 잡아낸 것**
4. **AUC는 0.5(찍기) ~ 1.0(완벽).** 임계값과 상관없이 모델의 구분 능력을 비교한다.
5. **배깅 = 병렬, 분산↓ (랜덤포레스트) / 부스팅 = 순차, 편향↓ (XGBoost)**
6. **Train 점수는 높은데 Test 점수가 뚝 떨어지면 과대적합.** Test 데이터는 마지막까지 봉인.
7. **K-Fold 교차검증 = 검증 폴드를 바꿔 가며 K번 평가하고 평균.** 분류는 **Stratified K-Fold**.

---

## 🟥 PART 1. 모델링과 변수 — 무엇으로(X) 무엇을(y) 예측할까

💡 **쉽게 말해:** 과거 데이터에서 "이런 고객은 이렇게 되더라"는 규칙을 함수로 만들고, 새 고객에게 적용해 결과를 미리 짐작하는 것.

### 모델링 = y = f(X)
- **학습(Training):** 과거 데이터의 X와 정답 y를 함께 보며 규칙을 찾는다.
- **예측(Prediction):** 찾은 규칙에 새 X를 넣어 모르는 y를 추정한다(ŷ).
- 모델은 **완벽한 정답이 아니라 '쓸 만한 추정'** 을 만드는 도구.

| 구분 | 독립변수 X | 종속변수 y |
|---|---|---|
| 역할 | 결과에 영향을 주는 **원인 쪽** | 예측하고 싶은 **결과 쪽** |
| 개수 | 하나 또는 여러 개 | 보통 하나 |
| 다른 이름 | 설명변수, 입력변수, 예측변수, **특성(feature)** | 반응변수, 목표변수(**target**), 레이블 |

👉 같은 표라도 **"무엇을 예측할지"에 따라 y가 바뀐다.**

### 클래스 불균형 (Class Imbalance)
분류 문제에서 y의 한쪽 클래스가 크게 많은 상태. 예: 카드 사기, 고객 이탈, 질병 진단, 불량품 검출

| 방법 | 방식 | 주의 |
|---|---|---|
| 언더샘플링 | 많은 클래스를 **줄여서** 맞춤 | 정보 손실 |
| 오버샘플링 | 적은 클래스를 **복제해서** 늘림 | 과적합 |
| SMOTE | 소수 데이터 **사이에 새 샘플을 합성** | 오버샘플링의 한 종류 |
| + 평가지표 바꾸기 | 정확도 대신 Precision·Recall·F1·AUC | |

🎤 **면접 한 줄:** "이탈처럼 소수 클래스를 맞히는 문제는 정확도만 보지 않고 재현율·F1·AUC로 평가하고, 필요하면 SMOTE나 가중치로 불균형을 보정합니다."

---

## 🟧 PART 2. 머신러닝 이해하기 — 정답(y)이 있으면 지도, 없으면 비지도

💡 **쉽게 말해:** 사람이 규칙을 일일이 짜는 대신, 데이터와 정답을 보여주고 **규칙을 스스로 찾게** 하는 것.

| | 지도학습 Supervised | 비지도학습 Unsupervised |
|---|---|---|
| 정답 y | **있음** | **없음** |
| 목적 | X로 y 예측 | 숨은 패턴·그룹·관계 발견 |
| 유형 | 회귀(연속형 y) · 분류(범주형 y) | 군집 · 연관 · 차원축소 |
| 대표 기법 | 선형·로지스틱 회귀, 의사결정나무, 랜덤포레스트, XGBoost, KNN, SVM | K-means, 계층적 군집, DBSCAN, Apriori, PCA |
| 그로스 예시 | 이탈 예측, 매출 예측 | **고객 세분화**, **장바구니 분석** |

🧠 **기억법:** 회귀 = "**얼마나** 될까?" / 분류 = "**어느 쪽**일까?" / 군집 = "**어떻게 묶일까?**"

📊 **그림으로 보기 — 머신러닝 문제 고르는 법**

```mermaid
flowchart TD
  Q{"정답 y가 있나?"} -->|있음| S["지도학습"]
  Q -->|없음| U["비지도학습"]
  S --> Q2{"y가 숫자? 범주?"}
  Q2 -->|숫자| R["회귀<br/>매출·집값 예측"]
  Q2 -->|범주| C["분류<br/>이탈·스팸 여부"]
  U --> CL["군집<br/>고객 세분화"]
  U --> AS["연관<br/>장바구니 분석"]
  U --> DR["차원축소<br/>PCA"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef sup fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef unsup fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  class Q,Q2 q
  class S,R,C sup
  class U,CL,AS,DR unsup
  linkStyle default stroke:#495057,stroke-width:2px
```

### 군집분석 ① K-means (비계층적)
1. 중심 K개를 찍는다 → 2. 각 점을 가장 가까운 중심에 배정 → 3. 중심을 군집 평균으로 이동 → 4. 배정이 안 바뀔 때까지 반복
- **K는 미리 정해야 한다** → 엘보우 기법·**실루엣 계수**로 선택
- 이상치에 민감, 처음 찍은 중심에 따라 결과가 달라질 수 있음

```mermaid
flowchart LR
  A["① 중심 K개<br/>무작위로 찍기"] --> B["② 각 점을<br/>가까운 중심에 배정"] --> C["③ 중심을<br/>군집 평균으로 이동"] --> D{"배정이<br/>바뀌었나?"}
  D -->|예| B
  D -->|아니오| E["✅ 군집 완성"]
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class A,B,C step
  class D q
  class E good
  linkStyle default stroke:#495057,stroke-width:2px
```

### 군집분석 ② 계층적 군집
- 모든 점을 각자 군집으로 시작 → **가장 가까운 두 군집을 하나씩 합침** → **덴드로그램**(나무 그림)
- 원하는 높이에서 자르면 군집 수가 정해짐
- 연결 방법: 최단·최장·평균 연결, **와드 연결**(합쳤을 때 분산 증가가 최소)

### 군집분석 ③ DBSCAN
- **밀도** 기반: 빽빽한 곳은 군집, 밀도가 낮은 점은 **노이즈(이상치)** 로 분류
- 예: 반도체 칩 표면 분석에서 불량 위치(튀는 값) 찾기

### 연관분석 (장바구니 분석) — 예: 거래 5건, {빵} → {우유}

📊 **그림으로 보기 — 장바구니 5개**

| 거래 | 🍞 빵 | 🥛 우유 | 그 밖에 |
|---|:---:|:---:|---|
| 1 | ✅ | ✅ | |
| 2 | ✅ | ✅ | 계란 |
| 3 | ✅ | ✅ | 버터 |
| 4 | ✅ | | 잼 |
| 5 | | | 콜라·과자 |
| **개수** | **4** | **3** (모두 빵과 함께) | |

| 지표 | 뜻 | 계산 |
|---|---|---|
| **지지도** Support | 전체 거래 중 둘을 함께 산 비율 | P(빵∩우유) = 3/5 = **0.60** |
| **신뢰도** Confidence | 빵을 산 거래 중 우유도 산 비율 | P(우유\|빵) = 3/4 = **0.75** |
| **향상도** Lift | 우연보다 얼마나 자주 함께 사나 | 0.75 / P(우유) 0.60 = **1.25** |

- **향상도 > 1 → 양의 연관** (우연보다 자주 함께 산다), = 1 → 무관, < 1 → 음의 연관
- **Apriori:** 최소 지지도 이상인 조합만 남기며 규칙을 찾는 대표 알고리즘

🎤 **면접 한 줄:** "정답이 없는 고객 데이터는 K-means로 세분화하고, 실루엣 계수로 군집 수를 정했습니다. 교차판매는 향상도가 1보다 큰 연관규칙을 근거로 제안합니다."

---

## 🟨 PART 3. 회귀 모델 — 숫자를 맞히는 직선 긋기

💡 **쉽게 말해:** 점들 사이로 가장 잘 맞는 직선을 긋고, 그 직선이 **얼마나 틀렸는지** 재는 것.

### 회귀 종류
| 종류 | 식 | 특징 |
|---|---|---|
| 단순선형회귀 | y = β0 + β1x | 독립변수 1개, 직선 |
| 다중선형회귀 | y = β0 + β1x1 + … + βpxp | 독립변수 여러 개 |
| 다항회귀 | y = β0 + β1x + β2x² | 곡선 관계 |

- **β0 절편:** x가 0일 때 y / **β1 기울기(회귀계수):** x가 1 늘 때 y가 변하는 양 / **ε 오차:** 직선이 설명 못 하는 부분

### 선형회귀 4가지 가정 — "선독등정"
**선**형성(X와 y가 직선 관계) · **독**립성(오차끼리 독립) · **등**분산성(오차 분산 일정) · **정**규성(오차가 정규분포)

### 최소자승법 (OLS)
**잔차(e = y − ŷ)를 제곱해서 모두 더한 값이 가장 작은 직선**을 고른다.
- 제곱하는 이유: +/− 부호를 없애고, 큰 오차에 더 큰 벌점

### 회귀 평가지표 — 모두 **작을수록 좋다**
예) 실제 7·5·10·6, 예측 5·6·7·8 → 오차 +2·−1·+3·−2

| 지표 | 계산 | 특징 | 예시 값 |
|---|---|---|---|
| **MAE** | 평균 \|y − ŷ\| | 이상치에 덜 민감 | 2.0 |
| **MSE** | 평균 (y − ŷ)² | 큰 오차에 큰 벌점 | 4.5 |
| **RMSE** | √MSE | **원래 단위로 해석** | 2.12 |
| R² | 모델이 설명하는 분산 비율 | 1에 가까울수록 좋음 | |

### 규제 회귀 (Ridge · Lasso · ElasticNet)
계수가 너무 커지지 않게 **벌점**을 줘서 과대적합을 막는 회귀.
- **Ridge(L2):** 계수를 0 가까이 줄임 / **Lasso(L1):** 필요 없는 변수의 계수를 **0으로** 만들어 변수 선택 효과 / **ElasticNet:** 둘을 섞음

🎤 **면접 한 줄:** "회귀 모델은 RMSE로 원래 단위의 오차 크기를 보고, 변수가 많아 과대적합이 의심되면 Lasso로 중요 변수만 남깁니다."

---

## 🟩 PART 4. 분류 모델과 평가 — 범주를 맞히고 채점하기

💡 **쉽게 말해:** "이 고객은 이탈할까, 남을까?"를 맞히는 여러 방법과, 그 답안지를 채점하는 방법.

### 분류 모델 한눈에

| 모델 | 핵심 아이디어 | 장점 | 주의 |
|---|---|---|---|
| **로지스틱 회귀** | 선형식 → **시그모이드** → 0~1 **확률**, 보통 0.5 이상이면 1 | 해석 쉬움, 임계값 조절 가능 | 이름은 회귀지만 **분류** 모델 |
| **의사결정나무** | 질문(조건)으로 둘씩 나눔 | 해석 쉬움, 스케일링 불필요 | 과대적합 쉬움 → **가지치기** |
| **랜덤포레스트** (배깅) | 복원추출 표본으로 나무 여러 개 병렬 학습 → 투표 | 안정적, 과대적합에 강함 | 해석이 나무 하나보다 어려움 |
| **XGBoost** (부스팅) | 앞 모델이 틀린 데이터에 가중치 → 순차 보완 | 정확도 높음, 캐글 단골 | 규제·조기종료 필요 |
| **KNN** | 가장 가까운 K개 이웃의 다수결 | 단순, 학습 단계 없음 | **스케일링 필수**, 데이터 많으면 느림 |
| **SVM** | 두 클래스 사이 **마진(여백)이 가장 넓은** 경계선 | 고차원에 강함 | 경계를 정하는 점 = **서포트 벡터** |

### 📊 의사결정나무 예시 (은행 이탈 · 설명용 수치)

```mermaid
flowchart TD
  R{"뿌리 마디<br/>활동회원인가?"} -->|예| A{"나이 ≥ 45?"}
  R -->|아니오| B{"상품 수 ≥ 3?"}
  A -->|예| L1["🍂 이탈 61%"]
  A -->|아니오| L2["🌳 유지 88%"]
  B -->|예| L3["🍂 이탈 83%"]
  B -->|아니오| L4["🌳 유지 64%"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef churn fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  classDef stay fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class R,A,B q
  class L1,L3 churn
  class L2,L4 stay
  linkStyle default stroke:#495057,stroke-width:2px
```

### 의사결정나무 — 어떤 질문으로 나눌까? (지니 지수)
**Gini = 1 − Σpᵢ²** → 0이면 순수(한 클래스뿐), 0.5면 가장 불순(반반)

| 마디 상태 | 그림 (🔴 이탈 · 🔵 유지) | 지니 | 판정 |
|---|---|:---:|---|
| 반반 | 🔴🔴🔴🔴🔴🔵🔵🔵🔵🔵 | 0.5 | 가장 불순 |
| 8 : 2 | 🔴🔴🔴🔴🔴🔴🔴🔴🔵🔵 | 0.32 | 중간 |
| 한쪽뿐 | 🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴 | **0** | 순수 ✅ |

- 나눈 뒤 자식 마디가 **순수해질수록 좋은 질문**

### 앙상블 — 여러 모델의 지혜를 모은다

| | 보팅 Voting | 배깅 Bagging | 부스팅 Boosting |
|---|---|---|---|
| 모델 구성 | **다른** 알고리즘 | **같은** 알고리즘 여러 개 | **같은** 알고리즘 여러 개 |
| 학습 방식 | 각자 학습 → 투표 | **병렬**, 부트스트랩(복원추출) | **순차**, 오답에 가중치 |
| 주된 효과 | | **분산↓** (안정적) | **편향↓** (정확해짐) |
| 대표 모델 | | 랜덤포레스트 | AdaBoost, GBM, **XGBoost**, LightGBM |

+ **스태킹:** 여러 모델의 예측값을 다시 입력으로 받아 메타 모델이 최종 예측

🧠 **기억법:** 배깅은 "**다 같이 동시에**", 부스팅은 "**하나씩 이어서 오답노트**"

```mermaid
flowchart LR
  subgraph BAG["배깅 · 병렬 (랜덤포레스트)"]
    D1[("원본 데이터")] --> S1["복원추출 표본1"] & S2["표본2"] & S3["표본3"]
    S1 --> M1["나무1"]
    S2 --> M2["나무2"]
    S3 --> M3["나무3"]
    M1 & M2 & M3 --> V["🗳️ 투표 → 최종"]
  end
  subgraph BOOST["부스팅 · 순차 (XGBoost)"]
    B1["모델1"] -->|"틀린 데이터 가중치↑"| B2["모델2"] -->|"또 틀린 것 가중치↑"| B3["모델3"] --> W["⚖️ 가중 결합 → 최종"]
  end
  classDef data fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class D1 data
  class S1,S2,S3,M1,M2,M3 step
  class B1,B2,B3 key
  class V,W good
  style BAG fill:#E7F5FF,stroke:#1971C2,stroke-width:2px
  style BOOST fill:#FFF4E6,stroke:#D9480F,stroke-width:2px
  linkStyle default stroke:#495057,stroke-width:2px
```

### ⭐ 혼동행렬 — 고객 100명 이탈 예측 예시

| | 예측: 이탈(P) | 예측: 유지(N) |
|---|---|---|
| **실제: 이탈** | 🟩 **TP 30** (맞힘) | 🟥 **FN 10** (놓침 → 고객 잃음, 2종 오류) |
| **실제: 유지** | 🟧 **FP 15** (오판 → 괜한 쿠폰비, 1종 오류) | 🟩 **TN 45** (맞힘) |

🧠 **읽는 법:** 앞 글자 = **맞혔나?**(True/False), 뒷 글자 = **무엇으로 예측했나?**(Positive/Negative)

| 지표 | 질문 | 계산 | 값 |
|---|---|---|---|
| **Accuracy** 정확도 | 전체 중 맞힌 비율 | (TP+TN)/전체 = 75/100 | **0.75** |
| **Precision** 정밀도 | "이탈"이라 예측한 것 중 진짜 이탈 | TP/(TP+FP) = 30/45 | **0.67** |
| **Recall** 재현율·민감도 | 실제 이탈 중 잡아낸 비율 | TP/(TP+FN) = 30/40 | **0.75** |
| **F1** | 정밀도·재현율 둘 다 | 2PR/(P+R) | **0.71** |

🧠 **기억법:** 정밀도 = "**내 말**을 얼마나 믿을 수 있나" / 재현율 = "**놓치지 않는** 능력"

📊 **그림으로 보기 — 어떤 지표를 볼까?**

```mermaid
flowchart TD
  Q{"무엇이 더 아픈가?"} -->|"놓치면 큰일 (FN)<br/>이탈·사기·질병"| R["재현율 Recall ↑"]
  Q -->|"잘못 경보하면 큰일 (FP)<br/>중요 메일이 스팸함에"| P["정밀도 Precision ↑"]
  Q -->|"둘 다 중요"| F["F1 Score"]
  Q -->|"모델끼리 비교"| A["ROC-AUC"]
  style Q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style R fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style P fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style F fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  style A fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

### ROC 커브와 AUC
- 임계값을 바꿔 가며 **TPR(재현율)** 과 **FPR(= FP/(FP+TN), 거짓 경보율)** 을 그린 곡선 = ROC
- 그 아래 면적 = **AUC** → 곡선이 **왼쪽 위로 붙을수록** 좋은 모델

| AUC | 0.5 | 0.6 | 0.7 | 0.8 | 0.9+ |
|---|---|---|---|---|---|
| 해석 | 랜덤(찍기) | 미흡 | 보통 | 양호 | 우수 |

🎤 **면접 한 줄:** "이탈 예측은 놓친 고객(FN)의 비용이 크기 때문에 재현율을 우선 보고, 쿠폰 비용(FP)과의 균형은 F1과 임계값 조정으로 맞춥니다. 모델 비교는 AUC로 합니다."

---

## 🟦 PART 5. 과적합과 검증 — 처음 보는 데이터에서도 잘 맞히나?

💡 **쉽게 말해:** 기출문제만 외운 학생은 모의고사는 100점이어도 수능에서 무너진다. 모델도 **안 본 데이터로 시험**을 봐야 진짜 실력이 보인다.

### 과소적합 vs 적정 vs 과대적합

| | 과소적합 | 적정적합 | 과대적합 |
|---|---|---|---|
| 비유 | 공부를 덜 한 학생 | 개념을 이해한 학생 | 기출만 암기한 학생 |
| Train | 62점 | 91점 | **99점** |
| Test | 60점 | **88점** | **64점** |
| 해결 | 더 복잡한 모델, 변수 추가, 규제 완화, 학습 더 | | 데이터 더 모으기, **규제(Ridge·Lasso)**, 가지치기, 변수 줄이기, 교차검증, 조기종료 |

📊 **그림으로 보기 — 점수 차이(간격)가 과대적합 신호**

| | Train 점수 | Test 점수 | 간격 |
|---|---|---|:---:|
| 과소적합 | 🟨🟨🟨🟨🟨🟨 62 | 🟨🟨🟨🟨🟨🟨 60 | 2 (둘 다 낮음) |
| 적정적합 | 🟩🟩🟩🟩🟩🟩🟩🟩🟩 91 | 🟩🟩🟩🟩🟩🟩🟩🟩🟩 88 | 3 ✅ |
| 과대적합 | 🟦🟦🟦🟦🟦🟦🟦🟦🟦🟦 99 | 🟥🟥🟥🟥🟥🟥 64 | **35 ⚠️** |

👉 **학습 오차는 계속 줄지만, 검증 오차는 어느 순간 다시 커진다** → 그 직전이 적정 지점.

### 데이터 분리 — Train / Validation / Test

| 데이터 | 비유 | 용도 | 비율 |
|---|---|---|---|
| **Train** | 내신(교과서·문제집) | 모델이 규칙을 배움 | 약 60~70% |
| **Validation** | 모의고사 | 하이퍼파라미터 고르기, 모델 비교 | 약 10~20% |
| **Test** | **수능** | 마지막에 **딱 한 번** 최종 성능 확인 | 약 20% |

```mermaid
flowchart LR
  A[("원본 1,000행")] -->|"무작위 셔플 + stratify"| B["Train 80%<br/>800행"]
  A --> T["🔒 Test 20%<br/>200행 · 마지막에 한 번"]
  B --> TR["Train 60%<br/>600행 · 학습"]
  B --> V["Validation 20%<br/>200행 · 튜닝·모델 선택"]
  style A fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  style B fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  style TR fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style V fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style T fill:#FFA8A8,stroke:#C92A2A,stroke-width:3px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

- **행(관측치)을 무작위로 섞어서** 나눈다. 열(변수)은 그대로.
- ⚠️ **데이터 누수(Data Leakage):** 수능 문제를 미리 보고 공부하면 점수는 높아도 실력이 아니다 → **Test는 끝까지 봉인**

### 층화추출 분할 (stratify=y)
원본이 A 60% · B 40%면 Train·Test에서도 **6:4 그대로** 유지. 단순 무작위로 나누면 운 나쁘게 Test에 B가 하나도 없을 수 있다. **불균형 데이터일수록 필수.**

| 원본 20개 (🟦 A 12 · 🟨 B 8) | Train | Test |
|---|---|---|
| 단순 무작위 (운 나쁘면) | 🟦 47% · 🟨 53% | 🟦 100% · 🟨 0% ❌ 평가 왜곡 |
| 층화 `stratify=y` | 🟦 60% · 🟨 40% | 🟦 60% · 🟨 40% ✅ |

### 교차검증 — K-Fold (K = 5)
데이터를 5조각으로 나누고, **검증 조각을 하나씩 바꿔 가며 5번** 학습·평가 → 점수 평균
- 예: 0.82, 0.79, 0.84, 0.77, 0.80 → **평균 0.80**
- 장점: ① 데이터가 적을 때 모두 활용 ② 한 번 나눈 운에 덜 흔들림 ③ 과대적합 점검·튜닝
- K는 보통 5 또는 10, 분류는 **Stratified K-Fold**, Test는 여전히 봉인

📊 **그림으로 보기 — 🟧 검증 폴드 · ⬜ 학습 폴드 · 🔒 Test 따로 봉인**

| 회차 | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 | Test | 검증 점수 |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | 🟧 | ⬜ | ⬜ | ⬜ | ⬜ | 🔒 | 0.82 |
| 2 | ⬜ | 🟧 | ⬜ | ⬜ | ⬜ | 🔒 | 0.79 |
| 3 | ⬜ | ⬜ | 🟧 | ⬜ | ⬜ | 🔒 | 0.84 |
| 4 | ⬜ | ⬜ | ⬜ | 🟧 | ⬜ | 🔒 | 0.77 |
| 5 | ⬜ | ⬜ | ⬜ | ⬜ | 🟧 | 🔒 | 0.80 |
| | | | | | | **평균** | **0.80** |

🎤 **면접 한 줄:** "Test 데이터는 마지막까지 분리해 두고, 모델 선택은 Stratified K-Fold 평균 점수로 했습니다. Train과 검증 점수 차이로 과대적합을 점검합니다."

---

## 🗺️ 한눈에 보는 분석 모형 지도

| 구분 | 모형 | 평가 |
|---|---|---|
| 지도 · 회귀 (연속형 y) | 단순·다중·다항 선형회귀, Ridge, Lasso, ElasticNet | MSE, RMSE, MAE, R² |
| 지도 · 분류 (범주형 y) | 로지스틱, 다중 로지스틱 | 혼동행렬, Precision, Recall |
| 지도 · 회귀+분류 | KNN, 의사결정나무, SVM, 앙상블(보팅·배깅·부스팅·스태킹), 인공신경망 | F1, ROC-AUC (분류일 때) |
| 비지도 · 군집 | 계층적 군집, K-means, DBSCAN, 혼합분포군집, SOM | 실루엣 계수 |
| 비지도 · 연관 | Apriori, FP-Growth | 향상도 > 1이면 양의 연관 |
| 비지도 · 차원축소 | PCA(주성분분석), MDS(다차원척도법) | 누적 설명 분산 비율 |

---

## 🏦 내 프로젝트에 적용하면? (은행 고객 이탈 분석)

| 오늘 배운 것 | 이탈 분석에 적용 |
|---|---|
| X와 y 나누기 | y = 이탈 여부(Exited), X = 나이·잔액·상품 수·활동 여부 등 |
| 문제 유형 | y가 0/1 범주 → **지도학습 · 이진 분류** |
| 클래스 불균형 | 이탈 고객이 소수 → 정확도 대신 **재현율·F1·AUC**, 분할할 때 **stratify=y** |
| 혼동행렬 비용 | FN(놓친 이탈 고객) = 고객 손실 / FP(오판) = 쿠폰 비용 → 비즈니스 비용으로 임계값 결정 |
| 모델 비교 | 로지스틱(해석용 기준선) vs 랜덤포레스트 vs XGBoost → **AUC로 비교** |
| 해석 | 의사결정나무·특성 중요도로 "어떤 고객이 왜 떠나나" 설명 |
| 비지도 활용 | K-means로 고객 세분화 → 세그먼트별 이탈률 비교·맞춤 리텐션 전략 |
| 검증 | Test 20% 봉인, Stratified 5-Fold로 모델 선택 |

---

## 🃏 셀프 테스트 카드 (오른쪽 칸 가리고 풀기)

| 질문 | 정답 |
|---|---|
| y가 연속형 숫자면 어떤 문제? | 회귀 (지도학습) |
| y가 없으면? | 비지도학습 (군집·연관·차원축소) |
| 사기 5% 데이터에서 "전부 정상" 모델의 정확도와 재현율은? | 정확도 95%, 재현율 0% |
| SMOTE란? | 소수 클래스 데이터 사이에 새 샘플을 합성하는 오버샘플링 |
| K-means에서 K는 어떻게 정하나? | 엘보우 기법, 실루엣 계수 |
| 향상도 1.25의 뜻은? | 우연보다 1.25배 자주 함께 산다 (양의 연관) |
| 최소자승법이 최소화하는 것은? | 잔차 제곱합 Σ(y − ŷ)² |
| 원래 단위로 해석하는 회귀 지표는? | RMSE |
| 선형회귀 4가정은? | 선형성·독립성·등분산성·정규성 (선독등정) |
| 로지스틱 회귀는 회귀인가 분류인가? | 분류 (시그모이드로 확률 예측) |
| 지니 지수 0의 뜻은? | 한 클래스만 있는 순수한 마디 |
| 배깅과 부스팅의 학습 방식 차이는? | 배깅 병렬(분산↓), 부스팅 순차(편향↓) |
| KNN 전에 꼭 해야 할 전처리는? | 스케일링 (정규화·표준화) |
| TP 30, FP 15일 때 정밀도는? | 30/45 = 0.67 |
| TP 30, FN 10일 때 재현율은? | 30/40 = 0.75 |
| AUC 0.5의 뜻은? | 랜덤으로 찍는 수준 |
| Train 99점, Test 64점이면? | 과대적합 |
| Test 데이터를 미리 보면 생기는 문제는? | 데이터 누수 (성능 과대평가) |
| stratify=y를 쓰는 이유는? | Train·Test의 클래스 비율을 원본과 같게 유지 |
| 5-Fold 교차검증은 몇 번 학습하나? | 5번, 점수 평균으로 판단 |

---

## 🧰 scikit-learn 코드 치트시트

```python
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, Lasso
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import (mean_absolute_error, mean_squared_error,
                             confusion_matrix, classification_report, roc_auc_score)

# 1. 분할 — Test 먼저 떼어 두고, 클래스 비율 유지
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# 2. 스케일링 — Train으로만 fit (데이터 누수 방지)
scaler = StandardScaler().fit(X_train)
X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)

# 3. 분류 모델 + 교차검증
model = RandomForestClassifier(class_weight="balanced", random_state=42)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
print(cross_val_score(model, X_train, y_train, cv=cv, scoring="roc_auc").mean())

# 4. 최종 평가 — Test는 여기서 딱 한 번
model.fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]
pred = (proba >= 0.5).astype(int)            # 임계값 조절 가능
print(confusion_matrix(y_test, pred))
print(classification_report(y_test, pred))   # precision · recall · f1
print(roc_auc_score(y_test, proba))

# 5. 회귀 평가
reg = LinearRegression().fit(X_train, y_train_reg)
p = reg.predict(X_test)
mae = mean_absolute_error(y_test_reg, p)
rmse = mean_squared_error(y_test_reg, p) ** 0.5

# 6. 군집 — K-means (스케일링 후)
km = KMeans(n_clusters=3, n_init=10, random_state=42).fit(X_train_s)
labels = km.labels_
```
