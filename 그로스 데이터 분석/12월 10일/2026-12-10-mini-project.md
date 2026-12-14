**English** | [한국어](2026-12-10-mini-project.ko.md)

# 📘 Dashboard Mini-Project — From Topic & PRD to an HTML Dashboard Demo (2026-12-10)

> **One-line summary:** In two days, pick **one question** and take it all the way through **PRD (plan) → analysis → HTML dashboard → presentation**. The key: **define the problem and the flow before building any screen.**

## 🧭 The flow of the day — memorize this line

**Pick → Plan → Analyze → Show → Tell**

| # | Part | One word | Key terms | Output |
|---|---|---|---|---|
| 🟥 1 | Project overview | **Understand** | 5 stages, one output every half day | — |
| 🟧 2 | Topic selection | **Pick** | Own topic · synthetic data · provided e-commerce data, 3 sample topics | One-sentence question |
| 🟨 3 | Writing the PRD | **Plan** | WHY·WHAT·HOW in 8 sections, Must/Should/Could, 3–5 KPIs | **1 PRD** |
| 🟩 4 | Deliverable & demo | **Show & tell** | What → So what → Now what, HTML dashboard, 4 feedback lenses | **dashboard.html** + talk |

```mermaid
flowchart LR
  A["1️⃣ Topic<br/>what to analyze?"] --> B["2️⃣ PRD<br/>what · why · which features?"] --> C["3️⃣ Analysis<br/>2–3 insights"] --> D["4️⃣ Visualization<br/>HTML dashboard"] --> E["5️⃣ Presentation<br/>demo · feedback"]
  style A fill:#FFA8A8,stroke:#C92A2A,stroke-width:2px,color:#212529
  style B fill:#FFC078,stroke:#D9480F,stroke-width:3px,color:#212529
  style C fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  style D fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  style E fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  linkStyle default stroke:#495057,stroke-width:2px
```

### 🎨 Color code — same meaning in every note

| Color | Meaning |
|---|---|
| 🟨 Yellow | **Question / decision point** |
| 🟦 Blue | **Process / step** |
| 🟪 Purple | **Raw data** |
| 🟩 Green | **Good result / answer** ✅ |
| 🟧 Orange | **Key concept — remember this** |
| 🟥 Red | **Risk / warning / don't miss** |

🌈 Part colors follow the rainbow (🟥1 🟧2 🟨3 🟩4). See the [12/09 note](2026-12-09-ml-techniques.md) for the research behind it.

---

## 🔥 Top 7 to remember

1. **Final deliverable = an HTML dashboard with insights + a presentation.** Not a pretty screen — a screen that **answers the question**.
2. **This morning (the PRD) matters most.** A fuzzy PRD makes a fuzzy analysis and a fuzzy dashboard.
3. **8 PRD sections = WHY (overview, problem) → WHAT (features, KPIs, scenario) → HOW (method, design, constraints).**
4. **Write the problem as observation → problem → analysis question.**
5. **Prioritize features (Must → Should → Could)** so the core ships even when time runs out.
6. **3–5 KPIs, at least one per question, each with a comparison baseline** (vs last month, target, average).
7. **Insight = What (number) → So what (meaning) → Now what (action).** Don't stop at observation.

---

## 🟥 Part 1. Overview — two days, one question, one dashboard

💡 **In plain words:** one output every half day, and each step builds on the previous step's output.

| When | Task | Output |
|---|---|---|
| 🗓️ Day 1 AM | Pick a topic, write the PRD | 🟧 **PRD** |
| 🗓️ Day 1 PM | Load data, clean, EDA, test hypotheses | 2–3 insights |
| 🗓️ Day 2 AM | Turn insights into KPIs and charts | `dashboard.html` |
| 🗓️ Day 2 PM | Demo: problem → insight → recommendation | Talk & feedback |

---

## 🟧 Part 2. Choosing a topic — what problem or question will you solve?

💡 **In plain words:** two questions decide your path — "Do I have a clear interest?" and "Can I get the data?"

