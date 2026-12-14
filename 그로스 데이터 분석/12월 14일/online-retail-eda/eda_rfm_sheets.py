"""RFM (Recency, Frequency, Monetary) sheets for the EDA report.

'RFM 고객목록' holds one row per customer with raw R/F/M values and scores;
'RFM 분석' summarises it entirely with COUNTIF/SUMIF/AVERAGEIF-style formulas.
"""
import pandas as pd
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter as L

from eda_build_excel import (BORDER, DEC, F_BASE, F_BOLD, FILL_TOTAL, GBP, GBP2, HEAT_RULE,
                             INT, NAVY, PCT, finish_chart, formula_col, header, note, q,
                             section, title, widths, write_df)

S_RFM_A, S_RFM_L = "RFM 분석", "RFM 고객목록"
SEGMENTS = [
    ("챔피언", "R≥4, F≥4", "최근에 자주 구매하는 핵심 고객 — VIP 혜택, 신상품 우선 노출, 리뷰·추천 요청"),
    ("충성 고객", "R≥3, F≥3", "꾸준히 구매 — 업셀·크로스셀, 멤버십/로열티 프로그램"),
    ("신규·최근 고객", "R≥4, F≤2", "최근 첫 구매 — 웰컴 시리즈, 2번째 구매 쿠폰으로 재구매 유도"),
    ("이탈 위험", "R≤2, F≥3", "과거 우수 고객이 최근 미구매 — 개인화 윈백 캠페인 최우선"),
    ("휴면", "R≤2, F≤2", "오래전 1~2회 구매 — 저비용 리마케팅, 반응 없으면 관리 대상 제외"),
    ("관심 필요", "그 외 (R=3 또는 F 중간)", "중간 수준 — 개인화 추천, 한정 기간 프로모션"),
]
SEG_FORMULA = ('=IF(AND(H{r}>=4,I{r}>=4),"챔피언",IF(AND(H{r}>=3,I{r}>=3),"충성 고객",'
               'IF(AND(H{r}>=4,I{r}<=2),"신규·최근 고객",IF(AND(H{r}<=2,I{r}>=3),"이탈 위험",'
               'IF(AND(H{r}<=2,I{r}<=2),"휴면","관심 필요")))))')


def sheet_rfm_list(wb, R) -> dict:
    """One row per customer. Returns absolute column ranges for the analysis sheet."""
    ws = wb.create_sheet(S_RFM_L)
    snap = R["snapshot"].strftime("%Y-%m-%d")
    title(ws, "RFM 고객 목록", f"고객 {len(R['rfm']):,}명 · 기준일 {snap} · 구매액 내림차순. "
          "RFM 코드·총점·세그먼트는 수식 (점수를 바꾸면 자동 반영)")
    df = (R["rfm"].sort_values("M", ascending=False).reset_index()
          [["Customer ID", "Country", "First", "Last", "R", "F", "M",
            "R_score", "F_score", "M_score"]])
    df["Customer ID"] = df["Customer ID"].astype(int)
    df.columns = ["고객 ID", "국가", "첫 구매일", "마지막 구매일", "R 최근성(일)",
                  "F 구매횟수", "M 구매액", "R 점수", "F 점수", "M 점수"]
    first, last = write_df(ws, df, 4, 1, {"첫 구매일": "yyyy-mm-dd",
                                          "마지막 구매일": "yyyy-mm-dd", "R 최근성(일)": INT,
                                          "F 구매횟수": INT, "M 구매액": GBP2})
    formula_col(ws, 11, first, last, "RFM 코드", 4, lambda r: f"=H{r}&I{r}&J{r}", "@")
    formula_col(ws, 12, first, last, "RFM 총점", 4, lambda r: f"=H{r}+I{r}+J{r}", "0")
    formula_col(ws, 13, first, last, "세그먼트", 4, lambda r: SEG_FORMULA.format(r=r), "@")
    for r in range(first, last + 1):
        for c in (8, 9, 10, 11, 12):
            ws.cell(row=r, column=c).alignment = Alignment(horizontal="center")
    ws.auto_filter.ref = f"A4:M{last}"
    ws.freeze_panes = "B5"
    widths(ws, {"A": 10, "B": 18, "C": 12, "D": 13, "E": 12, "F": 11, "G": 13,
                "H": 8, "I": 8, "J": 8, "K": 10, "L": 10, "M": 15})
    rng = lambda col: f"{q(S_RFM_L)}!${col}${first}:${col}${last}"
    return {k: rng(c) for k, c in
            {"R": "E", "F": "F", "M": "G", "Rs": "H", "Fs": "I", "Ms": "J",
             "tot": "L", "seg": "M"}.items()}


