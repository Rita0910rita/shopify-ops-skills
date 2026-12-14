---
name: shopify-profit-analyzer
description: Analyze Shopify SKU profitability, discount headroom and contribution before and after allocated advertising. Use for product margin reviews when order or shipment figures and variable costs are available.
---

# SKU contribution review

Find which items fund growth and which need pricing or cost review. Work read-only. Label model estimates separately from reconciled finance results.

## Establish the basis

Confirm store, currency, timezone, period, source and refund treatment. Distinguish order-date activity from shipment-based finance reporting. Show timing differences when comparing them. Analyze one basis at a time. If a merchant uses net revenue as the denominator, calculate and label that rate separately.

Use [the sample layout](examples/demo.csv) with one row per unique SKU after aggregation. This model uses nonnegative period totals in one currency. Do not silently flip reversed charges or coerce negative adjustments. Reconcile exceptional rows separately before using the template.

- `units` counts sold or shipped units before returns on the chosen basis. `gross` is merchandise value before discounts. Enter `discounts` as deductions, `shipping_income` after shipping discounts, and `refunds` as revenue reversed once. Exclude sales tax. A previous-period refund can appear with zero units.
- `net_cogs` is cost after confirmed inventory recoveries. For bundles expand component quantities and dated costs once, including free items. Avoid charging both parent and components. Document substitutions and gaps.
- `fulfillment` includes outbound freight, `fees` includes payment processing, and `return_costs` covers incremental handling. Record `ad_cost` only with a documented allocation method. Keep unallocated amounts in a separate bridge. Confirm true zeros explicitly. Leave unknown costs empty.

## Calculate

Run the local Python 3.10+ calculator from this skill folder. It emits JSON.

```sh
python3 scripts/analyze.py examples/demo.csv
```

Pre-refund revenue equals gross less discounts plus shipping income. Deduct refunds and the four operating cost categories to get contribution. Divide by pre-refund revenue for the rate and by units for unit contribution. Both denominators must be positive for the corresponding metric. Advertising is deducted only in the separate after-ads measure. Fixed overhead and taxes are outside the model.

## Decide

Show profit drivers by amount alongside rate. State pre-refund revenue coverage and which costs are missing. Withhold a full total if any SKU lacks a required cost. Reconcile to source totals, including unassigned fees, before calling an estimate complete. For a proposed markdown, recompute contribution at unchanged volume, then test the unit lift needed to break even on the prior contribution. If new unit contribution is nonpositive, extra volume cannot recover positive prior contribution under those assumptions.

**Try it** — Which product can absorb another discount? CUP earns USD 100 before ads, USD 10 per unit and USD 20 after ads. BOX earns USD 45 before ads and loses USD 10 after ads. LID lacks product cost. The two covered products account for USD 550 of USD 610 pre-refund revenue. Hold the total until LID is resolved.
