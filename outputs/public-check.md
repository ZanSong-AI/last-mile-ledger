# When equal counts are a warning

**53 of 246 country/area-years** carry a distribution proxy flag. A match can be built into the source. Never use these matches as independent validation of demand or a model's accuracy.

The [WHO World malaria report 2025 annexes](https://www.who.int/publications/m/item/annexes-world-malaria-report-2025) report rapid diagnostic tests (RDTs) distributed in 4G and examinations in 4J. When distribution is missing, 4G sometimes substitutes tests performed (§). A long-format import would lose that flag. This audit reads the annotated worksheet.

| Year | 4G rows | Flagged § | Missing one or both | Exact matches / numeric pairs | After excluding § |
|---|---:|---:|---:|---:|---:|
| 2022 | 82 | 18 | 10 | 25/72 | 7/54 |
| 2023 | 82 | 21 | 7 | 25/75 | 4/54 |
| 2024 | 82 | 14 | 5 | 20/77 | 6/63 |

**What I would do.** Keep a provenance column for observed, proxy and missing values. Review unflagged matches too. Investigate large gaps with the country team before using either series as demand. Tests performed approximate use. Distribution can feed future inventory, while testing can draw on earlier deliveries. Neither series measures unmet demand.

## One-year holdout

For 72 countries/areas on the 4G roster with four numeric years of 4J examinations, predict 2024 using only prior years. The previous year gives **12.6% WAPE** and the 2021–23 mean gives **16.4% WAPE**. WAPE is the sum of absolute errors divided by total 2024 examinations on the same rows. Large programs carry more weight. This is one retrospective holdout on one report vintage. It measures a proxy for use, without adjusting for stockouts or reporting changes. It cannot set a clinic reorder quantity.

## Procurement is another layer

The [Global Fund's 2024 PPM summary, slide 5](https://archive.theglobalfund.org/media/skedqy4c/archive_bm53-05-procurement-nextgen-market-shaping_update_en.pdf#page=5) reports about USD 224.1 million of rapid diagnostic test orders within USD 1.78 billion of approved health-product orders, roughly **12.6%** using rounded inputs. This category spans programs and includes supply management costs. Dividing that spend by global malaria examinations would mix scopes, dates and products. No country-level unit cost can be inferred here.

## Reproduction

Use the first tab in each workbook, match names after normalizing apostrophes and removing trailing footnote digits and commas, and keep a 4G left join by country/area and year. Ethiopia has no RDT examined row in the 4J table and stays unmatched. Missing or non-numeric pairs never count as zero. Use the fixed 2022–24 window. These national aggregates are separate from the illustrative hub simulation. The downloadable workbooks remain with the publisher.

- [4G](https://cdn.who.int/media/docs/default-source/malaria/world-malaria-reports/wmr2025_annex_4g.xlsx?sfvrsn=77f12a71_6) · SHA-256 `37957451f8f35bee12ead3163d7c0555f2fe7504d4433ec60f1e179153c9bc39`
- [4J](https://cdn.who.int/media/docs/default-source/malaria/world-malaria-reports/wmr2025_annex_4j.xlsx?sfvrsn=d0026327_5) · SHA-256 `aceab5921db1305013cd12a95e854549b9e151771aa27a00fb3a6bd8552c51d6`

Source credit: World Health Organization, World malaria report 2025, annexes 4G and 4J. Calculations and interpretation are independent. No endorsement is implied.
