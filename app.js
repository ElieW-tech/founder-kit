"use strict";
const $=id=>document.getElementById(id);
let ru=navigator.language.startsWith("ru"),model="product",state={};
const T=(a,b)=>ru?b:a;
const texts={
 lab:["LAUNCH CALCULATOR","КАЛЬКУЛЯТОР ЗАПУСКА"],title:["Can you fund the first year?","Хватит ли денег на первый год?"],
 subtitle:["Change the assumptions. See when cash runs short.","Меняйте исходные данные и следите за остатком денег."],
 download:["Download plugin ↓","Скачать плагин ↓"],inputs:["Inputs · USD","Параметры · USD"],reset:["Reset","Сбросить"],
 result:["YEAR ONE · USD","ПЕРВЫЙ ГОД · USD"],more:["Fees, taxes and losses","Комиссии, налоги и потери"],
 save:["Save numbers.json","Сохранить numbers.json"],cash:["Cash by month","Остаток по месяцам"],
 notes:["Model assumptions","Условия расчёта"],
 method:["Synthetic starting values. All amounts in USD. Constant monthly volume, immediate settlement. Taxes use retained sales and positive monthly profit. Costs may fall due earlier within a month. No financing or automatic tax advice.","Примеры вымышлены. Суммы в долларах США. Объём стабилен, оплата сразу. Налоги считаются с выкупленной выручки и положительной месячной прибыли. Внутри месяца денег может потребоваться больше. Финансирование и особенности местного законодательства не учитываются."],
 survey:["What price feels right?","Как покупатели воспринимают цену?"],
 help:["Paste one row per buyer. Four increasing prices in USD, from too cheap to a bargain, expensive and too expensive. Separate with commas, tabs or semicolons.","Вставьте по строке на покупателя. Нужны четыре возрастающие цены в долларах — слишком дёшево, выгодно, дорого и слишком дорого. Разделитель — запятая, табуляция или точка с запятой."],
 demo:["Use example","Пример"],clear:["Clear","Очистить"],privacy:["Calculations stay in this tab. No sign-in, storage or analytics.","Расчёты выполняются в этой вкладке. Без регистрации, хранения данных и аналитики."],
 print:["Print / PDF","Печать / PDF"],caveat:["Ranges indicate ties. Perceived value does not predict sales. Test with paying customers.","Интервалы показывают неоднозначность оценки. Проверьте восприятие цены реальными покупками."],
 product:["Product","Товар"],saas:["Subscription","Подписка"],agency:["Agency","Услуги"],marketplace:["Marketplace","Маркетплейс"],
 price:["Unit price","Цена за единицу"],cost:["Direct cost per unit","Прямые расходы на единицу"],qty:["Orders per month","Заказов в месяц"],fixed:["Fixed costs per month","Постоянные в месяц"],
 budget:["Available cash","Доступно денег"],startup:["Setup, excluding stock","Запуск без запаса"],opening_inventory:["Prepaid stock total","Аванс за весь запас"],prepaid_cost_per_unit:["Prepaid part per unit","Из них на единицу"],
 cac:["CAC per acquisition","Цена привлечения"],initial_customers:["Starting subscribers","Подписчиков на старте"],churn_pct:["Monthly churn %","Уход за месяц, %"],
 fee_pct:["Platform fee %","Комиссия площадки, %"],acquiring_pct:["Payment fee %","Эквайринг, %"],turnover_tax_pct:["Turnover tax %","Налог с оборота, %"],
 profit_tax_pct:["Profit tax %","Налог с прибыли, %"],return_pct:["Refunds %","Возвраты, %"],return_cost:["Cost per refund","Затраты на возврат"],defect_pct:["Defects %","Брак, %"],
 capacity:["Monthly capacity","Мощность за месяц"]};
