"use strict";
const $=id=>document.getElementById(id);
let ru=navigator.language.startsWith("ru");
const T=(a,b)=>ru?b:a;
const texts={
 cash:["Cash by month","Остаток по месяцам"],
 survey:["What price feels right?","Как покупатели воспринимают цену?"],
 help:["Paste one row per buyer. Four increasing prices in USD, from too cheap to a bargain, expensive and too expensive. Separate with commas, tabs or semicolons.","Вставьте по строке на покупателя. Нужны четыре возрастающие цены в долларах — слишком дёшево, выгодно, дорого и слишком дорого. Разделитель — запятая, табуляция или точка с запятой."],
 caveat:["Ranges indicate ties. Perceived value does not predict sales. Test with paying customers.","Интервалы показывают неоднозначность оценки. Проверьте восприятие цены реальными покупками."]};
const label=k=>T(...texts[k]);
const fmt=x=>x==null?"—":new Intl.NumberFormat(ru?"ru-RU":"en-US",{maximumFractionDigits:2}).format(x);
const compact=x=>new Intl.NumberFormat(ru?"ru-RU":"en-US",{notation:"compact",maximumFractionDigits:1}).format(x);
function chart(xs,lines,percent=false,profit=false){
 const lo=Math.min(0,...lines.map(l=>Math.min(...l))),hi=Math.max(percent?100:1,...lines.map(l=>Math.max(...l)));
 const x=v=>78+594*(v-xs[0])/(xs[xs.length-1]-xs[0]||1),y=v=>22+188*(hi-v)/(hi-lo);
 const colors=["#167765","#bb592b","#4b60b1","#943962"];
 let g='<svg viewBox="0 0 700 250" role="img" aria-label="'+(profit?T("Monthly profit","Прибыль за месяц"):label(percent?"survey":"cash"))+'">';
 for(let i=0;i<=4;i++){
   const v=lo+(hi-lo)*i/4;
   g+='<path d="M78 '+y(v)+'H672" stroke="#dce5df"/><text x="68" y="'+(y(v)+5)+'" text-anchor="end">'+compact(v)+(percent?"%":"")+'</text>';
 }
 if(!percent)g+='<path d="M78 '+y(0)+'H672" stroke="#b24a2b" stroke-dasharray="5 4"/>';
 lines.forEach((line,i)=>{
   if(!percent)g+='<defs><linearGradient x1="0" x2="0" y1="0" y2="1" id="fill"><stop stop-color="#21b58b" stop-opacity=".24"/><stop offset="1" stop-color="#21b58b" stop-opacity=".02"/></linearGradient></defs><polygon fill="url(#fill)" points="78,210 '+line.map((v,j)=>x(xs[j])+','+y(v)).join(" ")+' 672,210"/>';
   g+='<polyline fill="none" stroke="'+colors[i]+'" stroke-width="3.6" points="'+line.map((v,j)=>x(xs[j])+','+y(v)).join(" ")+'"/>';
   if(!percent)line.forEach((v,j)=>{
     g+='<circle r="5" cx="'+x(xs[j])+'" cy="'+y(v)+'" fill="'+(v<0?"#b34a22":colors[0])+'"><title>'+xs[j]+' · '+fmt(v)+'</title></circle>';
   });
 });
 for(let i=0;i<=(profit?5:6);i++){
   const v=xs[0]+(xs[xs.length-1]-xs[0])*i/(profit?5:6);
   g+='<text x="'+x(v)+'" y="241" text-anchor="middle">'+compact(v)+'</text>';
 }
 return g+'</svg>';
}
function pricing(){
 const r=survey($("answers").value);
 $("counts").textContent=($("answers").value===sample?T("Synthetic example · ","Условный пример · "):"")+T("Valid ","Принято ")+r.n+T(" · Excluded "," · Исключено ")+r.excluded;
 $("priceGraph").innerHTML=r.n?chart(r.xs,r.curves,true)+'<div class="legend">'+T(["Too cheap","Bargain","Expensive","Too expensive"],["Слишком дёшево","Выгодно","Дорого","Слишком дорого"]).map(t=>"<span>"+t+"</span>").join("")+"</div>":"";
 $("points").innerHTML=r.n?Object.entries(r.intervals).map(([k,pair])=>"<div><small>"+k+"</small><strong>"+Array.from(new Set(pair.map(fmt))).join("–")+"</strong></div>").join(""):"";
}

