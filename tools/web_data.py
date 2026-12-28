"""Embed public synthetic examples for offline use."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]


def bundle():
    models = {k: json.loads((ROOT/"examples"/k/"numbers.json").read_text(encoding="utf-8"))
              for k in ("product","saas","agency","marketplace")}
    answers=(ROOT/"examples/survey.csv").read_text(encoding="utf-8").strip()
    return "const presets="+json.dumps(models,indent=2)+";\nconst sample="+json.dumps(answers)+";\n"


if __name__=="__main__":
    (ROOT/"docs/presets.js").write_text(bundle(),encoding="utf-8")