def _cell(ws, r: int, c: int, v, fmt: str | None = None, bold: bool = False):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font, cell.border = (F_BOLD if bold else F_BASE), BORDER
    if fmt:
        cell.number_format = fmt
    return cell


def _definitions(ws, r: int, snap: str) -> int:
    section(ws, r, 1, "1. RFM 정의와 점수 산정 방법")
    d = pd.DataFrame([
        ("R (Recency, 최근성)", f"기준일({snap}) − 마지막 구매일 (일)", "작을수록 좋음 → 최근 고객이 5점"),
        ("F (Frequency, 구매빈도)", "고유 송장(주문) 수", "클수록 좋음 → 자주 산 고객이 5점"),
        ("M (Monetary, 구매금액)", "정제 후 총 구매액 (£, 취소 제외)", "클수록 좋음 → 많이 쓴 고객이 5점"),
    ], columns=["지표", "계산 방법", "점수 (1~5, 5분위)"])
    _, last = write_df(ws, d, r + 1, 1)
    note(ws, last + 1, 1, "각 지표를 고객 순위 기준으로 5등분(각 약 20%). 동점(특히 F=1 고객)은 순위 순서로 "
         "나뉘므로 같은 값이 인접한 두 점수에 걸칠 수 있음.")
    return last + 3


def _score_ranges(ws, r: int, rg: dict) -> int:
    section(ws, r, 1, "2. 점수별 실제 값 구간")
    header(ws, r + 1, 1, ["점수", "R 최소(일)", "R 최대(일)", "F 최소", "F 최대",
                          "M 최소", "M 최대", "고객수 (R 기준)"])
    for i, s in enumerate(range(5, 0, -1)):
        row = r + 2 + i
        _cell(ws, row, 1, s, "0", bold=True)
        for col, (key, sk, fmt) in enumerate([("R", "Rs", INT), ("F", "Fs", INT),
                                              ("M", "Ms", GBP)]):
            c = 2 + col * 2
            _cell(ws, row, c, f"=_xlfn.MINIFS({rg[key]},{rg[sk]},$A{row})", fmt)
            _cell(ws, row, c + 1, f"=_xlfn.MAXIFS({rg[key]},{rg[sk]},$A{row})", fmt)
        _cell(ws, row, 8, f"=COUNTIF({rg['Rs']},$A{row})", INT)
    return r + 9


def _stats(ws, r: int, rg: dict) -> int:
    section(ws, r, 1, "3. R · F · M 기술통계")
    header(ws, r + 1, 1, ["지표", "평균", "중앙값", "최소", "25%", "75%", "최대"])
    for i, (lab, key, fmt) in enumerate([("R 최근성(일)", "R", DEC), ("F 구매횟수", "F", DEC),
                                         ("M 구매액(£)", "M", GBP2)]):
        row = r + 2 + i
        _cell(ws, row, 1, lab, bold=True)
        x = rg[key]
        for c, f in enumerate([f"=AVERAGE({x})", f"=MEDIAN({x})", f"=MIN({x})",
                               f"=QUARTILE({x},1)", f"=QUARTILE({x},3)", f"=MAX({x})"], start=2):
            _cell(ws, row, c, f, fmt)
    note(ws, r + 5, 1, "F·M은 평균이 중앙값보다 훨씬 큼 → 소수 대량 구매 고객이 분포를 끌어올림.")
    return r + 7


