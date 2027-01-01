"use strict";
function ledgerLabels(p){
 return [T("Mo.","Мес."),p.model==="saas"?T("Active","Клиенты"):T("Units","Объём"),T("Revenue","Выручка"),T("Profit","Прибыль"),T("Flow","Поток"),T("Balance","Остаток")];
}
function insights(base,i){
 const p=variant(base,i),f=forecast(p),initial=forecast(base),m=x=>money(x,p);
 const low=Math.min(...f.balances),month=f.balances.indexOf(low);
 const when=month?T("at the end of month ","в конце месяца №")+month:T("at launch","на старте");
 const after=f.revenue-f.profit-p.fixed*12-f.tax;
 const change=[T("Original price, volume and costs.","Исходная цена, объём и расходы."),
   T("Price per sale","Цена продажи")+" "+m(base.price)+" → "+m(p.price),
   T("Daily volume","Объём в день")+" "+fmt(base.pace)+" → "+fmt(p.pace),
   T("Direct cost per unit","Прямые затраты на единицу")+" "+m(base.direct)+" → "+m(p.direct)][i];
 const strategy=f.balances[0]<0?T("Cover the opening gap of "+m(-f.balances[0])+" before your first sale. Review setup costs and supplier prepayments.","До первой продажи нужно найти ещё "+m(-f.balances[0])+". Проверьте разовые затраты и попробуйте договориться с поставщиком о меньшей предоплате."):
 f.gap?T("Plan for "+m(f.gap)+" in extra funding "+when+". Check weekly payment dates.","Понадобится ещё "+m(f.gap)+" "+when+". Проверьте график платежей по неделям."):
 T("Your budget covers the plan with "+m(low)+" left. Compare that reserve with a delayed launch in Risk.","После покрытия расходов остаётся резерв "+m(low)+". В разделе «Риск» проверьте, хватит ли его при задержке запуска.");
 const rows=[
 [T("What changes","Что изменилось"),change+(i?T(". Annual profit changes by ",". Изменение прибыли за год ")+m(f.profit-initial.profit)+".":"")],
 [T("Will the budget last?","Хватит ли денег"),T("Budget ","Бюджет ")+m(p.budget)+T(" less setup "," минус запуск ")+m(p.startup)+T(" and inventory "," и запасы ")+m(p.inventory)+T(" leaves "," даёт на старте ")+m(f.balances[0])+T(". The lowest balance is ",". Минимальный остаток ")+m(low)+" "+when+"."],
 [T("Annual profit","Как получена прибыль"),T("Sales after returns ","Из выручки после возвратов ")+m(f.revenue)+T(" less variable costs including acquisition "," вычитаем переменные затраты с привлечением ")+m(after)+T(", fixed expenses ",", постоянные расходы ")+m(p.fixed*12)+T(" and taxes "," и налоги ")+m(f.tax)+T(" leave ",". Остаётся ")+m(f.profit)+"."],
 [T("Break-even point","Безубыточность"),f.be==null?T("Each sale contributes zero or less. Check your price and direct costs.","Вклад с продажи неположительный. Проверьте цену и себестоимость."):T("Monthly fixed costs ","Делим ежемесячные расходы ")+m(p.fixed)+T(" divided by contribution "," на вклад ")+m(f.contribution)+T(", rounded up, gives "," и округляем вверх. Порог · ")+fmt(f.be)+(p.model==="saas"?T(" active subscribers, allowing for replacement of cancellations."," активных подписчиков с учётом замены ушедших."):T(" sales per month."," продаж в месяц."))],
 [T("First step","С чего начать"),strategy+(f.over?T(" Confirm capacity before committing."," Проверьте, хватит ли ресурсов на весь объём."):"")+(f.profit<=0?T(" Revisit pricing before adding more funding."," Год не приносит прибыли. Проверьте цену и затраты."):"")]
 ];
 for(const [k,factor,title,tip] of [
  ["price",1.1,T("Price +10%","Цена +10%"),T("Test willingness to pay at unchanged sales volume.","Проверьте, готовы ли покупатели платить больше при прежнем объёме.")],
  ["direct",.9,T("Direct cost −10%","Себестоимость −10%"),T("Compare suppliers at the same quality.","Сравните цены поставщиков при том же качестве.")],
  ["fixed",.9,T("Fixed costs −10%","Постоянные расходы −10%"),T("Identify bills that can wait without slowing sales.","Найдите расходы, которые можно отложить без потери продаж.")]]){
  const alt={...p,[k]:p[k]*factor};alt.prepaid=Math.min(alt.prepaid,alt.direct);
  const result=forecast(alt);
  rows.push([title+"  ·  "+m(alt[k]),tip+T(" Annual profit "," Прибыль за год ")+m(result.profit)+T(", change ",", изменение ")+m(result.profit-f.profit)+T(", shortfall ",", дефицит ")+m(result.gap)+"."]);
 }
 return rows;
}
// Encode local high-resolution pages without uploading a project or loading remote code.
function pdfPages(images){
 const data=[],offsets=[0],enc=new TextEncoder();let pos=0;
 function add(v){const bytes=typeof v==="string"?enc.encode(v):v;pos+=bytes.length;data.push(bytes)}
 function obj(id,body){offsets[id]=pos;add(id+" 0 obj\n"+body+"\nendobj\n")}
 add("%PDF-1.4\n");
 obj(1,"<< /Type /Catalog /Pages 2 0 R >>");
 obj(2,"<< /Type /Pages /Count "+images.length+" /Kids ["+images.map((_,i)=>(3+i*3)+" 0 R").join(" ")+"] >>");
 images.forEach((bytes,i)=>{
  const n=3+3*i,s="q 595 0 0 842 0 0 cm /Im Do Q\n";
  obj(n,"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /Im "+(n+2)+" 0 R >> >> /Contents "+(n+1)+" 0 R >>");
  obj(n+1,"<< /Length "+s.length+" >>\nstream\n"+s+"endstream");
  offsets[n+2]=pos;add((n+2)+" 0 obj\n<< /Type /XObject /Subtype /Image /Width 1785 /Height 2526 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length "+bytes.length+" >>\nstream\n");
  add(bytes);add("\nendstream\nendobj\n");
 });
 const x=pos;add("xref\n0 "+offsets.length+"\n0000000000 65535 f \n");
 for(const n of offsets.slice(1))add(String(n).padStart(10,"0")+" 00000 n \n");
 add("trailer\n<< /Size "+offsets.length+" /Root 1 0 R >>\nstartxref\n"+x+"\n%%EOF\n");
 return new Blob(data,{type:"application/pdf"});
}
function makeReport(base,mode,rate,original){
 const p=variant(base,mode),f=forecast(p),sections=insights(base,mode),images=[];
 const c=document.createElement("canvas");c.width=1785;c.height=2526;
 const g=c.getContext("2d");g.scale(3,3);
 const navy="#112d3b",teal="#066e5c",muted="#47616a",light="#ecf5f1";
 let y=0;
 function rect(x,y,w,h,color){g.fillStyle=color;g.fillRect(x,y,w,h)}
 function line(s,x,y,size=11,color=navy,bold=false,width=505,right=false){
  g.fillStyle=color;g.font=(bold?"bold ":"")+size+"px Arial, sans-serif";g.textAlign=right?"right":"left";g.fillText(s,x,y,width);
 }
 function end(){images.push(Uint8Array.from(atob(c.toDataURL("image/jpeg",.95).split(",")[1]),x=>x.charCodeAt(0)))}
 function page(title){
  rect(0,0,595,842,"white");rect(42,35,13,13,teal);
  line("FOUNDER KIT   /   "+modes()[mode]+"   /   "+p.currency,64,46,10,teal,true,350);
  line(new Date().toLocaleDateString(ru?"ru-RU":"en-US"),550,46,10,muted,false,95,true);
  line(title,42,91,25,navy,true);
  line(p.name.replace(/\s+/g," ").slice(0,54)+"   ·   "+modelLabel(p.model)+T("   ·   12 months","   ·   12 месяцев"),42,114,11,muted);
  rect(42,790,510,1,light);line((rate?rate+"   /   ":"")+T("Inputs ","Ввод ")+original+T("   /   Report ","   /   Отчёт ")+p.currency,42,811,9,muted,false,465);
  line(images.length+1,550,811,10,teal,true,28,true);y=150;
 }
 function block([h,body]){
  g.font="11px Arial, sans-serif";const lines=[];let current="";
  for(const word of body.split(/\s+/)){
   if(current&&g.measureText(current+" "+word).width>505){lines.push(current);current=""}
   current+=(current?" ":"")+word;
  }
  lines.push(current);
  if(y+lines.length*15+22>782){end();page(T("Continued","Продолжение"))}
  line(h,42,y,14,teal,true);y+=19;
  for(const s of lines){line(s,42,y);y+=15}y+=14;
 }
 page(T("Scenario overview","Экономика сценария"));rect(42,134,510,70,navy);
 [[T("Revenue","Выручка"),f.revenue],[T("Profit","Прибыль"),f.profit],[T("Shortfall","Дефицит"),f.gap]].forEach(([k,v],i)=>{
  line(k,57+i*168,157,10,"#a5e1d0",true);line(fmt(v),57+i*168,186,18,"white",true,145)
 });
 y=235;sections.slice(0,4).forEach(block);
 const keys=Object.keys(inputCopy).filter(k=>p.model==="saas"||!["accounts","churn"].includes(k));
 if(y+Math.ceil(keys.length/2)*19+20>778){end();page(T("Inputs","Исходные данные"))}
 line(T("Scenario inputs","Данные сценария"),42,y,14,teal,true);y+=19;
 keys.forEach((k,i)=>{const x=42+(i%2)*260,row=y+Math.floor(i/2)*19;line(fieldName(k,p),x,row,10,muted,false,152);line(fmt(p[k]),x+242,row,10,navy,true,86,true)});
 end();page(T("Cash flow","Движение денег"));
 line(T("Cash balance including budget","Остаток с учётом бюджета"),42,149,14,teal,true);
 const min=Math.min(0,...f.balances),max=Math.max(0,...f.balances),py=v=>274-(v-min)/Math.max(1,max-min)*102;
 rect(44,py(0),504,.6,muted);g.strokeStyle=teal;g.lineWidth=2;g.beginPath();
 f.balances.forEach((v,i)=>{g.lineTo(45+42*i,py(v));line(i,43+42*i,295,9,muted)});g.stroke();
 const table=[ledgerLabels(p),...f.ledger.map((r,i)=>[i+1,...Object.values(r).map(fmt)])];
 table.forEach((row,i)=>{
  const yy=329+i*23;if(i%2===0)rect(42,yy-15,510,23,light);
  row.forEach((v,j)=>line(v,[76,148,247,344,442,545][j],yy,10,j===5?teal:navy,!i||j===5,[32,66,93,91,92,97][j],true));
 });
 y=650;const m=f.ledger[0];
 block([T("Month one","Сверка первого месяца"),T("Opening balance ","На старте ")+fmt(f.balances[0])+T(", profit ",", прибыль ")+fmt(m.net)+T(", prepaid inventory sold ",", ранее оплаченные запасы ")+fmt(m.flow-m.net)+T(", cash flow ",", денежный поток ")+fmt(m.flow)+T(", closing balance ",", остаток ")+fmt(m.cash)+"."]);
 block([T("Payback and taxes","Окупаемость и налоги"),T("Cash returns to the initial budget ","Срок возврата к исходному бюджету ")+(f.payback?f.payback+T(" mo."," мес."):T("over 12 months","более года"))+T(". Annual taxes ",". Налоги за год ")+fmt(f.tax)+"."]);
 end();page(T("Action plan","План действий"));sections.slice(4).forEach(block);
 block([T("How to compare","Как читать сравнение"),T("Each test changes one input in your selected scenario. Do not add their effects. Confirm demand and weekly payment dates before committing.","Каждый вариант меняет один параметр выбранного сценария. Эффекты нельзя складывать. Проверьте спрос и даты платежей по неделям.")]);
 block([T("Assumptions","Условия расчёта"),T("Payments settle immediately. Platform fees and revenue taxes apply after refunds. Processing fees apply to the full price. Profit tax applies only in profitable months. The forecast can miss cash gaps within a month.","Оплата поступает сразу. Комиссию площадки и налог с оборота считаем после возвратов. Комиссию банка считаем с полной цены. Налог на прибыль учитывается только в прибыльные месяцы. Возможны разрывы внутри месяца.")]);
 end();return pdfPages(images);
}
