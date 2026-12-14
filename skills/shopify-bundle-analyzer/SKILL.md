---
name: shopify-bundle-analyzer
description: Use order baskets to identify Shopify product pairings, measure directional attach rates and lift, and choose a cross-sell or bundle experiment. Use for basket analysis and bundle planning.
---

# Bundle and cross-sell analysis

Choose a product pair, a placement and a test that could improve contribution per eligible visit. Work read-only. Never create discounts or publish bundles.

## Build the right baskets

- Verify store, market, local period, return cutoff and channel. Use the full set of eligible paid orders, including single-item baskets. Dropping singletons inflates attach rates. Exclude canceled, test and fully returned orders.
- Use stable, anonymous order keys and distinct SKU codes. Check whether an export contains separate component lines for a bundle parent. Keep one representation. Remove forced combinations, required components and free gifts from organic discovery, documenting what you removed. Analyze prebuilt kits separately.
- Sum sold units less returned units by order and SKU, once. Investigate negative balances. An order with three units of A and one of B contributes once to the pair. For replenishment across orders, use a customer cohort analysis instead.
- Match variants that could actually be used together. Check stock overlap, placement and any promotion already favoring the pair. If mixing markets changes the result, recommend a segment-specific test.

## Run the calculation

From this skill folder, use Python 3.10+ on [the example](examples/demo.csv) or an equivalent normalized file.

```sh
python3 scripts/analyze.py examples/demo.csv --min-orders 2
```

The CSV header is `order_key,sku,net_qty`. Use integer quantities and one row per key and SKU. Zero removes a line. The calculator reports JSON, ranks by joint count then lift, and drops pairs under the chosen joint count without changing denominators. Set a sample floor suitable for the decision. For large wholesale baskets, narrow to the relevant catalog first and disclose changes to eligibility.

For N orders, pair support is joint orders divided by N. B's attach rate on A is joint orders divided by A orders. Compare with A's attach rate on B. Lift divides the first rate by B's overall order share. High lift with few joint orders is fragile. A common add-on can have high support yet little incremental promise.

## Recommend a test

Show counts, both attach rates and lift, followed by stock and compatibility checks. Propose an eligible audience, current experience, one change and an observation window. Monitor contribution per eligible session, returns and standalone cannibalization. Hold discount advice until unit costs and shipping effects are known.

**Example request** — Which add-on should we test for mug buyers? Among eight fictional orders, three of four mug orders include a lid. Lids occur in four of eight baskets, giving 75% attach and 1.5× lift. Check fit and try a full-price lid placement first. Three joint orders suggest a test. The sample is too small to forecast sales.
