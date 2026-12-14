"""③ 퍼널 분석 — 방문부터 구매까지, 어느 단계에서 가장 많이 떠나는가.

공개된 '세션 단위 행동 로그'는 로그인이 필요한 곳이 대부분이라,
실무에서 흔한 패턴(모바일 결제 이탈 등)을 반영한 **시뮬레이션 데이터**를 고정 시드로 생성해 쓴다.
(시드 고정 → 누가 실행해도 같은 결과 = 재현 가능)
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import ACCENT, BAD, SERIES, easy, interview, p, save, title

STEPS = ["방문", "상품 조회", "장바구니", "결제 시작", "구매 완료"]
CHANNELS = {"검색광고": 0.35, "SNS": 0.25, "오가닉": 0.25, "이메일": 0.15}
# 각 단계로 넘어갈 기본 확률
BASE = [0.62, 0.28, 0.55, 0.62]
# 채널·기기별 보정 배수 (단계별)
CH_MULT = {"검색광고": [1.0, 1.05, 1.0, 1.0], "SNS": [0.85, 0.75, 0.95, 0.95],
           "오가닉": [1.05, 1.0, 1.0, 1.02], "이메일": [1.15, 1.3, 1.1, 1.05]}
DEV_MULT = {"모바일": [1.0, 1.0, 0.95, 0.70], "데스크톱": [1.0, 1.0, 1.05, 1.25]}


def simulate(n: int = 60_000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ch = rng.choice(list(CHANNELS), size=n, p=list(CHANNELS.values()))
    dev = rng.choice(["모바일", "데스크톱"], size=n, p=[0.68, 0.32])
    reached = np.ones(n, dtype=int)  # 몇 번째 단계까지 갔나 (1 = 방문만)
    alive = np.ones(n, dtype=bool)
    for i, base in enumerate(BASE):
        prob = base * np.array([CH_MULT[c][i] for c in ch]) * np.array([DEV_MULT[d][i] for d in dev])
        go = alive & (rng.random(n) < np.clip(prob, 0, 0.98))
        reached[go] = i + 2
        alive = go
    return pd.DataFrame({"channel": ch, "device": dev, "reached": reached})


def funnel_table(df: pd.DataFrame) -> pd.DataFrame:
    counts = [(df["reached"] >= i + 1).sum() for i in range(len(STEPS))]
    t = pd.DataFrame({"step": STEPS, "users": counts})
    t["step_rate"] = t["users"] / t["users"].shift(1)       # 직전 단계 대비 전환율
    t["overall_rate"] = t["users"] / t["users"].iloc[0]     # 방문 대비 누적 전환율
    t["drop"] = 1 - t["step_rate"]
    return t


def run() -> str:
    df = simulate()
    t = funnel_table(df)
    worst = t.iloc[1:].sort_values("drop", ascending=False).iloc[0]

    # 차트 1: 전체 퍼널
    fig, ax = plt.subplots(figsize=(9, 4.2))
    colors = [ACCENT] * len(t)
    colors[t.index[t["step"] == worst["step"]][0]] = BAD
    ax.bar(t["step"], t["users"], color=colors)
    for i, r in t.iterrows():
        ax.text(i, r["users"], f"{r['users']:,}\n({p(r['overall_rate'])})", ha="center", va="bottom", fontsize=9)
        if i > 0:
            ax.annotate(f"전환 {p(r['step_rate'])}", (i - 0.5, t["users"].max() * 0.55), ha="center",
                        fontsize=9, color=BAD if r["step"] == worst["step"] else "#374151")
    ax.set_ylim(0, t["users"].max() * 1.2)
    ax.set_yticks([])
    title(ax, "구매 퍼널 — 막대 위: 인원(방문 대비 %), 막대 사이: 직전 단계 대비 전환율")
    chart_all = save(fig, "funnel_overall.png")

    # 차트 2: 기기별 단계 전환율
    dev = {d: funnel_table(g) for d, g in df.groupby("device")}
    fig, ax = plt.subplots(figsize=(9, 4))
    x = np.arange(1, len(STEPS))
    for k, (d, td) in enumerate(dev.items()):
        ax.bar(x + (k - 0.5) * 0.38, td["step_rate"].iloc[1:], 0.38, label=d, color=SERIES[k])
        for xi, v in zip(x, td["step_rate"].iloc[1:]):
            ax.text(xi + (k - 0.5) * 0.38, v + 0.01, p(v, 0), ha="center", fontsize=8.5)
    ax.set_xticks(x, [f"{STEPS[i - 1]}→{STEPS[i]}" for i in x], fontsize=9)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
    ax.legend(frameon=False)
    title(ax, "기기별 단계 전환율 — 어디서 차이가 벌어지나")
    chart_dev = save(fig, "funnel_by_device.png")

    mob, desk = dev["모바일"], dev["데스크톱"]
    pay_gap = desk["step_rate"].iloc[4] - mob["step_rate"].iloc[4]
    # 모바일 결제 전환율이 데스크톱 수준이 되면 늘어나는 구매 수 (what-if)
    mob_checkout = mob["users"].iloc[3]
    extra = int(mob_checkout * pay_gap)

    ch_rows = ["| 채널 | 방문 | 구매 | 방문→구매 전환율 |", "|---|---:|---:|---:|"]
    ch_rates = {}
    for c, g in df.groupby("channel"):
        tc = funnel_table(g)
        ch_rates[c] = tc["overall_rate"].iloc[-1]
        ch_rows.append(f"| {c} | {tc['users'].iloc[0]:,} | {tc['users'].iloc[-1]:,} | {p(ch_rates[c], 2)} |")
    best_ch = max(ch_rates, key=ch_rates.get)
    worst_ch = min(ch_rates, key=ch_rates.get)

    steps_md = "\n".join(
        ["| 단계 | 인원 | 직전 단계 대비 | 방문 대비 |", "|---|---:|---:|---:|"]
        + [f"| {r['step']} | {r['users']:,} | {'-' if i == 0 else p(r['step_rate'])} | {p(r['overall_rate'], 2)} |" for i, r in t.iterrows()]
    )

    return f"""## ③ 퍼널 분석 — "어디서 손님이 떠나나?"