const examples=["Forma Studio","Orbit Cloud","Mono Studio","Forma Market"];
const icons=["M3 7l9-5 9 5v10l-9 5-9-5z M3 7l9 5 9-5M12 12v10M7 5l10 5","M20 10a8 8 0 0 0-14-4L3 9m0-5v5h5M4 14a8 8 0 0 0 14 4l3-3m0 5v-5h-5","M3 7h18v13H3z M8 7V4h8v3M3 11l9 3 9-3M12 12v4","M4 11v10h16V11M2 10l3-7h14l3 7q-2 4-5 0-2 4-5 0-2 4-5 0-3 4-5 0M9 21v-6h6v6"];
const modelLabel=k=>T(["Product sales","Subscriptions","Client services","Marketplace sales"],["Продажа товаров","Подписка","Услуги на заказ","Маркетплейс"])[models.indexOf(k)];
const explain=k=>T([
 "You sell directly, like candles in your own shop. Count every item sold.",
 "Customers pay every month for an app or club. Count new subscribers and cancellations.",
 "Clients pay for a job, such as a photo shoot or a website. Count each paid order.",
 "You sell through a platform such as Ozon. Include fees, returns and defects."
],["Вы продаёте товары напрямую, например свечи в своём магазине. Считайте каждую проданную штуку.",
 "Клиенты каждый месяц платят за приложение или клуб. Учитывайте новых подписчиков и отток.",
 "Клиент платит за работу, например за фотосессию или сайт. Считайте каждый оплаченный заказ.",
 "Вы продаёте товары через площадку, например Ozon. Учитывайте комиссию, возвраты и брак."])[models.indexOf(k)];
const modes=()=>T(["Base plan","Price −10%","Volume −20%","Direct costs +15%"],["Базовый план","Цена −10%","Объём −20%","Прямые затраты +15%"]);
const tips=()=>T(["Use your original numbers.","Cut price while volume stays fixed.","Reduce daily orders or sign-ups by 20%.","Increase direct cost per unit, keeping fixed costs unchanged."],
 ["Вернуть исходные данные.","Снизить цену при прежнем объёме продаж.","Сократить продажи или число новых подписчиков на 20%.","Увеличить прямые расходы на единицу. Постоянные затраты останутся прежними."]);
