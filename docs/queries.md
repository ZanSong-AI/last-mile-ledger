# Reconcile the review

Run `python3 ledger.py --db example.db` once and open that file with any SQLite client.

## Why the rates diverge

```sql
SELECT sum(delivered <= promised) AS on_time, count(*) AS received
FROM legs JOIN orders USING(order_id) WHERE delivered IS NOT NULL;

SELECT status, count(*) AS orders FROM service GROUP BY status;

SELECT order_id, shipment, shipped_qty, delivered, promised, cost_cents
FROM legs JOIN orders USING(order_id) WHERE order_id='PO-1001';
```

### Change one definition at a time

| Unit and inclusion rule | On time | Total | Rate | Change |
|---|---:|---:|---:|---:|
| Received shipments belonging to completed orders | 93 | 111 | 83.8% | — |
| Completed orders, last receipt by promise | 73 | 91 | 80.2% | −3.6 pp |
| All orders due, last receipt by promise | 73 | 96 | 76.0% | −4.2 pp |

The first change adjusts how split deliveries are counted. In the second, the numerator stays fixed and five unconfirmed orders enter the denominator. In this fixture all five open orders have **zero** recorded receipts. With a partially received open order, the first row could differ from the headline shipment rate. The differences depend on the sequence of definitions. They do not establish why an order was late.

```sql
SELECT s.status, count(*) AS shipments,
       sum(CASE WHEN l.delivered <= s.promised THEN 1 ELSE 0 END) AS on_time,
       count(l.delivered) AS received,
       sum(CASE WHEN l.delivered IS NOT NULL THEN l.shipped_qty ELSE 0 END) AS received_cartons
FROM service s JOIN legs l USING (order_id)
GROUP BY s.status;

SELECT sum(status='On time') AS met,
       sum(status!='Open') AS completed,
       count(*) AS due
FROM service;
```

The 18 late orders account for 23 shipments. Five of those shipments arrived by the promise. Each of the five satisfied a carrier milestone while leaving its clinic waiting for the rest of that order.

### What to investigate first

Cedar and Mesa both met 17 of 24 promises. Mesa has two open orders and Cedar has one. Start by confirming receipt of the oldest open order, PO-1023. Compare like routes, weights and service levels before drawing conclusions from their different freight costs.

```sql
SELECT order_id, clinic, promised, cartons, arrived
FROM service WHERE status='Open' ORDER BY promised, order_id;

SELECT clinic, due, on_time, overdue, mean_cycle_days, freight_per_closed_usd
FROM clinics ORDER BY overdue DESC, freight_per_closed_usd DESC;
```

## Recover the shipment and compare the logger

```sql
SELECT * FROM events WHERE serial='S-1001B-01' ORDER BY step;
SELECT shipment, samples, min_c, max_c, cold_status FROM legs
WHERE delivered IS NOT NULL AND cold_status IN ('Excursion','Missing');
```

## Which days support the expiry estimate?

```sql
SELECT * FROM pace;
SELECT lot, expiry, days_left, on_hand FROM stock WHERE sku='AX' ORDER BY expiry;
SELECT day, used, available FROM usage CROSS JOIN snapshot
WHERE sku='AX' AND day BETWEEN date(as_of,'-27 days') AND as_of
ORDER BY day;
```
