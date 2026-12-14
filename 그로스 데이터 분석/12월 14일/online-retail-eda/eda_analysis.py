"""EDA computations for the Online Retail II dataset.

Produces a dict of DataFrames / scalars consumed by eda_build_excel.py.
"""
import numpy as np
import pandas as pd

ORIG_COLS = ["Invoice", "StockCode", "Description", "Quantity",
             "InvoiceDate", "Price", "Customer ID", "Country"]
NON_PRODUCT_RE = (r"^(POST|DOT|M|m|C2|C3|D|S|B|BANK CHARGES|ADJUST\d*|AMAZONFEE"
                  r"|PADS|CRUK|TEST\d+|GIFT|gift_.*)$")
WEEKDAYS_KO = ["월", "화", "수", "목", "금", "토", "일"]


def load(src: str) -> pd.DataFrame:
    sheets = pd.read_excel(src, sheet_name=None, engine="calamine")
    df = pd.concat([d.assign(SourceSheet=n) for n, d in sheets.items()],
                   ignore_index=True)
    for c in ["Invoice", "StockCode", "Description", "Country"]:
        df[c] = df[c].astype("string")
    return df


def overview(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in ORIG_COLS:
        s = df[c]
        sample = s.dropna().iloc[0]
        rows.append({"컬럼": c, "자료형": str(s.dtype), "전체 행": len(s),
                     "결측 수": int(s.isna().sum()), "고유값 수": int(s.nunique()),
                     "예시": str(sample)})
    return pd.DataFrame(rows)


def matched_originals(sales: pd.DataFrame, cancels: pd.DataFrame) -> pd.Index:
    """Index of sale lines reversed by a cancellation, matched one-to-one.

    A cancel line (qty -q) reverses the earliest unmatched sale line of the same
    customer, stock code, unit price and quantity q that happened before it.
    """
    key = ["Customer ID", "StockCode", "Price", "Q"]
    c = cancels.dropna(subset=["Customer ID"])
    c = c.assign(Q=-c["Quantity"])[key + ["InvoiceDate"]].sort_values("InvoiceDate")
    s = sales.dropna(subset=["Customer ID"])
    s = s.assign(Q=s["Quantity"])[key + ["InvoiceDate"]].sort_values("InvoiceDate")
    c["k"] = c.groupby(key).cumcount()
    s["k"] = s.groupby(key).cumcount()
    m = s.reset_index().merge(c, on=key + ["k"], suffixes=("", "_c"))
    return pd.Index(m.loc[m["InvoiceDate"] <= m["InvoiceDate_c"], "index"])


def clean(df: pd.DataFrame):
    steps = []
    d = df.drop_duplicates(subset=ORIG_COLS)
    steps.append(("완전 중복 행 제거 (시트 간 2010-12 중복 포함)", len(df) - len(d)))
    is_cancel = d["Invoice"].str.startswith("C")
    cancels = d[is_cancel]
    d2 = d[~is_cancel]
    steps.append(("취소 송장 (Invoice 'C' 시작) 분리", int(is_cancel.sum())))
    reversed_idx = matched_originals(d2, cancels)
    d2 = d2.drop(index=reversed_idx)
    steps.append(("취소와 짝이 맞는 원 주문 라인 제거 (같은 고객·상품·단가·수량)", len(reversed_idx)))
    is_adj = d2["Invoice"].str.startswith("A")
    d2 = d2[~is_adj]
    steps.append(("회계 조정 송장 (Invoice 'A' 시작) 제거", int(is_adj.sum())))
    is_np = d2["StockCode"].str.match(NON_PRODUCT_RE)
    d2 = d2[~is_np]
    steps.append(("비상품 코드 제거 (배송비·수수료·수동입력·테스트 등)", int(is_np.sum())))
    bad = (d2["Quantity"] <= 0) | (d2["Price"] <= 0)
    d2 = d2[~bad].copy()
    steps.append(("수량 ≤ 0 또는 단가 ≤ 0 제거 (재고 조정·무상 출고)", int(bad.sum())))
    d2["Revenue"] = d2["Quantity"] * d2["Price"]
    d2["Month"] = d2["InvoiceDate"].dt.to_period("M")
    return d, d2, cancels, pd.DataFrame(steps, columns=["정제 단계", "제거 행 수"])


def describe(sales: pd.DataFrame) -> pd.DataFrame:
    order_val = sales.groupby("Invoice")["Revenue"].sum()
    series = {"수량 (Quantity)": sales["Quantity"], "단가 (Price, £)": sales["Price"],
              "라인 매출 (£)": sales["Revenue"], "주문당 금액 (£)": order_val}
    rows = []
    for name, s in series.items():
        q1, q3 = s.quantile([.25, .75])
        upper = q3 + 1.5 * (q3 - q1)
        rows.append({"지표": name, "건수": len(s), "평균": s.mean(), "표준편차": s.std(),
                     "최소": s.min(), "1%": s.quantile(.01), "25%": q1,
                     "중앙값": s.median(), "75%": q3, "99%": s.quantile(.99),
                     "최대": s.max(), "왜도": s.skew(),
                     "IQR 상한": upper, "이상치 수 (IQR)": int((s > upper).sum())})
    return pd.DataFrame(rows)


def monthly(sales: pd.DataFrame) -> pd.DataFrame:
    g = sales.groupby("Month").agg(매출=("Revenue", "sum"), 주문수=("Invoice", "nunique"),
                                   고객수=("Customer ID", "nunique"),
                                   판매수량=("Quantity", "sum"))
    out = g.reset_index()
    out["Month"] = out["Month"].astype(str)
    return out.rename(columns={"Month": "월"})


def time_patterns(sales: pd.DataFrame):
    s = sales.assign(wd=sales["InvoiceDate"].dt.weekday,
                     hr=sales["InvoiceDate"].dt.hour)
    pivot = s.pivot_table(index="wd", columns="hr", values="Revenue",
                          aggfunc="sum", fill_value=0)
    pivot = pivot.reindex(range(7), fill_value=0)
    pivot.index = [WEEKDAYS_KO[i] for i in pivot.index]
    wd = s.groupby("wd").agg(매출=("Revenue", "sum"), 주문수=("Invoice", "nunique"))
    wd = wd.reindex(range(7), fill_value=0)
    wd.index = [WEEKDAYS_KO[i] for i in wd.index]
    hr = s.groupby("hr").agg(매출=("Revenue", "sum"), 주문수=("Invoice", "nunique"))
    return pivot, wd.reset_index(names="요일"), hr.reset_index(names="시간")


def countries(sales: pd.DataFrame) -> pd.DataFrame:
    g = sales.groupby("Country").agg(매출=("Revenue", "sum"), 주문수=("Invoice", "nunique"),
                                     고객수=("Customer ID", "nunique"))
    return g.sort_values("매출", ascending=False).reset_index(names="국가")


def products(sales: pd.DataFrame):
    desc = (sales.groupby("StockCode")["Description"]
            .agg(lambda s: s.mode().iloc[0] if s.notna().any() else ""))
    g = sales.groupby("StockCode").agg(판매수량=("Quantity", "sum"), 매출=("Revenue", "sum"),
                                       주문수=("Invoice", "nunique"),
                                       평균단가=("Price", "mean"))
    g.insert(0, "상품명", desc)
    g = g.reset_index(names="상품코드")
    top_rev = g.sort_values("매출", ascending=False).head(20)
    top_qty = g.sort_values("판매수량", ascending=False).head(20)
    ranked = g.sort_values("매출", ascending=False)
    cum = ranked["매출"].cumsum() / ranked["매출"].sum()
    grade = np.where(cum <= .8, "A", np.where(cum <= .95, "B", "C"))
    abc = (ranked.assign(등급=grade).groupby("등급")
           .agg(상품수=("상품코드", "size"), 매출=("매출", "sum")).reset_index())
    return top_rev, top_qty, abc, len(g)


def customers(sales: pd.DataFrame):
    cs = sales.dropna(subset=["Customer ID"])
    snapshot = cs["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = cs.groupby("Customer ID").agg(
        R=("InvoiceDate", lambda s: (snapshot - s.max()).days),
        F=("Invoice", "nunique"), M=("Revenue", "sum"))
    rank = lambda s, asc: pd.qcut(s.rank(method="first", ascending=asc), 5,
                                  labels=[1, 2, 3, 4, 5]).astype(int)
    r, f = rank(rfm["R"], False), rank(rfm["F"], True)
    seg = np.select(
        [(r >= 4) & (f >= 4), (r >= 3) & (f >= 3), (r >= 4) & (f <= 2),
         (r <= 2) & (f >= 3), (r <= 2) & (f <= 2)],
        ["챔피언", "충성 고객", "신규·최근 고객", "이탈 위험", "휴면"], default="관심 필요")
    g = cs.groupby("Customer ID")
    rfm = rfm.assign(
        R_score=r, F_score=f, M_score=rank(rfm["M"], True), 세그먼트=seg,
        Country=g["Country"].agg(lambda s: s.mode().iloc[0]),
        First=g["InvoiceDate"].min().dt.normalize(),
        Last=g["InvoiceDate"].max().dt.normalize())
    seg_tbl = (rfm.groupby("세그먼트").agg(고객수=("R", "size"), 평균_최근성_일=("R", "mean"),
                                         평균_구매횟수=("F", "mean"), 평균_구매액=("M", "mean"),
                                         총매출=("M", "sum"))
               .sort_values("총매출", ascending=False).reset_index())
    bins = [0, 1, 2, 5, 10, 20, np.inf]
    labels = ["1회", "2회", "3~5회", "6~10회", "11~20회", "21회 이상"]
    freq = (rfm.assign(구간=pd.cut(rfm["F"], bins, labels=labels))
            .groupby("구간", observed=False).agg(고객수=("F", "size"), 매출=("M", "sum"))
            .reset_index())
    freq["구간"] = freq["구간"].astype(str)
    m_sorted = rfm["M"].sort_values(ascending=False)
    pareto = pd.DataFrame({
        "상위 고객 비율": [.01, .05, .10, .20, .50],
        "고객수": [int(round(len(m_sorted) * p)) for p in [.01, .05, .10, .20, .50]]})
    pareto["매출"] = [m_sorted.head(n).sum() for n in pareto["고객수"]]
    return rfm, seg_tbl, freq, pareto, snapshot


def cohorts(sales: pd.DataFrame) -> pd.DataFrame:
    cs = sales.dropna(subset=["Customer ID"])[["Customer ID", "Month"]].drop_duplicates()
    first = cs.groupby("Customer ID")["Month"].min().rename("Cohort")
    cs = cs.join(first, on="Customer ID")
    cs["Offset"] = (cs["Month"] - cs["Cohort"]).apply(lambda x: x.n)
    mat = cs.pivot_table(index="Cohort", columns="Offset", values="Customer ID",
                         aggfunc="nunique")
    mat.index = mat.index.astype(str)
    return mat


def cancellations(nodup: pd.DataFrame, cancels: pd.DataFrame):
    c = cancels.assign(Amount=-(cancels["Quantity"] * cancels["Price"]),
                       Month=cancels["InvoiceDate"].dt.to_period("M").astype(str))
    allm = nodup.assign(Month=nodup["InvoiceDate"].dt.to_period("M").astype(str))
    monthly = pd.DataFrame({
        "전체 송장수": allm.groupby("Month")["Invoice"].nunique(),
        "취소 송장수": c.groupby("Month")["Invoice"].nunique(),
        "취소 금액": c.groupby("Month")["Amount"].sum()}).fillna(0).reset_index(names="월")
    by_country = (c.groupby("Country").agg(취소_송장수=("Invoice", "nunique"),
                                           취소_금액=("Amount", "sum"))
                  .sort_values("취소_금액", ascending=False).head(10).reset_index(names="국가"))
    prod = c[~c["StockCode"].str.match(NON_PRODUCT_RE)]
    top_prod = (prod.groupby("StockCode")
                .agg(상품명=("Description", "first"), 취소수량=("Quantity", lambda s: -s.sum()),
                     취소건수=("Invoice", "nunique"), 취소금액=("Amount", "sum"))
                .sort_values("취소건수", ascending=False).head(15).reset_index(names="상품코드"))
    return monthly, by_country, top_prod


def run(src: str) -> dict:
    raw = load(src)
    nodup, sales, cancels, steps = clean(raw)
    pivot, wd, hr = time_patterns(sales)
    top_rev, top_qty, abc, n_products = products(sales)
    rfm, seg_tbl, freq, pareto, snapshot = customers(sales)
    c_month, c_country, c_prod = cancellations(nodup, cancels)
    return dict(
        raw=raw, sales=sales, overview=overview(raw), steps=steps,
        describe=describe(sales), monthly=monthly(sales), heat=pivot, weekday=wd,
        hour=hr, countries=countries(sales), top_rev=top_rev, top_qty=top_qty,
        abc=abc, n_products=n_products, rfm=rfm, seg=seg_tbl, freq=freq,
        pareto=pareto, snapshot=snapshot, cohort=cohorts(sales),
        c_month=c_month, c_country=c_country, c_prod=c_prod,
        n_cancel_inv=cancels["Invoice"].nunique(),
        n_all_inv=nodup["Invoice"].nunique(),
        overlap_rows=int(raw.duplicated(subset=ORIG_COLS).sum()),
        missing_cust_rows=int(raw["Customer ID"].isna().sum()),
    )
