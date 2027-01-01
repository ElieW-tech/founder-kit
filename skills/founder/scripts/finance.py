"""Expected quantities, decimal money, 12 monthly periods and a launch-delay checkpoint."""
from decimal import Decimal as D, ROUND_CEILING
import math

from language import tr
from validation import validate


def cost(rows):
    return sum((D(str(r["cost"])) for r in rows), D(0))


def ceil(x):
    return x.to_integral_value(rounding=ROUND_CEILING)


def analyse(s, price=None, volume=1, factor=1, *, delay_days=0):
    validate(s)
    def val(k):
        return D(str(s.get(k, 0)))

    def rate(k):
        return val(k)/100

    p = val("price") if price is None else D(str(price))
    volume, factor = D(str(volume)), D(str(factor))
    if any(not x.is_finite() or x < 0 for x in (p,volume,factor)) or not p or not 0 <= delay_days <= 365:
        raise ValueError(tr("Check price, volume and delay", "Проверьте цену, объём и задержку"))
    days = val("days_per_month")
    saas = s.get("model") == "saas"
    churn, cac = rate("churn_pct"), val("cac")
    returned = rate("return_pct")
    revenue_unit = p*(1-returned)
    unit_cost = cost(s["variable"])*factor/(1-rate("defect_pct"))
    unit_cost += returned*val("return_cost") + p*rate("acquiring_pct") + revenue_unit*rate("fee_pct")
    sales_tax = revenue_unit*rate("turnover_tax_pct")
    before_cac = revenue_unit-unit_cost-sales_tax
    margin = before_cac - cac*(churn if saas else 1)
    fixed, initial = cost(s["fixed_monthly"]), cost(s["startup"])
    inv = val("opening_inventory")
    balance = low = -initial-inv
    plan = val("plan_per_day")*volume
    cap = val("capacity_per_day") if s.get("capacity_per_day") is not None else None
    ramp = [D(str(v))*volume for v in s.get("ramp_per_day", [val("plan_per_day")]*12)]
    lock = s.get("cash_locked", [0]*12)
    release = s.get("cash_released", [0]*12)
    held = inv
    active = val("initial_customers")
    months = []
    delay = D(str(delay_days))
    for i, pace in enumerate(ramp):
        # 30 calendar days in each modeled month. New orders during the delay are lost.
        lost = min(D(30), max(D(0),delay-i*30))/30
        new = pace*days*(1-lost)
        if saas:
            active = active*(1-churn)+new
            units = active
        else:
            units = new
        revenue = units*revenue_unit
        variable = units*unit_cost+new*cac
        turnover = units*sales_tax
        operating = revenue-variable-turnover-fixed
        profit_tax = max(D(0), operating)*rate("profit_tax_pct")
        net = operating-profit_tax
        extra, freed = D(str(lock[i])), D(str(release[i]))
        if "prepaid_cost_per_unit" in s:
            used = min(inv, units*val("prepaid_cost_per_unit"))
            inv -= used
            freed += used
        held += extra-freed
        if held < 0:
            raise ValueError(tr(f"Month {i+1} — excess release of working capital",
                                f"Месяц {i+1} — высвобождение превышает вложения"))
        low = min(low, balance-extra-fixed*lost)
        flow = net-extra+freed
        balance += flow
        low = min(low,balance)
        months.append(dict(month=i+1, units=units, new=new, revenue=revenue, variable=variable,
                           fixed=fixed, turnover_tax=turnover, profit_tax=profit_tax, operating=operating,
                           profit=net, cash_flow=flow, balance=balance,
                           cash_on_hand=balance+val("budget") if "budget" in s else None))
    pay = next((i+1 for i in range(12) if min(m["balance"] for m in months[i:]) >= 0), None)
    be = ceil(fixed/margin) if margin>0 else None
    profit = sum(m["profit"] for m in months)
    revenue = sum(m["revenue"] for m in months)
    target = active if saas else plan*days
    target_profit = (active*before_cac-months[-1]["new"]*cac-fixed if saas else target*margin-fixed)
    target_profit -= max(0,target_profit)*rate("profit_tax_pct")
    flags = []
    if margin <= 0:
        flags.append(tr("Nonpositive unit contribution","Вклад с продажи неположительный"))
    if profit <= 0:
        flags.append(tr("No profit for the year","За год нет прибыли"))
    if cap is not None:
        limit = cap if saas else cap*days
        if be is not None and be>limit:
            flags.append(tr("Break-even exceeds capacity","Порога безубыточности не достичь при этой мощности"))
        if max([target]+[m["units"] for m in months])>limit or (not saas and max(ramp)>cap):
            flags.append(tr("Plan exceeds capacity","План продаж превышает мощность"))
    if target_profit<=0:
        flags.append(tr("No profit at target","При плановом объёме нет прибыли"))
    if "budget" in s and val("budget") < -low:
        flags.append(tr("Funding shortfall","Доступных денег недостаточно"))
    ltv = before_cac/churn if saas and churn else None
    return dict(retained_revenue_unit=revenue_unit, project=s["project"], model=s.get("model","product"), currency=s["currency"],
                unit=s["unit"], price=p, variable=revenue_unit-margin, contribution=margin,
                contribution_pct=100*margin/revenue_unit, fixed=fixed, startup=initial,
                opening_balance=-initial-val("opening_inventory"), plan_per_day=plan,
                margin_at_plan_pct=100*target_profit/(target*revenue_unit) if target else None,
                breakeven_month=be, breakeven_day=ceil(be/days) if be is not None and not saas else None,
                capacity_per_day=cap, year_revenue=revenue, year_profit=profit,
                year_operating=sum(m["operating"] for m in months),
                year_tax=sum(m["profit_tax"]+m["turnover_tax"] for m in months),
                net_margin_pct=100*profit/revenue if revenue else None,
                cash_needed=-low, shortfall=max(D(0),-low-val("budget")) if "budget" in s else None,
                starting_cash=val("budget")-initial-val("opening_inventory") if "budget" in s else None,
                year_end_cash=months[-1]["cash_on_hand"],
                payback_month=pay, end_balance=balance, months=months, flags=flags,
                cac=cac, ltv=ltv, ltv_cac=ltv/cac if ltv is not None and cac else None)


