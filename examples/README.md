# Worked examples

All inputs are fictional. Open a case, make the decision, then compare it with the reasoning below. Example results are specific to the supplied inputs.

## A weekly review in three decisions

The cases below represent separate stores. Keep each comparison on its own reporting basis.

### 1. Sales fell 25%. Should we change the ads?

[Daily input](../skills/shopify-daily-analyst/examples/demo.csv) · [Skill](../skills/shopify-daily-analyst/SKILL.md)

| SKU | Prior 7-day mean | Latest day | Change | Share of net decline |
| --- | ---: | ---: | ---: | ---: |
| A | $1,000 | $600 | −$400 | 80% |
| B | $600 | $400 | −$200 | 40% |
| C | $400 | $500 | +$100 | −20% |
| **Total** | **$2,000** | **$1,500** | **−$500** | **100%** |

Investigate A’s gross sales first. Returns account for the entire decline on B. Cutting ads on both products would assume a shared cause that the order data cannot establish. A record of lost availability would change the immediate priority.

### 2. Is the acquisition channel paying back?

[Cohort input](../skills/shopify-ltv-analyzer/examples/demo.csv) · [Skill](../skills/shopify-ltv-analyzer/SKILL.md)

The January search cohort has two customers. The first customer contributes $60 − $33 = $27. The second contributes $40 − $23 = $17. That gives $22 per customer at day 30 against $30 acquisition cost. A repeat order placed exactly 30 days after the first adds $24. It belongs in the 60-day window, where cumulative contribution reaches $34 per customer.

Report recovery at the first observed checkpoint of 60 days. The March cohort is too young for its first checkpoint. Compare customer groups only at equally complete ages.

### 3. Does a high click rate justify more spending?

[Creative evidence](../skills/shopify-meta-creative-review/examples/demo.md) · [Skill](../skills/shopify-meta-creative-review/SKILL.md)

Creative B gets 400 link clicks to A’s 200. Both generate 180 landing-page views. At $120 each, A records six purchases and B records three. Keep A as the control. Check B’s landing-page arrival rate and replace the unsupported speed claim before a new test. The small, nonrandom sample limits any claim about incremental sales.

## More decisions to try

| Input | Expected check |
| --- | --- |
| [Product page](../skills/shopify-product-audit/examples/demo.md) | Verify the two-pack count. Both prices agree. |
| [Profit](../skills/shopify-profit-analyzer/examples/demo.csv) | CUP contributes $20 after ads, BOX loses $10 and LID is missing a cost. Withhold a store total. |
| [Weekly report](../skills/shopify-weekly-report/examples/demo.csv) | With a $24,000 goal, $21,600 is 90%. The rate effect offsets $4,800 of gains. |
| [Basket pairs](../skills/shopify-bundle-analyzer/examples/demo.csv) | Three of four mug orders include lids. The lift is 1.5× across eight orders. |
| [SEO and GEO](../skills/shopify-seo-blog/examples/demo.md) | Update the existing divider guide. Keep the disputed compatibility and sale claims out of the draft. |
| [Google Ads](../skills/shopify-google-ads-review/examples/demo.csv) | Verified ROAS is 3.56×. Keep $120 pending review outside the verified denominator. |
| [Store reconciliation](../skills/shopify-multistore-reconciliation/examples/demo.csv) | Six of eight cells are comparable. Five match. A manual zero conflicts with a negative return amount. |
| [Customer feedback](../skills/shopify-voc-analyzer/examples/demo.md) | Eight records become six cases. One case contributes to both leading themes. |
| [Email](../skills/shopify-email-performance/examples/demo.csv) | Campaign revenue falls $1,000. Flow revenue rises $260. Check list mix before increasing sends. |
| [Inventory](../skills/shopify-inventory-forecast/examples/demo.csv) | A could run short on day six, before a normal receipt. Consider the 15-unit early gap separately from the 84-unit order. |
| [Launch](../skills/shopify-launch-tracker/examples/demo.csv) | Resolve the shipping problem. The small tray has a 13-unit shortfall under the no-inbound assumption. |
| [Competitor offers](../skills/shopify-competitor-analysis/examples/demo.md) | Four refills cost $24 delivered at our store and $26 at A. Verify B’s shipping before ranking it. |

[Back to the skill directory](../README.md#skill-directory)
