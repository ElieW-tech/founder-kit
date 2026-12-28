"""Собрать доступные разделы одного проекта. Вывод Markdown в stdout."""
from language import tr, RUSSIAN
import argparse
from decimal import Decimal
import json
from pathlib import Path
from unit_economics import scenarios,report
from panel import tally

PARTS={"summary":tr('Decision', "Решение"),"idea":tr('Inputs', "Исходные данные"),"board":tr('Board', "Совет директоров"),
       "competitors":tr('Competitors', "Конкуренты"),"consumer":tr('Buyers', "Покупатели"),"pricing":tr('Pricing', "Цена"),"offer":tr('Offer', "Предложение"),
       "cfo":tr('Finance', "Финансы"),"marketing":tr('Marketing', "Маркетинг"),"brand":tr('Brand', "Бренд"),"ops":tr('Operations', "Операции"),"launch":tr('Launch', "Запуск")}

def compile_plan(d):
    if any((d/k).is_symlink() for k in ["numbers.json","project.json","panel"]+[x+".md" for x in PARTS]):
        raise ValueError("Unexpected symlink")
    meta=json.loads((d/"project.json").read_text(encoding="utf-8"))
    project=meta["project"]
    if not project.strip() or "\n" in project:
        raise ValueError(tr('Provide a project ID', "Укажите идентификатор проекта"))
    def section(key):
        path=d/(key+".md")
        if not path.exists():
            return ""
        tag,_,body=path.read_text(encoding="utf-8-sig").partition("\n")
        if tag.strip()!="project: "+project:
            raise ValueError(tr('Missing or mismatched project ID in ', "Чужой проект или нет метки в ")+path.name)
        return body.strip()
    sections={k:section(k) for k in PARTS}
    gaps=[]
    issues=[]
    calc=""
    if (d/"numbers.json").exists():
        s=json.loads((d/"numbers.json").read_text(encoding="utf-8"),parse_float=Decimal)
        if s["project"]!=project:
            raise ValueError(tr('Financial data belong to another project', "Финансы другого проекта"))
        rows=scenarios(s)
        calc=report(rows).replace(tr('## Unit economics', "## Экономика"),tr("### Unit economics", "### Экономика"))
        b=rows[tr('Base', "База")]
        issues.extend(b["flags"])
        if b["capacity_per_day"] is None:
            gaps.append(tr('Capacity missing', "Не указана мощность"))
        if s.get("budget") is None:
            gaps.append(tr('Budget missing', "Не указан доступный бюджет"))
        if b["payback_month"] is None:
            gaps.append(tr('No payback within year one', "Вложения не окупаются в пределах первого года"))
        financial=tr('Revise the model', "Требует пересмотра") if issues else tr('Positive modeled outcome', "Положительный результат по модели")
    else:
        financial=tr('Insufficient data', "Недостаточно данных")
        gaps.append(tr('Missing financial model', "Нет финансовой модели"))
    if (d/"panel").exists():
        p=tally(d/"panel")
        if p["project"]!=project:
            raise ValueError(tr('Panel belongs to another project', "Панель другого проекта"))
        threshold=meta.get("min_buy_rate",0.25)
        if type(threshold) not in (int,float) or not 0<=threshold<=1:
            raise ValueError(tr('Panel threshold must be in [0,1]', "Порог панели должен лежать в пределах 0–1"))
        signal=tr(f"Simulation. Chose the product: {p['buy']} of {p['n']} responses. Planned: {p['expected']}.", f"Моделирование. Выбрали товар {p['buy']} из {p['n']} ответивших. Запланировано {p['expected']}.")
        if p["expected"]!=p["n"]:
            gaps.append(tr('Incomplete simulation', "Неполная симуляция"))
        elif p["buy_rate"] is not None:
            signal+=tr(f" Share {p['buy_rate']:.1%}. Heuristic threshold {threshold:.1%}.", f" Доля {p['buy_rate']:.1%}. Условный ориентир {threshold:.1%}.")
            if p["buy_rate"]<threshold:
                gaps.append(tr('Simulated interest below target. Recheck the offer', "Модельный интерес ниже ориентира. Перепроверить предложение"))
        if not sections["consumer"]:
            gaps.append(tr("Missing panel interpretation","Нет разбора ответов панели"))
        sections["consumer"]=signal+"\n\n"+sections["consumer"]
    for key,label in PARTS.items():
        if not sections[key] and key!="cfo":
            gaps.append(tr('Missing section «', "Нет раздела «")+label+"»")
    if meta.get("field_test") not in ("pass","fail","unknown",None):
        raise ValueError(tr('Invalid field_test value', "Неверное значение field_test"))
    if meta.get("field_test")=="fail":
        issues.append(tr('Field test failed', "Не выполнен критерий полевого теста"))
    if meta.get("field_test")!="pass" or not isinstance(meta.get("evidence"),str) or not meta["evidence"].strip():
        gaps.append(tr('No documented successful field test', "Нет подтверждённого успешного полевого теста"))
    if meta.get("ready") is not True or not sections["ops"]:
        gaps.append(tr('Launch readiness unconfirmed', "Готовность к запуску не подтверждена"))
    if meta.get("verified_inputs") is not True or not sections["cfo"]:
        gaps.append(tr('Verify inputs and sources', "Подтвердить исходные цифры и источники"))
    decision=tr('Reconsider', "Пересмотреть") if issues else tr('Insufficient evidence', "Недостаточно подтверждений") if gaps else tr('Consider a limited launch', "Рассмотреть ограниченный запуск")
    lines=[tr(f"# Business plan · {project}", f"# Бизнес-план · {project}"),"",f"**{decision}**","",tr(f"Economics. {financial}.", f"Экономика. {financial}."),""]
    lines+=["- "+x for x in issues+gaps]
    if meta.get("evidence"):
        lines+=["",tr('Field test — ', "Полевой тест — ")+str(meta["evidence"])]
    for key,title in PARTS.items():
        body=sections[key]
        if body or (key=="cfo" and calc):
            lines+=["","## "+title,"",body]
            if key=="cfo" and calc:
                lines+=["",calc]
    return "\n".join(lines),not issues and not gaps

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    try:
        plan,ok=compile_plan(args.folder)
        print(plan.split("\n## ")[0] if args.check else plan)
        if args.check and not ok:
            raise SystemExit(1)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,ArithmeticError) as e:
        parser.error(tr(f"Cannot compile plan — {e}", f"Невозможно собрать план — {e}"))
