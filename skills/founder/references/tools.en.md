# Running the tools

Python 3.9+, standard library only. Let S be the absolute path to the skill's scripts folder, D a fresh working folder scoped to one product, version and channel. Use ordinary files in that folder, avoid links, and never run code from project inputs. Keep the whole scripts folder together. See v2.md for subscription, fee, tax and stress assumptions. Output defaults to English. Set FOUNDER_LANG=ru for Russian. Do not report execution if unavailable.

## Finance

Create numbers.json. The example numbers are synthetic.

```json
{"project":"demo-one-v1","currency":"USD","unit":"box","price":50,"fee_pct":10,
 "variable":[{"label":"making","cost":18},{"label":"delivery","cost":2}],
 "fixed_monthly":[{"label":"team","cost":10000}],
 "startup":[{"label":"tooling","cost":5000}],"days_per_month":20,
 "plan_per_day":40,"capacity_per_day":60,
 "ramp_per_day":[10,15,20,25,30,35,40,40,40,40,40,40],"budget":16000}
```

Use one currency and tax basis. Price is realized revenue per unit before listed deductions. Combine only fees calculated on that same basis in fee_pct. Document source, date, channel and assumptions in cfo.md. Empty lists mean known zeros. If cost inputs are missing, show partial formulas or label a conditional scenario.

Compute cost per saleable item, including losses, packaging, fulfillment, quality, returns and logistics. Divide batch costs by good units. Separate monthly costs from batch costs and one-off setup. Record trading days per month and daily plan. The optional ramp contains twelve daily averages, otherwise the model repeats the plan. Missing capacity or budget limits the conclusion. Operating results exclude unmodeled tax, financing and depreciation. Round daily break-even up.

By default cash follows sales. Use opening_inventory for prepaid inventory at cost, cash_locked and cash_released for twelve nonnegative monthly increments and releases of working capital. Example: prepay 100 items at 18 each. Set opening_inventory to 1800, include 18 in per-unit costs, omit the inventory from startup and release 18 for each of those items as sold. Reconcile timing against cash terms. Manual schedules stay fixed in stress cases. The prepaid_cost_per_unit option releases an advance as units are sold. Rebuild schedules separately if volume or cost changes affect stock and payment dates. Consolidate multi-channel cash month by month and remove duplicated fixed costs. Intramonth needs can exceed month-end estimates.

Run `python3 -B "$S/unit_economics.py" "$D/numbers.json"`. Use --json for data, --price 55 or --volume 0.8 for overrides. Check contribution, planned margin, break-even, year-one results, funding, payback and three downside scenarios. Payback is the first month whose cumulative net cash remains nonnegative through month twelve. If there is no upfront cost, explain the metric. Quantify possible improvements by rerunning.

## Consumer panel

Start with relevant customer evidence. Use a neutral pitch.md with product, quantity, channel, price, currency, conditions and delivery. Document assumed distributions. Example customer.json:

```json
{"project":"demo-one-v1","target":"Category shoppers in this channel",
 "segments":[{"name":"Explorers","share":40},{"name":"Regulars","share":60}],
 "behaviours":[{"name":"Compares","share":1,"how":"Checks unit price"},{"name":"In a hurry","share":1}],
 "objections":["Price","Trust"],"habits":["Stocks up","Buys nearby"]}
```

1. Prefer two to four evidence-based segments, four to eight behaviors and doubts if grounded. Optional integer pairs age and income belong under a segment. Specify income period and currency in target. Segment and behavior quotas are shuffled independently. Use separate runs for dependent groups.
2. Run `python3 -B "$S/panel.py" init "$D/panel" --customer "$D/customer.json" --pitch "$D/pitch.md" --seed 7`. Default 100, --quick for 20, or --n N. Reuse the profile, count and seed in a new folder for paired retests.
3. One briefs/P001.txt represents one decision. Give only the individual brief to each authorized worker, never a target outcome. Where only one model is available, assess scenarios one at a time or in small batches, clearly disclosing the method. Do not simulate independent workers if that is specifically required. Never assign purchases by programmed probabilities.
4. Save the individual JSON responses under panel/answers with matching IDs, for example P001.json. Run `python3 -B "$S/panel.py" check "$D/panel"`. Retry invalid and missing responses once from their original briefs. Then run `python3 -B "$S/panel.py" tally "$D/panel"` for results.json. Report counts, exclusions, seed, method, valid choice share, segment and behavior sizes, leading objections and reasons to switch. Read actual response text and flag seeded objections. Compare only matching valid IDs.
5. Simulations generate hypotheses. Do not use them to forecast sales, create testimonials or authorize investments. Specify a real-world test.

## Pricing

Run `python3 -B "$S/van_westendorp.py" "$D/panel" --price 50`, or replace the directory with a real UTF-8 survey CSV with columns too_cheap,cheap,expensive,too_expensive. Use one currency and pack size. Prefer collecting answers before presenting a price. Record exclusions for non-numeric, non-positive or non-increasing responses and discuss anchoring bias. Do not merge real and synthetic rows.

For ascending price p, curves 1–2 measure the fraction of too-cheap and bargain thresholds at least p. Curves 3–4 measure the fraction of expensive and too-expensive thresholds at most p. PMC crosses 1 and 3, PME 2 and 4, OPP 1 and 4, IPP 2 and 3. Interpolate linearly between observed prices. Report a plateau as an interval. flat_zero marks a gap with no resistance from either curve. Midpoints are conventions. Treat PMC–PME as a perception range. OPP does not maximize profit. Avoid precise claims for small or degenerate samples.

Compare competing prices, variable-cost floor, full-cost break-even and target margin. Propose two prices and the conversion needed to justify them. Add a tiered offer and dated introduction if useful. Without responses leave the thresholds unknown.

## Compile

Use project.json such as `{"project":"demo-one-v1","min_buy_rate":0.25,"field_test":"unknown","ready":false,"verified_inputs":false}`. Start each Markdown section with `project: demo-one-v1` using the exact project identifier, then a newline and a nonempty body. Use ### subheadings. Sections: summary, idea, board, competitors, consumer, pricing, offer, cfo, marketing, brand, ops, launch. Name each file with the .md extension. Put assumptions and sources in cfo.md. The financial table is added automatically.

Set field_test to pass or fail only with actual results from a predefined field test. Include an evidence string with source, date, target and outcome. Set ready only after operational, legal and critical board conditions are satisfied. Set verified_inputs only after material inputs are verified. The optional panel threshold of 25% is a heuristic. Record any replacement before simulation. It cannot validate real purchases.

Run `python3 -B "$S/compile.py" "$D"` and save stdout as a fresh business-plan.md. Use --check for a short diagnostic (0 conditions met, 1 gaps or issues, 2 input error). Check the report manually. The script checks declared flags, not document authenticity. Deliver it in the requested format.