> ⚠️ 시뮬레이션 데이터 (세션 {len(df):,}개, 고정 시드). 실무에서 흔한 패턴을 반영해 만든 연습용 데이터입니다.

![전체 퍼널]({chart_all})

{steps_md}

![기기별 전환율]({chart_dev})

{chr(10).join(ch_rows)}

### 핵심 발견
- 가장 많이 떠나는 단계는 **{STEPS[STEPS.index(worst['step']) - 1]} → {worst['step']}** (이탈률 {p(worst['drop'])}). 상품은 보지만 장바구니에 담지 않는다 → 상품 상세 페이지(가격·리뷰·배송 정보) 개선 후보.
- **모바일은 결제 시작 → 구매 완료 전환율이 데스크톱보다 {pay_gap * 100:.0f}%p 낮다** ({p(mob['step_rate'].iloc[4])} vs {p(desk['step_rate'].iloc[4])}). 방문의 대부분이 모바일이라 영향이 크다.
- **What-if:** 모바일 결제 전환율을 데스크톱 수준으로만 올려도 구매가 **약 {extra:,}건 (+{extra / t['users'].iloc[-1] * 100:.0f}%)** 늘어난다 → 간편결제 도입, 입력 항목 축소 같은 **모바일 결제 UX 개선이 우선순위 1위**.
- 채널별로는 **{best_ch}** 전환율이 가장 높고({p(ch_rates[best_ch], 2)}), **{worst_ch}**가 가장 낮다({p(ch_rates[worst_ch], 2)}) → {worst_ch}는 유입은 많아도 구매 의도가 약하니 광고비 대비 효과(ROAS)를 따로 봐야 한다.

{easy("가게 입구 → 진열대 → 장바구니 → 계산대 → 결제 완료까지 손님 수를 단계마다 세는 거예요. 갑자기 확 줄어드는 단계가 '고쳐야 할 곳'이에요. 전체만 보지 말고 모바일/PC처럼 나눠 보면 진짜 원인이 보여요.")}

{interview("퍼널을 기기·채널별로 쪼개 모바일 결제 단계의 전환율 격차를 찾고, 이를 데스크톱 수준으로 개선할 때의 추가 구매 수를 what-if로 정량화해 우선순위를 제안했습니다.")}
"""
