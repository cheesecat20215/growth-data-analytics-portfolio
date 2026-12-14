"""④ A/B 테스트 분석 — '새 버전이 정말 더 좋은가, 아니면 우연인가'를 통계로 판단한다.

시나리오(시뮬레이션, 고정 시드): 결제 페이지의 '원클릭 결제' 버튼 도입 실험
- A(대조군): 기존 결제 페이지 / B(실험군): 원클릭 결제 버튼
- 핵심 지표: 구매 전환율 / 가드레일 지표: 평균 주문 금액(AOV) — 전환율은 올랐는데 객단가가 떨어지면 안 되니까
"""
from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import BAD, GOOD, MUTED, SERIES, easy, interview, p, save, title

ALPHA = 0.05
POWER = 0.80
BASELINE = 0.031   # 실험 전 과거 데이터로 알고 있던 기존 전환율
MDE = 0.15         # 최소 탐지 효과: "15% 이상 좋아져야 출시할 가치가 있다"고 사전에 합의


def norm_cdf(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def norm_ppf(q: float) -> float:
    """표준정규분포의 역함수 (이분법, 외부 라이브러리 없이)."""
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if norm_cdf(mid) < q else (lo, mid)
    return (lo + hi) / 2


def two_proportion_test(x_a: int, n_a: int, x_b: int, n_b: int) -> dict:
    """두 그룹 전환율 차이의 z-검정 + 95% 신뢰구간."""
    pa, pb = x_a / n_a, x_b / n_b
    pooled = (x_a + x_b) / (n_a + n_b)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (pb - pa) / se_pooled
    p_value = 2 * (1 - norm_cdf(abs(z)))
    se = math.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)
    zc = norm_ppf(1 - ALPHA / 2)
    diff = pb - pa
    return {"pa": pa, "pb": pb, "diff": diff, "lift": diff / pa, "z": z, "p_value": p_value,
            "ci": (diff - zc * se, diff + zc * se)}


def srm_check(n_a: int, n_b: int) -> float:
    """표본 비율 불일치(SRM) 검사: 50:50으로 나눴는데 실제 인원이 너무 다르면 실험 자체가 고장 난 것."""
    expected = (n_a + n_b) / 2
    chi2 = ((n_a - expected) ** 2 + (n_b - expected) ** 2) / expected
    return 2 * (1 - norm_cdf(math.sqrt(chi2)))  # 자유도 1 카이제곱의 p-value


def sample_size_per_group(base: float, mde_rel: float) -> int:
    """기준 전환율 base에서 상대 mde_rel 만큼의 차이를 80% 확률로 잡아내려면 그룹당 몇 명이 필요한가."""
    p1, p2 = base, base * (1 + mde_rel)
    za, zb = norm_ppf(1 - ALPHA / 2), norm_ppf(POWER)
    pbar = (p1 + p2) / 2
    n = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    return math.ceil(n)


def simulate(seed: int = 7, days: int = 14, daily: int = 3_600) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for d in range(days):
        n = rng.poisson(daily)
        group = rng.choice(["A", "B"], size=n)
        # B는 초반 며칠 '신기 효과(novelty)'로 조금 더 높다가 안정된다
        rate = np.where(group == "A", 0.031, 0.0355 + 0.006 * math.exp(-d / 2))
        converted = rng.random(n) < rate
        aov = np.where(converted, rng.lognormal(mean=np.log(52), sigma=0.45, size=n)
                       * np.where(group == "B", 0.99, 1.0), 0.0)
        rows.append(pd.DataFrame({"day": d + 1, "group": group, "converted": converted, "order_value": aov}))
    return pd.concat(rows, ignore_index=True)