```mermaid
flowchart TD
  Q1{"Clear topic<br/>in mind?"}
  Q1 -- "no" --> E["🛒 Provided e-commerce data<br/>sales · products · customers"]
  Q1 -- "yes" --> Q2{"Can you get<br/>real data?"}
  Q2 -- "yes" --> R["📂 Own topic + real data<br/>public data · own card history"]
  Q2 -- "no" --> S["🤖 Own topic + synthetic data<br/>realistic data made with AI"]
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef raw fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  class Q1,Q2 q
  class E raw
  class R good
  class S key
  linkStyle default stroke:#495057,stroke-width:2px
```

| Type | Topic | Data | Core question / feature | Sample KPIs | ⚠️ Watch out |
|---|---|---|---|---|---|
| 📊 Analysis | My card spending patterns | 3–6 months of card statements | Which category, weekday and hour gets the spend? Share of fixed costs? | Monthly spend, MoM change, top category, subscriptions total | 🟥 Remove card/approval numbers; mask or use synthetic data in the demo |
| 🗺️ Web service | Map of public housing notices (LH/SH) | LH portal, public data API | Address → coordinates (geocoding), map markers + region/type/deadline filters | Notices by region, closing within 7 days, share by type, avg. competition | 🟥 Scraping and map API keys → **confirm data access on Day 1 morning** |
| 🧮 Simulator | Parking-account rate recommender | Bank rates collected by hand → CSV | Enter budget → expected interest per bank → ranking | Top bank, expected annual interest, gap #1 vs #2, collection date | 🟧 Turn **tiered rates** (3% up to 5M KRW, 1% above) into formulas — the winner changes with budget |
| 🛒 Default | Provided e-commerce dataset | From the course | Sales (when, how much?), products (what drives revenue?), customers (who buys often?) | Monthly revenue & MoM, category share, **RFM & repeat rate** | Read the columns first, then pick questions they can answer |

### Making synthetic data in 5 steps

```mermaid
flowchart LR
  A["1 Define columns<br/>date · category · amount"] --> B["2 Pick size<br/>6 months · ~800 rows"] --> C["3 Plant patterns<br/>late-weekend delivery ↑"] --> D["4 Reality check<br/>describe · histograms"] --> E["5 Label it<br/>'synthetic data' badge"]
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef risk fill:#FFA8A8,stroke:#C92A2A,stroke-width:3px,color:#212529
  class A,B,C,D step
  class E risk
  linkStyle default stroke:#495057,stroke-width:2px
```

⚠️ **Trap:** never present a pattern you planted as a "discovery". State the limits of synthetic data.

🎤 **Interview line:** "I pick topics by interest and data availability; when I use synthetic data I label it and explain its limits."

---

## 🟨 Part 3. Writing the PRD — problem and flow before screens

💡 **In plain words:** a PRD (product requirements document) is the blueprint: **what** you'll build, **why**, and **with which features** — on one page.

```mermaid
flowchart LR
  subgraph WHY["❓ WHY build it"]
    P1["01 Overview & need<br/>background"]
    P2["02 Problem<br/>whose problem?"]
  end
  subgraph WHAT["🎯 WHAT to build"]
    P3["03 Features<br/>Must · Should · Could"]
    P4["04 Layout & KPIs<br/>which metrics where?"]
    P5["05 User scenario<br/>in what order?"]
  end
  subgraph HOW["🛠️ HOW to build it"]
    P6["06 Method<br/>data · tools · steps"]
    P7["07 Design guide<br/>color · layout · charts"]
    P8["08 Constraints<br/>blockers & fallbacks"]
  end
  WHY --> WHAT --> HOW
  classDef q fill:#FFE066,stroke:#E67700,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  class P1,P2 q
  class P3,P4,P5 key
  class P6,P7,P8 step
  style WHY fill:#FFF9DB,stroke:#E67700
  style WHAT fill:#FFF4E6,stroke:#D9480F
  style HOW fill:#E7F5FF,stroke:#1971C2
  linkStyle default stroke:#495057,stroke-width:2px
```

**01–02 Problem: observation → problem → question**

| Step | Card-spending example |
|---|---|
| 🟪 Observation | Card bill up **20%** on average over the last 3 months |
| 🟥 Problem | Missing my 500K KRW monthly savings goal (as a new graduate) |
| 🟨 Question | **In which categories and time slots** did spending grow? |

**03 Features with priorities**

