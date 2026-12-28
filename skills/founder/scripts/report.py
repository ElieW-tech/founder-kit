"""Self-contained, printable HTML. No scripts, remote assets or external fonts."""
import argparse
from html import escape
from pathlib import Path

from finance import analyse, sensitivity, simulate
from language import tr
from unit_economics import fmt
from validation import read_numbers
from van_westendorp import calculate

COLORS=("#167765","#bb592b","#4b60b1","#943962")


def chart(xs, series, labels, percent=False):
    low=min(0,min(min(row) for row in series))
    high=max(100 if percent else 1,max(max(row) for row in series))
    def x(v):
        return 112+818*(v-xs[0])/(xs[-1]-xs[0] or 1)
    def y(v):
        return 30+214*(high-v)/(high-low)
    pieces=['<svg role="img" aria-label="'+escape(" · ".join(labels))+'" viewBox="0 0 960 286" xmlns="http://www.w3.org/2000/svg">']
    for i in range(5):
        v=low+(high-low)*i/4
        label=f"{v:,.5g}" + ("%" if percent else "")
        pieces.append(f'<path d="M112 {y(v)}H930" stroke="#dce4e2"/><text x="102" y="{y(v)+5}" text-anchor="end">{label}</text>')
    if not percent:
        pieces.append(f'<path d="M112 {y(0)}H930" stroke="#a13d28" stroke-width="2" stroke-dasharray="5 5"/>')
    for j,row in enumerate(series):
        color=COLORS[j]
        points=" ".join(f"{x(k):.3f},{y(v):.3f}" for k,v in zip(xs,row))
        pieces.append(f'<polyline fill="none" stroke="{color}" stroke-width="3.5" points="{points}"/>')
        if not percent:
            for k,v in zip(xs,row):
                pieces.append(f'<circle cx="{x(k)}" cy="{y(v)}" r="5" fill="{color if v>=0 else "#ba4724"}"><title>{k} · {fmt(v)}</title></circle>')
    for i in range(7):
        v=xs[0]+(xs[-1]-xs[0])*i/6
        pieces.append(f'<text x="{x(v)}" y="273" text-anchor="middle">{v:.4g}</text>')
    pieces.append("</svg>")
    return "".join(pieces)+"<div class='legend'>"+"".join(
        f'<span style="color:{COLORS[i]}">● {escape(l)}</span>' for i,l in enumerate(labels))+"</div>"


CSS="""*{box-sizing:border-box}body{background:#edf2f0;color:#17362f;font:16px/1.5 system-ui,sans-serif;margin:0}
main{max-width:1080px;margin:auto;padding:30px 22px}header{background:#103c35;color:white;border-radius:18px;padding:28px}
small{font-size:13px;letter-spacing:.04em}h1{font-size:32px;line-height:1.2;margin:12px 0}h2{font-size:21px;margin:0 0 10px}
section{background:#fff;padding:22px;border-radius:16px;margin:16px 0;break-inside:avoid}strong{display:block;font-size:25px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}article{padding:12px;background:#eff8f4;border-radius:10px}
.warn{background:#ffede2;color:#973916}svg{width:100%;height:auto;display:block}text{font-size:15px;fill:#425d57}
.legend{display:flex;flex-wrap:wrap;gap:20px;font-size:14px}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{text-align:right;padding:7px;white-space:nowrap;border-bottom:1px solid #dfe8e4}th:first-child,td:first-child{text-align:left}
@media(max-width:680px){.cards{grid-template-columns:1fr}main{padding:10px}section{padding:13px}h1{font-size:24px}strong{font-size:21px}}
@media print{body{background:white;font-size:11px}header{background:white;color:#17362f;padding:0}section{padding:8px}td,th{padding:4px}.scroll{overflow:visible}}"""


