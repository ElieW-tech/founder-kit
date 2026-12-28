"""Van Westendorp. CSV с ответами в одной валюте или проверенная панель."""
from language import tr, RUSSIAN
import argparse
import csv
import json
import math
from bisect import bisect_right, bisect_left
from pathlib import Path

FIELDS=("too_cheap","cheap","expensive","too_expensive")

def prices(row):
    values=[]
    for key in FIELDS:
        x=row[key]
        if isinstance(x,bool):
            raise ValueError(key)
        n=float(str(x).strip().replace(",","."))
        if not math.isfinite(n) or n<=0 or (values and values[-1]>=n):
            raise ValueError(tr('Expected four positive strictly increasing prices', "Нужны четыре строго возрастающие положительные цены"))
        values.append(n)
    return values

def estimate(rows):
    if not rows:
        raise ValueError(tr('No valid responses', "Нет корректных ответов"))
    cols=[sorted(col) for col in zip(*rows)]
    grid=sorted(set().union(*cols))
    def crossing(left,right):
        # Убывающая доля ответов >= p и возрастающая доля <= p.
        if max(cols[left])<min(cols[right]):
            return [max(cols[left]),min(cols[right])]
        diff=[len(rows)-bisect_left(cols[left],p)-bisect_right(cols[right],p) for p in grid]
        zeros=[p for p,d in zip(grid,diff) if d==0]
        if zeros:
            return [zeros[0],zeros[-1]]
        for i,d in enumerate(diff[1:],1):
            if d<0<diff[i-1]:
                p=grid[i-1]+(grid[i]-grid[i-1])*diff[i-1]/(diff[i-1]-d)
                return [round(p,6)]*2
        raise ValueError(tr('No intersection', "Нет пересечения"))
    points={k:crossing(i,j) for k,i,j in (("PMC",0,2),("OPP",0,3),("IPP",1,2),("PME",1,3))}
    return {"n":len(rows),"intervals":points,"midpoints":{k:round(sum(v)/2,6) for k,v in points.items()},
            "flat_zero":[k for k,(i,j) in {"PMC":(0,2),"OPP":(0,3),"IPP":(1,2),"PME":(1,3)}.items()
                         if max(cols[i])<min(cols[j])]}

def calculate(path,price=None):
    bad=[]
    data=[]
    if path.is_dir():
        from panel import collect
        meta,answers,missing,broken=collect(path)
        data=[prices(a) for a in answers]
        bad=missing+broken
        source=tr('Simulation · ', "Моделирование · ")+meta["project"]
    else:
        source=tr('CSV · verify source', "CSV · проверить происхождение")
        with path.open(encoding="utf-8-sig",newline="") as fh:
            sample=fh.readline()
            fh.seek(0)
            delim=max(",;\t",key=sample.count)
            reader=csv.DictReader(fh,delimiter=delim)
            if not set(FIELDS)<=set(reader.fieldnames or []):
                raise ValueError(tr('Required columns: ', "Нужны колонки ")+", ".join(FIELDS))
            for i,row in enumerate(reader,2):
                try:
                    data.append(prices(row))
                except (ValueError,TypeError,KeyError):
                    bad.append(i)
    result=estimate(data)
    result.update(source=source,excluded=bad)
    grid=sorted(set().union(*data))
    cols=[sorted(col) for col in zip(*data)]
    result["curves"]=[[p]+[round(100*(len(data)-bisect_left(c,p) if i<2 else bisect_right(c,p))/len(data),6)
                           for i,c in enumerate(cols)] for p in grid]
    if price is not None:
        if not math.isfinite(price) or price<=0:
            raise ValueError(tr('Invalid price', "Проверьте цену"))
        mid=result["midpoints"]
        result["test_price"]=price
        result["relative_to_midpoints"]=tr('below', "ниже") if price<mid["PMC"] else tr('above', "выше") if price>mid["PME"] else tr('inside', "внутри")
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("--price",type=float)
    args=parser.parse_args()
    try:
        print(json.dumps(calculate(args.source,args.price),ensure_ascii=False,indent=2,allow_nan=False))
    except (OSError,ValueError,KeyError,TypeError,csv.Error) as e:
        parser.error(str(e))
