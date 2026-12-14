# From a carton to an event

The [event view](../metrics.sql) reconstructs custody from a local serialized carton. Inspect [the three milestones](../outputs/example_trace.csv). This is a conceptual crosswalk. No valid GS1 identifiers are issued, no EPCIS messages are exchanged and no DSCSA determination is made.

| Question | Demo source | To validate with trading partners |
|---|---|---|
| What moved? | SKU, lot, serial, expiry | Product and packaging hierarchy, validated GTIN, lot and serial. Keep the product master separate from individual serials. |
| When? | Hub receipt, shipment and clinic receipt day | Full event time, timezone offset, record time, delayed captures and corrections. |
| Where? | Hub or clinic label | Resolve actual business location, read point and source/destination party identifiers. |
| Why? | Receiving or shipping with a shipment key | Confirm business step, disposition, transaction references and exception workflow. |
| Under what conditions? | Logger samples on a leg | Device identity, unit, time, calibration, expected interval, excursion review and quality sign-off. |

A U.S. prescription-drug workflow requires product, jurisdiction and trading-partner review. The [FDA guidance](https://www.fda.gov/media/171666/download) describes a product identifier including the standardized numerical identifier, lot and expiration. The demonstration has no NDC, package-level identifier exchange, authorized-party checks or transaction statement. Neither a generic SKU nor a local serial can substitute for those. The code does not infer that international supplies are covered.

[GS1 EPCIS standard](https://ref.gs1.org/standards/epcis/) · [GS1 event concepts](https://support.gs1.org/support/solutions/articles/43000755325-what-is-electronic-product-code-information-services-epcis-) · [FDA DSCSA resources](https://www.fda.gov/drugs/drug-supply-chain-security-act-dscsa/drug-supply-chain-security-act-law-and-policies)
