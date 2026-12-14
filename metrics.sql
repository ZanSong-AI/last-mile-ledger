-- Roll up the logger first. Incomplete traces stay unknown, even without a breach.
CREATE VIEW legs AS
WITH packages AS (
 SELECT shipment, count(*) AS shipped_qty FROM cartons WHERE shipment IS NOT NULL GROUP BY shipment
), logger AS (
 SELECT shipment, count(*) AS samples, min(celsius) AS min_c, max(celsius) AS max_c
 FROM readings GROUP BY shipment
)
SELECT s.*, o.clinic, o.sku, p.product, k.shipped_qty, coalesce(l.samples,0) AS samples,
       l.min_c, l.max_c,
       CASE WHEN p.low_c IS NULL THEN 'Ambient'
            WHEN l.min_c<p.low_c OR l.max_c>p.high_c THEN 'Excursion'
            WHEN coalesce(l.samples,0)<>4 THEN 'Missing'
            ELSE 'Within band' END AS cold_status
FROM shipments s JOIN orders o USING(order_id) JOIN products p USING(sku)
JOIN packages k USING(shipment) LEFT JOIN logger l USING(shipment);

-- Performance cohort: every order promised by the cut-off. Overdue open orders count.
CREATE VIEW service AS
WITH rollup AS (
 SELECT o.*, coalesce(sum(CASE WHEN l.delivered<=x.as_of THEN l.shipped_qty END),0) AS arrived,
        max(CASE WHEN l.delivered<=x.as_of THEN l.delivered END) AS latest,
        coalesce(sum(l.cost_cents),0) AS freight_cents, count(l.shipment) AS legs
 FROM orders o CROSS JOIN snapshot x LEFT JOIN legs l USING(order_id)
 WHERE o.promised<=x.as_of GROUP BY o.order_id
)
SELECT r.*, CASE WHEN arrived<cartons THEN 'Open'
                 WHEN latest>promised THEN 'Late' ELSE 'On time' END AS status,
       CASE WHEN arrived=cartons THEN CAST(julianday(latest)-julianday(ordered) AS INTEGER) END AS cycle_days
FROM rollup r;

CREATE VIEW clinics AS
SELECT clinic, count(*) AS due, sum(status='On time') AS on_time, sum(status='Open') AS overdue,
       sum(status='Late') AS late, round(100.0*sum(status='On time')/count(*),1) AS otd_pct,
       sum(cartons) AS requested, sum(arrived) AS delivered,
       round(avg(cycle_days),1) AS mean_cycle_days,
       round(avg(CASE WHEN status!='Open' THEN freight_cents END)/100,2) AS freight_per_closed_usd
FROM service GROUP BY clinic;

CREATE VIEW stock AS
SELECT l.sku, l.lot, l.expiry, CAST(julianday(l.expiry)-julianday(x.as_of) AS INTEGER) AS days_left,
       count(*) AS on_hand
FROM cartons c JOIN lots l USING(lot) CROSS JOIN snapshot x LEFT JOIN shipments s USING(shipment)
WHERE c.received<=x.as_of AND (s.shipped IS NULL OR s.shipped>x.as_of)
GROUP BY l.lot;

-- Use a 28-day network consumption proxy. Missing and stockout days stay visible.
CREATE VIEW pace AS
SELECT p.sku, count(u.used) AS observed,
       count(CASE WHEN u.available=1 THEN u.used END) AS usable,
       avg(CASE WHEN u.available=1 THEN u.used END) AS per_day
FROM products p CROSS JOIN snapshot x LEFT JOIN usage u
  ON u.sku=p.sku AND u.day BETWEEN date(x.as_of,'-27 days') AND x.as_of GROUP BY p.sku;

-- EPCIS-inspired event spine. These are local identifiers, not GS1 identifiers.
CREATE VIEW events AS
SELECT c.serial,c.lot,l.sku,c.received AS event_day,1 AS step,'receiving' AS action,'Central hub' AS location,
       NULL AS shipment FROM cartons c JOIN lots l USING(lot)
UNION ALL
SELECT c.serial,c.lot,l.sku,s.shipped,2,'shipping','Central hub',s.shipment
FROM cartons c JOIN lots l USING(lot) JOIN shipments s USING(shipment)
UNION ALL
SELECT c.serial,c.lot,l.sku,s.delivered,3,'receiving',o.clinic,s.shipment
FROM cartons c JOIN lots l USING(lot) JOIN shipments s USING(shipment) JOIN orders o USING(order_id)
WHERE s.delivered IS NOT NULL;
