"""Одна валюта, один продукт и канал. Расчёт по месяцам, без сетевых запросов."""
from language import tr, RUSSIAN
import argparse
import json
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path

def num(x):
    if isinstance(x, bool) or not isinstance(x, (float,int,D)):
        raise ValueError(tr(f"Expected a number, got {x!r}", f"Требуется число, получено {x!r}"))
    n=D(str(x))
    if not n.is_finite() or n<0:
        raise ValueError(tr(f"Expected a finite nonnegative number, got {x}", f"Ожидалось конечное неотрицательное число, получено {x}"))
    return n

def costs(items):
    if not isinstance(items,list):
        raise ValueError(tr('Expected cost items', "Нужен список статей расходов"))
    total=D(0)
    for item in items:
        if not item["label"].strip():
            raise ValueError(tr('Missing cost label', "Пустое название статьи"))
        total+=num(item["cost"])
    return total

def line(s, key, default):
    a=s.get(key,default)
    if not isinstance(a,list) or len(a)!=12:
        raise ValueError(key+tr(' must contain 12 values', " должен содержать 12 чисел"))
    return list(map(num,a))

def analyse(s,price=None,volume=1,factor=1):
    p=num(price if price is not None else s["price"])
    days=num(s["days_per_month"])
    rate=num(s["fee_pct"])/100
    if not p or rate>=1 or not 1<=days<=31 or days!=int(days):
        raise ValueError(tr('Check price, fee rate and trading days', "Проверьте цену, процент комиссии и число дней"))
    var=costs(s["variable"])*num(factor)
    fixed=costs(s["fixed_monthly"])
    initial=costs(s["startup"])
    plan=num(s["plan_per_day"])*num(volume)
    ramp=[v*num(volume) for v in line(s,"ramp_per_day",[num(s["plan_per_day"])]*12)]
    cap=num(s["capacity_per_day"]) if s.get("capacity_per_day") is not None else None
    # Изменение оборотного капитала в денежном потоке. Избегать двойного учёта запасов.
    lock=line(s,"cash_locked",[0]*12)
    release=line(s,"cash_released",[0]*12)
    prepaid=num(s.get("opening_inventory",0))
    margin=p*(1-rate)-var
    be=(fixed/margin).to_integral_value(rounding=ROUND_CEILING) if margin>0 else None
    balance=-initial-prepaid
    low=balance
    months=[]
    held=prepaid
    for i,q in enumerate(ramp):
        units=q*days
        op=units*margin-fixed
        held+=lock[i]-release[i]
        if held<0:
            raise ValueError(tr(f"Month {i+1} — releases exceed tied-up funds", f"Месяц {i+1} — высвобождение больше вложенных средств"))
        balance+=op-lock[i]+release[i]
        low=min(low,balance)
        months.append(dict(month=i+1,units=units,revenue=p*units,variable=(p-margin)*units,
                           fixed=fixed,profit=op,cash_flow=op-lock[i]+release[i],balance=balance))
    pay=next((i+1 for i in range(12) if min(m["balance"] for m in months[i:])>=0),None)
    yr=sum(m["profit"] for m in months)
    flags=[]
    if margin<=0: flags.append(tr('Nonpositive unit contribution', "Вклад с продажи неположительный"))
    if yr<=0: flags.append(tr('No operating profit for the year', "За год нет операционной прибыли"))
    if cap is not None:
        if be is not None and be>cap*days: flags.append(tr('Break-even exceeds capacity', "Порога безубыточности не достичь при этой мощности"))
        if max([plan]+ramp)>cap: flags.append(tr('Plan exceeds capacity', "План продаж превышает мощность"))
    if plan*days*margin<=fixed: flags.append(tr('No operating profit at planned volume', "На плановом объёме нет операционной прибыли"))
    if s.get("budget") is not None and num(s["budget"]) < -low: flags.append(tr('Funding shortfall', "Доступных денег недостаточно"))
    return dict(project=s["project"],currency=s["currency"],unit=s["unit"],price=p,variable=var+p*rate,
                contribution=margin,contribution_pct=100*margin/p,fixed=fixed,startup=initial,
                plan_per_day=plan,margin_at_plan_pct=100*(margin-fixed/(plan*days))/p if plan else None,
                breakeven_month=be,breakeven_day=(be/days).to_integral_value(rounding=ROUND_CEILING) if be is not None else None,
                capacity_per_day=cap,year_revenue=sum(m["revenue"] for m in months),year_profit=yr,
                cash_needed=-low,payback_month=pay,end_balance=balance,months=months,flags=flags)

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
         tr(f"Price {fmt(b['price'])}, variable expenses {fmt(b['variable'])}, contribution {fmt(b['contribution'])} ({fmt(b['contribution_pct'])}%).", f"Цена {fmt(b['price'])}, переменные расходы {fmt(b['variable'])}, вклад {fmt(b['contribution'])} ({fmt(b['contribution_pct'])}%)."),
         tr(f"Monthly fixed costs {fmt(b['fixed'])}. One-time expenses {fmt(b['startup'])}.", f"Постоянные расходы за месяц {fmt(b['fixed'])}. Разовые расходы {fmt(b['startup'])}."),
         tr(f"Break-even per month / day — {fmt(b['breakeven_month'])} / {fmt(b['breakeven_day'])}. Operating margin at plan {fmt(b['margin_at_plan_pct'])}%.", f"Безубыточность за месяц / день — {fmt(b['breakeven_month'])} / {fmt(b['breakeven_day'])}. Операционная маржа при плане {fmt(b['margin_at_plan_pct'])}%."),
         tr(f"Annual revenue {fmt(b['year_revenue'])}. Year-end cumulative balance {fmt(b['end_balance'])}.", f"Годовая выручка {fmt(b['year_revenue'])}. Остаток после возврата стартовых вложений {fmt(b['end_balance'])}."),
         tr('Cash needs include opening and month-end balances. Intramonth funding needs may be higher. A dash indicates no payback within year one.', "Потребность в деньгах по остаткам на конец месяца. Внутримесячный разрыв может быть больше. Прочерк у окупаемости означает, что она за год не достигнута."),
         "", tr('| Scenario | Contribution | Year 1 operating result | Cash needed | Payback month | Flags |', "| Сценарий | Вклад | Опер. результат за год | Нужно средств | Месяц окупаемости | Ограничения |"),
         "|---|---:|---:|---:|---:|---|"]
    for k,r in rows.items():
        out.append(f"| {k} | {fmt(r['contribution'])} | {fmt(r['year_profit'])} | {fmt(r['cash_needed'])} | {r['payback_month'] or '—'} | {', '.join(r['flags']) or '—'} |")
    out.extend(["",tr('| Month | Units | Sales | Variable | Fixed | Operating result | Cash flow | Cumulative |', "| Месяц | Количество | Выручка | Переменные | Постоянные | Опер. результат | Поток | Накоплено |"),
                "|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for m in b["months"]:
        out.append("| "+str(m["month"])+" | "+" | ".join(fmt(m[k]) for k in list(m)[1:])+" |")
    return "\n".join(out)

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("numbers",type=Path)
    a.add_argument("--price",type=float)
    a.add_argument("--volume",type=float,default=1)
    a.add_argument("--json",action="store_true")
    args=a.parse_args()
    try:
        s=json.loads(args.numbers.read_text(encoding="utf-8"),parse_float=D)
        rows=scenarios(s,args.price,args.volume)
        print(json.dumps(rows,ensure_ascii=False,default=float,allow_nan=False) if args.json else report(rows))
    except (ValueError,TypeError,KeyError,ArithmeticError,OSError,AttributeError) as e:
        a.error(tr(f"Check inputs — {e}", f"Проверьте исходные данные — {e}"))
