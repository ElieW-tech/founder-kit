# Founder Kit

[Русская версия](README.ru.md) · [Plugin ZIP](downloads/founder-kit-1.0.0.zip) · [Example inputs](examples/) · [MIT](LICENSE)

**Should you commit to the first production run?** Founder helps you check how much cash you need, what buyers might reject and what evidence would justify the next expense. One bilingual skill for ChatGPT and Codex covers eleven business tasks and five specialist reviews.

> **Example decision** · A fictional desk organizer earns $25 per sale. Prepaying for 800 units and tooling costs $19,400. The available $16,000 leaves a $3,400 shortfall before the first sale. Negotiate a smaller prepayment or secure the difference before ordering.

## Get started

Choose one installation route. Review the [instructions](skills/founder/SKILL.md) and [Python files](skills/founder/scripts/) first.

**ChatGPT on the web** · Open the [plugin file](downloads/founder-kit-1.0.0.zip) and select **Download raw file** on GitHub. In ChatGPT open **Plugins → Add ZIP file** and select the downloaded file without extracting it. If prompted, review and enable the plugin. Type `@` and select Founder. Availability depends on the account, workspace and upload permissions. The whole project archive contains development files and is unsuitable for plugin import. See [OpenAI’s plugin guide](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).

**Codex CLI or IDE** · Download and extract the plugin ZIP. Copy the entire `skills/founder` folder to `~/.agents/skills/founder` for your account or `.agents/skills/founder` inside one project. Check for an existing folder before copying. The final file path must end in `founder/SKILL.md`. In Codex select `$founder` or use `/skills`. See [skill locations](https://learn.chatgpt.com/docs/build-skills).

**Chat only** · If installation is unavailable, attach the [workflow](skills/founder/references/review.en.md) as a reference for a one-time discussion. Automated calculations require a compatible Python environment. Local tools use only the Python 3.9+ standard library.

## Try it

- “@founder We have $16,000. Use the attached numbers.json. Can we afford the first run? Show the month-by-month cash balance and a lower-risk option.”
- “@founder Compare the offer with current alternatives in our market. Link each price, normalize pack sizes and show what you could not verify.”
- “@founder Run 20 synthetic buyer scenarios. Which objections should we test with real customers before ordering?”
- “@founder Review this R&D project for ownership, evidence and funding gaps. List the documents needed before committing.”

In Codex replace `@founder` with `$founder`. Ask in English or Russian. To run all eleven modes, request a full review. You can also request just one.

| Decision | Mode | What you get |
|---|---|---|
| Is it worth pursuing? | board | Offer value, defensibility and product experience. Three votes and explicit conditions. |
| What are the alternatives? | competitors | Direct rivals, substitutes, comparable prices and dated sources |
| Who might decline? | consumer | Buyer profiles, refusals and possible changes |
| Which prices should we test? | pricing | Van Westendorp thresholds, cost floor and two test prices |
| What should we promise? | offer | Costed offer and paired retest |
| Can we fund it? | cfo | Twelve months of economics, capacity, payback and downside scenarios |
| How do we attract customers? | marketing | Channel budget, acquisition ceiling, ten openings and a 30-day calendar |
| How should it look and sound? | brand | Name shortlist, preliminary checks, voice and visual brief |
| Can we deliver? | ops | Supply, staffing, procedures, quality and risk |
| When do we launch? | launch | Small field test, countdown, launch day and first month |
| What do we decide? | plan | Consolidated findings, financial status and open conditions |

[Five focused reviews](skills/founder/references/checks.en.md) cover intellectual property, grants, R&D evidence, manufacturing readiness and legal requirements. Use one when it changes the decision.

## Reproduce the example

From the project root, run the following commands. On Windows substitute `py -3` for `python3` where appropriate.

```sh
python3 skills/founder/scripts/unit_economics.py examples/numbers.json
python3 skills/founder/scripts/van_westendorp.py examples/survey.csv --price 50
python3 skills/founder/scripts/compile.py examples
python3 -m unittest discover -s tests -v
```

Expect 20 units per selling day to break even, $120,000 in modeled operating profit over year one and a decision to reconsider because cash is short. The plan intentionally shows missing evidence. Every example, including the CSV, is synthetic. Set `FOUNDER_LANG=ru` for Russian output.

For a panel, use a fresh output folder. This step creates briefs only.

```sh
python3 skills/founder/scripts/panel.py init demo-panel --customer examples/customer.json --pitch examples/pitch.md --quick
```

See the [data guide](skills/founder/references/tools.en.md) for answering, checking, tallying and compiling. The default panel size is 100, quick mode uses 20. A single model may assess many scenarios. The number of cards does not establish independence. Synthetic answers cannot establish demand, predict conversion or serve as testimonials.

## Scope and provenance

- The scripts work offline. The host assistant may use enabled search and file tools. Avoid sharing sensitive data in public queries, issues or commits. Keep private project folders outside this codebase.
- Check dates, taxes, regulatory requirements and rights with qualified local specialists. Cash calculations use opening and month-end balances. Verify payment dates and inventory assumptions separately. Plan checks rely on declared inputs.
- After editing the plugin, rebuild the included archive with `python3 tools/package.py` and rerun the tests. Installed ZIP copies require a fresh import to receive updates.
- Inspired by [Jake Schincariol’s Founder Skill](https://github.com/Jakeschincariol/founder-skill). This independent bilingual implementation adds specialist reviews and working-capital checks. No affiliation with OpenAI, the original project or authors whose frameworks are discussed. Distributed under the [MIT license](LICENSE).
