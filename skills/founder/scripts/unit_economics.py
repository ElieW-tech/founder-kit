"""Одна валюта, один продукт и канал. Расчёт по месяцам, без сетевых запросов."""
from language import tr, RUSSIAN
import argparse
import json
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path

from finance import analyse, sensitivity, simulate
from validation import read_numbers


def num(value):
    v = D(str(value))
    if not v.is_finite() or v < 0:
        raise ValueError(tr("Expected a nonnegative number","Нужно неотрицательное число"))
    return v


def scenarios(s,price=None,volume=1):
    p=num(s["price"] if price is None else price)
    v=num(volume)
    return {k:analyse(s,p*D(a),v*D(b),D(c)) for k,a,b,c in [
        (tr('Base', "База"),"1","1","1"),(tr('Price −10%', "Цена −10%"),"0.9","1","1"),
        (tr('Volume −20%', "Продажи −20%"),"1","0.8","1"),(tr('Direct costs +15%', "Прямые затраты +15%"),"1","1","1.15")]}

def fmt(v):
    if not RUSSIAN and v is not None:
        return f"{v:,.2f}"
    return "—" if v is None else f"{v:,.2f}".replace(","," ").replace(".",",")

def report(rows):
    b=rows[tr('Base', "База")]
    out=[tr(f"## Unit economics · {b['currency']} · {b['unit']}", f"## Экономика · {b['currency']} · {b['unit']}"),"",
         tr(f"Price {fmt(b['price'])}, retained revenue {fmt(b['retained_revenue_unit'])}, variable expenses {fmt(b['variable'])}, contribution {fmt(b['contribution'])} ({fmt(b['contribution_pct'])}%).", f"Цена {fmt(b['price'])}, выручка после возвратов {fmt(b['retained_revenue_unit'])}, переменные расходы {fmt(b['variable'])}, вклад {fmt(b['contribution'])} ({fmt(b['contribution_pct'])}%)."),
         tr(f"Monthly fixed costs {fmt(b['fixed'])}. One-time expenses {fmt(b['startup'])}.", f"Постоянные расходы за месяц {fmt(b['fixed'])}. Разовые расходы {fmt(b['startup'])}."),
         tr(f"Break-even per month / day — {fmt(b['breakeven_month'])} / {fmt(b['breakeven_day'])}. Modeled margin at plan {fmt(b['margin_at_plan_pct'])}%.", f"Безубыточность за месяц / день — {fmt(b['breakeven_month'])} / {fmt(b['breakeven_day'])}. Расчётная маржа при плане {fmt(b['margin_at_plan_pct'])}%."),
         tr(f"Annual revenue {fmt(b['year_revenue'])}. Year-end cumulative balance {fmt(b['end_balance'])}.", f"Годовая выручка {fmt(b['year_revenue'])}. Остаток после возврата стартовых вложений {fmt(b['end_balance'])}."),
         tr('Cash needs include opening and month-end balances. Intramonth funding needs may be higher. A dash indicates no payback within year one.', "Потребность в деньгах по остаткам на конец месяца. Внутримесячный разрыв может быть больше. Прочерк у окупаемости означает, что она за год не достигнута."),
         "", tr('| Scenario | Contribution | Year 1 net result | Cash needed | Payback month | Flags |', "| Сценарий | Вклад | Результат за год | Нужно средств | Месяц окупаемости | Ограничения |"),
         "|---|---:|---:|---:|---:|---|"]
    for k,r in rows.items():
        out.append(f"| {k} | {fmt(r['contribution'])} | {fmt(r['year_profit'])} | {fmt(r['cash_needed'])} | {r['payback_month'] or '—'} | {', '.join(r['flags']) or '—'} |")
    out.extend(["",tr('| Month | Units | Sales | Variable | Fixed | Turnover tax | Profit tax | Net result | Cash flow | Cumulative |', "| Месяц | Количество | Выручка | Переменные | Постоянные | Налог с оборота | Налог на прибыль | Результат после налогов | Поток | Накоплено |"),
                "|---:"*10+"|"])
    for m in b["months"]:
        out.append("| "+str(m["month"])+" | "+" | ".join(fmt(m[k]) for k in ("units","revenue","variable","fixed","turnover_tax","profit_tax","profit","cash_flow","balance"))+" |")
    out += ["", tr("Modeled taxes · ", "Расчётные налоги · ")+fmt(b["year_tax"]),
            tr("Year margin · ", "Маржа за год · ")+fmt(b["net_margin_pct"])+"%",
            tr("Budget shortfall · ", "Дефицит бюджета · ")+fmt(b["shortfall"])]
    if b["starting_cash"] is not None:
        out.append(tr("Cash after setup and stock / year-end cash (including budget) · ",
                      "Остаток после запуска и закупки / на конец года с учётом бюджета · ")+
                   fmt(b["starting_cash"])+" / "+fmt(b["year_end_cash"]))
    if b["model"]=="saas":
        out.extend(["",tr("Break-even in active accounts at steady state. Plan margin uses month 12 active accounts.",
                         "Порог в активных подписчиках при стабильной базе. Маржа при плане рассчитана по активной базе месяца 12."),
                    "LTV / CAC · "+fmt(b["ltv_cac"])+"   LTV · "+fmt(b["ltv"])+"   CAC · "+fmt(b["cac"])])
    return "\n".join(out)

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("numbers",type=Path)
    a.add_argument("--price",type=float)
    a.add_argument("--volume",type=float,default=1)
    a.add_argument("--json",action="store_true")
    a.add_argument("--sensitivity",action="store_true")
    a.add_argument("--monte-carlo",type=int,nargs="?",const=1000)
    a.add_argument("--seed",type=int,default=7)
    a.add_argument("--cac-spread",type=float,default=30)
    a.add_argument("--delay",nargs=2,type=int,default=[14,28])
    a.add_argument("--returns",nargs=2,type=float)
    a.add_argument("--defects",nargs=2,type=float)
    args=a.parse_args()
    try:
        s=read_numbers(args.numbers)
        if args.price is not None:
            s["price"]=args.price
        if args.volume != 1:
            s["ramp_per_day"]=[num(v)*num(args.volume) for v in s.get("ramp_per_day",[s["plan_per_day"]]*12)]
            s["plan_per_day"]=num(s["plan_per_day"])*num(args.volume)
        rows=scenarios(s)
        extra={}
        if args.sensitivity:
            extra["sensitivity"]=sensitivity(s)
        if args.monte_carlo is not None:
            extra["risk"]=simulate(s,args.monte_carlo,args.seed,cac_spread=args.cac_spread,
                                   delay=args.delay,returns=args.returns,defects=args.defects)
        if args.json:
            print(json.dumps({**rows,**extra},ensure_ascii=False,default=float,allow_nan=False))
        else:
            print(report(rows))
            for row in extra.get("sensitivity",[]):
                print(row["lever"],tr("break-even","порог"),fmt(row["breakeven"]),
                      tr("annual profit change","изменение прибыли за год"),fmt(row["profit_delta"]))
            if "risk" in extra:
                r=extra["risk"]
                print(tr("Conditional funding gap","Дефицит при заданных условиях"),
                      str(r["gap_pct"])+"%", "P50",fmt(r["cash_p50"]),"P95",fmt(r["cash_p95"]),
                      "n",r["runs"],"seed",r["seed"])
                print(json.dumps({k:v for k,v in r.items() if k.endswith(("_days","_pct"))}))
    except (ValueError,TypeError,KeyError,ArithmeticError,OSError,AttributeError) as e:
        a.error(tr(f"Check inputs — {e}", f"Проверьте исходные данные — {e}"))
