"""All data in these tests are synthetic. No network or model calls."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "founder" / "scripts"
sys.path.insert(0, str(ROOT / "tools"))
from package import INCLUDE


class FounderTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.d = Path(work.name) / "case"
        shutil.copytree(ROOT / "examples", self.d)
        self.p = self.d / "panel"

    def run_cli(self, script, *args, status=0, lang="en"):
        env = dict(os.environ, FOUNDER_LANG=lang, PYTHONUTF8="1")
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / (script + ".py")), *map(str, args)],
            capture_output=True, encoding="utf-8", env=env, cwd=self.d, timeout=10,
        )
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        return result.stdout

    def finance(self, **changes):
        path = self.d / "numbers.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(changes)
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def init_panel(self, size=20, lang="en"):
        return self.run_cli("panel", "init", self.p, "--customer", self.d / "customer.json",
                            "--pitch", self.d / "pitch.md", "--n", size, lang=lang).strip()

    def test_contribution_and_upfront_cash(self):
        report = json.loads(self.run_cli("unit_economics", self.finance(), "--json"))
        self.assertEqual(len(report), 4)
        b = report["Base"]
        self.assertEqual(b["contribution"], 25)
        self.assertEqual(b["cash_needed"], 19400)
        self.assertEqual(b["breakeven_day"], 20)
        self.assertEqual(b["year_profit"], 120000)
        self.assertEqual(b["end_balance"], 115000)
        self.assertEqual(b["payback_month"], 1)
        self.assertEqual(b["flags"], ["Funding shortfall"])
        self.assertEqual(report["Price −10%"]["contribution"], 20.5)

    def test_ramp(self):
        file = self.finance(opening_inventory=0, cash_released=[0]*12,
                            ramp_per_day=[10,15,20,25,30,35]+[40]*6)
        b = json.loads(self.run_cli("unit_economics", file, "--json"))["Base"]
        self.assertEqual((b["cash_needed"], b["payback_month"]), (12500, 6))

    def test_no_viable_margin(self):
        b = json.loads(self.run_cli("unit_economics", self.finance(price=15), "--json"))["Base"]
        self.assertIsNone(b["breakeven_day"])
        self.assertIsNone(b["payback_month"])

    def test_bad_costs(self):
        for fee in [100, -1, True, "unknown"]:
            self.run_cli("unit_economics", self.finance(fee_pct=fee), status=2)

    def test_language(self):
        self.assertIn("Безубыточность", self.run_cli("unit_economics", self.finance(), lang="ru"))
        self.assertIn("Break-even", self.run_cli("unit_economics", self.finance()))
        self.assertIn("Пересмотреть", self.run_cli("compile", self.d, lang="ru"))

    def test_deterministic_panel(self):
        first = self.init_panel(100)
        cards = json.loads((self.p / "run.json").read_text(encoding="utf-8"))["cards"]
        self.assertEqual(len(cards), 100)
        self.assertEqual(sum(c["segment"] == "Home office" for c in cards), 60)
        self.assertEqual(len(list((self.p / "answers").iterdir())), 0)
        self.p = self.d / "repeat"
        self.assertEqual(first, self.init_panel(100))
        self.assertEqual(cards, json.loads((self.p / "run.json").read_text(encoding="utf-8"))["cards"])

    def test_missing_and_mismatched_responses(self):
        token = self.init_panel(3, lang="ru")
        self.assertIn("Смоделируй", (self.p / "briefs/P001.txt").read_text(encoding="utf-8"))
        for key in ("P001", "P002"):
            record = dict(id=key, run=token if key == "P001" else "different", buys=False,
                          purchases=0, code="price", reason="test", objection="test", flip="test",
                          too_cheap=20, cheap=30, expensive=45, too_expensive=60)
            (self.p / "answers" / (key + ".json")).write_text(json.dumps(record), encoding="utf-8")
        r = json.loads(self.run_cli("panel", "check", self.p, status=1))
        self.assertEqual((r["invalid"], r["missing"], r["n"]), (["P002"], ["P003"], 1))
        self.assertEqual(json.loads(self.run_cli("panel", "tally", self.p)), r)
        self.assertEqual(json.loads(self.run_cli("van_westendorp", self.p))["n"], 1)

    def test_prices(self):
        f = self.d / "survey.csv"
        head = "too_cheap,cheap,expensive,too_expensive\n"
        rows = [",".join(str(i+j) for j in (0,10,20,30)) for i in range(10,201,10)]
        f.write_text(head + "\n".join(rows + ["4,3,2,1"]), encoding="utf-8")
        r = json.loads(self.run_cli("van_westendorp", f))
        self.assertEqual(r["midpoints"], dict(PMC=115, OPP=120, IPP=120, PME=125))
        self.assertEqual(r["excluded"], [22])

    def test_sparse_price_interval(self):
        f = self.d / "survey.csv"
        f.write_text("too_cheap;cheap;expensive;too_expensive\n10,5;20;30;40\n", encoding="utf-8")
        r = json.loads(self.run_cli("van_westendorp", f))
        self.assertEqual(r["intervals"]["PMC"], [10.5,30])
        self.assertIn("PMC", r["flat_zero"])

    def test_project_isolation(self):
        self.finance(project="another")
        self.run_cli("compile", self.d, status=2)
        self.finance(project="demo-box-v1")
        (self.d / "offer.md").write_text("project: another\nDraft", encoding="utf-8")
        self.run_cli("compile", self.d, status=2)

    def test_decision_gates(self):
        self.assertIn("Reconsider", self.run_cli("compile", self.d, "--check", status=1))
        self.finance(budget=25000)
        for key in "summary idea board competitors consumer pricing offer cfo marketing brand ops launch".split():
            (self.d / (key+".md")).write_text("project: demo-box-v1\nExample", encoding="utf-8")
        self.assertIn("Insufficient evidence", self.run_cli("compile", self.d, "--check", status=1))
        meta = dict(project="demo-box-v1", verified_inputs=True, ready=True,
                    field_test="pass", evidence="Fictional fixture only")
        (self.d / "project.json").write_text(json.dumps(meta), encoding="utf-8")
        self.assertIn("Consider a limited launch", self.run_cli("compile", self.d, "--check"))

    def test_package_matches_source(self):
        with ZipFile(ROOT / "downloads" / ("founder-kit-" + json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"] + ".zip")) as z:
            self.assertEqual(sorted(z.namelist()), sorted(INCLUDE))
            self.assertIsNone(z.testzip())
            for name in INCLUDE:
                self.assertEqual(z.read(name), (ROOT / name).read_bytes(), name)


if __name__ == "__main__":
    unittest.main()