def _grids(ws, r: int, rg: dict) -> int:
    section(ws, r, 1, "4. R × F 그리드 — 고객수 (좌) / 평균 구매액 (우)")
    header(ws, r + 1, 1, ["R \\ F"] + [f"F={f}" for f in range(1, 6)])
    header(ws, r + 1, 8, ["R \\ F"] + [f"F={f}" for f in range(1, 6)])
    for i, s in enumerate(range(5, 0, -1)):
        row = r + 2 + i
        _cell(ws, row, 1, f"R={s}", bold=True)
        _cell(ws, row, 8, f"R={s}", bold=True)
        for f in range(1, 6):
            _cell(ws, row, 1 + f, f"=COUNTIFS({rg['Rs']},{s},{rg['Fs']},{f})", INT)
            _cell(ws, row, 8 + f, f'=IFERROR(AVERAGEIFS({rg["M"]},{rg["Rs"]},{s},'
                                  f'{rg["Fs"]},{f}),"")', GBP)
    ws.conditional_formatting.add(f"B{r + 2}:F{r + 6}", ColorScaleRule(**HEAT_RULE))
    ws.conditional_formatting.add(f"I{r + 2}:M{r + 6}", ColorScaleRule(**HEAT_RULE))
    note(ws, r + 7, 1, "좌상단(R·F 모두 높음)=챔피언, 좌하단(R 낮고 F 높음)=이탈 위험. "
         "F가 높을수록 평균 구매액도 급격히 커짐.")
    return r + 9


def _total_score(ws, r: int, rg: dict) -> tuple[int, int, int]:
    section(ws, r, 1, "5. RFM 총점(R+F+M, 3~15점) 분포")
    header(ws, r + 1, 1, ["총점", "고객수", "총매출", "고객 비중", "매출 비중", "평균 구매액"])
    first = r + 2
    last = first + 12
    for i, s in enumerate(range(15, 2, -1)):
        row = first + i
        _cell(ws, row, 1, s, "0", bold=True)
        _cell(ws, row, 2, f"=COUNTIF({rg['tot']},$A{row})", INT)
        _cell(ws, row, 3, f"=SUMIF({rg['tot']},$A{row},{rg['M']})", GBP)
        _cell(ws, row, 4, f"=B{row}/SUM(B${first}:B${last})", PCT)
        _cell(ws, row, 5, f"=C{row}/SUM(C${first}:C${last})", PCT)
        _cell(ws, row, 6, f'=IF(B{row}=0,"",C{row}/B{row})', GBP)
    return first, last, last + 2


def _segments(ws, r: int, rg: dict) -> tuple[int, int, int]:
    section(ws, r, 1, "6. RFM 세그먼트 요약")
    cols = ["세그먼트", "규칙", "고객수", "고객 비중", "평균 R(일)", "평균 F", "평균 M",
            "R 점수", "F 점수", "M 점수", "총매출", "매출 비중", "액션 제안"]
    header(ws, r + 1, 1, cols)
    first = r + 2
    last = first + len(SEGMENTS) - 1
    for i, (seg, rule, action) in enumerate(SEGMENTS):
        row = first + i
        _cell(ws, row, 1, seg, bold=True)
        _cell(ws, row, 2, rule)
        _cell(ws, row, 3, f"=COUNTIF({rg['seg']},$A{row})", INT)
        _cell(ws, row, 4, f"=C{row}/SUM(C${first}:C${last})", PCT)
        for c, (key, fmt) in enumerate([("R", "#,##0"), ("F", DEC), ("M", GBP),
                                        ("Rs", "0.0"), ("Fs", "0.0"), ("Ms", "0.0")], start=5):
            _cell(ws, row, c, f'=IFERROR(AVERAGEIF({rg["seg"]},$A{row},{rg[key]}),"")', fmt)
        _cell(ws, row, 11, f"=SUMIF({rg['seg']},$A{row},{rg['M']})", GBP)
        _cell(ws, row, 12, f"=K{row}/SUM(K${first}:K${last})", PCT)
        _cell(ws, row, 13, action).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[row].height = 28
    tr = last + 1
    for c, f, fmt in [(1, "합계", None), (3, f"=SUM(C{first}:C{last})", INT),
                      (4, f"=SUM(D{first}:D{last})", PCT), (11, f"=SUM(K{first}:K{last})", GBP),
                      (12, f"=SUM(L{first}:L{last})", PCT)]:
        cell = _cell(ws, tr, c, f, fmt, bold=True)
        cell.fill = FILL_TOTAL
    return first, last, tr + 2


