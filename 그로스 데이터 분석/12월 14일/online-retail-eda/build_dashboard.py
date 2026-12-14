"""Inject dashboard_data.json into dashboard_template.html -> dashboard.html."""
from pathlib import Path

tpl = Path("dashboard_template.html").read_text(encoding="utf-8")
data = Path("dashboard_data.json").read_text(encoding="utf-8").replace("</", "<\\/")
assert tpl.count("/*DATA*/null") == 1
Path("dashboard.html").write_text(tpl.replace("/*DATA*/null", data), encoding="utf-8")
print("built dashboard.html")
