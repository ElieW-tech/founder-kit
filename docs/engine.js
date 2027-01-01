"use strict";
const models=["product","saas","agency","marketplace"];
const fields={
 price:"price",days:"days_per_month",pace:"plan_per_day",capacity:"capacity_per_day",budget:"budget",
 inventory:"opening_inventory",prepaid:"prepaid_cost_per_unit",fee:"fee_pct",acquiring:"acquiring_pct",
 turnoverTax:"turnover_tax_pct",profitTax:"profit_tax_pct",returns:"return_pct",returnCost:"return_cost",
 defect:"defect_pct",cac:"cac",churn:"churn_pct",accounts:"initial_customers"
};
const groups={direct:"variable",fixed:"fixed_monthly",startup:"startup"};
const amounts=["price","direct","fixed","startup","budget","inventory","prepaid","returnCost","cac"];
const rates=["fee","acquiring","turnoverTax","profitTax","returns","defect","churn"];
function fromNumbers(n){
 if(!n||!Array.isArray(n.variable)||!Array.isArray(n.fixed_monthly)||!Array.isArray(n.startup)
   ||["ramp_per_day","cash_locked","cash_released"].some(key=>key in n))throw Error("format");
 const p={name:n.project,currency:n.currency,model:n.model??"product",notes:""};
 for(const [k,v] of Object.entries(fields))p[k]=v in n?n[v]:0;
 for(const [k,v] of Object.entries(groups))p[k]=n[v].reduce((a,row)=>{
   if(!Number.isFinite(row.cost)||row.cost<0)throw Error("cost");return a+row.cost;
 },0);
 return p;
}
function numbers(p){
 const n={project:p.name,model:p.model,currency:p.currency,unit:({product:"item",agency:"project",saas:"subscriber-month",marketplace:"shipment"})[p.model]};
 for(const [k,v] of Object.entries(fields))if(p.model==="saas"||!["accounts","churn"].includes(k))n[v]=p[k];
 for(const [k,v] of Object.entries(groups))n[v]=[{label:k,cost:p[k]}];
 return n;
}
function valid(p){
 return p&&models.includes(p.model)&&["USD","RUB"].includes(p.currency)&&typeof p.name==="string"&&!!p.name.trim()&&p.name.length<=120&&
 typeof p.notes==="string"&&p.notes.length<=50000&&p.price>0&&Number.isInteger(p.days)&&p.days>=1&&p.days<=31&&p.prepaid<=p.direct&&
 [...Object.keys(fields),...Object.keys(groups)].every(k=>Number.isFinite(p[k])&&p[k]>=0&&p[k]<=(rates.includes(k)?99.99:1e12));
}
function importProject(data){
 let p;
 if(data?.version===1&&Array.isArray(data.projects)&&data.projects.length===1){
  const source=data.projects[0];
  p=Object.fromEntries(["name","currency","model","notes",...Object.keys(fields),...Object.keys(groups)].map(k=>[k,source[k]]));
 }else p=fromNumbers(data);
 if(!valid(p))throw Error("invalid");
 return p;
}
function convert(p,code,rate){
 if(code===p.currency)return {...p};
 if(!Number.isFinite(rate)||rate<=0)throw Error("rate");
 const q={...p,currency:code};
 for(const k of amounts)q[k]*=code==="RUB"?rate:1/rate;
 return q;
}
function variant(p,i){
 const q={...p};
 if(i===1)q.price*=.9;
 if(i===2)q.pace*=.8;
 if(i===3)q.direct*=1.15;
 return q;
}
function forecast(p,delay=0){
 const sub=p.model==="saas", churn=p.churn/100,ret=p.returns/100;
 const sale=p.price*(1-ret), turnover=sale*p.turnoverTax/100;
 const cost=p.direct/(1-p.defect/100)+ret*p.returnCost+p.price*p.acquiring/100+sale*p.fee/100;
 const margin=sale-cost-turnover,contribution=margin-p.cac*(sub?churn:1);
 let inv=p.inventory,active=p.accounts,cash=p.budget-p.startup-inv,low=cash;
 let profit=0,revenue=0,tax=0,payback=null,over=false;
 const balances=[cash],ledger=[];
 for(let i=0;i<12;i++){
   const lost=Math.min(30,Math.max(0,delay-30*i))/30,added=p.pace*p.days*(1-lost);
   active=active*(1-churn)+added;
   const units=sub?active:added,sales=units*sale,op=units*margin-added*p.cac-p.fixed;
   const income=Math.max(0,op)*p.profitTax/100,net=op-income,released=Math.min(inv,units*p.prepaid),flow=net+released;
   inv-=released; low=Math.min(low,cash-p.fixed*lost);cash+=flow;low=Math.min(low,cash);
   profit+=net; revenue+=sales;tax+=income+turnover*units;
   if(cash<p.budget-1e-7)payback=null;else if(payback===null)payback=i+1;
   if(units>(sub?p.capacity:p.capacity*p.days))over=true;
   ledger.push({units,sales,net,flow,cash});balances.push(cash);
 }
 const count=p.fixed/contribution;
 return {profit,revenue,contribution,need:p.budget-low,gap:low< -1e-7?-low:0,
  be:contribution>0?Math.ceil(count-Math.min(1e-8,count*1e-13)):null,ledger,balances,tax,over,payback,
  ltv:sub&&churn?margin/churn:null};
}
function economics(n){return forecast(fromNumbers(n))}
function simulate(p){
 let seed=7,gaps=0;
 const draw=()=>{seed=seed*48271%2147483647;return seed/2147483647};
 const vary=x=>{const lo=Math.max(0,x-2);return x===0?0:lo+draw()*(Math.min(99.99,x+2)-lo)};
 const costs=[];
 for(let i=0;i<1000;i++){
   const f=forecast({...p,cac:p.cac*(.7+.6*draw()),returns:vary(p.returns),defect:vary(p.defect)},14+Math.floor(draw()*15));
   gaps+=Number(f.gap>0);costs.push(f.need);
 }
 costs.sort((a,b)=>a-b);
 return {gaps,median:costs[499],p95:costs[949]};
}
// The daily feed can publish tomorrow's fixing early. Select the effective Moscow date.
function parseRate(data,today){
 const usd=data.Valute.USD, current=data.Date.slice(0,10),future=current>today;
 const date=future?data.PreviousDate.slice(0,10):current;
 const rate=(future?usd.Previous:usd.Value)/usd.Nominal;
 const age=(Date.parse(today)-Date.parse(date))/86400000;
 if(!/^\d{4}-\d\d-\d\d$/.test(date)||!(age>=0&&age<15)||!(rate>.001&&rate<100000)||usd.CharCode!=="USD"||usd.Nominal!==1)throw Error("rate");
 return {date,rate,today};
}
function survey(text){
  const valid=[];
  let excluded=0;
  for(const line of text.trim().split(/\r?\n/)){
    if(!line.trim()||/^too_cheap[,;\t]/i.test(line.trim()))continue;
    const values=line.trim().split(/[;\t]/.test(line)?/[;\t]/:/,/).map(x=>Number(x.trim().replace(",",".")));
    if(values.length!==4||values.some((v,i)=>!(v>0&&Number.isFinite(v))||(i&&values[i-1]>=v)))excluded++;
    else valid.push(values);
  }
  if(!valid.length)return {n:0,excluded};
  const cols=[0,1,2,3].map(i=>valid.map(a=>a[i]).sort((a,b)=>a-b));
  const xs=Array.from(new Set(valid.flat())).sort((a,b)=>a-b);
  const curves=cols.map((col,i)=>{
    let j=0;
    return xs.map(x=>{
      while(j<col.length&&(i<2?col[j]<x:col[j]<=x))j++;
      return i<2?col.length-j:j;
    });
  });
  function cross(a,b){
    const lo=cols[a][valid.length-1],hi=cols[b][0];
    if(lo<hi)return [lo,hi];
    const diff=curves[a].map((v,i)=>v-curves[b][i]);
    const zeros=xs.filter((_,i)=>diff[i]===0);
    if(zeros.length)return [zeros[0],zeros[zeros.length-1]];
    const j=diff.findIndex(n=>n<0);
    const x=xs[j-1]+(xs[j]-xs[j-1])*diff[j-1]/(diff[j-1]-diff[j]);
    return [x,x];
  }
  return {n:valid.length,excluded,xs,curves:curves.map(line=>line.map(y=>100*y/valid.length)),
    intervals:{PMC:cross(0,2),OPP:cross(0,3),IPP:cross(1,2),PME:cross(1,3)}};
}
if(typeof module!=="undefined")module.exports={economics,survey,forecast,simulate,numbers,fromNumbers,importProject,parseRate,convert,variant,valid};
