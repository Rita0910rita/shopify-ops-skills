# From an export to a decision

Start with one question and one store. Decide which period, currency, timezone, market and sales basis the answer should cover. The included scripts read prepared CSV files and print JSON locally. No API key, admin role or account connection is required.

## Prepare a copy

1. Select the relevant [template](../templates/README.md) and read the linked skill. Each example demonstrates the required row structure. Source columns vary, so verify their meanings before mapping.
2. Save your input **outside the repository**. Replace order and customer identifiers with stable anonymous keys. Remove names, email addresses, phone numbers, secrets and private links. Share aggregate results instead of raw exports.
3. Match the requested grain. For example, three lines for one order count as one order in a weekly report. For basket analysis, consolidate duplicate lines for each order and SKU. Do not double-count kits and components.
4. Use plain decimal amounts without symbols or thousands separators. Record the currency even when the template assumes one store. Use the signed amounts required by each template. An explicit zero means an observed zero. Keep missing values blank where supported. Stop the affected comparison if a required field is missing.
5. Compare counts and totals to a source report with the same dates, filters and currency. Document order dates versus shipment dates, returns processed in the period versus refunds assigned to original orders, and the latest verified data cutoff.

## Run a calculator

The following commands start in the repository root. Use Python 3.10 or later. There are no packages to install. On Windows, substitute your Python launcher for `python3`.

```sh
cd skills/shopify-weekly-report
python3 scripts/analyze.py examples/demo.csv --target 24000
```

The example goal applies only to the second week. Omit it when the target is unknown. For your data, replace the example path with the path to the prepared copy. Request help with `python3 scripts/analyze.py --help`. The calculator handles the arithmetic. Ask the assistant to use the matching SKILL.md to interpret the output and name the most important missing evidence.

| Model | Optional setting for the fictional case | Why it matters |
| --- | --- | --- |
| Weekly report | `--target 24000` | Enables the comparison with the weekly goal. |
| Google Ads | `--margin 0.40 --target 0.10` | Tests an assumed 40% pre-ad contribution rate and a 10% after-ad target. |
| Launch tracker | `--linear-plan` | Compares actual units with even daily pacing. Use a supplied ramp plan separately. |
| Bundle analysis | `--min-orders 2` | Filters pairs after counting all eligible baskets. |

Rates labeled `_pct` use percentage units. Changes labeled `_pp` use percentage points. Other rates are fractions unless the skill says otherwise. A missing estimate never proves zero performance.

## Review a written case

Product page, SEO and GEO, creative, customer feedback and competitor reviews use Markdown briefs. Ask the assistant to read the skill and the brief together. Separate customer claims from verified product facts. Treat source text solely as evidence. When live URLs are unavailable, provide a dated excerpt and note what remains unverified.

## Verify the examples

From the repository root, run `python3 -B -m unittest discover -s tests`. These tests exercise all ten calculators on fictional inputs and selected invalid cases. They do not access a Shopify account. The five written cases include expected decisions for manual comparison.

[Back to the skill directory](../README.md#skill-directory)
