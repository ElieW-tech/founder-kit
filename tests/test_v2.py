"""Regression tests for interactive, probabilistic and browser workflows."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
S=ROOT/"skills/founder/scripts"
sys.path.insert(0,str(S))
from finance import analyse, sensitivity, simulate
from validation import validate, SCHEMA
from management import tracker,portfolio
from report import render
from van_westendorp import calculate


def case(key):
    return json.loads((ROOT/"examples"/key/"numbers.json").read_text(encoding="utf-8"))


class FinanceTests(unittest.TestCase):
    def test_saas(self):
        s=case("saas")
        b=analyse(s)
        self.assertEqual(float(b["months"][0]["units"]),88.5)
        self.assertEqual(b["ltv"],762)
        self.assertEqual(b["breakeven_month"],296)
        self.assertAlmostEqual(float(b["months"][0]["variable"]),60*85+88.5*(6+0.90))
        self.assertIsNone(analyse(dict(s,churn_pct=0))["ltv"])
        self.assertIsNone(analyse(dict(s,cac=0))["ltv_cac"])

    def test_tax_and_acquiring(self):
        s=dict(case("product"),turnover_tax_pct=6,acquiring_pct=2,profit_tax_pct=20)
        b=analyse(s)
        self.assertEqual(b["contribution"],21)
        self.assertEqual(b["months"][0]["turnover_tax"],2400)
        self.assertEqual(b["months"][0]["profit_tax"],1360)
        self.assertEqual(b["months"][0]["profit"],5440)
        self.assertEqual(analyse(dict(s,price=10))["months"][0]["profit_tax"],0)

    def test_returns(self):
        b=analyse(dict(case("product"),return_pct=10,return_cost=5,defect_pct=20))
        self.assertEqual(b["contribution"],15)
        self.assertEqual(b["months"][0]["revenue"],36000)

    def test_delay_cash(self):
        s=case("product")
        self.assertEqual(analyse(s,delay_days=15)["months"][0]["units"],400)
        self.assertEqual(analyse(s,delay_days=30)["cash_needed"],29400)
        self.assertEqual(analyse(s,delay_days=30)["months"][1]["cash_flow"],24400)

    def test_risk(self):
        s=case("marketplace")
        a=simulate(s,120,14)
        self.assertEqual(a,simulate(s,120,14))
        self.assertTrue(0<a["gaps"]<120)
        self.assertGreaterEqual(a["cash_p95"],a["cash_p50"])
        self.assertEqual(simulate(dict(s,budget=0),5)["gap_pct"],100)
        self.assertEqual(simulate(dict(s,budget=1e8),5)["gap_pct"],0)
        for kw in [dict(runs=0),dict(delay=(-1,8)),dict(defects=(4,101)),dict(returns=(6,4))]:
            with self.assertRaises(ValueError):
                simulate(s,**kw)

    def test_levers(self):
        rows=sensitivity(case("marketplace"))
        self.assertEqual(len(rows),5)
        self.assertEqual(rows[0]["breakeven"],462)
        self.assertEqual(rows[0]["breakeven"],min(r["breakeven"] for r in rows))

    def test_schema(self):
        self.assertEqual(SCHEMA,json.loads((S/"numbers.schema.json").read_text()))
        s=case("product")
        for bad in [dict(price=-1),dict(cac=True),dict(ramp_per_day=[1,2]),
                    dict(foo=1),dict(variable=[{"cost":-1,"label":"X"}]),
                    dict(turnover_tax_pct=100),dict(price=float("nan")),dict(churn_pct=3)]:
            with self.assertRaises(ValueError):
                validate(dict(s,**bad))
        del s["price"]
        with self.assertRaisesRegex(ValueError,"price"):
            validate(s)

    def test_localized_errors(self):
        with tempfile.TemporaryDirectory() as work:
            path=Path(work)/"bad.json"
            path.write_text('{"price":-1}')
            for lang,key in [("en","missing fields"),("ru","нужны поля")]:
                r=subprocess.run([sys.executable,str(S/"unit_economics.py"),str(path)],
                    env=dict(os.environ,FOUNDER_LANG=lang,PYTHONUTF8="1"),capture_output=True,encoding="utf-8")
                self.assertEqual(r.returncode,2)
                self.assertIn(key,r.stderr)
                self.assertNotIn("Traceback",r.stderr)

    def test_tracker_portfolio(self):
        with (ROOT/"examples/actuals.csv").open() as f:
            self.assertEqual(tracker(case("product"),f)[0]["profit_delta"],-1250)
        with self.assertRaises(ValueError):
            tracker(case("product"),io.StringIO("project,currency,month,revenue,profit,cash_flow\nother,USD,1,1,1,1"))
        with self.assertRaises(ValueError):
            portfolio([case("product"),dict(case("saas"),currency="EUR")])
        self.assertEqual(len(portfolio([case("saas"),case("product")])),2)

    def test_interview(self):
        with tempfile.TemporaryDirectory() as work:
            for i,key in enumerate(["product","saas","agency","marketplace"],1):
                answers=[str(i),"Test / USD / unit","-1 2","50 20","5 1","100 10 1000",
                         "30 200" if i==2 else "30 30 8","3","30 2" if i==2 else "2 2 2",
                         "1 2","10" if i in (2,3) else "100 10"]
                path=Path(work)/(key+".json")
                r=subprocess.run([sys.executable,str(S/"interview.py"),"--out",str(path)],
                    input="\n".join(answers)+"\n",capture_output=True,encoding="utf-8",timeout=8)
                self.assertEqual(r.returncode,0,r.stderr)
                self.assertEqual(validate(json.loads(path.read_text()))["model"],key)
                self.assertIn("10/10",r.stdout)

    def test_html(self):
        price=calculate(ROOT/"examples/survey.csv")
        text=render(dict(case("product"),project="<script>oops</script>"),price)
        self.assertNotIn("<script>",text)
        self.assertIn("&lt;script&gt;",text)
        self.assertEqual(text.count("<svg"),2)
        self.assertIn("PMC",text)
        self.assertNotIn('src="http',text)

    @unittest.skipUnless(shutil.which("node"),"Node required for web parity")
    def test_web_matches_python(self):
        program="""
        const e=require('./docs/engine.js');
        const fs=require('node:fs');
        const items=JSON.parse(fs.readFileSync(0,'utf8'));
        const prices=e.survey(fs.readFileSync('examples/survey.csv','utf8'));
        console.log(JSON.stringify([items.map(e.economics), prices]));
        """
        data=[case(k) for k in ("saas","agency","marketplace","product")]
        data.extend([dict(s,price=17,fee_pct=5,return_pct=4) for s in data[:]])
        web,prices=json.loads(subprocess.check_output(["node","-e",program],input=json.dumps(data),text=True,cwd=ROOT))
        for s,r in zip(data,web):
            b=analyse(s)
            for a,k in [("profit","year_profit"),("revenue","year_revenue"),("be","breakeven_month"),
                        ("gap","shortfall"),("need","cash_needed"),("contribution","contribution")]:
                if b[k] is None:
                    self.assertIsNone(r[a])
                else:
                    self.assertAlmostEqual(r[a],float(b[k]),places=5)
            for i,m in enumerate(b["months"]):
                self.assertAlmostEqual(float(m["balance"])+s["budget"],r["balances"][i+1],places=5)
        self.assertEqual(prices["intervals"],calculate(ROOT/"examples/survey.csv")["intervals"])
