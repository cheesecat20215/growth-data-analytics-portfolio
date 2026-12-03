"""공통 설정: 경로, 색상, 한글 폰트, 숫자 표기."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CHARTS = ROOT / "charts"

ACCENT = "#4F46E5"   # 강조(보라)
GOOD = "#059669"     # 긍정(초록)
BAD = "#DC2626"      # 부정(빨강)
MUTED = "#9CA3AF"    # 보조(회색)
SERIES = ["#4F46E5", "#0EA5E9", "#F59E0B", "#10B981", "#EC4899", "#6B7280"]


def setup_plot() -> None:
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("NanumGothic", "Malgun Gothic", "AppleGothic", "Noto Sans CJK KR"):
        if name in available:
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["axes.spines.top"] = False
    plt.rcParams["axes.spines.right"] = False
    CHARTS.mkdir(exist_ok=True)


def title(ax, text: str) -> None:
    ax.set_title(text, loc="left", fontsize=12, fontweight="bold")


def save(fig, name: str) -> str:
    path = CHARTS / name
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return f"charts/{name}"


def p(v: float, digits: int = 1) -> str:
    """비율(0~1)을 % 문자열로."""
    return f"{v * 100:.{digits}f}%"


def easy(text: str) -> str:
    return f"💡 **쉽게 말해:** {text}"


def interview(text: str) -> str:
    return f"🎤 **면접 한 줄:** \"{text}\""
