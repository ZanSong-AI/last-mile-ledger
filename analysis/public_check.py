"""Cross-check RDT distribution vs tests while retaining imputation markers.
Run separately from the synthetic ledger. Raw workbooks stay outside Git.
"""
import argparse
import hashlib
import re
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'https://cdn.who.int/media/docs/default-source/malaria/world-malaria-reports/wmr2025_annex_'
SOURCES = {'4g': PREFIX+'4g.xlsx?sfvrsn=77f12a71_6', '4j': PREFIX+'4j.xlsx?sfvrsn=d0026327_5'}
GLOBAL_FUND = 'https://archive.theglobalfund.org/media/skedqy4c/archive_bm53-05-procurement-nextgen-market-shaping_update_en.pdf#page=5'


def key(country):
    return re.sub(r'[0-9,]+$', '', country.replace('’', chr(39))).strip().casefold()


def extract(folder):
    g, j = [load_workbook(folder/(k+'.xlsx'), data_only=True, read_only=True) for k in SOURCES]
    # Long_Format omits the § indicator. Use the annotated table as the spine.
    rows = list(g['ANNEX_G'].values)
    if 'RDTs distributed' not in rows[2][7] or not any(
            '§ The number of RDTs tested' in str(r[0]) for r in rows):
        raise ValueError('Check 4G column and proxy definition')
    dist = {}
    for r in rows[3:]:
        if r[0]:
            name = key(r[0])
        if r[1] not in (2022, 2023, 2024):
            continue
        if r[8] not in (None,'§') or (name,r[1]) in dist:
            raise ValueError('Unexpected footnote or duplicate')
        dist[name,r[1]] = (r[7],r[8]=='§')
    tests = {}
    for r in list(j['ANNEX_J'].values)[3:]:
        if r[0]:
            name = key(r[0])
        if str(r[1]).strip() == 'RDT examined':
            for year,n in zip((2022,2023,2024),r[9:12]):
                if (name,year) in tests:
                    raise ValueError('Duplicate test row')
                tests[name,year] = n
    assert tuple(list(j['ANNEX_J'].values)[2][9:12]) == (2022,2023,2024)
    absent = set(dist) - set(tests)
    if absent != {('ethiopia', y) for y in (2022, 2023, 2024)}:
        raise ValueError('Reconcile changes to the set of unmatched countries before using the result')
    return [(name,y,a,tests.get((name,y)),flag) for (name,y),(a,flag) in dist.items()]


def backtest(folder, data):
    """Predict 2024 reported test counts without looking at future observations."""
    book = load_workbook(folder/'4j.xlsx',data_only=True,read_only=True)
    window = list(book['ANNEX_J'].values)
    assert tuple(window[2][8:12]) == (2021,2022,2023,2024)
    cohort = {r[0] for r in data}
    rows = []
    for r in window[3:]:
        if r[0]:
            name = key(r[0])
        if name not in cohort or str(r[1]).strip() != 'RDT examined':
            continue
        if all(isinstance(n,(float,int)) for n in r[8:12]):
            a,b,c,y = r[8:12]
            rows.append((abs(c-y),abs((a+b+c)/3-y),y))
    assert rows and sum(r[2] for r in rows)>0
    return (len(rows), *(100*sum(r[i] for r in rows)/sum(r[2] for r in rows) for i in [0,1]))


def report(folder):
    data = extract(folder)
    n,lag,avg = backtest(folder,data)
    summary = []
    for year in (2022,2023,2024):
        rows = [r for r in data if r[1]==year]
        paired = [r for r in rows if all(isinstance(x,(int,float)) for x in r[2:4])]
        direct = [r for r in paired if not r[4]]
        proxy = sum(r[4] for r in rows)
        exact = sum(r[2]==r[3] for r in paired)
        kept = sum(r[2]==r[3] for r in direct)
        summary.append(f'| {year} | {len(rows)} | {proxy} | {len(rows)-len(paired)} | {exact}/{len(paired)} | {kept}/{len(direct)} |')
    count = sum(r[4] for r in data)
    # Separate procurement lens. Two published, rounded values, same page and currency.
    rdt_millions, total_millions = 224.1, 1780
    hashes = '\n'.join(f'- [{k.upper()}]({url}) · SHA-256 `{hashlib.sha256((folder/(k+".xlsx")).read_bytes()).hexdigest()}`' for k,url in SOURCES.items())
    result = f"""# When equal counts are a warning

**{count} of {len(data)} country/area-years** carry a distribution proxy flag. A match can be built into the source. Never use these matches as independent validation of demand or a model's accuracy.

The [WHO World malaria report 2025 annexes](https://www.who.int/publications/m/item/annexes-world-malaria-report-2025) report rapid diagnostic tests (RDTs) distributed in 4G and examinations in 4J. When distribution is missing, 4G sometimes substitutes tests performed (§). A long-format import would lose that flag. This audit reads the annotated worksheet.

| Year | 4G rows | Flagged § | Missing one or both | Exact matches / numeric pairs | After excluding § |
|---|---:|---:|---:|---:|---:|
{chr(10).join(summary)}

**What I would do.** Keep a provenance column for observed, proxy and missing values. Review unflagged matches too. Investigate large gaps with the country team before using either series as demand. Tests performed approximate use. Distribution can feed future inventory, while testing can draw on earlier deliveries. Neither series measures unmet demand.

## One-year holdout

For {n} countries/areas on the 4G roster with four numeric years of 4J examinations, predict 2024 using only prior years. The previous year gives **{lag:.1f}% WAPE** and the 2021–23 mean gives **{avg:.1f}% WAPE**. WAPE is the sum of absolute errors divided by total 2024 examinations on the same rows. Large programs carry more weight. This is one retrospective holdout on one report vintage. It measures a proxy for use, without adjusting for stockouts or reporting changes. It cannot set a clinic reorder quantity.

## Procurement is another layer

The [Global Fund's 2024 PPM summary, slide 5]({GLOBAL_FUND}) reports about USD {rdt_millions} million of rapid diagnostic test orders within USD 1.78 billion of approved health-product orders, roughly **{100*rdt_millions/total_millions:.1f}%** using rounded inputs. This category spans programs and includes supply management costs. Dividing that spend by global malaria examinations would mix scopes, dates and products. No country-level unit cost can be inferred here.

## Reproduction

Use the first tab in each workbook, match names after normalizing apostrophes and removing trailing footnote digits and commas, and keep a 4G left join by country/area and year. Ethiopia has no RDT examined row in the 4J table and stays unmatched. Missing or non-numeric pairs never count as zero. Use the fixed 2022–24 window. These national aggregates are separate from the illustrative hub simulation. The downloadable workbooks remain with the publisher.

{hashes}

Source credit: World Health Organization, World malaria report 2025, annexes 4G and 4J. Calculations and interpretation are independent. No endorsement is implied.
"""
    (ROOT/'outputs/public-check.md').write_text(result,encoding='utf-8')
    print(*summary,sep='\n')


if __name__ == '__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--data',type=Path,default=ROOT/'.cache')
    args=cli.parse_args()
    args.data.mkdir(parents=True,exist_ok=True)
    for k,url in SOURCES.items():
        dest=args.data/(k+'.xlsx')
        if not dest.exists():
            import subprocess
            subprocess.run(['curl','-fsSL','--max-time','90',url,'-o',str(dest)],check=True)
    report(args.data)
