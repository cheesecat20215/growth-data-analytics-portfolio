# Analysis Log

**English** | [한국어](process.ko.md)

This document records the order of the work and the decisions made along the way. It is the backbone for answering "How did you approach the analysis?" in an interview.

## Step 0: Check the data
- Two files were provided.
  - `churn_train.csv`: 15,000 rows with the churn label (`Exited`).
  - `churn_test.csv`: no `Exited` column, so churn rate cannot be calculated. It was excluded.
- Numeric columns are stored as decimals such as `40.0` and `1.0`, so they were rounded to integers.
- **Is the data synthetic?**
  - Customer IDs are duplicated and surnames are garbled.
  - The distributions look unusually clean.
  - For these reasons the data was judged synthetic, and this was recorded as a limitation.
- Columns left out of the analysis:
  - Row number, customer ID and surname: identifiers with no relationship to churn.
  - `Exited`: the outcome variable, so it was removed from the list of explanatory variables.

## Step 1: First questions: gender, balance, age
- The first three questions were: Does churn differ by gender? Do customers with larger balances churn more? Do older customers churn more?
- Results:
  - Female 28.3%, male 14.1%.
  - More than half of customers have a zero balance, and the 100k–125k balance band churns the most.
  - Churn peaks in the 50s.
- Lesson: **customers with more money churn more** is counter-intuitive. Step 6 later shows this result was an illusion.

## Step 2: Main EDA dashboard
- Requirements for the dashboard:
  - Top 5 churn drivers
  - Churn rate for each Top 5 variable
  - Action points
  - A dropdown for each variable's detail view
  - Hover tooltips
  - 1–3 colors
- **Information Value (IV) was used as the strength measure.**
  - IV summarizes, in one number, how differently churned and retained customers are spread across a variable's bins.
  - It was chosen because it compares numeric and categorical variables on the same scale.
  - IV of 0.1 or more is usually read as "medium or stronger".
- Numeric variables were binned. For example, age in 10-year bands, and balance as 0 / <100k / 100k–125k / 125k–150k / 150k+.
- **Highest vs lowest bin comparisons only used bins with at least 100 customers.** This avoids illusions caused by small samples.
- Action points were ordered by **customers × churn rate (impact)**, not by churn rate alone.
  - For example, customers with 4 products have the highest churn rate, 97.5%.
  - But there are only 40 of them, so they rank below 1-product customers (6,000+).

## Step 3: Usability and design (feedback rounds)
- Feedback said the page was too busy, so it was compacted to **one screen at 100% zoom**.
- Key numbers and headings were made bold.
- Common color pairs (grey/blue, coral/navy) were replaced with mustard, teal and sage.
  - **Mustard is used only to mean "above average = attention".**
- "Top influencing variable" was renamed to "Top churn factor".
  - However, IV measures association, not cause.
  - So the label also says "#1 by IV (association)".

## Step 4: Double-check every number
- Every number in the dashboard was recalculated with separate scripts (awk / PowerShell) and compared.
- The check found a real bug.
  - PowerShell variable names are case-insensitive.
  - So `$e` and `$E` overwrote each other, which produced wrong IV values and medians.
  - The variables were renamed to fix it.
- Lesson: **verification code needs verifying too.**

## Step 5: Why teammates got a different answer
- With the same data, teammates found "age" as the top churn factor, while this dashboard showed "number of products".
- Cause:
  - The two variables are almost equally strong.
  - With age in **10-year bands**, number of products ranks first. With **5-year bands**, or using correlation, age ranks first.
- Finer bins tend to raise IV slightly, so IV comparisons need consistent binning.
- Conclusion:
  - It is not that one answer is right. **The two variables are effectively tied for first.**
  - The chart book's slope chart shows both methods' rankings side by side.

## Step 6: Chart book: the same data in many chart types
- The same data was drawn in 9 chart types. Why each one was used:
  - Donut: share of the whole
  - Slope: comparing rankings from two methods
  - Bubble: group size and churn rate together
  - Combo: customer count and churn rate on one axis
  - Overlapping area: comparing distributions
  - Heatmap: crossing two variables
  - Box plot: center and spread of a distribution
  - 100% stacked bar: composition
  - Lollipop: many categories with a light look

## Step 7: Variable combinations (2–3 variables)
- Ten views combining variables were added. Each view has one question, one chart and a five-line reading.
- The most important finding was **Simpson's paradox**.
  - Balance alone: with balance 28.8%, zero balance 15.8%.
  - Among 1-product customers only: zero balance 47.8%, with balance 31.9%. The direction flips.
  - This happens because most zero-balance customers (7,046) are in the low-churn 2-product group.
  - The Step 1 conclusion "more money, more churn" was an illusion created by a **hidden variable: number of products**.
- Other findings:
  - Country × Age: the Germany effect is independent of age.
  - Active × Tenure: tenure has almost no effect even after controlling for activity.
  - Combining three variables clearly separates the riskiest group (Germany / female / inactive 62.5%) from the safest (France / male / active 5.7%).
- Chart types were chosen to fit the data:
  - Ordered x-axis (age, tenure): line chart
  - Category comparison: grouped bars
  - Cross-tab with many cells: heatmap

## Verified key numbers
| Metric | Value |
|---|---|
| Overall | 15,000 customers / 3,058 churned / 20.4% |
| Number of products | 1: 38.1% · 2: 4.3% · 3: 95.4% (218 customers) · 4: 97.5% (40 customers) |
| Age | Under 30: 3.6% · 40s: 37.3% · 50s: 75.4% |
| Country | Germany 42.0% · France 15.5% · Spain 15.9% |
| Active | Inactive 28.7% · Active 12.1% |
| Gender | Female 28.3% · Male 14.1% |
| Gender × Age | Men 30s 4.9% → 50s 66.5% · Women 11.0% → 82.2% |
| Country × Gender × Active | Highest: Germany / female / inactive 62.5% · Lowest: France / male / active 5.7% |
