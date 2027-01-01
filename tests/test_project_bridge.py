"""Cross-check browser exports, the skill and Mac-compatible project data."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/founder/scripts"))
from validation import normalize
from finance import simulate
from unit_economics import scenarios


@unittest.skipUnless(shutil.which("node"), "Node required for web exports")
class ProjectBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(subprocess.check_output(["node", "-e", """
            const e=require('./docs/engine.js');
            console.log(JSON.stringify(['product','saas','agency','marketplace'].map(model=>{
              const p=e.importProject(require('./examples/'+model+'/numbers.json'));
              p.notes='PRIVATE';
              const archive={version:1,projects:[p]};
              require('node:assert/strict').deepEqual(e.importProject(archive),p);
              return {archive,n:e.numbers(p),risk:e.simulate(p),
                      plans:[0,1,2,3].map(i=>e.forecast(e.variant(p,i)))};
            })));
        """], cwd=ROOT, text=True))

    def test_ledger_and_risk(self):
        for row in self.rows:
            with self.subTest(model=row["n"]["model"]):
                n = normalize(row["archive"])
                self.assertEqual(n, row["n"])
                self.assertNotIn("PRIVATE", json.dumps(n))
                for a, b in zip(scenarios(n).values(), row["plans"]):
                    self.assertAlmostEqual(float(a["year_profit"]), b["profit"], places=5)
                    self.assertAlmostEqual(float(a["year_end_cash"]), b["balances"][-1], places=5)
                    self.assertAlmostEqual(float(a["starting_cash"]), b["balances"][0], places=5)
                    for m, cash in zip(a["months"], b["balances"][1:]):
                        self.assertAlmostEqual(float(m["cash_on_hand"]), cash, places=5)
                r = simulate(n)
                self.assertEqual(r["gaps"], row["risk"]["gaps"])
                self.assertAlmostEqual(float(r["cash_p50"]), row["risk"]["median"], places=5)
                self.assertAlmostEqual(float(r["cash_p95"]), row["risk"]["p95"], places=5)

    def test_invalid_archives(self):
        p = self.rows[0]["archive"]["projects"][0]
        for items in ([], [p,p], [None], [{}], [dict(p, price=True)], [dict(p, days=2.5)],
                      [dict(p, fee=100)], [dict(p, budget=float("nan"))], [dict(p, prepaid=p["direct"]+1)]):
            with self.assertRaises(ValueError):
                normalize(dict(version=1, projects=items))
        with self.assertRaises(ValueError):
            normalize(dict(version=2, projects=[p]))
