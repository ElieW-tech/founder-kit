"""Check bilingual structural parity, examples, internal links and version pins."""
from pathlib import Path
import json
import re
from web_data import bundle

R=Path(__file__).resolve().parents[1]
S=R/"skills/founder"
version=json.loads((R/"plugin.json").read_text(encoding="utf-8"))["version"]
en,ru=[(R/k).read_text(encoding="utf-8") for k in ("README.md","README.ru.md")]
assert (R/"docs/presets.js").read_text(encoding="utf-8")==bundle()
assert "/main/downloads/founder-kit-"+version+".zip" in (R/"docs/index.html").read_text(encoding="utf-8")
for text in (en,ru):
    assert "founder-kit-"+version+".zip" in text
    assert len(re.findall(r"^## ",text,re.M))==len(re.findall(r"^## ",en,re.M))
    for k in "init audit portfolio investor funding red-team tracker export --monte-carlo --sensitivity report.py mcp_server.py".split():
        assert k in text,k
modes=lambda t:re.findall(r"^\| [^|\n]+ \| ([a-z-]+) \|",t,re.M)
assert len(modes(en))==11 and modes(en)==modes(ru)
def links(text):
    return {re.sub(r"README(?:\.ru)?\.md","README.md",u).replace("tools.en.md","tools.md").replace("review.en.md","analysis.md").replace("checks.en.md","checks.ru.md").replace("operator.en.md","operator.ru.md")
            for u in re.findall(r"\]\(([^)]+)\)",text)}
assert links(en)==links(ru),links(en)^links(ru)
for p in [R/"README.md",R/"README.ru.md",S/"SKILL.md"]:
    for url in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf-8")):
        if not url.startswith("https://"):
            assert (p.parent/url).exists(),url
for a,b in (("operator.en","operator.ru"),("checks.en","checks.ru"),("tools.en","tools"),("review.en","analysis")):
    files=[(S/("references/"+k+".md")).read_text(encoding="utf-8") for k in (a,b)]
    for field in ("tracker","funding","investor","red-team","portfolio","unit_economics.py","panel.py","compile.py","van_westendorp.py"):
        if field in files[0] and (a=="operator.en" or field.endswith(".py")):
            assert field in files[1],field
print("README sections, features, links, presets and version agree")