def run() -> str:
    df = simulate()
    g = df.groupby("group").agg(users=("converted", "size"), conv=("converted", "sum"))
    n_a, x_a, n_b, x_b = g.loc["A", "users"], g.loc["A", "conv"], g.loc["B", "users"], g.loc["B", "conv"]
    res = two_proportion_test(int(x_a), int(n_a), int(x_b), int(n_b))
    srm_p = srm_check(int(n_a), int(n_b))
    need = sample_size_per_group(BASELINE, MDE)  # 실험 '전에' 아는 값으로만 계산
    p_text = "< 0.0001" if res["p_value"] < 0.0001 else f"{res['p_value']:.4f}"

    # 가드레일: 구매자의 평균 주문 금액 (Welch 근사 z-검정)
    buyers = df[df["converted"]]
    va, vb = buyers.loc[buyers.group == "A", "order_value"], buyers.loc[buyers.group == "B", "order_value"]
    aov_diff = vb.mean() - va.mean()
    aov_z = aov_diff / math.sqrt(va.var() / len(va) + vb.var() / len(vb))
    aov_p = 2 * (1 - norm_cdf(abs(aov_z)))

    # 누적 일별 추이 (중간에 결과를 훔쳐보면 왜 위험한지)
    daily = df.groupby(["day", "group"])["converted"].agg(["sum", "size"]).unstack()
    cum = daily.cumsum()
    cum_rate = cum["sum"] / cum["size"]
    cum_p = [two_proportion_test(int(cum["sum"].loc[d, "A"]), int(cum["size"].loc[d, "A"]),
                                 int(cum["sum"].loc[d, "B"]), int(cum["size"].loc[d, "B"]))["p_value"] for d in cum.index]

    # 차트 1: 전환율 + 95% 신뢰구간
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for i, (grp, rate, n) in enumerate([("A (기존)", res["pa"], n_a), ("B (원클릭)", res["pb"], n_b)]):
        half = 1.96 * math.sqrt(rate * (1 - rate) / n)
        ax.errorbar(rate, i, xerr=half, fmt="o", color=SERIES[i], capsize=6, markersize=9, linewidth=2)
        ax.text(rate, i + 0.18, f"{p(rate, 2)}  (±{half * 100:.2f}%p)", ha="center", fontsize=10)
    ax.set_yticks([0, 1], ["A (기존)", "B (원클릭)"])
    ax.set_ylim(-0.6, 1.6)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.1f}%")
    title(ax, "구매 전환율과 95% 신뢰구간 — 막대가 겹치지 않을수록 확실한 차이")
    chart_ci = save(fig, "ab_conversion_ci.png")

    # 차트 2: 누적 p-value 추이
    fig, ax1 = plt.subplots(figsize=(9, 4))
    ax1.plot(cum.index, cum_rate["A"], color=SERIES[0], marker="o", label="A 누적 전환율")
    ax1.plot(cum.index, cum_rate["B"], color=SERIES[1], marker="o", label="B 누적 전환율")
    ax1.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.1f}%")
    ax1.set_xlabel("실험 경과일")
    ax2 = ax1.twinx()
    ax2.plot(cum.index, cum_p, color=MUTED, linestyle="--", label="p-value")
    ax2.axhline(ALPHA, color=BAD, linewidth=1)
    ax2.text(cum.index[-1], ALPHA, " p=0.05", color=BAD, va="bottom", ha="right", fontsize=8)
    ax2.set_ylim(0, max(max(cum_p) * 1.1, 0.2))
    ax2.spines["right"].set_visible(True)
    lines = ax1.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    ax1.legend(lines, [l.get_label() for l in lines], frameon=False, fontsize=8.5, loc="upper right")
    title(ax1, "날짜별 누적 결과 — 초반 '신기 효과'와 p-value 변화")
    chart_cum = save(fig, "ab_cumulative.png")

    significant = res["p_value"] < ALPHA
    guard_ok = not (aov_p < ALPHA and aov_diff < 0)
    srm_ok = srm_p >= 0.001
    enough = min(n_a, n_b) >= need
    if not srm_ok:
        decision = "⛔ **판단 보류** — 그룹 인원 비율이 비정상(SRM)이라 실험 설정부터 점검해야 합니다."
    elif not enough:
        decision = "⏳ **판단 보류** — 사전에 정한 표본 수를 아직 채우지 못했습니다. 중간에 멈추면 피킹 문제가 생깁니다."
    elif significant and res["diff"] > 0 and guard_ok:
        decision = f"✅ **B 출시 권장** — 전환율이 통계적으로 유의하게 {p(res['lift'])} 올랐고, 객단가(가드레일)는 유의하게 나빠지지 않았습니다."
    elif significant and res["diff"] > 0:
        decision = "⚠️ **조건부** — 전환율은 올랐지만 객단가가 유의하게 떨어졌습니다. 총매출 기준으로 다시 판단해야 합니다."
    else:
        decision = (f"➖ **출시 보류** — B가 {p(res['lift'])} 높게 나왔지만 p = {res['p_value']:.3f}로, "
                    "이 정도 차이는 우연으로도 충분히 생길 수 있습니다. 신뢰구간도 0을 포함합니다.")

    early_day = next((d for d, pv in zip(cum.index, cum_p) if pv < ALPHA), None)
    lo, hi = res["ci"]
    p_final = "< 0.0001" if res["p_value"] < 0.0001 else f"{res['p_value']:.3f}"
    sig_days = sum(pv < ALPHA for pv in cum_p)
    if early_day and not significant:
        peek_line = (f"- 🚨 **피킹의 함정이 실제로 나타났다.** 누적 p-value는 **{early_day}일째에 0.05 아래**로 떨어졌고, "
                     f"14일 중 **{sig_days}일 동안** '성공'처럼 보였다. 하지만 "
                     f"사전에 정한 표본을 다 채운 최종 결과는 **p = {p_final}로 유의하지 않다.** {early_day}일째에 멈췄다면 효과가 불확실한 기능을 출시할 뻔했다. "
                     "그래서 표본 수와 기간을 **미리 정하고, 그 전에는 결론 내지 않는 것**이 원칙이다.")
        interview_line = (f"A/B 테스트에서 {early_day}일째 중간 결과는 유의했지만 사전에 정한 표본을 채운 최종 결과는 유의하지 않아, "
                          "피킹으로 인한 거짓 양성을 막고 출시를 보류했습니다. 신뢰구간·가드레일·SRM도 함께 검증했습니다.")
    else:
        peek_line = (f"- 누적 p-value는 {early_day}일째에 처음 0.05 아래로 내려갔다. " if early_day else "- 누적 p-value가 날짜에 따라 출렁인다. ") + \
                    "그러나 중간에 '유의하게 나오는 순간' 멈추면 **거짓 양성** 확률이 커지므로(**피킹 문제**), 사전에 정한 표본을 채운 뒤에 판단했다."
        interview_line = ("A/B 테스트에서 전환율만이 아니라 신뢰구간, 가드레일 지표, SRM을 함께 검증했고, "
                          "사전에 필요 표본을 계산해 피킹으로 인한 거짓 양성을 피했습니다.")
    mde_line = (f"- 관측된 개선율 **{p(res['lift'])}**는 사전에 '이 정도는 돼야 의미 있다'고 정한 **{p(MDE, 0)}보다 작다.** "
                "→ 다음 선택지: ① 효과가 작아도 가치가 있다면 MDE를 낮춰 더 큰 표본으로 재실험 ② 다른 개선 아이디어로 이동."
                if res["lift"] < MDE else
                f"- 관측된 개선율 **{p(res['lift'])}**는 사전에 정한 최소 의미 효과 {p(MDE, 0)} 이상이다.")

    return f"""## ④ A/B 테스트 — "새 버전이 정말 나은가, 우연인가?"

> ⚠️ 시뮬레이션 데이터 (14일, 사용자 {len(df):,}명, 고정 시드). 시나리오: 결제 페이지에 '원클릭 결제' 버튼 도입

### 결론
{decision}

| 항목 | A (기존) | B (원클릭) |
|---|---:|---:|
| 사용자 수 | {n_a:,} | {n_b:,} |
| 구매 수 | {x_a:,} | {x_b:,} |
| **구매 전환율** | {p(res['pa'], 2)} | **{p(res['pb'], 2)}** |
| 평균 주문 금액 (가드레일) | £{va.mean():.2f} | £{vb.mean():.2f} |

| 통계 검정 | 결과 | 쉽게 말해 |
|---|---|---|
| 상대 개선율 (lift) | **{p(res['lift'])}** | B가 A보다 전환율이 이만큼 높다 |
| p-value | {p_text} | 0.05보다 작으면 "우연이라고 보기 어렵다" |
| 차이의 95% 신뢰구간 | {lo * 100:+.2f}%p ~ {hi * 100:+.2f}%p | 진짜 차이는 대략 이 범위 안. 0을 안 걸치면 차이가 있다 |
| 가드레일 (객단가) p-value | {aov_p:.3f} | 0.05보다 크면 "객단가는 유의하게 안 변했다" |
| SRM 검사 p-value | {srm_p:.3f} | 50:50으로 잘 나뉘었는지. 너무 작으면(＜0.001) 실험 고장 |
| 사전 설계: 필요 표본 | 그룹당 {need:,}명 | 기존 전환율 {p(BASELINE)}에서 {p(MDE, 0)} 개선을 80% 확률로 잡아내려면 필요한 인원. 실험 **전에** 정함 → 실제 {min(n_a, n_b):,}명 {'✅ 충족' if min(n_a, n_b) >= need else '❌ 부족 (결론 보류 필요)'} |

![전환율 신뢰구간]({chart_ci})

![누적 추이]({chart_cum})

### 핵심 발견
- B의 초반 전환율이 특히 높다가 점점 내려와 안정된다 → **신기 효과(novelty effect)**. 처음 며칠만 보고 판단했다면 효과를 과대평가했을 것.
{peek_line}
{mde_line}
- 전환율만 보지 않고 **가드레일 지표(객단가)**와 **SRM**까지 확인해야 "출시해도 된다"고 말할 수 있다.

{easy("손님을 동전 던지기로 두 줄로 나눠서, 한 줄엔 기존 계산대, 다른 줄엔 새 계산대를 쓰게 한 다음 어느 줄이 더 많이 샀는지 비교하는 거예요. p-value는 '이 정도 차이가 그냥 운으로 생길 확률'이에요. 그 확률이 5%보다 작으면 '운이 아니라 진짜 차이'라고 봐요.")}

{interview(interview_line)}
"""