def sensitivity(s):
    base = analyse(s)
    options = [
        (tr("Price +10%", "Цена +10%"), dict(s,price=D(str(s["price"]))*D("1.1"))),
        (tr("Direct cost −10%","Прямые затраты −10%"), dict(s,variable=[
            dict(item,cost=D(str(item["cost"]))*D(".9")) for item in s["variable"]])),
        (tr("Fixed costs −10%","Постоянные расходы −10%"), dict(s,fixed_monthly=[
            dict(item,cost=D(str(item["cost"]))*D(".9")) for item in s["fixed_monthly"]]))
    ]
    cac = D(str(s.get("cac",0)))
    if cac:
        options.append(("CAC −10%", dict(s,cac=cac*D(".9"))))
    if s.get("conversion_pct") and s["conversion_pct"] <= 99:
        c = D(str(s["conversion_pct"]))
        # Fixed traffic at constant acquisition spend.
        options.append((tr("Conversion +1 pp","Конверсия +1 п.п."),dict(s,cac=cac*c/(c+1),
            plan_per_day=D(str(s["plan_per_day"]))*(c+1)/c,
            ramp_per_day=[D(str(x))*(c+1)/c for x in s.get("ramp_per_day",[s["plan_per_day"]]*12)])))
    ranked = []
    for label, variant in options:
        alt = analyse(variant)
        ranked.append(dict(lever=label,breakeven=alt["breakeven_month"],
                           profit_delta=alt["year_profit"]-base["year_profit"],flags=alt["flags"]))
    return sorted(ranked,key=lambda r:(r["breakeven"] if r["breakeven"] is not None else math.inf,
                                      -r["profit_delta"]))


def simulate(s, runs=1000, seed=7, *, cac_spread=30, delay=(14,28), returns=None, defects=None):
    """Independent bounded uniform draws. Probabilities are conditional on the input ranges."""
    validate(s)
    if "budget" not in s:
        raise ValueError(tr("Simulation requires budget","Для моделирования нужен бюджет"))
    if type(runs)!=int or not 1<=runs<=20000 or not 0<=cac_spread<=100:
        raise ValueError(tr("Use 1–20000 runs and CAC spread 0–100","Нужно 1–20000 прогонов и разброс CAC 0–100"))
    def bounds(key, pair):
        if pair is None:
            v=float(s.get(key,0))
            pair=(max(0,v-2),min(99.99,v+2)) if v else (0,0)
        if not 0<=pair[0]<=pair[1]<100:
            raise ValueError(key+tr(" — expected 0 ≤ low ≤ high < 100"," — нужно 0 ≤ минимум ≤ максимум < 100"))
        return pair
    returns,defects = bounds("return_pct",returns),bounds("defect_pct",defects)
    if not 0<=delay[0]<=delay[1]<=365:
        raise ValueError(tr("Check delay range in days","Проверьте диапазон задержки в днях"))
    # Same draw order and generator as the browser and Mac app.
    state = seed % 2147483647 or 1
    def uniform(lo, hi):
        nonlocal state
        state = state * 48271 % 2147483647
        return lo + (hi-lo) * (state / 2147483647)
    def rate(pair):
        return uniform(*pair) if pair[1] else 0
    cash, gaps = [], 0
    for _ in range(runs):
        cac=float(s.get("cac",0))*uniform(1-cac_spread/100,1+cac_spread/100)
        draw=dict(s,cac=cac,return_pct=rate(returns),defect_pct=rate(defects))
        b=analyse(draw,delay_days=int(uniform(delay[0],delay[1]+1)))
        cash.append(b["cash_needed"])
        gaps+=int(b["shortfall"]>0)
    cash.sort()
    return dict(runs=runs,seed=seed,gaps=gaps,gap_pct=round(gaps*100/runs,3),
                cash_p50=cash[math.ceil(.50*runs)-1],cash_p95=cash[math.ceil(.95*runs)-1],
                delay_days=delay,cac_spread_pct=cac_spread,returns_pct=returns,defects_pct=defects)