const $text=(id,v)=>$(id).textContent=v;
function el(tag,text,cls){const a=document.createElement(tag);if(text!=null)a.textContent=text;if(cls)a.className=cls;return a}
function hint(node,description){
 node.dataset.tip=description;node.setAttribute("aria-description",description);return node;
}
function button(text,help,action,selected){
 const b=hint(el("button",text),help);b.type="button";b.onclick=action;
 if(selected!=null)b.setAttribute("aria-pressed",selected);
 return b;
}
function bind(id,en,rus,helpEn,helpRu,fn){
 const b=$(id);b.textContent=T(en,rus);hint(b,T(helpEn,helpRu));b.onclick=fn;
}
let tipTimer,noticeTimer;
function hideTip(){clearTimeout(tipTimer);$("tip").hidden=true}
function showTip(event){
 const target=event.target.closest("[data-tip]");
 hideTip();if(!target)return;
 tipTimer=setTimeout(()=>{
   if(!target.isConnected)return;
   const tip=$("tip"),rect=target.getBoundingClientRect();
   const parent=target.closest("dialog")||document.body;
   if(tip.parentElement!==parent)parent.append(tip);
   tip.textContent=target.dataset.tip;tip.hidden=false;
   tip.style.left=Math.max(8,Math.min(innerWidth-tip.offsetWidth-8,rect.left))+"px";
   tip.style.top=(rect.bottom+tip.offsetHeight+12>innerHeight?Math.max(4,rect.top-tip.offsetHeight-7):rect.bottom+7)+"px";
 },420);
}
for(const e of ["pointerover","focusin"])document.addEventListener(e,showTip);
for(const e of ["pointerout","focusout","pointerdown","scroll","keydown"])document.addEventListener(e,hideTip,true);
function notify(message){
 clearTimeout(noticeTimer);$("status").hidden=false;$text("status",message);
 noticeTimer=setTimeout(()=>$("status").hidden=true,5500);
}
const storeKey="founder.web.projects.v1";
function readStore(){return JSON.parse(localStorage.getItem(storeKey)||"[]")}
function writeStore(list){localStorage.setItem(storeKey,JSON.stringify(list))}
function demoProject(i){return {...fromNumbers(presets[models[i]]),name:examples[i]}}
let project=demoProject(0),selected=null,mode=0,tab=0,profitChart=false,simulation=null,quote=null,showCode="USD";
let pending=false,fxError=false,request=0,baseline=JSON.stringify(project);
try{const lang=localStorage.getItem("founder.lang");if(lang)ru=lang==="ru"}catch{}
function display(){return convert(project,showCode,quote?.rate)}
function original(){request++;pending=fxError=false;quote=null;showCode=project.currency}
function loadProject(p,id=null,unsaved=false){
 project={...p};selected=id;baseline=unsaved?"":JSON.stringify(project);
 mode=tab=0;profitChart=false;simulation=null;original();
 $("details").open=p.model==="marketplace";closeDialog();draw();
}
function safeChange(){return baseline===JSON.stringify(project)||confirm(T("Discard unsaved changes to this project?","Закрыть проект без сохранения изменений?"))}
function openDialog(title){
 hideTip();$text("dialogTitle",title);const d=$("dialogBody");d.replaceChildren();
 if(!$("modal").open)$("modal").showModal();return d;
}
function closeDialog(){hideTip();$("modal").close()}
$("modal").onclose=()=>{hideTip();document.body.append($("tip"))};
function modelButton(i,creating,action){
 const m=models[i],b=button("",(creating?T("Start a new project. ","Создать свой проект. "):T("Explore a sample. ","Открыть пример. "))+explain(m),action,creating?null:!selected&&project.model===m&&project.name===examples[i]);
 const icon=el("span",null,"icon "+m),caption=el("span",modelLabel(m));
 icon.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons[i]+'"/></svg>';
 caption.append(el("small",creating?explain(m):examples[i]));b.append(icon,caption);return b;
}
function focusForm(){document.querySelector(".inputs").scrollIntoView({block:"start"});$("name").focus({preventScroll:true});$("name").select()}
function newProject(){
 const d=openDialog(T("How will you earn money?","Как вы будете зарабатывать?"));
 const select=el("select");for(const code of ["RUB","USD"])select.append(new Option(code,code));select.value=ru?"RUB":"USD";
 const l=el("label",T("Input currency  ","Валюта для ввода данных  "));l.append(select);
 const choices=el("div",null,"choices");
 models.forEach((model,i)=>choices.append(modelButton(i,true,()=>{
  if(!safeChange())return;
  const p={model,name:"",currency:select.value,notes:""};
  for(const k of [...Object.keys(fields),...Object.keys(groups)])p[k]=0;
  p.days=model==="saas"?30:20;
  loadProject(p);focusForm();
 })));
 d.append(l,choices,el("p",T("Enter your own prices, sales and costs. You can switch display currencies later.","Введите свои цены, объём и затраты. Валюту просмотра можно сменить позже.")));
}
function storeError(){notify(T("Browser storage unavailable. Export a project file instead.","Хранилище браузера недоступно. Скачайте проект в файл."))}
function save(){
 if(!valid(project))return focusForm();
 try{
  const list=readStore(),id=selected||Date.now()+"-"+Math.random();
  const entry={id,project:{...project}};
  writeStore([entry,...list.filter(e=>e.id!==id)]);selected=id;baseline=JSON.stringify(project);draw();
  notify(T("Saved in this browser. Download JSON to keep a backup.","Сохранено в этом браузере. Для резервной копии скачайте JSON."));
 }catch{storeError()}
}
function library(){
 const d=openDialog(T("My projects","Мои проекты"));
 d.append(el("p",T("Saved on this browser only. Export JSON before clearing browser data.","Только в этом браузере. Перед очисткой данных скачайте проекты в JSON.")));
 const bar=el("div",null,"row");
 const dup=button(T("Make a copy","Создать копию"),T("Work with a copy, keeping the original.","Открыть копию и сохранить оригинал."),()=>{
   loadProject({...project,name:project.name.slice(0,105)+T(" · copy"," · копия")},null,true);focusForm();
 });dup.disabled=!valid(project);
 bar.append(button(T("Import JSON","Загрузить JSON"),T("Load a Mac project or numbers.json","Открыть проект Mac или numbers.json"),pickFile),dup);d.append(bar);
 try{
  const list=readStore();
  if(!list.length)d.append(el("p",T("Choose Save to keep your first project here.","Нажмите «Сохранить», чтобы здесь появился ваш первый проект.")));
  for(const entry of list){
   const p=entry.project;if(!valid(p))continue;
   const row=el("div",null,"row projectRow"),name=el("div",p.name);
   name.append(el("small"," · "+modelLabel(p.model)+" · "+p.currency));
   row.append(name,button(T("Open","Открыть"),explain(p.model),()=>{if(safeChange())loadProject(p,entry.id)}),
    button(T("Delete","Удалить"),T("Remove from this browser","Удалить из браузера"),()=>{
     if(!confirm(T("Delete this saved project? ","Удалить сохранённый проект? ")+p.name))return;
     try{writeStore(readStore().filter(e=>e.id!==entry.id));if(selected===entry.id){selected=null;baseline="";draw()}library()}catch{closeDialog();storeError()}
    }));d.append(row);
  }
 }catch{d.append(el("p",T("Browser storage unavailable.","Хранилище браузера недоступно.")))}
}
function download(blob,name){
 const a=el("a");a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function exportJSON(mac){
 if(!valid(project))return;
 const data=mac?{version:1,projects:[project]}:numbers(project);
 download(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}),mac?"Founder-Kit.json":"numbers.json");
}
function pickFile(){$("file").value="";$("file").click()}
$("file").onchange=async()=>{
 const file=$("file").files[0];if(!file)return;
 try{
  if(file.size>2000000)throw Error();
  const p=importProject(JSON.parse(await file.text()));
  if(safeChange()){loadProject(p,null,true);notify(T("Imported. Save to keep a local copy.","Проект открыт. Нажмите «Сохранить», чтобы оставить копию в браузере."))}
 }catch{closeDialog();notify(T("Choose one Founder Kit project or a flat monthly numbers.json in RUB or USD. Check all values.","Нужен один проект Founder Kit или numbers.json с постоянным планом в RUB или USD. Проверьте данные."))}
};
function today(){return new Intl.DateTimeFormat("sv-SE",{timeZone:"Europe/Moscow"}).format(new Date())}
async function exchange(code){
 const id=++request;
 pending=true;fxError=false;update();
 const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),12000);
 try{
  const res=await fetch("https://www.cbr-xml-daily.ru/daily_json.js",{credentials:"omit",referrerPolicy:"no-referrer",cache:"no-store",signal:ctrl.signal});
  if(!res.ok)throw Error();
  const q=parseRate(await res.json(),today());
  if(id===request){quote=q;showCode=code;simulation=null}
 }catch{if(id===request){fxError=true;quote=null;showCode=project.currency;simulation=null}}
 finally{clearTimeout(timer);if(id===request){pending=false;update()}}
}
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&quote&&quote.today!==today()&&!pending)exchange(showCode)});
function rateLabel(){
 return quote?T("Bank of Russia via CBR-XML-Daily","ЦБ РФ через CBR-XML-Daily")+" · 1 USD = "+quote.rate.toFixed(4).replace(".",ru?",":".")+" RUB · "+quote.date:"";
}
function fxPanel(){
 $("switch").replaceChildren(...["USD","RUB"].map(c=>{
  const b=button(c,c===project.currency?T("Show original amounts offline.","Показать исходные суммы без сети."):T("Fetch the exchange rate and display amounts in ","Запросить курс ЦБ через CBR-XML-Daily и показать суммы в ")+c,()=>{if(c===project.currency){original();simulation=null;update()}else exchange(c)},showCode===c);
  b.disabled=pending;return b;
 }));
 $("refresh").disabled=pending;
 $("fxInfo").hidden=!pending&&!quote&&!fxError;
 $text("rateText",pending?T("Checking rate…","Проверяю курс…"):fxError?T("Rate unavailable. Showing the original currency.","Курс недоступен. Суммы показаны в валюте проекта."):rateLabel()+T(" · Inputs in "," · Ввод в ")+project.currency);
 $("fxInfo").querySelector("a").hidden=!!quote&&!fxError;
}


