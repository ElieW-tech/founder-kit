# Founder Kit

[Русская версия](README.ru.md) · [Plugin ZIP](downloads/founder-kit-2.1.0.zip) · [Example inputs](examples/) · [Mac app · DMG](https://raw.githubusercontent.com/ElieW-tech/founder-kit/main/downloads/Founder-Kit-latest.dmg) · [MIT](LICENSE)

**Should you commit to the first production run?** Founder helps you check how much cash you need, what buyers might reject and what evidence would justify the next expense. One bilingual skill for ChatGPT and Codex covers eleven business tasks and five specialist reviews.

> **Example decision** · A fictional desk organizer earns $25 per sale. Prepaying for 800 units and tooling costs $19,400. The available $16,000 leaves a $3,400 shortfall before the first sale. Negotiate a smaller prepayment or secure the difference before ordering.

[Open the calculator](https://eliew-tech.github.io/founder-kit/) · [Offline calculator](downloads/founder-calculator.html) · [Releases](https://github.com/ElieW-tech/founder-kit/releases/latest)

## Use the browser and Mac together

Choose a business model and enter your own prices or open an example. Hover over a control or focus it for help in English or Russian. Compare four scenarios, review monthly cash flow, run 1,000 launch simulations and download a three-page PDF. The PDF uses page images. Use the print view for text.

**Save** keeps a project in this browser. Export **Project JSON** to transfer a project with notes to Mac or another browser. There is no automatic sync. Use **numbers.json** to share inputs with the Founder skill without notes. Browser import combines cost lines and supports a constant plan in USD or RUB. Keep your original file for monthly schedules and detailed costs.

Currency conversion fetches a dated Bank of Russia rate from [CBR-XML-Daily](https://www.cbr-xml-daily.ru/) without sending your project. It changes the displayed results and PDF only. Without a connection use the input currency.

## Founder Kit for Mac

**[Download the latest DMG](https://raw.githubusercontent.com/ElieW-tech/founder-kit/main/downloads/Founder-Kit-latest.dmg)** · [Version 0.2.0](downloads/Founder-Kit-0.2.0.dmg) · [SHA-256](downloads/Founder-Kit-0.2.0.dmg.sha256)

For macOS 14 or later on Apple Silicon and Intel. Pick product sales, subscriptions, client services or marketplace sales. Explore a 12-month forecast with English or Russian tooltips and PDF reports. The Mac app has its own version number, independent of the skill.

Open the DMG and drag **Founder Kit** to **Applications**. Alternatively, quit Founder Kit, review the [installer](install-mac.sh) and run this in Terminal.

```bash
curl -fsSL https://raw.githubusercontent.com/ElieW-tech/founder-kit/main/install-mac.sh | /bin/bash
```

The command checks the DMG’s SHA-256 and the app’s local signature, then installs it in `~/Applications` without sudo. It keeps a backup when updating 0.1.0 in that folder. A copy in `/Applications` stays untouched. Run `open "$HOME/Applications/Founder Kit.app"` to open the per-user copy.

This build is signed locally without Apple Developer ID or notarization. macOS may block it. Check the source and checksum before opening it. No Xcode or local project files are required.

## First calculation in ten questions

> @founder init I want to launch a subscription. Ask one question at a time, then show when cash runs out and what changes if acquisition costs rise.

Start without files. Try four examples for a [physical product](examples/product/numbers.json), [subscription](examples/saas/numbers.json), [agency](examples/agency/numbers.json) or [marketplace](examples/marketplace/numbers.json). The interview takes your own inputs. In the browser, start from an example and save numbers.json. Paste four numbers per row to estimate price thresholds.

[![First-batch calculator showing a $3,400 funding gap](media/calculator.png)](https://eliew-tech.github.io/founder-kit/)

## What's in 2.1.0

- Model acquisition cost, monthly churn, LTV, defects, refunds, channel fees, payment processing and user-entered tax rates. Simplified tax scenarios do not replace a tax calculation.
- Monte Carlo reports the share of simulated funding gaps under stated assumptions. Sensitivity ranks changes by break-even volume. Adding one percentage point of conversion holds traffic and spend fixed.
- The standalone HTML report plots cash balances, the annual ledger and four price curves where answers are available. The preview uses fictional marketplace inputs.
- [Management modes](skills/founder/references/operator.en.md) include audit, portfolio, investor, funding, red-team, tracker and export. Auditing, investor memos, funding reviews and pre-mortems run in conversation. Comparison, variance analysis and exports also have command-line tools.

![Marketplace report excerpt](media/preview.png)

## Get started

Choose one installation route. Review the [instructions](skills/founder/SKILL.md) and [Python files](skills/founder/scripts/) first.

**ChatGPT on the web** · Open the [plugin file](downloads/founder-kit-2.1.0.zip) and select **Download raw file** on GitHub. In ChatGPT open **Plugins → Add ZIP file** and select the downloaded file without extracting it. If prompted, review and enable the plugin. Type `@` and select Founder. Availability depends on the account, workspace and upload permissions. The whole project archive contains development files and is unsuitable for plugin import. See [OpenAI’s plugin guide](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).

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

## Local calculations and export

Run from the repository root. Set `export FOUNDER_LANG=ru` for Russian. On Windows replace $S with the scripts path.

```sh
S=skills/founder/scripts
python3 "$S/interview.py" --out ../numbers.json
python3 "$S/unit_economics.py" examples/marketplace/numbers.json --sensitivity --monte-carlo 1000 --seed 7
python3 "$S/report.py" examples/marketplace/numbers.json --risk --survey examples/survey.csv --out ../report.html
python3 "$S/management.py" tracker examples/product/numbers.json --actuals examples/actuals.csv
python3 "$S/management.py" portfolio examples/product/numbers.json examples/agency/numbers.json
```

[Model assumptions](skills/founder/references/v2.md) · [Input schema](skills/founder/scripts/numbers.schema.json). For ledger exports install `python -m pip install -r requirements-export.txt` in a virtual environment. Run `python skills/founder/scripts/management.py export examples/product/numbers.json --out ../ledger.xlsx`. Use .docx or .pdf to change format. For PDF pass --font with a local Unicode TTF. HTML, JSON and text calculations work without these packages.

## Local MCP server

For an MCP client with local stdio, create a Python 3.11+ environment with `python3 -m venv .venv`. Install the SDK with `.venv/bin/python -m pip install -r requirements-mcp.txt`. Replace both absolute paths. Windows uses .venv/Scripts/python.exe. Configuration varies by client. Run the server on your own machine and review the host's data policy before sharing sensitive inputs.

```json
{
  "mcpServers": {
    "founder": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["/absolute/path/to/founder-kit/skills/founder/scripts/mcp_server.py"],
      "env": {"FOUNDER_LANG": "en"}
    }
  }
}
```

Run `.venv/bin/python tests/mcp_smoke.py` to call all six tools. The protocol was tested locally. Verify support for individual editors separately.

## Build

Every main push checks tests, bilingual README structure, commands and links, archive consistency, examples and the browser. Human review still matters for translation quality. For a new version change plugin.json and links, update the release notes and run `python3 tools/web_data.py`, `python3 tools/offline.py` and `python3 tools/package.py`. A new version publishes after checks pass. Existing releases are preserved. The gh-pages branch contains only the static files from docs.
