"""Export data for the standalone treemap page (2nd-purchase conversion + RFM).

Usage: python treemap_data.py <source.xlsx> <out.json>
"""
import json
import sys

import pandas as pd

import eda_analysis

FREQ_BUCKETS = [("1회", 1, 1), ("2회", 2, 2), ("3–5회", 3, 5), ("6–10회", 6, 10),
                ("11회+", 11, 10**9)]
STATUS = [("활성", 0, 90), ("주의", 91, 180), ("이탈", 181, 10**9)]
SEG_ORDER = ["챔피언", "충성 고객", "신규·최근 고객", "관심 필요", "이탈 위험", "휴면"]


def label_of(value: int, table: list[tuple[str, int, int]]) -> str:
    return next(lab for lab, lo, hi in table if lo <= value <= hi)


def second_purchase_gaps(cs: pd.DataFrame) -> pd.Series:
    """Days between each repeat customer's first and second order."""
    inv = cs.groupby(["Customer ID", "Invoice"])["InvoiceDate"].min().reset_index()
    inv = inv.sort_values(["Customer ID", "InvoiceDate"])
    inv["k"] = inv.groupby("Customer ID").cumcount()
    first = inv[inv["k"] == 0].set_index("Customer ID")["InvoiceDate"]
    second = inv[inv["k"] == 1].set_index("Customer ID")["InvoiceDate"]
    return (second - first.loc[second.index]).dt.days


def conversion_tree(rfm: pd.DataFrame) -> dict:
    df = rfm.assign(bucket=rfm["F"].map(lambda v: label_of(v, FREQ_BUCKETS)),
                    status=rfm["R"].map(lambda v: label_of(v, STATUS)))
    groups = []
    for lab, *_ in FREQ_BUCKETS:
        part = df[df["bucket"] == lab]
        kids = [{"name": s, "n": int((part["status"] == s).sum()),
                 "rev": float(part.loc[part["status"] == s, "M"].sum())} for s, *_ in STATUS]
        groups.append({"name": lab, "n": int(len(part)), "rev": float(part["M"].sum()),
                       "children": [k for k in kids if k["n"]]})
    return {"total": {"n": int(len(df)), "rev": float(df["M"].sum())}, "groups": groups}


def rfm_tree(rfm: pd.DataFrame) -> dict:
    groups = []
    for seg in SEG_ORDER:
        part = rfm[rfm["세그먼트"] == seg]
        kids = [{"name": f"M{m}", "m": m, "n": int((part["M_score"] == m).sum()),
                 "rev": float(part.loc[part["M_score"] == m, "M"].sum())} for m in range(5, 0, -1)]
        groups.append({"name": seg, "n": int(len(part)), "rev": float(part["M"].sum()),
                       "r": float(part["R"].mean()), "f": float(part["F"].mean()),
                       "m": float(part["M"].mean()),
                       "children": [k for k in kids if k["n"]]})
    return {"total": {"n": int(len(rfm)), "rev": float(rfm["M"].sum())}, "groups": groups}


def main(src: str, out: str) -> None:
    raw = eda_analysis.load(src)
    _, sales, _, _ = eda_analysis.clean(raw)
    cs = sales.dropna(subset=["Customer ID"])
    rfm, _, _, _, snapshot = eda_analysis.customers(sales)
    gaps = second_purchase_gaps(cs)
    one = rfm[rfm["F"] == 1]
    data = {
        "snapshot": f"{snapshot:%Y-%m-%d}",
        "conversion": conversion_tree(rfm),
        "rfm": rfm_tree(rfm),
        "gap": {"n": int(len(gaps)), "median": float(gaps.median()),
                "within": {str(d): float((gaps <= d).mean()) for d in (14, 30, 60, 90, 180)}},
        "oneTimers": {"n": int(len(one)), "rev": float(one["M"].sum()),
                      "medianM": float(one["M"].median()), "medianR": float(one["R"].median()),
                      "repeatMedianM": float(rfm.loc[rfm["F"] >= 2, "M"].median())},
    }
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