const inputCopy={
 price:["Price per item","Цена за штуку","Full price before fees or refunds.","Полная цена до комиссий и возвратов."],
 direct:["Direct cost per sale","Себестоимость","Materials, labor or monthly cost per subscriber.","Материалы, работа или расходы за месяц на одного подписчика."],
 days:["Selling days / month","Дней продаж в месяц","Whole days, from 1 to 31.","Целое число дней от 1 до 31."],
 pace:["Sales per day","Продаж в день","For 6 orders in 20 days, enter 0.3.","Для 6 заказов за 20 дней введите 0,3."],
 capacity:["Daily capacity","Лимит в день","How many orders you can fulfil. The plan is not capped.","Сколько заказов можете выполнить. Прогноз не ограничивает продажи."],
 budget:["Starting budget","Бюджет на старте","Available cash before setup and inventory.","Все деньги до оплаты запуска и закупки запасов."],
 fixed:["Monthly fixed costs","Постоянные в месяц","Rent, salaries and other bills even without sales.","Аренда, оклады и другие расходы даже без продаж."],
 startup:["One-time setup","Разовый запуск","Equipment and setup, excluding stock.","Оборудование и прочие разовые расходы без запасов."],
 inventory:["Prepaid stock","Запасы на старте","Total paid for inventory before launch.","Общая сумма, уплаченная за запас до запуска."],
 prepaid:["Prepaid per item","Аванс за единицу","Part of the direct cost already paid from stock.","Часть себестоимости одной штуки, уже оплаченная из запаса."],
 cac:["Cost per new customer","Привлечение клиента","Ad spend divided by new customers. For one-off purchases this applies per sale.","Рекламный бюджет, делённый на новых клиентов. Для разовых заказов учитывается на каждую продажу."],
 accounts:["Initial subscribers","Уже подписаны","Paying customers at the start.","Платящие клиенты до первого месяца."],
 churn:["Monthly churn, %","Уход за месяц, %","Enter 5 when 5 of 100 leave monthly.","Если из 100 каждый месяц уходят 5, укажите 5."],
 fee:["Platform fee, %","Комиссия, %","Share of sales after refunds.","Доля площадки с продаж после возвратов."],
 acquiring:["Payment fee, %","Комиссия банка, %","Processing fee on the full price.","Доля банка от полной цены покупки."],
 turnoverTax:["Revenue tax, %","Налог с оборота, %","Rate on revenue after returns.","Ставка с выручки после возвратов."],
 profitTax:["Profit tax, %","Налог с прибыли, %","Applied to positive monthly profits.","Учитывается только в прибыльные месяцы."],
 returns:["Returns, %","Возвраты, %","How many purchases per 100 are returned?","Сколько покупок из 100 вернут?"],
 returnCost:["Cost of one return","Цена возврата","Return shipping and processing, excluding the refund itself.","Обратная доставка и обработка без самой суммы возврата."],
 defect:["Defects, %","Брак, %","Items out of 100 that cannot be sold.","Сколько изделий из 100 нельзя продать."]
};
function fieldName(k,p){
 if(p.model==="saas"){
  const a={price:T("Monthly price","Цена подписки"),pace:T("New users per day","Новых в день"),capacity:T("Active user limit","Лимит подписчиков"),direct:T("Cost per user","На подписчика")};
  if(a[k])return a[k];
 }
 if(p.model==="agency"&&k==="price")return T("Price per job","Цена заказа");
 if(p.model==="agency"&&k==="pace")return T("Jobs per day","Заказов в день");
 return T(...inputCopy[k]);
}
function fieldHelp(k){
 if(project.model==="saas"&&k==="capacity")return T("Maximum simultaneous active subscribers.","Сколько активных подписчиков можете обслужить одновременно.");
 return T(...inputCopy[k].slice(2));
}
function form(){
 $("name").value=project.name;$("notes").value=project.notes;
 $("name").oninput=()=>{project.name=$("name").value;update()};
 $("notes").oninput=()=>{project.notes=$("notes").value;update()};
 const main=["price","direct","days","pace","fixed","budget","startup","cac"];
 if(project.model==="saas")main.push("accounts","churn");
 if(["product","marketplace"].includes(project.model))main.push("inventory","prepaid");
 for(const [id,keys] of [["form",main],["extra",Object.keys(inputCopy).filter(k=>!main.includes(k)&&(project.model==="saas"||!["accounts","churn"].includes(k)))]]){
  $(id).replaceChildren();
  for(const k of keys){
    const l=hint(el("label"),fieldHelp(k)),input=el("input");
    input.type="text";input.inputMode="decimal";input.autocomplete="off";input.name=k;
    input.value=Number.isFinite(project[k])?String(project[k]).replace(".",ru?",":"."):"";
    input.oninput=()=>{
      const raw=input.value.replace(/\s/g,"").replace(",",".");
      project[k]=/^(?:\d+(?:\.\d*)?|\.\d+)$/.test(raw)?Number(raw):NaN;
      simulation=null;update();
    };
    input.onfocus=()=>input.select();
    input.setAttribute("aria-description",fieldHelp(k));
    l.append(el("span",fieldName(k,project)),input);$(id).append(l);
  }
 }
}
function nav(){
 const names=T(["Overview","Cash flow","Scenarios","Risk","Pricing"],["Обзор","Финансы","Сценарии","Риск","Опрос"]);
 const help=T(["Review profit, cash needs and payback.","Track profit and cash month by month.","Compare changes in demand, price or cost.","Check 1,000 possible launches.","Estimate perceived prices from your survey."],
 ["Прибыль, нужный бюджет и срок окупаемости.","Продажи, прибыль и остаток денег по месяцам.","Сравните изменения спроса, цены или затрат.","Проверьте, как часто не хватит денег в 1 000 вариантов запуска.","Узнайте, какую цену покупатели считают приемлемой."]);
 $("tabs").replaceChildren(...names.map((name,i)=>button(name,help[i],()=>{tab=i;nav();update()},tab===i)));
}
function draw(){
 document.documentElement.lang=ru?"ru":"en";document.title=T("Founder Kit · Launch calculator","Founder Kit · Расчёт запуска");
 document.querySelectorAll("[data-i]").forEach(a=>a.textContent=label(a.dataset.i));
 bind("language","RU","EN","Switch to Russian","Перейти на английский",()=>{
  ru=!ru;try{localStorage.setItem("founder.lang",ru?"ru":"en")}catch{}draw()
 });
 bind("projects","Projects","Проекты","Open, duplicate, import or delete a project.","Открыть, скопировать, загрузить или удалить проект.",library);
 bind("new","+ New project","+ Проект","Choose a business model and currency. Start with your own inputs.","Выберите тип бизнеса и валюту. Начните со своих данных.",newProject);
 bind("save","Save","Сохранить","Keep the inputs and private notes in this browser.","Сохранить исходные данные и заметки только в этом браузере.",save);
 bind("edit","Edit inputs","Ввод данных","Go to prices and expenses.","Перейти к ценам и расходам.",focusForm);
 bind("pdf","Download PDF ↓","Скачать PDF ↓","Save forecast, cash flow and recommendations without notes. Risk uses the base plan.","Прогноз, движение денег и рекомендации без заметок. В разделе риска используется базовый план.",()=>{
  if(quote&&quote.today!==today()){exchange(showCode);notify(T("Rate refreshing. Download again after it updates.","Обновляю курс. Скачайте отчёт после обновления."));return}
  try{download(makeReport(display(),tab===3?0:mode,rateLabel(),project.currency),"Founder-Kit-"+showCode+".pdf")}
  catch(e){notify(T("Could not generate PDF. Try Print.","Не удалось создать PDF. Воспользуйтесь печатью."));console.error(e)}
 });
 bind("reset","Reset","Сбросить","Restore the demo for this model.","Вернуть пример для этой модели.",()=>{if(safeChange())loadProject(demoProject(models.indexOf(project.model)))});
 bind("backup","Project JSON · Mac + web","Проект JSON · Mac и веб","Download inputs and private notes. Use this for transfer to another device.","Скачать исходные данные с личными заметками для другого устройства.",()=>exportJSON(true));
 bind("json","Save numbers.json","Скачать numbers.json","Inputs for the Founder skill. Excludes notes.","Для навыка Founder. Личные заметки исключены.",()=>exportJSON(false));
 bind("import","Import JSON","Импорт JSON","Load a Mac project or a numbers.json file.","Открыть проект Mac или файл numbers.json.",pickFile);
 bind("demo","Use example","Пример","Fill with fictional survey responses.","Подставить вымышленные ответы.",()=>{$("answers").value=sample;pricing()});
 bind("clear","Clear","Очистить","Remove all survey rows.","Удалить все строки опроса.",()=>{$("answers").value="";pricing()});
 bind("print","Print view","Печать","Print the current results, excluding private notes.","Напечатать открытый раздел без личных заметок.",()=>window.print());
 bind("cancel","×","×","Close without switching projects.","Закрыть, не меняя проект.",closeDialog);
 bind("refresh","↻","↻","Fetch the Bank of Russia rate via CBR-XML-Daily.","Обновить курс ЦБ через CBR-XML-Daily.",()=>exchange(showCode));
 $("refresh").setAttribute("aria-label",T("Refresh rate","Обновить курс"));
 bind("back","Original currency","Вернуть валюту проекта","Cancel conversion and show original amounts.","Вернуть исходные суммы без сети.",()=>{original();simulation=null;update()});
 $("models").replaceChildren(...models.map((m,i)=>modelButton(i,false,()=>{if(safeChange())loadProject(demoProject(i))})));
 $text("inputTitle",T("Inputs","Данные")+" · "+project.currency);
 $text("inputInfo",T("Edit the original amounts. Tap a field for help.","Вводите суммы в валюте проекта. Нажмите на поле для подсказки."));
 $text("nameLabel",T("Project name","Название проекта"));
 $text("extraLabel",T("Capacity, fees, taxes and returns","Лимит, комиссии, налоги и возвраты"));
 $text("noteLabel",T("Private notes","Личные заметки"));
 $text("noteHelp",T("Included only in saved projects and project JSON.","Только для сохранённых проектов и JSON проекта."));
 $("notes").setAttribute("aria-label",$("noteLabel").textContent);
 $text("mac",T("Mac app ↓","Для Mac ↓"));$text("plugin",T("Skill 2.1 ↓","Навык 2.1 ↓"));
 $text("privacy",T("Calculations run on your device. Save stores projects in this browser. Currency conversion contacts CBR-XML-Daily without sending project data.","Расчёты выполняются на устройстве. Кнопка «Сохранить» записывает проект в этот браузер. Для пересчёта валют запрашивается курс через CBR-XML-Daily без передачи данных проекта."));
 $text("method",T("Sales are settled immediately. The forecast checks opening and month-end balances. Check payment dates separately. Taxes use the rates you enter.","Оплата поступает сразу. Прогноз учитывает старт и конец каждого месяца. Проверьте даты платежей внутри месяца отдельно. Налоги рассчитываются по введённым ставкам."));
 form();nav();update();pricing();
}