def _rfm_insights(R) -> list[str]:
    rfm = R["rfm"]
    tot = rfm["M"].sum()
    seg = rfm.groupby("세그먼트").agg(n=("M", "size"), m=("M", "sum"))
    ch, risk, sl = (seg.loc[k] for k in ("챔피언", "이탈 위험", "휴면"))
    ch_n, risk_n, sl_n = int(ch.n), int(risk.n), int(sl.n)
    top = rfm[(rfm[["R_score", "F_score", "M_score"]] == 5).all(axis=1)]
    corr = rfm[["R", "F", "M"]].corr(method="spearman")
    return [
        f"챔피언 {ch_n:,}명({ch_n / len(rfm):.1%})이 고객 매출의 {ch.m / tot:.1%}를 차지 — 매출의 핵심.",
        f"RFM 555(모든 점수 최고) 고객은 {len(top):,}명으로 매출의 {top['M'].sum() / tot:.1%}를 기여.",
        f"이탈 위험 {risk_n:,}명이 과거 £{risk.m:,.0f}(매출 {risk.m / tot:.1%})를 기여 — 윈백 1순위.",
        f"휴면 고객은 {sl_n:,}명({sl_n / len(rfm):.1%})이지만 매출 비중은 {sl.m / tot:.1%}에 불과 — "
        "마케팅 비용 최소화 대상.",
        f"F와 M의 순위 상관계수 {corr.loc['F', 'M']:.2f} → 구매 횟수가 구매액을 크게 좌우. "
        f"R(경과일)과 F는 {corr.loc['R', 'F']:.2f} → 최근에 산 고객일수록 자주 구매.",
    ]


def sheet_rfm_analysis(wb, R, rg: dict) -> dict:
    ws = wb.create_sheet(S_RFM_A)
    snap = R["snapshot"].strftime("%Y-%m-%d")
    title(ws, "RFM 분석 (Recency · Frequency · Monetary)",
          f"Customer ID 보유 고객 {len(R['rfm']):,}명 · 기준일 {snap} · "
          f"모든 집계는 '{S_RFM_L}' 시트를 참조하는 수식")
    r = _definitions(ws, 4, snap)
    r = _score_ranges(ws, r, rg)
    r = _stats(ws, r, rg)
    r = _grids(ws, r, rg)
    t_first, t_last, r = _total_score(ws, r, rg)
    s_first, s_last, r = _segments(ws, r + 1, rg)
    section(ws, r, 1, "7. RFM 핵심 인사이트")
    for i, text in enumerate(_rfm_insights(R), start=1):
        ws.cell(row=r + i, column=1, value=f"{i}. {text}").font = F_BASE

    ch = BarChart()
    ch.title = "RFM 총점별 고객수"
    ch.add_data(Reference(ws, min_col=2, min_row=t_first - 1, max_row=t_last),
                titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=t_first, max_row=t_last))
    ch.series[0].graphicalProperties.solidFill = NAVY
    ch.width, ch.height = 16, 8
    finish_chart(ch)
    ws.add_chart(ch, f"H{t_first - 1}")

    sc = BarChart()
    sc.title = "세그먼트별 고객 비중 vs 매출 비중"
    for col in (4, 12):
        sc.add_data(Reference(ws, min_col=col, min_row=s_first - 1, max_row=s_last),
                    titles_from_data=True)
    sc.set_categories(Reference(ws, min_col=1, min_row=s_first, max_row=s_last))
    sc.series[0].graphicalProperties.solidFill = "9EC5E8"
    sc.series[1].graphicalProperties.solidFill = NAVY
    sc.y_axis.numFmt = "0%"
    sc.width, sc.height = 22, 9
    finish_chart(sc, legend=True)
    ws.add_chart(sc, f"O{s_first - 1}")
    widths(ws, {"A": 22, "B": 34, "C": 30, "D": 11, "E": 11, "F": 11, "G": 12, "H": 10,
                "I": 10, "J": 10, "K": 13, "L": 11, "M": 52})
    return {"champ_share": f"{q(S_RFM_A)}!L{s_first}"}


def add_rfm_sheets(wb, R) -> dict:
    """Insert the analysis sheet before the list sheet; return refs for the summary."""
    rg = sheet_rfm_list(wb, R)
    refs = sheet_rfm_analysis(wb, R, rg)
    wb.move_sheet(S_RFM_A, offset=-1)
    return refs
