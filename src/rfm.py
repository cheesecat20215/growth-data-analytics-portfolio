"""② RFM 고객 세분화 — 최근성(R)·빈도(F)·금액(M)으로 고객을 등급으로 나눈다."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import SERIES, easy, interview, p, save, title

# 세그먼트 판정 순서가 중요: 위에서부터 먼저 맞는 것으로 분류
SEGMENTS = [
    ("챔피언", lambda r, f: (r >= 4) & (f >= 4), "최근에 자주, 많이 산다 → VIP 혜택·리뷰 요청"),
    ("충성 고객", lambda r, f: (r >= 3) & (f >= 3), "꾸준히 온다 → 멤버십·교차 판매"),
    ("신규·유망", lambda r, f: (r >= 4) & (f <= 2), "최근 처음 왔다 → 두 번째 구매 유도"),
    ("이탈 위험", lambda r, f: (r <= 2) & (f >= 3), "예전엔 자주 왔는데 뜸하다 → 복귀 쿠폰 1순위"),
    ("휴면", lambda r, f: (r <= 2) & (f <= 2), "오래전 한두 번 → 저비용 리마인드만"),
    ("관심 필요", lambda r, f: np.ones_like(r, dtype=bool), "중간 지대 → 개인화 추천"),
]


def score(s: pd.Series, reverse: bool = False) -> pd.Series:
    """값을 5등분해 1~5점. 동점이 많아도 깨지지 않게 순위 기준으로 나눈다."""
    ranks = s.rank(method="first", ascending=not reverse)
    return pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)


def build_rfm(df: pd.DataFrame) -> pd.DataFrame:
    snapshot = df["invoice_date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("customer_id").agg(
        recency=("invoice_date", lambda x: (snapshot - x.max()).days),
        frequency=("invoice", "nunique"),
        monetary=("revenue", "sum"),
    )
    rfm["R"] = score(rfm["recency"], reverse=True)   # 최근일수록 높은 점수
    rfm["F"] = score(rfm["frequency"])
    rfm["M"] = score(rfm["monetary"])
    rfm["segment"] = "관심 필요"
    assigned = pd.Series(False, index=rfm.index)
    for name, rule, _ in SEGMENTS:
        hit = rule(rfm["R"].values, rfm["F"].values) & ~assigned.values
        rfm.loc[hit, "segment"] = name
        assigned |= hit
    return rfm


def run(df: pd.DataFrame) -> str:
    rfm = build_rfm(df)
    order = [s[0] for s in SEGMENTS]
    summary = rfm.groupby("segment").agg(customers=("monetary", "size"), revenue=("monetary", "sum"),
                                          recency=("recency", "median"), frequency=("frequency", "median")).reindex(order).fillna(0)
    summary["cust_share"] = summary["customers"] / summary["customers"].sum()
    summary["rev_share"] = summary["revenue"] / summary["revenue"].sum()

    fig, ax = plt.subplots(figsize=(9, 4.5))
    y = np.arange(len(order))
    ax.barh(y - 0.2, summary["cust_share"], 0.4, color="#C7D2FE", label="고객 수 비중")
    ax.barh(y + 0.2, summary["rev_share"], 0.4, color=SERIES[0], label="매출 비중")
    for i, (c, r) in enumerate(zip(summary["cust_share"], summary["rev_share"])):
        ax.text(c + 0.005, i - 0.2, p(c, 0), va="center", fontsize=8.5)
        ax.text(r + 0.005, i + 0.2, p(r, 0), va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(y, order)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(lambda x, _: f"{x * 100:.0f}%")
    ax.legend(frameon=False, loc="lower right")
    title(ax, "RFM 세그먼트별 고객 수 vs 매출 비중")
    chart = save(fig, "rfm_segments.png")

    # 파레토: 상위 20% 고객이 매출의 몇 %?
    top20 = rfm["monetary"].sort_values(ascending=False)
    top20_share = top20.head(int(len(top20) * 0.2)).sum() / top20.sum()

    rows = ["| 세그먼트 | 고객 수 | 고객 비중 | 매출 비중 | 최근 구매(중앙값) | 구매 횟수(중앙값) | 액션 |",
            "|---|---:|---:|---:|---:|---:|---|"]
    for name, _, action in SEGMENTS:
        s = summary.loc[name]
        rows.append(f"| {name} | {int(s.customers):,} | {p(s.cust_share)} | **{p(s.rev_share)}** | "
                    f"{s.recency:.0f}일 전 | {s.frequency:.0f}회 | {action} |")
    champ, risk = summary.loc["챔피언"], summary.loc["이탈 위험"]

    return f"""## ② RFM 고객 세분화 — "누구에게 먼저 집중할까?"

![RFM 세그먼트]({chart})

{chr(10).join(rows)}

### 핵심 발견
- **상위 20% 고객이 매출의 {p(top20_share)}**를 만든다 (파레토 법칙).
- **챔피언**은 고객의 {p(champ.cust_share)}뿐이지만 매출의 **{p(champ.rev_share)}**를 차지 → 이탈하면 타격이 가장 큰 그룹.
- **이탈 위험** 고객 {int(risk.customers):,}명(매출 비중 {p(risk.rev_share)})은 예전에 자주 샀지만 최근 {risk.recency:.0f}일째 구매가 없다 → **복귀 캠페인의 1순위 타깃**. 새 고객을 데려오는 것보다 비용이 적게 든다.

{easy("단골 가게 사장님이 손님을 '요즘 자주 오는 VIP', '예전엔 자주 왔는데 요즘 안 오는 손님', '한 번 왔다 간 손님'으로 나눠서, 각자에게 맞는 문자를 보내는 것과 같아요. R=얼마나 최근에, F=얼마나 자주, M=얼마나 많이.")}

{interview("RFM으로 고객을 6개 세그먼트로 나눠, 고객 비중은 작지만 매출 비중이 큰 그룹과 복귀 캠페인 우선 타깃을 숫자로 제시했습니다.")}
"""