| Priority | Feature | Description |
|---|---|---|
| 🟥 **Must** | Monthly spend trend | Pick a month → total and MoM change |
| 🟥 **Must** | Category share | Bar/donut; click for transactions |
| 🟧 Should | Weekday × hour heatmap | When spending clusters |
| 🟧 Should | Fixed vs variable costs | Auto-tag subscriptions, phone, rent |
| 🟦 Could | Budget alerts | Turn red when over budget |

**04 KPIs — three rules:** (1) numbers that answer the question, (2) only 3–5, most important on the **left**, (3) always add a baseline (vs last month / target / average).

| 🟧 Spend this month | vs last month | Top category | Daily average |
|:-:|:-:|:-:|:-:|
| **1.82M KRW** | 🟥 ▲ 12% | Delivery & dining | 61K KRW |
| 💬 **Insight:** 40% of November's increase came from Friday/Saturday late-night delivery | | | |

**05 User scenario**

```mermaid
flowchart LR
  U["👤 New grad A<br/>salary 2.5M · savings goal 500K"] --> S1["Opens link<br/>at month end"] --> S2["Checks KPIs<br/>spend +12%"] --> S3["Top category?<br/>delivery & dining"] --> S4["Clicks for detail<br/>Fri/Sat nights"] --> S5["✅ Decides<br/>delivery budget 150K"]
  classDef raw fill:#D0BFFF,stroke:#6741D9,stroke-width:2px,color:#212529
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class U raw
  class S1,S2,S3,S4 step
  class S5 good
  linkStyle default stroke:#495057,stroke-width:2px
```

**06 Method:** 🟪 collect (download/API/synthetic, CSV·Excel) → 🟦 clean (pandas) → 🟦 analyze (groupby, tests) → 🟦 visualize (Plotly, Chart.js) → 🟩 one HTML file (Claude Code).

**07 Design guide — readable beats pretty**

| Area | Rule |
|---|---|
| 🎨 Color | **1 main + 1 accent**, rest grey; color only when it means something |
| 📐 Layout | **KPIs → trend → detail**; important things top-left |
| 📊 Charts | Trend → line · compare → bar · share → donut (≤5) · distribution → histogram · relationship → scatter |
| 🔤 Text | **Chart title = the insight** (❌ "Monthly spend" → ✅ "Delivery drove November's spend up"); show units, period, source; 1 font, 3 sizes |

**08 Constraints & fallbacks**

| Constraint | Example | Fallback |
|---|---|---|
| 📂 Data | Download limits, missing categories | Download in 6-month chunks; tag merchants by keyword |
| 🔒 Privacy | Card numbers, merchants, locations | Mask; use synthetic data on screen |
| ⏰ Time | Analysis + dashboard in 2 days | Must first; Could only if time allows |
| 🔧 Tech | API keys, rate limits, geocoding, library errors | Get keys on Day 1 morning; save data as CSV |

**🤖 PRD draft prompt (save as a Skill)**

```text
Role: You are a PM planning a data-analysis dashboard.
Context: I'm building an HTML dashboard on '(topic)' in 2 days. My data is (period, columns).
Ask: Draft a PRD as a table with these 8 sections: overview & need / problem / features (Must·Should·Could) /
     layout (KPIs) / user scenario / method / design guide / constraints.
Rules: Don't include KPIs my data can't compute; leave missing information as questions.
```

⚠️ Don't paste the AI's problem statement as-is — **refine the problem and KPIs yourself.**

🎤 **Interview line:** "Before building a dashboard I write a PRD defining the problem, user, KPIs and priorities, so the core question gets answered even under time pressure."

---

## 🟩 Part 4. Deliverable & presentation — connect insight to a decision

💡 **In plain words:** don't stop at the numbers — finish with **"so what should we do?"**

**Why HTML:** 📎 one file anyone can open · 🖱️ filters and tooltips for exploration · 🎬 click through it live in the demo.

```mermaid
flowchart LR
  W["📊 What<br/>Nov spend +12%<br/>40% of it Fri/Sat night delivery"] --> S["💡 So what<br/>late-weekend habit spending<br/>is why savings fall short"] --> N["✅ Now what<br/>weekend delivery budget 150K<br/>turn on overspend alerts"]
  classDef step fill:#A5D8FF,stroke:#1971C2,stroke-width:2px,color:#212529
  classDef key fill:#FFC078,stroke:#D9480F,stroke-width:2px,color:#212529
  classDef good fill:#8CE99A,stroke:#2B8A3E,stroke-width:2px,color:#212529
  class W step
  class S key
  class N good
  linkStyle default stroke:#495057,stroke-width:2px
```

