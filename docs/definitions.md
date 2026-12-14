# Measurement contract

At the close of 30 November 2026 UTC, one warehouse serves four fictional clinics. Every generated order is promised during November. The population of monitored deliveries includes shipments of those orders received by the cutoff, even if they arrived in October. All amounts are USD and all physical counts are cartons. Treat this as one fixed ledger. Rebuild the cohort and logger windows before moving the cutoff.

| Measure | Grain and calculation | Review rule |
|---|---|---|
| Stock | One serialized carton received by cutoff with no dispatch by cutoff. Sum per SKU and lot. | Reconcile receipts to stock plus dispatched cartons. No returns, corrections or losses are simulated. |
| Expiry exposure | Sum of remaining cartons after allocating projected demand to earlier expiries within each SKU. | Check capacity at the destination. Actual waste is unknown. |
| Order cycle | Mean calendar days from order creation to the last complete receipt among closed orders. A same-day cycle is zero. | Show the open count separately to reveal selection bias. |
| On-time delivery in full | Orders fully received by their promised date divided by all due orders. | Late and open orders count against service. Do not average clinic percentages. |
| Temperature | Delivered monitored shipments within their synthetic band divided by classified monitored deliveries. Four samples expected. Any breach triggers review. Incomplete clean logs remain unknown. | Coverage = classified / monitored deliveries. Log completeness alone cannot establish product quality. |
| Cost to serve, partial | Sum shipment freight once per leg, then average over closed orders. Costs stored in cents. | Excludes labor, storage, returns and duties. Use the label freight per closed order until those inputs exist. |

## Expiry arithmetic

The 28-day daily-use baseline excludes absent reports and stockout days. A reported zero on a stocked day counts. Fewer than 14 usable days fails validation. Excluding stockouts can still bias the estimate. For each SKU, sort by expiry, then lot code. At each deadline, floor the daily rate times the remaining full days before expiry. Subtract earlier projected use once, cap by the lot balance and treat the rest as exposure. No use is assigned on the expiry date. The scenario ignores lead time, receipts in transit, reserves, rerouting, seasonality and substitution. The ±20% cases are sensitivity checks, not prediction intervals.

## Data model

`products → lots → cartons ← shipments ← orders`. Each order requests one SKU. Each carton can be shipped once. Each shipment has multiple logger records. Aggregate logger records and serials separately by shipment before joining them. A join between raw samples and cartons would multiply cost and units. Consumption is separately modeled at network SKU-day level. The independent public study is never joined to this ledger.

**Controls.** The synthetic fixture prevents duplicate IDs, orphaned keys, future events, empty shipments, over-shipment, SKU conflicts and thin demand histories. Real pilots would also need timezone rules, late scans, duplicate-event policies, cancellations, item conversions, returns, backorders and a signed-off data dictionary.