function stat(where,key,value){
 const row=el("div",null,"row stat");row.append(el("span",key),el("strong",value));where.append(row);
}
const money=(x,p)=>fmt(x)+" "+(p.currency==="USD"?"$":"₽");
function update(){
 $text("heading",project.name.trim()||T("Your first project","Ваш первый проект"));
 $text("kind",modelLabel(project.model)+"  /  "+(selected?T("My project","Мой проект"):baseline===JSON.stringify(project)&&examples.includes(project.name)?T("Example","Пример"):T("Draft","Черновик")));
 $text("desc",explain(project.model));
 document.querySelectorAll("#models button").forEach((b,i)=>b.setAttribute("aria-pressed",!selected&&project.model===models[i]&&project.name===examples[i]));
 const ok=valid(project);
 for(const a of document.querySelectorAll(".inputs input[name]")){
  const k=a.name,v=project[k],bad=!Number.isFinite(v)||v<0||v>(rates.includes(k)?99.99:1e12)||k==="days"&&(!Number.isInteger(v)||v<1||v>31)||k==="price"&&v===0||k==="prepaid"&&v>project.direct;
  a.setAttribute("aria-invalid",bad);
 }
 $("json").disabled=$("backup").disabled=$("save").disabled=!ok;
 $("pdf").disabled=!ok||pending||tab===4;
 $text("paceHint",Number.isFinite(project.days*project.pace)?(project.model==="saas"?T("New subscribers / month","Новых подписчиков в месяц"):T("Sales per month","Продаж в месяц"))+" · "+fmt(project.days*project.pace):"");
 if(tab!==4)fxPanel();
 document.querySelector(".fx").hidden=tab===4;if(tab===4)$("fxInfo").hidden=true;
 const issue=!project.name.trim()||!(project.price>0)?T("Enter a project name and a price above zero.","Укажите название проекта и цену выше нуля."):
 project.prepaid>project.direct?T("Prepaid cost per unit exceeds direct cost.","Аванс на единицу превышает себестоимость."):
 T("Check highlighted inputs, including fees. Use 1–31 whole days and percentages up to 99.99.","Проверьте выделенные поля, включая комиссии. Укажите 1–31 целых дней и ставки до 99,99%.");
 $text("invalid",ok||tab===4?"":issue);
 $("output").hidden=!ok||tab===4;$("survey").hidden=tab!==4;
 $("scenarioFlag").hidden=!ok||mode===0||tab>1;
 if(!ok||tab===4)return;
 ["overview","ledger","scenarios","risk"].forEach((id,i)=>$(id).hidden=i!==tab);
 const base=display(),p=variant(base,mode),b=forecast(p),cash=x=>money(x,p);
 bind("base",modes()[mode]+" · Reset ×",modes()[mode]+" · К базе ×","Return to your original assumptions.","Вернуться к исходным цифрам.",()=>{mode=0;update()});
 if(tab===1){
  const d=$("ledger");d.replaceChildren(el("h2",T("Cash flow","Движение денег")+" · "+p.currency));
  stat(d,T("Starting budget","Бюджет"),cash(p.budget));stat(d,T("Setup and inventory","Запуск и запасы"),cash(-p.startup-p.inventory));stat(d,T("Opening balance","Остаток на старте"),cash(b.balances[0]));
  const box=el("div",null,"table"),table=el("table"),head=el("tr");
  for(const title of ledgerLabels(p))head.append(el("th",title));
  table.append(head);
  b.ledger.forEach((r,i)=>{const row=el("tr");for(const v of [i+1,...Object.values(r)])row.append(el("td",fmt(v),v<0?"negative":""));table.append(row)});
  box.append(table);d.append(box,el("p",T("Balance includes your starting budget. Prepaid items release cash as they sell, so cash flow and profit may differ.","Остаток включает бюджет. При продаже оплаченных заранее товаров денежный поток выше прибыли на сумму использованного аванса.")));return;
 }
 if(tab===2){
  const d=$("scenarios"),box=el("div",null,"compare");
  d.replaceChildren(el("h2",T("What if the plan changes?","Что изменится за год?")),el("p",T("Compare annual profits. Select a scenario to use it in Overview, Cash flow and PDF. Your original inputs stay unchanged.","Сравните прибыль за год. Выбранный сценарий действует в обзоре, финансах и PDF. Исходные данные сохранятся.")),box);
  modes().forEach((name,i)=>{
   const f=forecast(variant(base,i)),btn=button(name,tips()[i],()=>{mode=i;update();$("scenarios").querySelector('[aria-pressed=true]').focus({preventScroll:true})},i===mode);
   btn.append(el("b",cash(f.profit)),el("small",T("Shortfall ","Дефицит ")+cash(f.gap)));box.append(btn);
  });
  stat(d,T("Profit vs. base plan","Изменение прибыли к базе"),cash(b.profit-forecast(base).profit));
  for(const [title,body] of insights(base,mode))d.append(el("h3",title),el("p",body));return;
 }
 if(tab===3){
  const d=$("risk"),run=button(T("Run simulation","Запустить моделирование"),T("Try 1,000 variations of the original plan.","Проверить 1 000 вариантов исходного плана."),()=>{simulation=simulate(base);update()});
  run.className="primary";
  d.replaceChildren(el("h2",T("Could cash run out?","Хватит ли денег при задержке старта?")),el("p",T("Test the base plan against 1,000 variations of a launch.","Проверим базовый план в 1 000 вариантах запуска.")),run);
  if(simulation){
   const s=simulation;
   d.append(el("h3",fmt(s.gaps/10)+"%"),el("p",fmt(s.gaps)+T(" of 1,000 runs had a shortfall."," из 1 000 вариантов с дефицитом.")));
   stat(d,T("Median cash needed","Медианный бюджет"),cash(s.median));stat(d,T("Budget for 95% of runs","Бюджет для 95% вариантов"),cash(s.p95));
  }
  d.append(el("h3",T("Assumptions","Условия моделирования")),el("p",T("Launch delays of 14–28 days, acquisition cost ±30%, returns and defects ±2 percentage points. Zero rates stay zero. Repeated runs use the same draws. Results are conditional on these assumptions.","Задержка запуска 14–28 дней, привлечение клиентов ±30%, возвраты и брак ±2 процентных пункта. Нулевые ставки не меняются. Набор вариантов повторяется. Доля дефицита относится только к этим условиям.")));return;
 }
 $text("result",T("Year one","Первый год")+" / "+modes()[mode]);$text("currency",p.currency);
 $("verdict").dataset.gap=b.gap?"yes":"no";
 $text("verdict",b.gap?T("Funding gap · ","Не хватает ")+cash(b.gap):T("Cash buffer · ","Запас денег ")+cash(Math.max(0,p.budget-b.need)));
 $("metrics").replaceChildren();
 for(const [l,v,h] of [[T("Revenue","Выручка"),b.revenue,T("Sales after refunds.","Продажи без возвратов.")],[T("Annual profit","Прибыль за год"),b.profit,T("After costs and taxes, before one-time setup.","После расходов и налогов, без разовых вложений.")],[T("Cash needed","Нужно на год"),b.need,T("Minimum starting budget for this plan.","Минимальный бюджет для запуска и первого года.")]]){
  const a=hint(el("div"),h);a.append(el("small",l),el("strong",fmt(v)));$("metrics").append(a);
 }
 const vs=profitChart?b.ledger.map(m=>m.net):b.balances;
 $text("graphTitle",profitChart?T("Monthly profit","Прибыль по месяцам"):label("cash"));
 bind("toggle",profitChart?"Balance ⇄":"Profit ⇄",profitChart?"Остаток ⇄":"Прибыль ⇄","Switch between profit and cash balance.","Переключить график прибыли и остатка денег.",()=>{profitChart=!profitChart;update()});
 $("graph").innerHTML=chart(vs.map((_,i)=>i+Number(profitChart)),[vs],false,profitChart);
 const min=Math.min(...vs),i=vs.indexOf(min)+Number(profitChart);
 $text("caption",T("Lowest point · ","Минимум · ")+cash(min)+" · "+(i?T("Month ","Месяц ")+i:T("Before sales","До первой продажи"))+"   /   "+T("Month 12 · ","Месяц 12 · ")+cash(vs.at(-1)));
 $text("summary",T("How the numbers work","Что означают цифры"));
 const d=$("stats");d.replaceChildren();
 stat(d,T("Contribution per unit","Вклад с единицы"),cash(b.contribution));
 stat(d,p.model==="saas"?T("Subscribers to break even","Подписчиков для безубыточности"):T("Monthly sales to break even","Продаж в месяц для безубыточности"),b.be===null?T("Not attainable","Недостижимо"):fmt(b.be));
 stat(d,T("Payback","Окупаемость"),b.payback?b.payback+T(" mo."," мес."):T("Over 12 months","> 12 мес."));
 stat(d,T("Annual taxes","Налоги за год"),cash(b.tax));
 if(b.ltv!==null)stat(d,T("Lifetime contribution before acquisition","Вклад за весь срок до затрат на привлечение"),cash(b.ltv));
 $text("type",(b.over?T("Your plan exceeds capacity. ","План превышает указанный лимит. "):"")+insights(base,mode)[4][1]);
}
$("answers").value=sample;$("answers").oninput=pricing;
draw();
