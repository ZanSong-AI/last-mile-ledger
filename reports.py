"""Reusable client, procurement and donor views. Values come from the ledger."""
from ledger import expiry, select, kpis, OUT


def write(db):
    k = kpis(db)
    clients = select(db, 'SELECT * FROM clinics ORDER BY clinic')
    oldest = select(db, "SELECT * FROM service WHERE status='Open' ORDER BY promised LIMIT 1")
    exceptions = select(db, """SELECT order_id,shipment,cold_status,samples FROM legs
          WHERE delivered IS NOT NULL AND cold_status IN ('Missing','Excursion') ORDER BY cold_status,shipment""")
    lots = sorted(expiry(db), key=lambda x: -x['at_risk'])
    rows=['# Client service review','',
          'November 2026 promises · all clinics · illustrative','',
          '| Clinic | Met in full | Open | Late | On time | Mean days closed | Freight / closed |',
          '|---|---:|---:|---:|---:|---:|---:|']
    for r in clients:
        rows.append(f"| {r['clinic']} | {r['on_time']}/{r['due']} | {r['overdue']} | {r['late']} | {r['otd_pct']}% | {r['mean_cycle_days']} | ${r['freight_per_closed_usd']:.2f} |")
    if oldest:
        a=oldest[0]
        rows.extend(['',f"**First follow-up.** Verify receipt of {a['order_id']} with {a['clinic']}. Promised {a['promised']}. An open order may reflect missing proof of delivery.",''])
    rows.extend(['## Temperature review','','Quality team to inspect each trace against its specific handling rules. A missing log requires evidence.','',
                 '| Order | Shipment | Review | Samples |','|---|---|---|---:|'])
    rows.extend(f"| {r['order_id']} | {r['shipment']} | {r['cold_status']} | {r['samples']}/4 |" for r in exceptions)
    (OUT/'client.md').write_text('\n'.join(rows)+'\n')
    rows=['# Procurement review','','30 November 2026 · illustrative cartons · hub snapshot','',
          'Verify destination use, transfer lead times and receiving restrictions before escalating a purchase or transfer. Expiry estimates exclude pipeline receipts and transit time.','',
          '| Lot | Days to expiry | On hand | Projected use | Review quantity | Usable days / 28 |',
          '|---|---:|---:|---:|---:|---:|']
    rows.extend(f"| {r['lot']} | {r['days_left']} | {r['on_hand']} | {r['projected_use']} | {r['at_risk']} | {r['usable']}/28 |" for r in lots)
    rows.extend(['','## Sensitivity','','| Use vs baseline | Cartons at risk |','|---|---:|'])
    for m in (0.8,1.0,1.2):
        rows.append(f"| {m:.0%} | {sum(r['at_risk'] for r in expiry(db,m)):,} |")
    (OUT/'procurement.md').write_text('\n'.join(rows)+'\n')
    (OUT/'donor.md').write_text(f"""# Program delivery note

November 2026 · four illustrative clinics · no patient data

**Service.** {k['on_time']} of {k['due']} orders due arrived in full on time. {k['closed']-k['on_time']} closed late and {k['open']} still need confirmation. Completed orders took {k['cycle']} days on average and cost USD {k['freight']} each in freight. Open orders are excluded from these last two averages.

**Data completeness.** {k['known']} of {k['cold']} monitored deliveries could be classified. Of those, {k['within']} stayed in the synthetic monitoring band. The quality team should review the {k['known']-k['within']} exceptions and recover the {k['cold']-k['known']} incomplete traces.

**Exposure.** At the modeled use rate, {k['risk']} of {k['stock']:,} hub cartons could remain unused by expiry. This is a planning scenario. It does not establish waste, product safety, treatment access or clinical outcomes.

[Definitions and limitations](../docs/definitions.md)
""")