| # | Talk section | Content | PRD link |
|---|---|---|---|
| 🟥 1 | Topic & problem | Why this topic, whose problem | 01·02 |
| 🟧 2 | Data & method | What data, how handled | 06·08 |
| 🟨 3 | Key insights | What → So what → Now what (2–3) | — |
| 🟩 4 | Live demo | Click through the user scenario | 05 |
| 🟦 5 | Retrospective | What to improve next time | — |

**Feedback lenses** (give "1 strength + 1 improvement"): 🟨 problem — is the question one clear sentence? · 🟩 evidence — is each insight backed by data? · 🟦 visuals — does each chart fit its question? · 🟧 completeness — do the Must features work?

🎤 **Interview line:** "I write every insight as What, So what, Now what, so the presentation ends with an action, not a number."

---

## 🎯 Topic recommendations for my project (growth-analyst portfolio lens)

💡 **In plain words:** choose something you can finish in two days (low data risk) that shows growth concepts interviewers ask about — retention, cohorts, funnels, A/B tests.

| Pick | Topic | Data | Growth skills shown | Doable in 2 days |
|---|---|---|---|---|
| ⭐ 1 | **🛒 E-commerce retention dashboard** — "Why don't first-time buyers come back?" | Provided e-commerce data | **Cohort retention, repeat rate, RFM segments** | 🟩 High (if customer ID + order date exist) |
| ⭐ 2 | **🏦 Bank churn early warning + campaign simulator** — "How many churners can our coupon budget save?" | My bank churn data (EDA done) | 12/09 classifier (recall/precision) → **churners caught and cost when targeting the top N%** | 🟩 High (data already cleaned) |
| 3 | **🧪 Onboarding A/B test dashboard** — "Did the new onboarding lift conversion?" | Synthetic | **Funnel, conversion, significance (CLT)** | 🟨 Medium (must state synthetic limits) |
| — | Card spending / housing map / parking account | — | Personal-finance or web-service flavor | 🟥 Privacy and API-key risk |

- 🟩 **Want one more skill on the portfolio → #1.** The churn project already shows EDA; cohorts and RFM widen it.
- 🟧 **Want to deepen an existing project → #2.** It goes analysis → prediction → action simulation, the strongest answer to "so what?".
- ⚠️ If the e-commerce data lacks **customer ID and order date**, #1 is hard — check the columns as soon as you get it.

---

## 🃏 Self-test cards

| Question | Answer |
|---|---|
| Final deliverable? | HTML dashboard with insights + presentation |
| Why is the PRD morning most important? | A fuzzy PRD makes fuzzy analysis and screens |
| 8 PRD sections in three groups? | WHY (overview, problem) / WHAT (features, KPIs, scenario) / HOW (method, design, constraints) |
| Three steps of a problem statement? | Observation → problem → analysis question |
| Feature priority levels? | Must → Should → Could |
| Three KPI rules? | Answers the question, only 3–5, add a baseline |
| Chart for share, and its limit? | Donut, 5 slices or fewer |
| A good chart title? | The insight as a sentence |
| Three steps of an insight? | What → So what → Now what |
| Forbidden with synthetic data? | Presenting planted patterns as discoveries |
| Four feedback lenses? | Problem, evidence, visuals, completeness |

---

## 🧰 One-page PRD template

```text
01 Overview & need : (background) → (why current tools fall short)
02 Problem         : observation ___ → problem ___ → question ___ ?
03 Features        : [Must] ___, ___ / [Should] ___ / [Could] ___
04 Layout & KPIs   : ___, ___, ___ (baseline: vs last month/target/average) · KPIs → trend → detail
05 User scenario   : (who) opens the dashboard (when), sees ___, clicks ___, finds ___, and decides ___.
06 Method          : (data) → pandas cleaning → (Plotly/Chart.js) → one HTML file
07 Design guide    : 1 main + 1 accent color, chart titles are insights
08 Constraints     : (constraint) → (fallback)
```
