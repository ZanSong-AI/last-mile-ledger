-- One hub. Each serial is one carton. Quantities never come from a sensor join.
PRAGMA foreign_keys=ON;
CREATE TABLE snapshot(as_of TEXT PRIMARY KEY);
CREATE TABLE products(sku TEXT PRIMARY KEY, product TEXT NOT NULL, low_c REAL, high_c REAL,
    CHECK ((low_c IS NULL) = (high_c IS NULL)), CHECK (high_c > low_c));
CREATE TABLE lots(lot TEXT PRIMARY KEY, sku TEXT NOT NULL REFERENCES products,
    expiry TEXT NOT NULL);
CREATE TABLE orders(order_id TEXT PRIMARY KEY, clinic TEXT NOT NULL, sku TEXT NOT NULL REFERENCES products,
    ordered TEXT NOT NULL, promised TEXT NOT NULL, cartons INTEGER NOT NULL CHECK(cartons>0),
    CHECK(promised>=ordered));
CREATE TABLE shipments(shipment TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders,
    shipped TEXT NOT NULL, delivered TEXT, cost_cents INTEGER NOT NULL CHECK(cost_cents>=0),
    CHECK(delivered>=shipped));
CREATE TABLE cartons(serial TEXT PRIMARY KEY, lot TEXT NOT NULL REFERENCES lots,
    received TEXT NOT NULL, shipment TEXT REFERENCES shipments);
CREATE TABLE readings(shipment TEXT REFERENCES shipments, sample INTEGER, celsius REAL NOT NULL,
    PRIMARY KEY (shipment,sample));
CREATE TABLE usage(sku TEXT REFERENCES products, day TEXT, used INTEGER CHECK(used>=0),
    available INTEGER NOT NULL CHECK (available IN (0,1)), PRIMARY KEY(sku,day));
CREATE INDEX cartons_shipment ON cartons(shipment);
CREATE INDEX shipments_order ON shipments(order_id);
