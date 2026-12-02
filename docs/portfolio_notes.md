# Portfolio & Interview Notes

**English** | [한국어](portfolio_notes.ko.md)

## Skills this project shows

| Skill | Evidence in this project |
|---|---|
| **Growth mindset** | Overall metric → segments → comparison to baseline (20.4% average) → impact → action |
| **Prioritization** | Actions start from the groups with the largest customers × churn rate, not the highest churn rate (4 products churn 97.5% but are only 40 customers) |
| **Awareness of pitfalls** | Found Simpson's paradox, flagged small samples, kept correlation separate from causation |
| **Methodology** | Explained why the #1 factor changes with binning and metric choice (age vs number of products) |
| **Verification habit** | Recalculated dashboard numbers with separate scripts and caught a bug in the verification code itself |
| **Visualization design** | Three-color rule (color = meaning), chart types matched to data shape, tooltips, one-screen layout |
| **Communication** | One question + a five-line reading per view, written for non-specialists |

## 30-second pitch
> "I analyzed churn data for 15,000 bank customers. Overall churn was 20.4%, and the number of products and age were the strongest factors. When I combined variables, I found that my first conclusion, that customers with larger balances churn more, was actually an illusion caused by the number of products. That's Simpson's paradox. I ended with five actions ranked by impact, and I made clear they are hypotheses to validate with A/B tests."

## Likely questions and talking points

**Q. Why did you use IV?**
- It compares numeric and categorical variables on the same scale.
- It has limits: the value depends on how bins are cut, and it does not control for other variables.
- So I cross-checked it with correlation and cross-tab analysis.

**Q. What would you do if a teammate got a different result?**
- First, I reproduced where the difference came from. The cause was the age binning (10-year vs 5-year bands).
- That showed the two variables were effectively tied for first.
- I then showed both results transparently in the dashboards.

**Q. Are your action points certain?**
- No. They are hypotheses drawn from correlations.
- For example, "move 1-product customers to 2 products" should be tested by running a cross-sell campaign as an A/B test and comparing churn rates.

**Q. What are the limits of this data?**
- It is synthetic (duplicated IDs, garbled surnames).
- It has no time dimension, so cohort analysis and time-to-churn analysis are not possible.

## Doing the same in industry tools
- **SQL**: `GROUP BY gender, age_band` with `AVG(exited)` gives the same cross-tab churn rates.
- **Python/pandas**: one line, `df.groupby(['Gender', 'age_band'])['Exited'].agg(['size', 'mean'])`. See `analysis/churn_eda.py`.
- **Tableau / Looker**: create an age-band calculated field, put gender on color and churn rate as an average measure. Add the overall average as a reference line.

## Possible extensions
- Logistic regression to see each variable's effect while controlling for the others.
- A churn prediction model (tree-based) with SHAP to explain each customer's risk factors.
- A written A/B test design for a retention campaign, including a sample size calculation.
