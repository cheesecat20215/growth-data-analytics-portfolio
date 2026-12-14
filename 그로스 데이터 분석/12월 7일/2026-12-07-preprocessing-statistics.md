**English** | [한국어](2026-12-07-preprocessing-statistics.ko.md)

# 📘 Data Preprocessing & Statistics Basics — Review Notes (2026-12-07)

> **One-line summary:** Turn messy data into analysis-ready data, and set the **yardstick (probability distributions)** for deciding whether a value is "unusual".

## 🧭 The flow of the day — memorize this line

**Look → Check → Set the standard → Fix → Reshape**

| # | Part | One word | Key terms |
|---|---|---|---|
| 🟥 1 | EDA review | **Look** | Univariate/bivariate/multivariate, Pearson vs Spearman, 6-step check |
| 🟧 2 | Quality & missing values | **Check** | GIGO, 6 quality dimensions, MCAR/MAR/MNAR, drop vs impute |
| 🟨 3 | Statistics basics | **Set the standard** | Distributions, 68-95-99.7 rule, Z-score, Central Limit Theorem |
| 🟩 4 | Outliers | **Fix** | IQR & Z-score, **check the cause first**, remove/cap/transform |
| 🟦 5 | Transform & integrate | **Reshape** | Normalization vs standardization, label vs one-hot, joins, derived features |

