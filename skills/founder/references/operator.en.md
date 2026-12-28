# First session and management reviews

## init · interview

Start with a single plain question in the user's language. Never require hand-written JSON or CSV. For a full interview ask the following ten questions in order, one at a time. Incorporate known facts, skip answered parts and allow the user to answer several topics at once. For an unknown explain why it matters. Use an explicitly labeled hypothetical range if requested. Never silently turn unknown into zero. Do not wait for ten turns if all inputs are present.

1. What are you selling and through which channel? Choose product, subscription, agency or marketplace.
2. What is the project name, currency and unit? A job, shipment or active paying month can all work.
3. What does one unit sell for, and what does it cost before commissions and advertising?
4. What share does the channel take? Is payment processing included?
5. What are monthly overhead, one-off setup excluding prepaid inventory and cash actually available?
6. What sales volume, selling days and capacity do you expect? For SaaS ask for monthly sign-ups and maximum active accounts.
7. How much do you spend for one new customer or order? Ask for conversion if testing changes to it.
8. What share returns, what is the incremental cost per return, and what share is defective? For SaaS ask for current subscribers and monthly churn.
9. Which tax percentages apply to retained revenue and to positive monthly earnings? Mark unresolved tax assumptions.
10. What must you pay before launch? For inventory get total advance and the prepaid part of each unit's direct cost. For agencies or subscriptions ask for first-month volume and ramp.

Convert monthly orders to plan_per_day by dividing by trading days. For SaaS use 30 and divide sign-ups by 30. Map inputs using the numbers schema. Show a concise assumptions list, generate numbers.json, validate it and run unit_economics.py with --sensitivity. With a budget add a clearly labeled stress scenario. Use report.py to produce the HTML and supply the reusable inputs. Without execution capability, give the generated JSON and explicitly identify untested estimates. For price data accept pasted rows of four ascending amounts and prepare the CSV yourself. Never fill missing survey rows from the business interview.

## audit · portfolio · investor · funding · red-team · tracker · export

- **audit** Reconcile dated sales, refunds and bank settlements against expenses, inventory and receivables. Separate earned margin from cash receipts. Rank leaks by annual value, evidence quality and corrective effort. Identify unreconciled totals.
- **portfolio** Use management.py portfolio on separate compatible projects. Compare incremental cash at risk, contribution, payback, capacity and sensitivity. Rank within a shared horizon and currency. Check competition for people and resources. Do not count the same budget twice. Explain why the preferred project fits the constraints.
- **investor** Draft a one-page investment memo with evidence of traction, market and alternatives, economics, capital requested, use of funds, milestones, downside and unresolved diligence. Keep synthetic demand out of traction.
- **funding** Build a monthly table comparing self-funding, a loan and a grant. Add drawdowns, fees, interest, principal and disbursement timing separately from operations. Show minimum cash and repayment headroom, with a no-award case. Distinguish restrictions, co-financing and dilution where relevant.
- **red-team** Assume failure in month twelve. List three independent causal paths, early warnings, quantified exposure and a test that could falsify each concern. State an explicit stop rule and the best rebuttal.
- **tracker** Run management.py tracker. Match project, currency and month. Use actual minus planned values. Explain large gaps by price, volume, timing and costs. Reforecast only future months and preserve the original baseline.
- **export** Use report.py for the standalone visual report or management.py export for a twelve-month ledger snapshot. Explain whether the balance includes budget. Check the exported file before delivery. Never publish user data as examples.
