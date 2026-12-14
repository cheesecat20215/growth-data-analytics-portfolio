"""모든 분석을 실행하고 README.md(포트폴리오 첫 화면)를 만든다."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import abtest
import cohort
import data
import funnel
import rfm
from common import ROOT, setup_plot

KST = timezone(timedelta(hours=9))


def main() -> None:
    setup_plot()
    df, stats = data.load()
    sections = [cohort.run(df), rfm.run(df), funnel.run(), abtest.run()]
    cleaning = ""
    if not stats.get("cached"):
        cleaning = (f"원본 {stats['raw_rows']:,}행 → 고객 ID 없음 {stats['no_customer_removed']:,}행, "
                    f"취소 거래 {stats['cancel_removed']:,}행, 수량·가격 오류 {stats['invalid_removed']:,}행 제거 → "
                    f"**{stats['clean_rows']:,}행** 분석")
    updated = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")

    readme = f"""# 📈 Growth Analytics Portfolio

그로스 데이터 분석가의 핵심 분석 4가지를 **실제 이커머스 데이터와 실험 시뮬레이션**으로 수행하고,
GitHub Actions로 **코드가 바뀔 때마다 분석·차트·리포트가 자동으로 다시 만들어지게** 한 프로젝트입니다.

> 마지막 자동 실행: {updated} · 📘 [학습 노트 — 개념 쉽게 설명 + 면접 한 줄](LEARNING.md)

| # | 분석 | 답하는 질문 | 데이터 | 비즈니스 액션 |
|---|---|---|---|---|
| ① | [코호트 리텐션](#-코호트-리텐션-분석--한-번-산-고객이-다시-오나) | 한 번 산 고객이 다시 오나? | 실제 거래 | 첫 30일 재구매 유도 |
| ② | [RFM 세분화](#-rfm-고객-세분화--누구에게-먼저-집중할까) | 누구에게 먼저 집중할까? | 실제 거래 | 이탈 위험 고객 복귀 캠페인 |
| ③ | [퍼널](#-퍼널-분석--어디서-손님이-떠나나) | 어디서 손님이 떠나나? | 시뮬레이션 | 모바일 결제 UX 개선 |
| ④ | [A/B 테스트](#-ab-테스트--새-버전이-정말-나은가-우연인가) | 새 버전이 정말 나은가? | 시뮬레이션 | 출시 여부 판단 |

---

{chr(10).join(s + chr(10) + '---' + chr(10) for s in sections)}

## 프로젝트 구조와 자동화

```
GitHub Actions (코드 푸시 · 매월 1일 · 수동 실행)
   │
   ├─ 1. pytest ── 지표 계산 로직 자동 검증 (틀리면 여기서 멈춤)
   ├─ 2. src/data.py ── UCI 원본 다운로드 → 정제 (캐시로 재사용)
   ├─ 3. src/cohort.py · rfm.py · funnel.py · abtest.py ── 분석 + 차트
   └─ 4. src/main.py ── README 자동 생성 → 커밋
```

- **데이터:** [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) (영국 온라인 선물몰 실제 거래, CC BY 4.0){(' — ' + cleaning) if cleaning else ''}
- **시뮬레이션 데이터(③④):** 세션 단위 행동 로그와 실험 데이터는 공개된 것이 드물어, 실무에서 흔한 패턴을 반영해 **고정 시드로 생성**했습니다. 누가 실행해도 같은 결과가 나옵니다(재현성).
- **통계:** scipy 없이 z-검정·신뢰구간·표본 크기 공식을 직접 구현하고, 테스트로 검증했습니다.
- **기술:** Python (pandas, numpy, matplotlib, pytest) · GitHub Actions
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print("README.md 생성 완료")


if __name__ == "__main__":
    main()
