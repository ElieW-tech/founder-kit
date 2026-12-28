"""Compare projects and actuals or export the modeled cash ledger."""
import argparse
import csv
import json
from decimal import Decimal as D
from pathlib import Path
from finance import analyse
from validation import read_numbers
from language import tr
from unit_economics import fmt

FIELDS = ("month","units","revenue","variable","fixed","turnover_tax","profit_tax","profit","cash_flow","balance")
LABELS = tr(["Month","Units","Sales","Variable","Fixed","Sales tax","Profit tax","Net result","Flow","Balance"],
            ["Месяц","Объём","Выручка","Перем.","Пост.","С оборота","С прибыли","Итог","Поток","Остаток"])


def portfolio(inputs):
    models = [analyse(s) for s in inputs]
    if not models or len({b["currency"] for b in models})!=1 or len({b["project"] for b in models})!=len(models):
        raise ValueError(tr("Use one currency and unique project IDs","Нужна одна валюта и разные коды проектов"))
    return [{k:b[k] for k in ("project","currency","year_profit","cash_needed","shortfall","payback_month","flags")}
            for b in sorted(models,key=lambda item:item["year_profit"],reverse=True)]


def tracker(data, stream):
    b=analyse(data)
    rows=[]
    seen=set()
    for row in csv.DictReader(stream):
        i=int(row["month"])
        if row["project"]!=b["project"] or row["currency"]!=b["currency"] or not 1<=i<=12 or i in seen:
            raise ValueError(tr("Check project, currency or duplicate month","Проверьте проект, валюту и повторы месяцев"))
        seen.add(i)
        diff={"month":i}
        for k in ("revenue","profit","cash_flow"):
            actual=D(row[k])
            if not actual.is_finite():
                raise ValueError(k)
            diff[k+"_delta"]=actual-b["months"][i-1][k]
        rows.append(diff)
    if not rows:
        raise ValueError(tr("No observations","Нет фактических данных"))
    return rows


def export(data,path,font=None):
    if path.exists() or path.is_symlink():
        raise ValueError(tr("Choose a new output file","Укажите новый файл"))
    b=analyse(data)
    title="Founder Kit · "+b["project"]+" · "+b["currency"]
    note=tr("Cumulative balances exclude financing. Opening cash flow ",
            "Накопленный остаток до финансирования. Стартовый поток ")+fmt(b["opening_balance"])
    values=[[m[k] for k in FIELDS] for m in b["months"]]
    cells=[LABELS]+[[str(r[0])]+[fmt(v) for v in r[1:]] for r in values]
    if path.suffix==".xlsx":
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        wb=Workbook()
        sheet=wb.active
        sheet.title="Founder"
        for i,v in enumerate([title,note],1):
            sheet.cell(i,1,v).data_type="s"
            sheet.merge_cells(start_row=i,start_column=1,end_row=i,end_column=len(LABELS))
        sheet.append(LABELS)
        for r in values:
            sheet.append([float(v) for v in r])
        for c in sheet[3]:
            c.font=Font(color="FFFFFF",bold=True)
            c.fill=PatternFill("solid",fgColor="165A4E")
            sheet.column_dimensions[c.column_letter].width=18
        sheet.freeze_panes="B4"
        for row in sheet.iter_rows(min_row=4,min_col=2):
            for c in row:
                c.number_format='#,##0.00;[Red](#,##0.00)'
        wb.save(path)
    elif path.suffix==".docx":
        from docx import Document
        from docx.shared import Pt, Mm
        from docx.enum.section import WD_ORIENT
        doc=Document()
        section=doc.sections[0]
        section.orientation=WD_ORIENT.LANDSCAPE
        section.page_width,section.page_height=Mm(297),Mm(210)
        section.left_margin=section.right_margin=Mm(12)
        doc.styles["Normal"].font.size=Pt(8)
        doc.add_heading(title,level=1)
        doc.add_paragraph(note)
        t=doc.add_table(rows=0,cols=len(LABELS))
        t.style="Light Shading Accent 1"
        for row in cells:
            for cell,text in zip(t.add_row().cells,row):
                cell.text=text
        doc.save(path)
    elif path.suffix==".pdf":
        from reportlab.pdfgen.canvas import Canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.lib.pagesizes import A4, landscape
        if not font:
            raise ValueError(tr("Pass --font with a Unicode TTF","Для PDF укажите --font и путь к TTF"))
        pdfmetrics.registerFont(TTFont("Ledger",str(font)))
        pdf=Canvas(str(path),pagesize=landscape(A4))
        def line(x,y,text,width,size):
            pdf.setFont("Ledger",min(size,size*width/max(1,pdfmetrics.stringWidth(text,"Ledger",size))))
            pdf.drawString(x,y,text)
        pdf.setFillColorRGB(.07,.23,.2)
        line(30,541,title,775,21)
        line(30,515,note,775,11)
        for i,row in enumerate(cells):
            pdf.setFillColorRGB(*((.07,.31,.28) if i==0 else (.94,.97,.96) if i%2 else (1,1,1)))
            pdf.rect(28,458-i*30,782,30,fill=1,stroke=0)
            pdf.setFillColorRGB(*((1,1,1) if i==0 else (.07,.23,.2)))
            for j,text in enumerate(row):
                line(32+j*78,469-i*30,text,72,9)
        pdf.save()
    else:
        raise ValueError("Use .xlsx, .docx or .pdf")


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("mode",choices=["portfolio","tracker","export"])
    a.add_argument("inputs",nargs="+",type=Path)
    a.add_argument("--actuals",type=Path)
    a.add_argument("--out",type=Path)
    a.add_argument("--font",type=Path)
    args=a.parse_args()
    try:
        inputs=[read_numbers(p) for p in args.inputs]
        if args.mode!="portfolio" and len(inputs)!=1:
            a.error(tr("Use one project","Укажите один проект"))
        if args.mode=="portfolio":
            result=portfolio(inputs)
        elif args.mode=="tracker":
            if not args.actuals:
                a.error("--actuals")
            with args.actuals.open(encoding="utf-8-sig",newline="") as f:
                result=tracker(inputs[0],f)
        else:
            if not args.out:
                a.error("--out")
            export(inputs[0],args.out,args.font)
            result=str(args.out)
        print(json.dumps(result,ensure_ascii=False,indent=2,default=float,allow_nan=False))
    except (ValueError,ImportError,KeyError,OSError,ArithmeticError,TypeError) as error:
        a.error(str(error))
