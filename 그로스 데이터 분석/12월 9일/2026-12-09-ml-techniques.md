**English** | [한국어](2026-12-09-ml-techniques.ko.md)

# 📘 Statistics & Machine-Learning Techniques for Deeper Analysis — Review Notes (2026-12-09)

> **One-line summary:** learn **rules (a model)** from data, then **check those rules still hold on data the model has never seen**.

## 🧭 The flow of the day — memorize this line

**Define → Split the problem → Predict numbers → Predict classes & score → Validate on unseen data**

| # | Part | One word | Key terms |
|---|---|---|---|
| 🟥 1 | Modeling & variables | **Define** | X (features) · y (target), class imbalance, SMOTE |
| 🟧 2 | Understanding ML | **Split** | Supervised (regression/classification) vs unsupervised (clustering/association), K-means, support · confidence · lift |
| 🟨 3 | Regression | **Numbers** | Linear regression, OLS, MAE · MSE · RMSE |
| 🟩 4 | Classification & evaluation | **Classes & score** | Logistic, decision tree, ensembles, KNN, SVM, confusion matrix, ROC · AUC |
| 🟦 5 | Overfitting & validation | **Validate** | Under/overfitting, train/valid/test, stratified split, K-Fold |

```mermaid
flowchart LR
  A["1️⃣ Define<br/>X vs y"] --> B["2️⃣ Split<br/>supervised vs unsupervised"] --> C["3️⃣ Numbers<br/>regression · RMSE"] --> D["4️⃣ Classes & score<br/>confusion matrix · AUC"] --> E["5️⃣ Validate<br/>sealed test · K-Fold"]
  style A fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style B fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style C fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style D fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style E fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

### 🎨 Color code — same meaning in every note

💡 **In plain words:** if each color always means the same thing, like a traffic light, you know "this is a warning" before you even read the words.

| Color | Meaning | Example |
|---|---|---|
| 🟨 Yellow | **Question / decision point** | "Is there an answer y?" |
| 🟦 Sky blue | **Process step**, supervised learning | K-means ①②③ |
| 🟪 Purple | **Unsupervised**, raw data | Clustering, association, original data |
| 🟩 Green | **Good outcome / correct** ✅ | Retained customer, good fit, final prediction |
| 🟧 Orange | **Key concept to remember** | Precision, boosting |
| 🟥 Red | **Risk / warning / must not miss** | Churn, recall (FN), sealed test set, overfitting |

🌈 **Part numbers** follow rainbow order (🟥1 🟧2 🟨3 🟩4 🟦5), so the color tells you which part you are in.

> 📚 Why: research on learning materials finds color helps attention and retention when it **signals what matters** and is used **consistently**; bright, saturated colors such as yellow and orange support motivation and retention, while purely decorative color can distract. ([Frontiers in Psychology 2024](https://frontiersin.org/articles/10.3389/fpsyg.2024.1393113/full), [Color education, Heliyon 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9674548/))

---

## 🔥 Top 7 to remember

1. **The form of y sets the problem.** Number → **regression**, category → **classification**, no y → **unsupervised**.
2. **Accuracy is a trap on imbalanced data.** With 5% fraud, "everything is normal" scores 95% accuracy and 0% recall.
3. **Precision = of what I called "churn", how much really churned. Recall = of real churners, how many I caught.**
4. **AUC runs from 0.5 (coin flip) to 1.0 (perfect)** and compares models regardless of threshold.
5. **Bagging = parallel, lowers variance (random forest). Boosting = sequential, lowers bias (XGBoost).**
6. **High train score but much lower test score = overfitting.** Keep the test set sealed until the end.
7. **K-Fold CV = rotate the validation fold, evaluate K times, average.** For classification use **Stratified K-Fold**.

---

## 🟥 Part 1. Modeling & variables — predict what (y) from what (X)

💡 **In plain words:** turn "customers like this tend to do that" into a function, then apply it to new customers.

- **Modeling = y = f(X).** Training: learn the rule from past X and known y. Prediction: feed new X to estimate ŷ.
- A model is **a useful approximation, not the truth**.

| | Independent variable X | Dependent variable y |
|---|---|---|
| Role | **Cause side** | **Outcome** to predict |
| Count | One or many | Usually one |
| Other names | Explanatory/input/predictor variable, **feature** | Response, **target**, label |

**Class imbalance** (fraud, churn, diagnosis, defects):

| Method | How | Watch out |
|---|---|---|
| Undersampling | Shrink the majority class | Information loss |
| Oversampling | Duplicate the minority class | Overfitting |
| SMOTE | Synthesize new samples between minority points | A kind of oversampling |
| + Change the metric | Precision · Recall · F1 · AUC instead of accuracy | |

🎤 **Interview line:** "For minority-class problems like churn, I evaluate with recall, F1 and AUC instead of accuracy, and correct imbalance with SMOTE or class weights when needed."

---

## 🟧 Part 2. Understanding ML — supervised if y exists, unsupervised if not

💡 **In plain words:** instead of hand-writing rules, show the data (and answers) and let the algorithm find the rules.

| | Supervised | Unsupervised |
|---|---|---|
| Answer y | **Yes** | **No** |
| Goal | Predict y from X | Find hidden patterns, groups, relations |
| Types | Regression · classification | Clustering · association · dimensionality reduction |
| Methods | Linear/logistic regression, trees, random forest, XGBoost, KNN, SVM | K-means, hierarchical, DBSCAN, Apriori, PCA |
| Growth example | Churn & revenue prediction | **Customer segmentation**, **basket analysis** |

🧠 **Memory hook:** regression = "**how much?**", classification = "**which one?**", clustering = "**how do they group?**"

📊 **Picture it — choosing the ML problem type**

```mermaid
flowchart TD
  Q{"Is there an answer y?"} -->|yes| S["Supervised"]
  Q -->|no| U["Unsupervised"]
  S --> Q2{"Is y a number or a category?"}
  Q2 -->|number| R["Regression<br/>revenue, house price"]
  Q2 -->|category| C["Classification<br/>churn, spam"]
  U --> CL["Clustering<br/>segmentation"]
  U --> AS["Association<br/>basket analysis"]
  U --> DR["Dimensionality reduction<br/>PCA"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef sup fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef unsup fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  class Q,Q2 q
  class S,R,C sup
  class U,CL,AS,DR unsup
  linkStyle default stroke:#495057,stroke-width:2px
```

- **K-means:** place K centers → assign points to nearest → move centers to the mean → repeat until stable. K is chosen upfront (elbow method, **silhouette score**); sensitive to outliers and starting centers.
- **Hierarchical clustering:** start with every point alone, merge the closest pair repeatedly → **dendrogram**; cut it to pick the cluster count. Linkage: single, complete, average, **Ward** (smallest variance increase).
- **DBSCAN:** density-based; dense regions become clusters, sparse points become **noise (outliers)**. Example: finding defect spots on semiconductor chips.

```mermaid
flowchart LR
  A["① Drop K centers<br/>at random"] --> B["② Assign each point<br/>to nearest center"] --> C["③ Move centers<br/>to cluster mean"] --> D{"Did assignments<br/>change?"}
  D -->|yes| B
  D -->|no| E["✅ Clusters done"]
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class A,B,C step
  class D q
  class E good
  linkStyle default stroke:#495057,stroke-width:2px
```

**Association rules** — 5 transactions, rule {bread} → {milk}:

| Basket | 🍞 Bread | 🥛 Milk | Other |
|---|:---:|:---:|---|
| 1 | ✅ | ✅ | |
| 2 | ✅ | ✅ | eggs |
| 3 | ✅ | ✅ | butter |
| 4 | ✅ | | jam |
| 5 | | | cola, snacks |
| **Count** | **4** | **3** (all with bread) | |

| Metric | Meaning | Value |
|---|---|---|
| **Support** | Share of all baskets with both | 3/5 = **0.60** |
| **Confidence** | Of bread baskets, share with milk | 3/4 = **0.75** |
| **Lift** | How much more often than chance | 0.75 / 0.60 = **1.25** |

Lift > 1 = positive association. **Apriori** keeps only itemsets above minimum support.

🎤 **Interview line:** "I segmented unlabeled customers with K-means, chose K with the silhouette score, and backed cross-sell ideas with association rules whose lift is above 1."

---

## 🟨 Part 3. Regression — drawing the best line for numbers

💡 **In plain words:** draw the line that fits the points best, then measure **how wrong** it is.

| Type | Formula | Note |
|---|---|---|
| Simple linear | y = β0 + β1x | One feature, straight line |
| Multiple linear | y = β0 + β1x1 + … + βpxp | Many features |
| Polynomial | y = β0 + β1x + β2x² | Curved relation |

- β0 intercept · β1 slope (change in y per +1 x) · ε error
- **Four assumptions:** linearity, independence of errors, equal variance (homoscedasticity), normality of errors
- **OLS** picks the line that minimizes the **sum of squared residuals** Σ(y − ŷ)².

| Metric | Formula | Note | Example |
|---|---|---|---|
| **MAE** | mean \|y − ŷ\| | Less sensitive to outliers | 2.0 |
| **MSE** | mean (y − ŷ)² | Big errors penalized more | 4.5 |
| **RMSE** | √MSE | **Same unit as y** | 2.12 |
| R² | Share of variance explained | Closer to 1 is better | |

**Regularized regression:** Ridge (L2) shrinks coefficients; Lasso (L1) can set them to **zero** (feature selection); ElasticNet mixes both. All fight overfitting.

🎤 **Interview line:** "I read RMSE to see error in the original unit, and use Lasso to keep only important features when overfitting is a risk."

---

## 🟩 Part 4. Classification & evaluation

💡 **In plain words:** different ways to answer "will this customer churn?", and how to grade the answer sheet.

| Model | Idea | Strength | Watch out |
|---|---|---|---|
| **Logistic regression** | Linear score → **sigmoid** → probability; ≥ 0.5 → 1 | Interpretable, tunable threshold | A **classifier** despite the name |
| **Decision tree** | Split by yes/no questions | Interpretable, no scaling needed | Overfits → **pruning** |
| **Random forest** (bagging) | Many trees on bootstrap samples, vote | Stable, resists overfitting | Harder to interpret |
| **XGBoost** (boosting) | Each model fixes the last one's errors | High accuracy, Kaggle favorite | Needs regularization/early stopping |
| **KNN** | Majority vote of K nearest neighbors | Simple, no training step | **Scaling required**, slow on big data |
| **SVM** | Boundary with the **widest margin** | Good in high dimensions | **Support vectors** define the boundary |

📊 **Decision tree example (bank churn · illustrative numbers)**

```mermaid
flowchart TD
  R{"Root<br/>Active member?"} -->|yes| A{"Age ≥ 45?"}
  R -->|no| B{"Products ≥ 3?"}
  A -->|yes| L1["🍂 Churn 61%"]
  A -->|no| L2["🌳 Stay 88%"]
  B -->|yes| L3["🍂 Churn 83%"]
  B -->|no| L4["🌳 Stay 64%"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef churn fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  classDef stay fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class R,A,B q
  class L1,L3 churn
  class L2,L4 stay
  linkStyle default stroke:#495057,stroke-width:2px
```

- **Gini = 1 − Σpᵢ²**: 0 = pure node, 0.5 = 50/50. Good splits make child nodes purer.

| Node | Picture (🔴 churn · 🔵 stay) | Gini |
|---|---|:---:|
| 50 : 50 | 🔴🔴🔴🔴🔴🔵🔵🔵🔵🔵 | 0.5 (most impure) |
| 80 : 20 | 🔴🔴🔴🔴🔴🔴🔴🔴🔵🔵 | 0.32 |
| 100 : 0 | 🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴 | **0** (pure ✅) |

| | Voting | Bagging | Boosting |
|---|---|---|---|
| Models | **Different** algorithms | **Same** algorithm, many copies | **Same** algorithm, many copies |
| Training | Each trains, then vote | **Parallel**, bootstrap samples | **Sequential**, weight on errors |
| Main effect | | **Variance ↓** | **Bias ↓** |
| Examples | | Random forest | AdaBoost, GBM, **XGBoost**, LightGBM |

+ **Stacking:** a meta-model learns from other models' predictions.

```mermaid
flowchart LR
  subgraph BAG["Bagging · parallel (random forest)"]
    D1[("Original data")] --> S1["Bootstrap sample 1"] & S2["Sample 2"] & S3["Sample 3"]
    S1 --> M1["Tree 1"]
    S2 --> M2["Tree 2"]
    S3 --> M3["Tree 3"]
    M1 & M2 & M3 --> V["🗳️ Vote → final"]
  end
  subgraph BOOST["Boosting · sequential (XGBoost)"]
    B1["Model 1"] -->|"weight errors ↑"| B2["Model 2"] -->|"weight errors ↑"| B3["Model 3"] --> W["⚖️ Weighted sum → final"]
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

**Confusion matrix — 100 customers:**

| | Predicted churn | Predicted stay |
|---|---|---|
| **Actual churn** | 🟩 **TP 30** | 🟥 **FN 10** (missed → customer lost, Type II) |
| **Actual stay** | 🟧 **FP 15** (false alarm → wasted coupon, Type I) | 🟩 **TN 45** |

| Metric | Question | Value |
|---|---|---|
| Accuracy | Share correct overall: 75/100 | **0.75** |
| Precision | Of predicted churn, real churn: 30/45 | **0.67** |
| Recall | Of real churn, caught: 30/40 | **0.75** |
| F1 | Harmonic mean of P and R | **0.71** |

🧠 **Memory hook:** precision = "can you trust **what I said**", recall = "**did I miss** anyone".

```mermaid
flowchart TD
  Q{"Which mistake hurts more?"} -->|"Missing one (FN)<br/>churn, fraud, disease"| R["Recall ↑"]
  Q -->|"False alarm (FP)<br/>real mail in spam"| P["Precision ↑"]
  Q -->|"Both matter"| F["F1 score"]
  Q -->|"Comparing models"| A["ROC-AUC"]
  style Q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style R fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style P fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  style F fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  style A fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

**ROC & AUC:** plot TPR (recall) against FPR (FP/(FP+TN)) across thresholds; AUC is the area under it. 0.5 random · 0.7 fair · 0.8 good · 0.9+ excellent. Curves hugging the top-left are better.

🎤 **Interview line:** "In churn prediction, missed churners (FN) cost the most, so I prioritize recall, balance coupon cost (FP) with F1 and threshold tuning, and compare models by AUC."

---

## 🟦 Part 5. Overfitting & validation

💡 **In plain words:** a student who memorized past exams aces the mock test but fails the real one. Models must be tested on unseen data.

| | Underfit | Good fit | Overfit |
|---|---|---|---|
| Analogy | Didn't study enough | Understood the concepts | Memorized past exams |
| Train | 62 | 91 | **99** |
| Test | 60 | **88** | **64** |
| Fix | More complex model, more features, less regularization | | More data, **regularization**, pruning, fewer features, CV, early stopping |

| | Train | Test | Gap |
|---|---|---|:---:|
| Underfit | 🟨🟨🟨🟨🟨🟨 62 | 🟨🟨🟨🟨🟨🟨 60 | 2 (both low) |
| Good fit | 🟩🟩🟩🟩🟩🟩🟩🟩🟩 91 | 🟩🟩🟩🟩🟩🟩🟩🟩🟩 88 | 3 ✅ |
| Overfit | 🟦🟦🟦🟦🟦🟦🟦🟦🟦🟦 99 | 🟥🟥🟥🟥🟥🟥 64 | **35 ⚠️** |

| Split | Analogy | Purpose | Share |
|---|---|---|---|
| **Train** | Homework | Learn the rules | ~60–70% |
| **Validation** | Mock exam | Tune hyperparameters, compare models | ~10–20% |
| **Test** | Final exam | Final score, **used once** | ~20% |

```mermaid
flowchart LR
  A[("Original 1,000 rows")] -->|"shuffle + stratify"| B["Train 80%<br/>800 rows"]
  A --> T["🔒 Test 20%<br/>200 rows · used once"]
  B --> TR["Train 60%<br/>600 rows · learn"]
  B --> V["Validation 20%<br/>200 rows · tune & choose"]
  style A fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  style B fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  style TR fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style V fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style T fill:#FFA8A8,stroke:#C92A2A,stroke-width:3px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

- Shuffle and split the **rows**; keep columns as they are.
- ⚠️ **Data leakage:** peeking at the test set inflates scores. Keep it sealed.
- **Stratified split (`stratify=y`)** keeps class ratios equal across splits; essential for imbalanced data.
- **K-Fold (K = 5):** rotate the validation fold 5 times and average (e.g., 0.82, 0.79, 0.84, 0.77, 0.80 → **0.80**). Use **Stratified K-Fold** for classification.

| Original 20 (🟦 A 12 · 🟨 B 8) | Train | Test |
|---|---|---|
| Plain random (unlucky) | 🟦 47% · 🟨 53% | 🟦 100% · 🟨 0% ❌ |
| Stratified `stratify=y` | 🟦 60% · 🟨 40% | 🟦 60% · 🟨 40% ✅ |

| Round | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 | Test | Score |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | 🟧 | ⬜ | ⬜ | ⬜ | ⬜ | 🔒 | 0.82 |
| 2 | ⬜ | 🟧 | ⬜ | ⬜ | ⬜ | 🔒 | 0.79 |
| 3 | ⬜ | ⬜ | 🟧 | ⬜ | ⬜ | 🔒 | 0.84 |
| 4 | ⬜ | ⬜ | ⬜ | 🟧 | ⬜ | 🔒 | 0.77 |
| 5 | ⬜ | ⬜ | ⬜ | ⬜ | 🟧 | 🔒 | 0.80 |
| | | | | | | **Mean** | **0.80** |

🟧 validation fold · ⬜ training folds · 🔒 test set sealed

🎤 **Interview line:** "I sealed the test set, selected models by Stratified K-Fold average, and watched the train-validation gap for overfitting."

---

## 🗺️ Model map

| Group | Models | Metrics |
|---|---|---|
| Supervised · regression | Simple/multiple/polynomial linear, Ridge, Lasso, ElasticNet | MSE, RMSE, MAE, R² |
| Supervised · classification | Logistic, multinomial logistic | Confusion matrix, precision, recall |
| Supervised · both | KNN, decision tree, SVM, ensembles, neural networks | F1, ROC-AUC |
| Unsupervised · clustering | Hierarchical, K-means, DBSCAN, mixture models, SOM | Silhouette score |
| Unsupervised · association | Apriori, FP-Growth | Lift > 1 = positive |
| Unsupervised · dimensionality reduction | PCA, MDS | Cumulative explained variance |

---

## 🏦 Applying it to my bank churn project

| Concept | Application |
|---|---|
| X vs y | y = churn flag (Exited); X = age, balance, products, active flag… |
| Problem type | Binary classification (supervised) |
| Imbalance | Churners are a minority → recall/F1/AUC, `stratify=y` |
| Error costs | FN = lost customer, FP = coupon cost → set the threshold by business cost |
| Model comparison | Logistic (baseline) vs random forest vs XGBoost, compared by AUC |
| Explanation | Tree rules and feature importance: who leaves and why |
| Unsupervised | K-means segments → churn rate per segment → targeted retention |
| Validation | 20% sealed test set, Stratified 5-Fold for model choice |

---

## 🧰 scikit-learn cheat sheet

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

scaler = StandardScaler().fit(X_train)          # fit on train only (no leakage)
X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)

model = RandomForestClassifier(class_weight="balanced", random_state=42)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cross_val_score(model, X_train, y_train, cv=cv, scoring="roc_auc").mean()

model.fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]
pred = (proba >= 0.5).astype(int)               # tune the threshold
confusion_matrix(y_test, pred); classification_report(y_test, pred); roc_auc_score(y_test, proba)

km = KMeans(n_clusters=3, n_init=10, random_state=42).fit(X_train_s)
```
