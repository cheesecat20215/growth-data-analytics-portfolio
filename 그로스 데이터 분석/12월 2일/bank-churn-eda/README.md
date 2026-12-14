# Bank Customer Churn EDA

**English** | [한국어](README.ko.md)

An exploratory growth analysis of 15,000 bank customers. It looks at **who leaves, how many leave, and what is associated with leaving**, and presents the results in interactive dashboards.
The analysis starts from the overall metric, then looks at one variable at a time, then at combinations of 2–3 variables. It ends with **actionable recommendations**.

> A portfolio project built while preparing for a Data Analyst / Growth Data Analyst role.

---

## 1. At a glance

| Item | Details |
|---|---|
| Data | `churn_train.csv`: 15,000 rows, 14 columns. `churn_test.csv` has no churn label, so it is excluded. |
| Key metric | Churn rate = churned customers ÷ customers → **20.4% overall** (3,058 customers) |
| Methods | Churn rate by segment, Information Value (IV), correlation, 2–3 variable cross-tabs |
| Deliverables | Two interactive HTML dashboards (EDA dashboard, chart book) |

## 2. Questions

1. What share of customers churn?
2. Which variables are most strongly associated with churn? (Top 5)
3. How much sharper do risk groups get when variables are combined? (e.g. do men also churn more as they get older?)
4. So what should the bank do? (Action points)

## 3. Key findings

### One variable at a time
| Variable | High-churn groups | Low-churn groups |
|---|---|---|
| Number of products | 1 product 38.1%, 3 products 95.4%, 4 products 97.5% (40 customers) | **2 products 4.3%** |
| Age | 50s 75.4%, 40s 37.3% | Under 30: 3.6% |
| Country | **Germany 42.0%** | France 15.5%, Spain 15.9% |
| Active member | Inactive 28.7% | Active 12.1% |
| Gender | Female 28.3% | Male 14.1% |

Credit score, tenure, salary and credit card ownership showed only small differences in churn rate.

### Combining variables (the 10 "variable combination" views in the dashboard)
- **Gender × Age**: Men also churn more as they age (30s 4.9% → 50s 66.5%). For women the same bands go from 11.0% to 82.2%.
- **Active member × Age**: Inactive customers in their 50s churn at 93.6%, versus 52.3% for active customers in their 50s.
- **Active member × Products**: Customers with one product who are inactive churn at 49.9%. With 3,485 customers, this is the largest high-risk group.
- **Country × Age**: Germany has the highest churn in every age band, so the country gap is not explained by age.
- **Country × Gender × Active member**: Germany / female / inactive churn at 62.5%, while France / male / active churn at 5.7%, about 11× lower.
- **Balance × Products: Simpson's paradox**
  - On its own, balance suggests customers *with* a balance churn more (28.8% vs 15.8% for a zero balance).
  - But among customers with one product, the direction flips: zero balance 47.8% vs with balance 31.9%.
  - The illusion appears because most zero-balance customers (7,046) hold two products, the lowest-churn group.

### Is the top churn factor age or number of products?
- The two are almost tied.
  - With age in **10-year bands**, IV ranks **number of products** first (EDA dashboard).
  - With **5-year bands**, or using correlation, **age** ranks first (chart book).
- Both results are kept on purpose: they show how analysis choices can change a headline conclusion. See [docs/process.md](docs/process.md).

## 4. Action points

These are ordered by impact (customers × churn rate).

1. **Move 1-product customers to 2 products**: cross-sell a second product. Metric: 2-product conversion rate.
2. **Re-activate inactive members**: app push notifications and usage rewards. Metric: active-member conversion rate.
3. **Retain customers in their 50s**: wealth management and retirement planning. Metric: churn rate by age band.
4. **Investigate churn in Germany**: exit surveys and competitor benchmarking. Metrics: Germany churn rate, NPS.
5. **Review customers with 3–4 products**: check for mis-selling or complaints. Metrics: churn rate, complaint count.

> All of these are hypotheses drawn from **correlations**. Each should be validated with an A/B test before rollout.

## 5. Dashboards

| File | Contents |
|---|---|
| [dashboard/eda_dashboard.html](dashboard/eda_dashboard.html) | Main EDA dashboard on a dark background. The dropdown has a home view, 10 single-variable views and 10 variable-combination views. Home shows KPIs, the Top 5 churn drivers, churn rate for each Top 5 variable, and action points. |
| [dashboard/chartbook.html](dashboard/chartbook.html) | The same data in 9 chart types: donut, slope, bubble, bar + line combo, overlapping area, heatmap, box plot, 100% stacked bar and lollipop. |

**Design principles**
- Only three colors, each with a meaning: mustard = attention (above average), teal = base, sage = secondary.
- Every chart has hover tooltips with the exact numbers.
- Each view fits on one screen at 100% browser zoom.
- Each combination view has a short reading of at most five numbered lines next to the chart.
- Groups with fewer than 50 customers are drawn as hollow points and flagged as a small sample.

> Each dashboard comes in **English** (`.html`) and **Korean** (`.ko.html`). Both versions are sources that run on the Claude Artifact dashboard runtime (`dash.calc`, `dash.draw`) with d3 v7. Opening a file directly in a browser will not load the data. Please read them as code showing the chart logic and calculations.

## 6. Repository structure

```
├── README.md / README.ko.md       ← project overview (English / Korean)
├── churn_train.csv                ← analysis data (15,000 rows, includes Exited) · not in repo
├── churn_test.csv                 ← no Exited column → excluded · not in repo
├── dashboard/
│   ├── eda_dashboard(.ko).html    ← main EDA dashboard source (English / Korean)
│   └── chartbook(.ko).html        ← 9-chart chart book source (English / Korean)
├── analysis/
│   ├── churn_eda.py               ← pandas script reproducing the analysis
│   └── combo_rates.awk            ← script actually used to verify combination rates
└── docs/
    ├── process(.ko).md            ← analysis log: what, why, how (English / Korean)
    └── portfolio_notes(.ko).md    ← interview talking points (English / Korean)
```

## 7. Reproduce

> **The data is not included.** Kaggle competition data may not be redistributable, so `churn_train.csv` and `churn_test.csv` were left out. Download the Bank Customer Churn Playground data from Kaggle and place the files here under the same names; the commands below then work as-is.

```bash
pip install pandas numpy
python analysis/churn_eda.py
```

`analysis/churn_eda.py` **has not been run yet**, because the environment where this repo was built had no Python. The dashboard numbers were cross-checked separately with the dashboard's own calculations and with `combo_rates.awk`:

```bash
awk -f analysis/combo_rates.awk churn_train.csv | sort
```

## 8. Limitations

- **Synthetic data.** It appears to come from a Kaggle Playground competition: customer IDs are duplicated and surnames are garbled. Conclusions should not be applied directly to a real bank.
- **Correlation ≠ causation.** "Customers with 2 products churn less" does not mean "selling one more product will reduce churn".
- **Small samples.** Rates for small groups, such as 4 products (40 customers) or some 60+ combinations, can swing a lot.
- **Binning affects conclusions.** Whether age is grouped in 10-year or 5-year bands changes which variable ranks first by IV.

## 9. Next steps

- Use logistic regression or tree models to compare effects while controlling for all variables at once.
- Score each customer's churn probability to prioritize retention campaign targets.
- Design an A/B test for a retention campaign: sample size, success metric and duration.
