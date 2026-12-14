# Last Mile Ledger

[**▶ Open the interactive dashboard**](https://zansong-ai.github.io/last-mile-ledger/) &nbsp; · &nbsp; No sign-in required

Set hub demand to **−20%** to see how many cartons could expire. Select **Mesa** to trace two open orders.

**Did every carton arrive by the promised date?** A Python and SQL case study in medical supply operations. All clinics, products, orders and monitoring limits are fictional. A separate analysis uses public WHO and Global Fund data.

[![November review. 73 of 96 orders on time. Lot AX-101 accounts for 107 cartons at risk.](outputs/review.svg)](https://zansong-ai.github.io/last-mile-ledger/)

[Static scorecard](outputs/review.svg)  ·  [Client service review](outputs/client.md)  ·  [Procurement decisions](outputs/procurement.md)  ·  [Donor update](outputs/donor.md)  ·  [Public data audit](outputs/public-check.md)

## One order, two answers

Cedar requested four cartons by November 1. Three arrived on October 31. The last arrived on November 3. Counting deliveries gives one success and one failure. The clinic experienced **one late order**.

| Question | Numerator | Denominator | Result |
|---|---:|---:|---:|
| Of the shipments with receipts, how many arrived by the promise? | 93 | 111 received shipments | 83.8% |
| Of all orders due, how many arrived in full by the promise? | 73 | 96 orders including 5 open | 76.0% |

Keep the completed orders fixed and count one result per order. The rate falls to **73/91, or 80.2%**. Restore the five open orders and it falls to **76.0%**. No delivery changed. [Reconcile both steps in SQL](docs/queries.md#why-the-rates-diverge). [Trace the last carton](outputs/example_trace.csv) · [Inspect orders](outputs/orders.csv) · [Inspect shipments](outputs/shipments.csv) · [Read the SQL](metrics.sql)

## Two decisions before the next dispatch

**Check lot AX-101.** It has 172 cartons and 13 usable days before expiry. Demand averaged five cartons on each of 21 observed in-stock days. That leaves 107 cartons exposed. Check downstream stock, lead time and receiving capacity before considering a transfer. [Review all lots](outputs/lots.csv) and [test slower or faster use](outputs/scenario.csv).

**Request four missing traces.** Of 56 completed monitored shipments, 46 have clean logs, six have excursions and four have incomplete evidence. Reporting just 88.5% within band hides monitoring coverage. [Review the queue](outputs/client.md#temperature-review).

## A separate check against public data

Across 246 country/area-years in WHO's 2025 malaria annexes, **53 distribution entries use tests performed as a proxy**. In 2024, apparent exact matches fell from 20 of 77 numeric pairs to 6 of 63 after excluding flagged substitutions. [See the source audit and forecast holdout](outputs/public-check.md) · [Reproduce the analysis](analysis/public_check.py)

## Run in under a minute

Python 3.10+ with SQLite. The fictional ledger uses only the standard library.

```sh
python3 ledger.py
python3 ledger.py --trace S-1001B-01
python3 -m unittest discover -s tests -v
python3 ledger.py --db example.db
```

The last command saves a new database for [SQL walkthroughs](docs/queries.md). The script refuses to overwrite an existing database. The optional public audit downloads two WHO workbooks with curl. Run it in a virtual environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-public.txt
.venv/bin/python analysis/public_check.py
```

[Schema](schema.sql) · [Metric definitions](docs/definitions.md) · [Traceability field map](docs/traceability.md) · [Test cases](tests/test_operations.py)

Independent portfolio demonstration built with AI assistance. The code, fixtures and calculated outputs are provided for review. No employer data, coursework source code, clinical records or live connections are used. No real-world release or compliance decision should rely on this example.
