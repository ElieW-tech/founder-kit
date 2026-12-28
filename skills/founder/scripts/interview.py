"""Ten conversational steps, also usable from a terminal."""
import argparse
import json
import math
from pathlib import Path

from language import tr
from unit_economics import scenarios, report
from validation import MODELS, validate


def prompt(i, en, ru, parse):
    while True:
        try:
            answer = input(f"{i}/10 · {tr(en,ru)}\n> ").strip()
            return parse(answer)
        except (IndexError, ValueError, OverflowError):
            print(tr("Check the answer and try again. Use spaces between numbers.",
                     "Проверьте ответ и повторите. Разделяйте числа пробелами."))


def numbers(text, limits):
    parts = text.replace(",", ".").split()
    if len(parts) != len(limits):
        raise ValueError()
    out = []
    for word, rule in zip(parts, limits):
        n = float(word)
        if not math.isfinite(n) or n<0 or n>1e15 or (rule=="%" and n>=100) or (rule=="+" and not n):
            raise ValueError()
        if rule=="d" and not (n.is_integer() and 1<=n<=31):
            raise ValueError()
        out.append(n)
    return out


def identity(text):
    items = [s.strip() for s in text.split("/")]
    if len(items)!=3 or any(not w or len(w)>160 for w in items):
        raise ValueError()
    return items


def choose(text):
    if text not in ("1","2","3","4"):
        raise ValueError()
    return MODELS[int(text)-1]


def subscription_volume(text):
    count,limit=numbers(text,"00")
    return count,30,limit


def interview():
    model=prompt(1,"What do you sell? 1 Goods · 2 Subscriptions · 3 Services · 4 Marketplace",
                 "Что продаёте? 1 Товар · 2 Подписка · 3 Услуги · 4 Маркетплейс",choose)
    saas=model=="saas"
    project,currency,unit=prompt(2,"Project / currency / sale unit (for example Studio / USD / job)",
        "Проект / валюта / единица продажи (например Студия / RUB / заказ)",identity)
    price,var=prompt(3,"Price and direct cost per unit, excluding fees and acquisition? For SaaS use one month.",
        "Цена и прямые затраты на единицу без комиссий и привлечения? Для подписки за месяц.",
        lambda text:numbers(text,"+0"))
    fee,acq=prompt(4,"Channel commission % and payment processing %? Enter 0 for none.",
        "Комиссия канала и эквайринг в процентах? Если нет, укажите нули.",lambda text:numbers(text,"%%"))
    fixed,start,budget=prompt(5,"Monthly overhead, one-time setup excluding stock, available budget?",
        "Постоянные расходы за месяц, разовые вложения без запасов и доступный бюджет?",
        lambda text:numbers(text,"000"))
    qty,days,cap=prompt(6,"New subscribers per month and maximum active accounts? Give two values." if saas
        else "Orders per month, selling days and maximum orders per day?",
        "Новых подписчиков в месяц и максимум активных подписчиков? Два числа." if saas
        else "Заказов за месяц, торговых дней и максимум заказов за день?",
        lambda text: numbers(text,"0d0") if not saas else subscription_volume(text))
    cac=prompt(7,"Acquisition cost per new customer? For one-off sales use cost per order.",
        "Сколько стоит привлечь нового клиента? Для разовых продаж укажите на заказ.",
        lambda text:numbers(text,"0")[0])
    extra={}
    if saas:
        extra["initial_customers"],extra["churn_pct"]=prompt(8,"Active subscribers now and monthly churn %?",
            "Сколько сейчас активных подписчиков и какой процент уходит за месяц?",lambda t:numbers(t,"0%"))
    else:
        extra["return_pct"],extra["return_cost"],extra["defect_pct"]=prompt(8,
            "Refunds %, extra cost per refund, defects %? Use 0 0 0 if none.",
            "Процент возвратов, расходы на один возврат и процент брака? При отсутствии укажите 0 0 0.",
            lambda t:numbers(t,"%0%"))
    tax,profit=prompt(9,"Turnover tax % and profit tax %? Enter 0 for inapplicable taxes.",
        "Налог с оборота и налог на прибыль в процентах? Неприменимые ставки укажите нулями.",
        lambda t:numbers(t,"%%"))
    if model in ("saas","agency"):
        first=prompt(10,"How many new customers in month one before reaching the plan in month two?",
            "Сколько новых клиентов будет в первый месяц до выхода на план со второго?",
            lambda t:numbers(t,"0")[0])
        extra["ramp_per_day"]=[first/days]+[qty/days]*11
    else:
        def stock(t):
            amount,cost=numbers(t,"00")
            if amount and not 0<cost<=var:
                raise ValueError()
            return amount,cost
        extra["opening_inventory"],extra["prepaid_cost_per_unit"]=prompt(10,
            "Prepaid stock total and prepaid part of the unit cost? Must be included in direct cost. Use 0 0 if none.",
            "Сумма аванса за запас и оплаченная часть прямых затрат на единицу? Без запаса введите 0 0.",
            stock)
    def item(en,ru,n):
        return [{"label":tr(en,ru),"cost":n}]
    return validate(dict(model=model,project=project,currency=currency,unit=unit,price=price,
        variable=item("Direct cost","Прямые расходы",var),fee_pct=fee,acquiring_pct=acq,
        fixed_monthly=item("Overhead","Постоянные",fixed),startup=item("Setup","Запуск",start),
        budget=budget,days_per_month=days,plan_per_day=qty/days,capacity_per_day=cap,
        turnover_tax_pct=tax,profit_tax_pct=profit,cac=cac,**extra))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path("numbers.json"))
    args=parser.parse_args()
    try:
        if args.out.exists():
            parser.error(tr("File exists. Choose another --out","Файл уже существует. Укажите другой --out"))
        data=interview()
        result=report(scenarios(data))
        with args.out.open("x",encoding="utf-8") as out:
            json.dump(data,out,indent=2,ensure_ascii=False,allow_nan=False)
        print(result)
    except (OSError,ValueError,EOFError) as error:
        parser.error(str(error) or tr("Interview incomplete","Интервью не закончено"))