def table(headings, rows):
    return '<div class="scroll"><table><thead><tr>'+''.join(f"<th>{escape(c)}</th>" for c in headings)+'</tr></thead><tbody>'+''.join(
        '<tr>'+''.join(f"<td>{escape(str(c))}</td>" for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'


def render(data, price_data=None, risk=None):
    b=analyse(data)
    cash=[float(m["balance"]) for m in b["months"]]
    budget=data.get("budget",0)
    funded=[float(budget)+float(b["opening_balance"])]+[float(budget)+v for v in cash]
    name=escape(b["project"])
    out=['<!DOCTYPE html><html lang="'+tr("en","ru")+'"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         f'<title>Founder Kit · {name}</title><style>{CSS}</style><main><header><small>FOUNDER KIT &nbsp; / &nbsp; {escape(b["currency"])}</small>',
         f'<h1>{name}</h1>',escape(" · ".join(b["flags"]) or tr("Base case within modeled limits","Базовый сценарий укладывается в заданные ограничения")),'</header>',
         '<section class="cards">']
    for key,label in [("year_profit",tr("Year 1 profit","Прибыль за год")),("cash_needed",tr("Funding needed","Нужно на старте")),
                      ("shortfall",tr("Budget gap","Дефицит бюджета")),("breakeven_month",tr("Monthly break-even","Порог за месяц")),
                      ("contribution",tr("Unit contribution","Вклад с единицы")),("payback_month",tr("Payback month","Месяц окупаемости"))]:
        warn=' class="warn"' if key=='shortfall' and b[key] or key=='year_profit' and b[key]<0 else ''
        out.append(f'<article{warn}>{label}<strong>{fmt(b[key])}</strong></article>')
    out.append('</section>')
    if b["model"]=="saas":
        out.append(f'<section>LTV • {fmt(b["ltv"])} &nbsp; CAC • {fmt(b["cac"])} &nbsp; LTV / CAC • {fmt(b["ltv_cac"])}<br>'+tr("Break-even counts active accounts at steady state.","Порог в активных подписчиках при стабильной базе.")+'</section>')
    out.append('<section><h2>'+tr("Available cash by month","Остаток денег по месяцам")+'</h2>')
    out.append(chart(list(range(13)),[funded],[tr("After funding","С учётом бюджета") if "budget" in data else tr("Before funding","До финансирования")]))
    out.append(tr("Month 0 includes setup and prepaid stock. Intramonth needs may be higher.","Месяц 0 учитывает запуск и аванс за запасы. Внутри месяца денег может потребоваться больше.")+'</section>')
    if risk:
        out.append('<section><h2>'+tr('Conditional funding risk','Риск нехватки денег при заданных условиях')+'</h2>')
        out.append(f'<strong>{risk["gap_pct"]}%</strong>P50 · {fmt(risk["cash_p50"])} &nbsp; P95 · {fmt(risk["cash_p95"])}<p>')
        out.append(tr("Runs / seed / delay in days","Прогоны / seed / задержка в днях")+f' — {risk["runs"]} / {risk["seed"]} / {risk["delay_days"]}</p>')
        out.append(f'CAC ±{risk["cac_spread_pct"]}% · '+tr("Returns / defects","Возвраты / брак")+f' {risk["returns_pct"]}% / {risk["defects_pct"]}%</section>')
    if price_data:
        chartdata=list(zip(*price_data["curves"]))
        labels=tr(["Too cheap","Bargain","Expensive","Too expensive"],["Слишком дёшево","Выгодно","Дорого","Слишком дорого"])
        out.append('<section><h2>'+tr("Price perceptions","Восприятие цены")+'</h2>')
        out.append(escape(price_data["source"])+f' · n = {price_data["n"]} · '+tr("Excluded","Исключено")+f' {len(price_data["excluded"])}')
        out.append(chart(chartdata[0],chartdata[1:],labels,True))
        out.append(table(["PMC","OPP","IPP","PME"],[[" – ".join(dict.fromkeys(map(fmt,price_data["intervals"][k]))) for k in ("PMC","OPP","IPP","PME")]]))
        out.append(tr("Intervals reflect ties. Validate prices with real purchases.","Интервалы отражают неоднозначность оценки. Проверьте цены на реальных покупках.")+"</section>")
    out.append("<section><h2>"+tr("Sensitivity","Чувствительность")+"</h2>")
    out.append(table(tr(["Change","Break-even","Δ profit","Flags"],["Изменение","Порог","Δ прибыли","Ограничения"]),
                     [[r["lever"],fmt(r["breakeven"]),fmt(r["profit_delta"]),", ".join(r["flags"])] for r in sensitivity(data)]))
    out.append("</section><section><h2>"+tr("Year one","Первый год")+"</h2>")
    out.append(table(tr(["Month","Units","Revenue","Taxes","Profit","Cash flow","Balance"],["Месяц","Объём","Выручка","Налоги","Прибыль","Поток","Остаток"]),
                     [[m["month"],fmt(m["units"]),fmt(m["revenue"]),fmt(m["turnover_tax"]+m["profit_tax"]),fmt(m["profit"]),fmt(m["cash_flow"]),fmt(float(m["balance"])+float(budget))] for m in b["months"]]))
    out.append("</section></main></html>")
    return "".join(out)


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("numbers",type=Path)
    a.add_argument("--survey",type=Path)
    a.add_argument("--out",type=Path,default=Path("report.html"))
    a.add_argument("--risk",action="store_true")
    args=a.parse_args()
    try:
        data=read_numbers(args.numbers)
        prices=calculate(args.survey) if args.survey else None
        if args.survey and args.survey.is_dir() and prices["source"].split(" · ",1)[1]!=data["project"]:
            raise ValueError(tr("Project mismatch","Данные другого проекта"))
        result=render(data,prices,simulate(data) if args.risk else None)
        with args.out.open("x",encoding="utf-8") as f:
            f.write(result)
    except (OSError,ValueError,TypeError,KeyError,ArithmeticError) as exc:
        a.error(str(exc))