```mermaid
flowchart LR
  A["1️⃣ Look<br/>6-step EDA"] --> B["2️⃣ Check<br/>quality · missing"] --> C["3️⃣ Set the standard<br/>normal · Z"] --> D["4️⃣ Fix<br/>outliers"] --> E["5️⃣ Reshape<br/>scaling · encoding · joins"]
  E -. "NaN after a left join<br/>→ check again" .-> B
  style A fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style C fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style D fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style E fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

👉 The dotted arrow: preprocessing is **a loop, not a straight line**.

### 🎨 Color code — same meaning in every note

💡 **In plain words:** when each color always means the same thing, like a traffic light, you get the message ("careful here!") before you even read the words.

| Color | Meaning | Examples in this note |
|---|---|---|
| 🟨 Yellow | **Question / decision point** | "Why is it missing?", "Is there an order?" |
| 🟦 Blue | **Process / step** | 6-step EDA, simple imputation |
| 🟪 Purple | **Raw data** | Raw data, members & orders tables |
| 🟩 Green | **Good result / answer** ✅ | Normal range, real signals to keep |
| 🟧 Orange | **Key concept — remember this** | Median, winsorizing & log transform |
| 🟥 Red | **Risk / warning / don't miss** | MNAR, input errors, fake order |

🌈 **Part colors** follow the rainbow (🟥1 🟧2 🟨3 🟩4 🟦5), so the color alone reminds you which part it was.

> 📚 Why: color in study material helps attention and memory when it **signals what matters** and is used **consistently**; bright, saturated colors such as yellow and orange are linked to better motivation and recall, while purely decorative color distracts. ([Frontiers in Psychology 2024](https://frontiersin.org/articles/10.3389/fpsyg.2024.1393113/full), [Color education, Heliyon 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9674548/))

---

## 🔥 Top 7 to remember

1. **GIGO** — garbage in, garbage out. Data quality sets the quality of the analysis.
2. **Ask *why* a value is missing first.** With **MNAR**, the fact that it is missing is itself information.
3. **With outliers, use the median, not the mean** (the median is robust to extremes).
4. **68 · 95 · 99.7** — share of data within ±1σ, ±2σ, ±3σ. This is why the Z-score rule is **|Z| > 3**.
5. **IQR outlier = below Q1 − 1.5×IQR or above Q3 + 1.5×IQR.**
6. **Never delete outliers blindly.** Input error → remove. Real signal (fraud, VIP customer) → keep.
7. **Ordered categories → label encoding; unordered categories → one-hot encoding.**

---

## 🟥 Part 1. EDA review — look before you fix

💡 **In plain words:** diagnose where the data is "sick" before treating it.

| Analysis | Variables | Tools |
|---|---|---|
| Univariate | 1 | Numeric: histogram, box plot, `describe()` · Categorical: frequency table, bar chart |
| Bivariate | 2 | See the chart below |
| Multivariate | 3+ | Correlation heatmap, pair plot |

```mermaid
flowchart TD
  Q{"What types are<br/>the two variables?"}
  Q -- "numeric × numeric" --> A["Scatter plot · correlation"]
  Q -- "categorical × numeric" --> B["Group means · grouped box plots"]
  Q -- "categorical × categorical" --> C["Crosstab · stacked bar"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  class Q q
  class A,B,C step
  linkStyle default stroke:#495057,stroke-width:2px
```

| | Pearson | Spearman |
|---|---|---|
| Data | Two continuous variables | Ranks / ordinal data |
| Relationship | **Linear** | **Monotonic** (steadily up or down) |
| Outliers | Sensitive | More robust |

- r ranges from −1 (perfect negative) through 0 (no linear relation) to +1 (perfect positive).
- ⚠️ **Correlation ≠ causation.**

**6-step EDA check:** size (`df.shape`) → structure (`df.dtypes`) → missing & duplicates (`isna`, `duplicated`) → summary stats (`describe()`) → distributions & relationships (charts) → hypotheses. Problems found in steps 3–4 become the preprocessing to-do list.

```mermaid
flowchart LR
  D[("🗂️ Raw data")] --> S1["1 Size<br/>shape"] --> S2["2 Structure<br/>dtypes"] --> S3["3 Missing · dupes<br/>isna"] --> S4["4 Summary stats<br/>describe"] --> S5["5 Charts<br/>distributions"] --> S6["6 Hypotheses"]
  S3 -. "problems" .-> P["🛠️ Preprocessing to-do list"]
  S4 -. "odd values" .-> P
  classDef raw fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class D raw
  class S1,S2,S3,S4,S5 step
  class P key
  class S6 good
  linkStyle default stroke:#495057,stroke-width:2px
```

🎤 **Interview line:** "I run EDA as size → structure → missing/duplicates → summary stats → visuals → hypotheses, and turn what I find into the preprocessing plan."

---

## 🟧 Part 2. Data quality & missing values

💡 **In plain words:** spoiled ingredients ruin the dish. Check the ingredients, then decide how to fill the gaps.

**6 quality dimensions:** Accuracy (a 30-year-old recorded as 35) · Completeness (no missing values) · Consistency ('Seoul' vs 'Seoul City') · Validity (no negative ages) · Timeliness (don't judge today with last year's stock) · Uniqueness (no duplicate orders).

**Preprocessing = clean · transform · integrate · reduce.** It takes the largest share of project time.

| Type | Missingness relates to | Example |
|---|---|---|
| **MCAR** | Nothing (pure chance) | System error |
| **MAR** | **Another** observed variable | Older people skip the income question |
| **MNAR** | **The value itself** | High earners skip the income question |

🧠 **Memory hook:** MCAR = no reason · MAR = because of *others* · MNAR = because of *itself*.

```mermaid
flowchart TD
  Q1{"Why is it missing?<br/>Any reason?"}
  Q1 -- "no reason" --> M1["MCAR 🎲<br/>e.g. system error<br/>→ dropping is fairly safe"]
  Q1 -- "there is a reason" --> Q2{"Because of what?"}
  Q2 -- "another variable" --> M2["MAR 👥<br/>e.g. older people skip income<br/>→ impute using age"]
  Q2 -- "its own value" --> M3["MNAR ⚠️<br/>e.g. high earners skip income<br/>→ keep an is_missing flag"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef risk fill:#FFA8A8,stroke:#C92A2A,stroke-width:3px,color:#212529
  class Q1,Q2 q
  class M1 good
  class M2 step
  class M3 risk
  linkStyle default stroke:#495057,stroke-width:2px
```

| Method | Code | Pro | Con |
|---|---|---|---|
| Drop | `dropna()` | Simple | Loses data |
| Simple imputation | `fillna(df[col].median())` | Fast | Shrinks variance |
| Model-based | `KNNImputer`, regression | Accurate | Complex |
| Forward/back fill | `ffill()`, `bfill()` | Good for time series | Needs a time order |

- **Numeric with outliers → median.** 30, 32, 33, 35, 36, **300** → mean 77.7 vs median 34.
- **Categorical → mode, or a separate "Unknown" category.**

| 📊 Picture it | Value (1 block ≈ 10) | |
|---|---|---|
| Most values | 🟦🟦🟦 30–36 | The real "typical" |
| One outlier | 🟥🟥🟥🟥🟥🟥🟥🟥🟥🟥 … 300 | Far away on its own |
| Mean | 🟥🟥🟥🟥🟥🟥🟥🟥 **77.7** | ❌ Pulled by 300 |
| Median | 🟧🟧🟧 **34** | ✅ Represents most values |

🎤 **Interview line:** "Before imputing I check whether data is MCAR, MAR or MNAR. I use the median for skewed numeric columns and the mode or an 'Unknown' category for categorical ones."

---

## 🟨 Part 3. Statistics basics — the yardstick for "unusual"

💡 **In plain words:** to call a value strange you must know what "normal" looks like. Distributions define normal.

| Type | Distribution | Meaning | Growth example |
|---|---|---|---|
| Discrete | **Bernoulli** | One trial: success/failure | Did this customer churn? |
| Discrete | **Binomial** | Successes in n trials | Converters out of 100 visitors |
| Discrete | **Poisson** | Events per time/space (λ = average) | Support calls per hour → staffing |
| Continuous | **Normal** | Symmetric bell around the mean | Height, measurement error |
| Continuous | **Standard normal** | Mean 0, SD 1 | Z-scores |

```mermaid
flowchart LR
  Q{"Can you count it?"}
  Q -- "yes · discrete" --> B1["Bernoulli<br/>1 trial: churn yes/no"] --> B2["Binomial<br/>successes in n trials"]
  Q -- "yes · discrete" --> P["Poisson<br/>events per hour"]
  Q -- "no · continuous" --> N["Normal<br/>bell curve"] --> Z["Standard normal<br/>mean 0 · SD 1 = Z"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  class Q q
  class B1,B2,P,N step
  class Z key
  linkStyle default stroke:#495057,stroke-width:2px
```

- **μ** = mean (center), **σ** = standard deviation (spread).
- **Empirical rule:** ±1σ ≈ 68%, ±2σ ≈ 95%, ±3σ ≈ 99.7% → outside ±3σ is only 0.3%.

**📊 Picture it — the farther from the mean, the rarer**

| Range | −3σ | −2σ | −1σ | Mean | +1σ | +2σ | +3σ | Beyond |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| ±1σ = 68% | | | 🟩 | 🟩 | 🟩 | | | |
| ±2σ = 95% | | 🟨 | 🟨 | 🟨 | 🟨 | 🟨 | | |
| ±3σ = 99.7% | 🟧 | 🟧 | 🟧 | 🟧 | 🟧 | 🟧 | 🟧 | |
| Outliers 0.3% | | | | | | | | 🟥 |

- **Z = (X − mean) ÷ SD.** Math 85 (mean 70, SD 10) → Z = 1.5; English 70 (mean 60, SD 5) → Z = 2.0 → English is relatively higher.
- **Central Limit Theorem:** whatever the population shape, with a large enough n (often 30+) the sample mean is approximately normal → we can use normal-based tests and confidence intervals. This is the foundation of **A/B testing**.

🎤 **Interview line:** "Thanks to the CLT, even skewed data gives approximately normal sample means at large n, which is why A/B tests can compare means with normal-based tests."

---

## 🟩 Part 4. Outliers — remove or fix?

💡 **In plain words:** a lone far-away value may be a mistake or a treasure. **Check the cause first.**

| Method | Rule | Note |
|---|---|---|
| **IQR** | < Q1 − 1.5×IQR or > Q3 + 1.5×IQR | Works on skewed data |
| **Z-score** | \|Z\| > 3 | Best near-normal data |
| **Visual** | Box plot, scatter plot | Cross-check the numbers |

- IQR example: Q1 = 20, Q3 = 40 → IQR = 20 → bounds −10 and 70.

| 📏 Number line | below −10 | −10 to 20 | 20 to 40 | 40 to 70 | above 70 |
|---|:-:|:-:|:-:|:-:|:-:|
| Zone | 🟥 Outlier | 🟩 Normal | 🟦🟦 Box (IQR) | 🟩 Normal | 🟥 Outlier |
| Rule | Below lower bound | Whisker | Q1 to Q3 | Whisker | Above upper bound |

- ⚠️ Outliers pull the mean and SD that the Z-score uses, so with many outliers or skew, **IQR is safer**.

| Treatment | When | Example |
|---|---|---|
| **Remove** | Obvious input error | Age 250 |
| **Cap (winsorize)** | Reduce influence of extremes | Top 1% → 99th percentile |
| **Log transform** | Long right tail | Income, revenue: 1, 10, 100, 1000 → 0, 1, 2, 3 |

```mermaid
flowchart TD
  F["🔍 Outlier found<br/>IQR · Z-score · box plot"] --> Q{"What caused it?"}
  Q -- "input error<br/>age 250" --> R["🗑️ Remove · fix"]
  Q -- "real signal<br/>fraud · VIP" --> K["💎 Keep<br/>analyze separately"]
  Q -- "real but<br/>too extreme" --> T["✂️ Winsorize<br/>📉 Log transform"]
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef risk fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  class F step
  class Q q
  class R risk
  class K good
  class T key
  linkStyle default stroke:#495057,stroke-width:2px
```

🎤 **Interview line:** "I detect outliers with IQR or Z-scores but check the cause before acting: errors get removed, real values get capped or log-transformed."

---

## 🟦 Part 5. Transform & integrate

💡 **In plain words:** match units (scaling), turn words into numbers (encoding), combine tables (joins), and create useful new columns (derived features).

| | Normalization (Min-Max) | Standardization (Z-score) |
|---|---|---|
| Formula | (x − min) ÷ (max − min) | (x − mean) ÷ SD |
| Result | 0 to 1 | Mean 0, SD 1 |
| Outliers | Fragile (one outlier stretches the range) | Less affected |

| | Label encoding | One-hot encoding |
|---|---|---|
| How | Category → 0, 1, 2 | One 0/1 column per category |
| Use for | **Ordered** (Bronze < Silver < Gold) | **Unordered** (cities) |

⚠️ Label-encoding unordered categories creates a fake order (Daegu 2 > Seoul 0).

```mermaid
flowchart LR
  Q{"Do the categories<br/>have an order?"}
  Q -- "yes<br/>Bronze → Silver → Gold" --> L["Label encoding<br/>0 · 1 · 2"]
  Q -- "no<br/>Seoul · Busan · Daegu" --> O["One-hot encoding<br/>3 columns · 0/1"]
  Q -. "label-encode unordered" .-> X["⚠️ Daegu 2 > Seoul 0<br/>a fake order appears"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  classDef risk fill:#FFA8A8,stroke:#C92A2A,stroke-width:3px,color:#212529
  class Q q
  class L,O good
  class X risk
  linkStyle default stroke:#495057,stroke-width:2px
```

**📊 One-hot encoding, pictured** (🟩 = 1, ⬜ = 0)

| Customer | Region | region_Seoul | region_Busan | region_Daegu |
|---|---|:-:|:-:|:-:|
| A | Seoul | 🟩 | ⬜ | ⬜ |
| B | Busan | ⬜ | 🟩 | ⬜ |
| C | Daegu | ⬜ | ⬜ | 🟩 |

- **Inner join:** only keys present on both sides. **Left join:** keeps every left row → unmatched rows get **NaN** → back to missing-value handling.

**📊 Left join, pictured** (members ⟕ orders, key = member_id)

| member_id | Members | Orders | Inner result | Left result |
|---|:-:|:-:|:-:|:-:|
| 1 | 🟪 | 🟪 | 🟩 kept | 🟩 kept |
| 2 | 🟪 | 🟪 | 🟩 kept | 🟩 kept |
| 3 | 🟪 | ⬜ no orders | ❌ dropped | 🟥 kept · order amount **NaN** |
| 9 | ⬜ not a member | 🟪 | ❌ dropped | ❌ dropped |

- **Derived features:** birth date → age · order date → weekday/month · total spend ÷ order count → **average order value**.

🎤 **Interview line:** "I one-hot encode unordered categories, handle NaNs created by left joins, and build derived features such as AOV that answer the business question directly."

---

## 🏦 Applying it to my bank churn project

| Concept | Application |
|---|---|
| Bernoulli | Each customer's churn flag (0/1) |
| Categorical × numeric | Box plots of age/balance by churned vs retained |
| IQR outliers | Older customers flagged by IQR are real — keep them |
| Log transform | Skewed balance/income |
| One-hot | Country, gender |
| Derived features | Balance ÷ salary, products × active flag |

---

## 🧰 pandas cheat sheet

```python
df.shape; df.dtypes; df.describe(); df.isna().sum(); df.duplicated().sum()

df["num"] = df["num"].fillna(df["num"].median())
df["cat"] = df["cat"].fillna("Unknown")

q1, q3 = df["x"].quantile([0.25, 0.75]); iqr = q3 - q1
outlier = (df["x"] < q1 - 1.5 * iqr) | (df["x"] > q3 + 1.5 * iqr)
z = (df["x"] - df["x"].mean()) / df["x"].std(); outlier_z = z.abs() > 3

df["x_clip"] = df["x"].clip(upper=df["x"].quantile(0.99))
df["x_log"] = np.log1p(df["x"])

df = pd.get_dummies(df, columns=["region"])
merged = members.merge(orders, on="member_id", how="left")
df["aov"] = df["total_amount"] / df["order_count"]
```