const label=k=>T(...texts[k]);
const fmt=x=>x==null?"—":new Intl.NumberFormat(ru?"ru-RU":"en-US",{maximumFractionDigits:2}).format(x);
const compact=x=>new Intl.NumberFormat(ru?"ru-RU":"en-US",{notation:"compact",maximumFractionDigits:1}).format(x);
function chart(xs,lines,percent=false){
 const lo=Math.min(0,...lines.map(l=>Math.min(...l))),hi=Math.max(percent?100:1,...lines.map(l=>Math.max(...l)));
 const x=v=>78+594*(v-xs[0])/(xs[xs.length-1]-xs[0]||1),y=v=>22+188*(hi-v)/(hi-lo);
 const colors=["#167765","#bb592b","#4b60b1","#943962"];
 let g='<svg viewBox="0 0 700 250" role="img" aria-label="'+label(percent?"survey":"cash")+'">';
 for(let i=0;i<=4;i++){
   const v=lo+(hi-lo)*i/4;
   g+='<path d="M78 '+y(v)+'H672" stroke="#dce5df"/><text x="68" y="'+(y(v)+5)+'" text-anchor="end">'+compact(v)+(percent?"%":"")+'</text>';
 }
 if(!percent)g+='<path d="M78 '+y(0)+'H672" stroke="#b24a2b" stroke-dasharray="5 4"/>';
 lines.forEach((line,i)=>{
   g+='<polyline fill="none" stroke="'+colors[i]+'" stroke-width="3.6" points="'+line.map((v,j)=>x(xs[j])+','+y(v)).join(" ")+'"/>';
   if(!percent)line.forEach((v,j)=>{
     g+='<circle r="5" cx="'+x(xs[j])+'" cy="'+y(v)+'" fill="'+(v<0?"#b34a22":colors[0])+'"><title>'+j+' · '+fmt(v)+'</title></circle>';
   });
 });
 for(let i=0;i<=6;i++){
   const v=xs[0]+(xs[xs.length-1]-xs[0])*i/6;
   g+='<text x="'+x(v)+'" y="241" text-anchor="middle">'+compact(v)+'</text>';
 }
 return g+'</svg>';
}
function reset(){
 const p=presets[model];
 state={...p,cost:p.variable.reduce((a,b)=>a+b.cost,0),fixed:p.fixed_monthly[0].cost,startup:p.startup[0].cost,
 qty:p.plan_per_day*p.days_per_month,capacity:p.capacity_per_day*(model==="saas"?1:p.days_per_month)};
 $("details").open=model==="marketplace";
 draw();
}
function read(){
 const base=presets[model],p=JSON.parse(JSON.stringify(base));
 for(const input of document.querySelectorAll(".inputs input")){
   const k=input.name;
   if(["cost","fixed","startup","qty","capacity"].includes(k))continue;
   p[k]=state[k]||0;
 }
 p.variable=[{label:"Direct costs",cost:state.cost}]; p.startup[0].cost=state.startup;p.fixed_monthly[0].cost=state.fixed;
 p.plan_per_day=state.qty/p.days_per_month;p.capacity_per_day=state.capacity/(model==="saas"?1:p.days_per_month);
 return p;
}
function update(){
 const p=read(),sub=model==="saas";
 const err=!!document.querySelector(".inputs input:invalid")||(p.opening_inventory>0&&(!p.prepaid_cost_per_unit||p.prepaid_cost_per_unit>state.cost));
 $("invalid").textContent=err?T("Check values and prepaid cost per unit (positive, within direct cost for prepaid stock).","Проверьте значения. При авансе на единицу нужна положительная сумма в пределах прямых затрат."):"";
 $("json").disabled=err;
 document.querySelectorAll(".hero,.plot,.more").forEach(el=>el.hidden=err);
 if(err)return;
 const b=economics(p),gap=b.gap>0.005;
 $("verdict").dataset.gap=gap?"yes":"no";
 $("verdict").textContent=gap?T("Funding gap · ","Не хватает ")+fmt(b.gap)+" USD":T("Cash buffer · ","Запас денег ")+fmt(Math.max(0,p.budget-b.need))+" USD";
 $("metrics").innerHTML=[[T("Funding needed","Нужно средств"),b.need],[T("Year profit","Прибыль за год"),b.profit],[sub?T("Break-even users","Порог подписчиков"):T("Break-even / mo","Порог за месяц"),b.be]].map(([label,v])=>'<div><small>'+label+'</small><strong>'+fmt(v)+'</strong></div>').join("");
 $("graph").innerHTML=chart(b.balances.map((_,i)=>i),[b.balances]);
 $("currency").textContent="USD";
 const min=Math.min(...b.balances);
 $("caption").textContent=T("Lowest balance · ","Минимум · ")+fmt(min)+" USD · "+T("month ","месяц ")+b.balances.indexOf(min)+T(". Month 0 includes startup expenses.",". В месяце 0 учтены затраты на запуск.");
 const peak=sub?Math.max(p.initial_customers,p.initial_customers*(1-p.churn_pct/100)**12+state.qty*(p.churn_pct?(1-(1-p.churn_pct/100)**12)/(p.churn_pct/100):12)):state.qty;
 $("type").textContent=(peak>state.capacity+1e-9?T("Plan exceeds capacity. ","План превышает мощность. "):"")+
 (b.be===null?T("No break-even at this price. ","При такой цене нет точки безубыточности. "):"")+
 (sub?"LTV · "+fmt(b.ltv)+" USD. "+T("Break-even assumes replacement of churned subscribers.","Порог предполагает замещение ушедших подписчиков."):T("Unit contribution · ","Вклад с заказа · ")+fmt(b.contribution)+" USD.");
}
function pricing(){
 const r=survey($("answers").value);
 $("counts").textContent=($("answers").value===sample?T("Synthetic example · ","Условный пример · "):"")+T("Valid ","Принято ")+r.n+T(" · Excluded "," · Исключено ")+r.excluded;
 $("priceGraph").innerHTML=r.n?chart(r.xs,r.curves,true)+'<div class="legend">'+T(["Too cheap","Bargain","Expensive","Too expensive"],["Слишком дёшево","Выгодно","Дорого","Слишком дорого"]).map(t=>"<span>"+t+"</span>").join("")+"</div>":"";
 $("points").innerHTML=r.n?Object.entries(r.intervals).map(([k,pair])=>"<div><small>"+k+"</small><strong>"+Array.from(new Set(pair.map(fmt))).join("–")+"</strong></div>").join(""):"";
}
function draw(){
 document.documentElement.lang=ru?"ru":"en"; $("language").textContent=ru?"EN":"RU";
 document.querySelectorAll("[data-i]").forEach(el=>el.textContent=label(el.dataset.i));
 $("models").replaceChildren();
 for(const key of Object.keys(presets)){
   const btn=document.createElement("button");btn.textContent=label(key);btn.setAttribute("aria-pressed",key===model);
   btn.onclick=()=>{if(model!==key){model=key;reset();}};$("models").append(btn);
 }
 const sub=model==="saas";
 const titles=sub?{qty:T("New accounts / month","Новых в месяц"),capacity:T("Active user capacity","Лимит активных"),price:T("Price per month","Цена месяца")}:{};
 function inputs(id,keys){
   $(id).replaceChildren();
   for(const key of keys){
     const lbl=document.createElement("label"),el=document.createElement("input");
     lbl.textContent=titles[key]||label(key);el.name=key;el.type="number";el.step="any";el.required=true;el.min=key==="price"?0.01:0;el.max=key.endsWith("_pct")?99.9999:1e12;
     el.value=state[key]??0;el.oninput=()=>{state[key]=el.valueAsNumber;update();};lbl.append(el);$(id).append(lbl);
   }
 }
 inputs("form",["price","cost","qty","fixed","budget","startup","cac",...(sub?["initial_customers","churn_pct"]:model==="agency"?[]:["opening_inventory","prepaid_cost_per_unit"])]);
 inputs("extra",["capacity","fee_pct","acquiring_pct","turnover_tax_pct","profit_tax_pct",...(sub?[]:["return_pct","return_cost","defect_pct"])]);
 update();pricing();
}
$("reset").onclick=reset;$("print").onclick=()=>window.print();
$("language").onclick=()=>{ru=!ru;draw();};
$("answers").value=sample;$("answers").oninput=pricing;
$("clear").onclick=()=>{$("answers").value="";pricing();};
$("demo").onclick=()=>{$("answers").value=sample;pricing();};
$("json").onclick=()=>{
 const a=document.createElement("a");const p=read();p.project="local-"+model;
 a.href=URL.createObjectURL(new Blob([JSON.stringify(p,null,2)],{type:"application/json"}));
 a.download="numbers.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
reset();
