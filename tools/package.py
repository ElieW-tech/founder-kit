"""Build the offline plugin from an explicit list of reviewed files."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SKILL_FILES = (
    "LICENSE", "SKILL.md", "agents/openai.yaml",
    "references/v2.md", "references/operator.ru.md", "references/operator.en.md",
    "references/analysis.md", "references/tools.md", "references/review.en.md",
    "references/tools.en.md", "references/checks.ru.md", "references/checks.en.md",
    "scripts/compile.py", "scripts/language.py", "scripts/panel.py",
    "scripts/finance.py", "scripts/validation.py", "scripts/numbers.schema.json",
    "scripts/interview.py", "scripts/management.py", "scripts/mcp_server.py", "scripts/report.py",
    "scripts/unit_economics.py", "scripts/van_westendorp.py",
)
INCLUDE = ["plugin.json", "LICENSE"] + ["skills/founder/" + name for name in SKILL_FILES]


def build():
    version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Review release filenames and README links before updating the version")
    folder = ROOT / "downloads"
    folder.mkdir(exist_ok=True)
    dest = folder / ("founder-kit-" + version + ".zip")
    if folder.is_symlink() or dest.is_symlink():
        raise ValueError("Unexpected symlink")
    with ZipFile(dest, "w") as output:
        for name in sorted(INCLUDE):
            path = ROOT / name
            if path.resolve() != path or not path.is_file():
                raise ValueError(name)
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            output.writestr(info, path.read_bytes(), compress_type=ZIP_STORED)
    return dest


if __name__ == "__main__":
    print(build().name)
