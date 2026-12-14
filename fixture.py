"""Deterministic fictitious ledger. All dates are UTC calendar days."""
from datetime import date, timedelta

CUT = date(2026, 11, 30)
SKUS = [
    ("AX", "Assay pack", 3, 7, 5, [172, 99, 140]),
    ("BX", "Buffer kit", 4, 10, 4, [61, 128, 151]),
    ("CX", "Collection kit", None, None, 7, [88, 290, 172]),
    ("DX", "Dressing pack", None, None, 6, [46, 115, 355]),
]
CLINICS = ["Cedar", "Harbor", "Mesa", "Willow"]


def day(offset):
    return (CUT + timedelta(days=offset)).isoformat()


def seed(db):
    put = db.execute
    put("INSERT INTO snapshot VALUES (?)", (day(0),))
    for idx, (sku, name, low, high, base, balances) in enumerate(SKUS):
        put("INSERT INTO products VALUES (?,?,?,?)", (sku, name, low, high))
        for j, expiry in enumerate([14 + idx*2, 45 + idx*3, 103 + idx]):
            lot = f"{sku}-{101+j}"
            put("INSERT INTO lots VALUES (?,?,?)", (lot, sku, day(expiry)))
            for n in range(balances[j]):
                put("INSERT INTO cartons VALUES (?,?,?,NULL)", (f"{lot}-R{n:03}", lot, day(-90+j)))
        for t in range(-83, 1):
            stocked = not (idx == 0 and t in [-22, -21, -20, -19, -18, -17])
            observed = (t + idx*5) % 31 != 0
            used = base + ((t*3+idx) % 5) - 2 if stocked else 0
            put("INSERT INTO usage VALUES (?,?,?,?)", (sku,day(t),used if observed else None,int(stocked)))

    for i in range(1, 97):
        clinic = CLINICS[(i-1) % 4]
        sku, _, low, high, _, _ = SKUS[((i-1)//4) % 4]
        order = f"PO-{1000+i}"
        due = -29 + (i-1)*30//96
        qty = 3 + i % 7
        split = i % 5 == 0 or i == 1
        amounts = [qty-1, 1] if split else [qty]
        put("INSERT INTO orders VALUES (?,?,?,?,?,?)", (order,clinic,sku,day(due-7-i%4),day(due),qty))
        for j, amount in enumerate(amounts):
            leg = f"S-{1000+i}{'AB'[j]}"
            late = i % 9 == 0 or i % 17 == 0 or i == 1 or (clinic=='Mesa' and i%7==0)
            arrival = due + (2 if late and j==len(amounts)-1 else j-1)
            received = None if arrival>0 or (i%23==0 and j==len(amounts)-1) else day(arrival)
            cost = 3100 + (i%4)*1050 + amount*420 + (1600 if low else 0)
            put("INSERT INTO shipments VALUES (?,?,?,?,?)", (leg,order,day(due-4+j),received,cost))
            for n in range(amount):
                lot = f"{sku}-{101+int(n>=5)}"
                put("INSERT INTO cartons VALUES (?,?,?,?)", (f"{leg}-{n+1:02}",lot,day(-90),leg))
            if low is not None:
                samples = 2 if i%13==0 else 4
                for k in range(samples):
                    reading = high+1.2 if k==2 and i%11==0 else (high+low)/2+(k-2)*0.3
                    put("INSERT INTO readings VALUES (?,?,?)", (leg,k,round(reading,1)))
