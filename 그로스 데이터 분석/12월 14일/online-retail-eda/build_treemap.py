"""Inject treemap_data.json into treemap_template.html -> treemap.html."""
from pathlib import Path

tpl = Path("treemap_template.html").read_text(encoding="utf-8")
data = Path("treemap_data.json").read_text(encoding="utf-8").replace("</", "<\\/")
assert tpl.count("/*DATA*/null") == 1
Path("treemap.html").write_text(tpl.replace("/*DATA*/null", data), encoding="utf-8")
print("built treemap.html")
