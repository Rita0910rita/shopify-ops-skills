# Shopify Ops Skills

**15 practical AI skills for Shopify and DTC teams** · [简体中文](README.zh-CN.md) · [Skill directory](#skill-directory) · [Worked examples](examples/README.md)

I turned the checklists and calculations I use to run Shopify stores into small, reusable workflows for AI assistants. Each one starts with a store decision, shows what the evidence supports and identifies the next check.

**Start with a question.** A two-pack advertises two mugs. The packing list shows one mug and one lid. Would you pay to send traffic to that page? Try the [product page audit](skills/shopify-product-audit/SKILL.md) with the fictional listing below.

## Quick start

Download and extract this repository. Open the folder containing this README in Codex or another assistant that can read local Markdown files. Paste this request.

```text
Read skills/shopify-product-audit/SKILL.md and apply it to
skills/shopify-product-audit/examples/demo.md.
Should we start advertising this variant? Show the evidence and a retest plan.
```

The two prices agree. The pack descriptions conflict. Check the packing record, correct the copy and switch variants to verify the change. The blurry image stays unverified.

**Prefer numbers?** Ten skills include local CSV calculators. From the repository root, try this with Python 3.10+ and no extra packages.

```sh
python3 skills/shopify-daily-analyst/scripts/analyze.py skills/shopify-daily-analyst/examples/demo.csv
```

In the fictional example, sales fell **$500**. SKU A lost $400 and SKU B lost $200, while SKU C gained $100. Check A’s sales and B’s returns separately before changing ad spend.

## Skill directory

All 15 skills have an example. **CSV** points to a sample for a calculator. **Brief** opens a fictional case for the assistant to review. Choose a skill name for its instructions.

### Tier 1 · Core operations

| Skill | Decision | What you get | Example |
| --- | --- | --- | --- |
| 🔍 [Product Page Audit](skills/shopify-product-audit/SKILL.md) | Do the price and pack contents match the selected variant? | A prioritized list of discrepancies, evidence and retest steps. | [Brief](skills/shopify-product-audit/examples/demo.md) |
| 📊 [Daily Sales Diagnostics](skills/shopify-daily-analyst/SKILL.md) | Which SKUs drove yesterday’s sales change? | A seven-day baseline, gains and losses by SKU, and checks for discounts and returns. | [CSV](skills/shopify-daily-analyst/examples/demo.csv) |
| 👥 [Customer LTV and Retention](skills/shopify-ltv-analyzer/SKILL.md) | Which acquisition cohorts have earned back their cost? | Repurchase, contribution per customer and recovery at 30 to 365 days. | [CSV](skills/shopify-ltv-analyzer/examples/demo.csv) |
| 💰 [SKU Profitability](skills/shopify-profit-analyzer/SKILL.md) | What does a discounted unit earn? | SKU contribution, advertising costs and gaps in cost coverage. | [CSV](skills/shopify-profit-analyzer/examples/demo.csv) |
| 📈 [Weekly Store Review](skills/shopify-weekly-report/SKILL.md) | Why did sales rise even as orders fell? | A target check and a breakdown of traffic, order rate and sales per order. | [CSV](skills/shopify-weekly-report/examples/demo.csv) |
| 📦 [Bundle Analysis](skills/shopify-bundle-analyzer/SKILL.md) | Which products should we test together? | Joint order counts, attach rates in both directions and lift. | [CSV](skills/shopify-bundle-analyzer/examples/demo.csv) |
| ✍️ [SEO and GEO Blog Writing](skills/shopify-seo-blog/SKILL.md) | Should we publish a new guide or improve an existing one? | A buyer question, sourced copy, metadata and editorial checks. | [Brief](skills/shopify-seo-blog/examples/demo.md) |

### Tier 2 · Specialist reviews

| Skill | Decision | What you get | Example |
| --- | --- | --- | --- |
| 🎨 [Meta Creative Review](skills/shopify-meta-creative-review/SKILL.md) | Did more clicks lead to better purchase results? | A claim check, funnel comparison and a controlled creative test. | [Brief](skills/shopify-meta-creative-review/examples/demo.md) |
| 📣 [Google Ads Review](skills/shopify-google-ads-review/SKILL.md) | Where does spend fall short of the margin target? | Purchase ROAS, CPA, target gaps and spend awaiting verification. | [CSV](skills/shopify-google-ads-review/examples/demo.csv) |
| 🧾 [Multi-store Reconciliation](skills/shopify-multistore-reconciliation/SKILL.md) | Which ledger entries need a second look? | Matched entries, discrepancies, blanks and failed sources by store. | [CSV](skills/shopify-multistore-reconciliation/examples/demo.csv) |
| 💬 [Voice of Customer Analysis](skills/shopify-voc-analyzer/SKILL.md) | Which complaints deserve attention first? | Deduplicated cases, overlapping themes and proposed changes. | [Brief](skills/shopify-voc-analyzer/examples/demo.md) |
| ✉️ [Email Performance](skills/shopify-email-performance/SKILL.md) | Did sending more email generate more attributed revenue? | Campaign and flow results, revenue per delivery and unsubscribe trends. | [CSV](skills/shopify-email-performance/examples/demo.csv) |
| 📦 [Inventory Forecast](skills/shopify-inventory-forecast/SKILL.md) | Will stock run out before the next receipt? | Stock cover, first shortage day, early deficit and pack-rounded quantities. | [CSV](skills/shopify-inventory-forecast/examples/demo.csv) |
| 🚀 [Launch Tracker](skills/shopify-launch-tracker/SKILL.md) | Is the product live and on pace to hit its goal? | Launch blockers, verified selling days, required pace and inventory gaps. | [CSV](skills/shopify-launch-tracker/examples/demo.csv) |
| 🔎 [Competitor Offer Analysis](skills/shopify-competitor-analysis/SKILL.md) | Should we match a rival’s headline price? | Comparable delivered prices, eligibility rules and a margin-aware test. | [Brief](skills/shopify-competitor-analysis/examples/demo.md) |

## Use your own data

- Start with [the input guide](docs/using-your-data.md) and [blank CSV templates](templates/README.md). Map your export into a separate copy. The calculators expect normalized inputs.
- For qualitative reviews, supply public pages, cropped screenshots or redacted text. Live URLs require browsing access. All demos work from local files.
- Keep private exports outside this repository. These examples need no credentials. The skills produce analyses and drafts without changing a live store, sending campaigns or placing orders.
- For a standalone workflow, copy its entire folder under `skills/` so the examples and calculator travel with it.

## Repository layout

```text
shopify-ops-skills/
├── README.md           English overview
├── README.zh-CN.md     Chinese overview
├── skills/             One folder per skill, with SKILL.md and examples
├── examples/           Worked decisions using fictional data
├── templates/          Header-only CSV files
├── docs/               Input and interpretation guide
└── tests/              Calculator checks
```

Feedback and requests are welcome in [Issues](https://github.com/Rita0910rita/shopify-ops-skills/issues). Please use fictional examples and remove any store or customer details.
