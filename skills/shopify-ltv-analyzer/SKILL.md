---
name: shopify-ltv-analyzer
description: Calculate observed Shopify customer value, repeat purchase rates and acquisition cost recovery over 30 to 365 days. Compare first-purchase cohorts and channels using normalized orders with a known cutoff.
---

# Customer LTV and repurchase

Help a merchant decide which acquisition cohorts warrant closer review. Separate observed sales, pre-acquisition contribution and cost recovery. Keep customer-level results private.

## Define the snapshot

Confirm store, local timezone, currency, order history start, exclusive order cutoff, refund snapshot and attribution rule. Require a verified first purchase per customer or label the groups as first observed. Do not mix partial history into verified cohorts. Exclude tests, cancellations and duplicates. Document how fully refunded first orders affect membership. Keep valid orders in the original cohort after later refunds unless a different rule is explicitly agreed.

Use one anonymous row per valid order. Normalize from source records into [this CSV layout](examples/demo.csv). Keep keys stable across channels without names, emails or shipping addresses.

- `customer_key` joins the history. `order_key` is unique. `ordered_at` is ISO 8601 in store-local time with the correct UTC offset. `as_of` is one exclusive offset-aware cutoff for the file. Use one `currency`.
- `channel` on the first order fixes acquisition source. Leave unknowns blank. Repeat orders stay with the original group regardless of last click.
- `net_sales` excludes tax, reflects discounts and shipping income, and deducts known refunds against original orders once. `variable_costs` includes net product cost, payment fees, fulfillment, outbound freight and return handling. Exclude acquisition cost. Blank cost means unknown.
- `cac` is an allocated acquisition cost on the first row for each customer only. If using channel spend, divide eligible spend by all acquired customers in that channel and period. Reconcile allocated totals before interpretation. Leave unavailable costs blank.

## Calculate and interpret

From this skill folder run Python 3.10+ on the normalized file.

```sh
python3 scripts/analyze.py examples/demo.csv
```

For each first month and channel, divide net sales, contribution and repeat customer counts by **all original customers**. Age is elapsed time from first purchase. Include ages below the window length. Wait until every member reaches the cutoff for each window. Missing costs suppress only affected margin and recovery metrics.

Compare equal, completed ages. Explain that the first recovered checkpoint bounds the payback observation. Refunds can reverse it. A blank result can mean no observed recovery, incomplete follow-up or missing inputs. These snapshot values include refunds known at the stated refund cutoff and do not reconstruct historical cash balances. Avoid extrapolating lifetime profit.

## Try it

Ask “Has Search earned back acquisition cost by day 30 or 60?” Two January customers average USD 22 contribution at day 30 against USD 30 CAC. The order exactly 30 days after first purchase enters the 60-day view, bringing contribution to USD 34 and repurchase to 50%. March has no complete 30-day result.
