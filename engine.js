"use strict";
// Browser subset: level monthly volumes, prepaid stock, immediate settlement.
function economics(p) {
  const recurring=p.model==="saas", churn=(p.churn_pct||0)/100;
  const cac=p.cac||0, ret=(p.return_pct||0)/100;
  const sum=rows=>rows.reduce((a,b)=>a+b.cost,0);
  const fixed=sum(p.fixed_monthly), monthly=p.plan_per_day*p.days_per_month;
  const netSale=p.price*(1-ret);
  const direct=sum(p.variable)/(1-(p.defect_pct||0)/100)+ret*(p.return_cost||0);
  const before=netSale*(1-(p.fee_pct+(p.turnover_tax_pct||0))/100)
                 -p.price*(p.acquiring_pct||0)/100-direct;
  const contribution=before-cac*(recurring?churn:1);
  let inv=p.opening_inventory||0, active=p.initial_customers||0;
  let cash=-sum(p.startup)-inv, profit=0, revenue=0;
  const balances=[cash];
  for(let i=0;i<12;i++){
    active=recurring?active*(1-churn)+monthly:monthly;
    const op=before*active-cac*monthly-fixed;
    const result=op-Math.max(0,op)*(p.profit_tax_pct||0)/100;
    const released=Math.min(inv,active*(p.prepaid_cost_per_unit||0));
    inv-=released;
    profit+=result;
    revenue+=active*netSale;
    cash+=result+released;
    balances.push(cash);
  }
  const need=-Math.min(...balances);
  const ratio=fixed/contribution;
  const be=contribution>1e-10?Math.ceil(ratio-1e-10):null;
  return {profit,revenue,contribution,need,gap:Math.max(0,need-p.budget),
          be,balances:balances.map(x=>x+p.budget),
          ltv:recurring&&churn?before/churn:null};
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
if(typeof module!=="undefined")module.exports={economics,survey};
