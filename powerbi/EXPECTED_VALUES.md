# Independent Power BI reference values

Baseline retrieved 30/11/2026. Values below are computed by Python and reconciled in SQL. They are not native DAX execution results.

## Imported row counts

| Table | Rows |
|---|---:|
| DimMonth | 93 |
| DimRegion | 17 |
| FactRent | 1,581 |
| DimTa | 66 |
| FactTa | 6,053 |
| DimQuarter | 31 |
| FactRealRent | 527 |
| DimDwelling | 58 |
| FactDwelling | 1,110 |
| DimIncomeGeo | 13 |
| FactIncome | 31 |
| FactAffordability | 31 |
| FactHousingCost | 78 |
| FactBurden | 6 |
| DimYear | 7 |
| SecurityUserRegion | 18 |

## September 2026 regional values

| Region | Geometric mean NZD/week | Median NZD/week | YoY | Lodged bonds |
|---|---:|---:|---:|---:|
| New Zealand | 571.00 | 599.00 | 2.33% | 12,828 |
| Northland | 537.00 | 580.00 | 5.09% | 303 |
| Auckland | 619.00 | 640.00 | -0.32% | 4,653 |
| Waikato | 540.00 | 580.00 | 2.86% | 1,071 |
| Bay of Plenty | 621.00 | 648.00 | 7.25% | 633 |
| Gisborne | 578.00 | 600.00 | -3.18% | 78 |
| Hawke's Bay | 590.00 | 600.00 | 6.88% | 267 |
| Taranaki | 548.00 | 570.00 | 2.81% | 225 |
| Manawatū–Whanganui | 503.00 | 520.00 | 4.36% | 558 |
| Wellington | 539.00 | 580.00 | 0.56% | 1,254 |
| West Coast | 369.00 | 430.00 | -5.87% | 27 |
| Canterbury | 536.00 | 560.00 | 3.88% | 1,425 |
| Otago | 572.00 | 580.00 | 7.32% | 468 |
| Southland | 477.00 | 500.00 | 14.66% | 165 |
| Tasman | 552.00 | 580.00 | 0.73% | 75 |
| Nelson | 506.00 | 550.00 | 4.76% | 147 |
| Marlborough | 563.00 | 595.00 | 11.93% | 72 |

## 2024 income comparison

| Income geography | Median annual gross income NZD | June rent NZD/week | Indicative ratio |
|---|---:|---:|---:|
| Northland | 81,004 | 522.00 | 33.51% |
| Auckland | 122,867 | 638.00 | 27.00% |
| Waikato | 91,893 | 507.00 | 28.69% |
| Bay of Plenty | 90,413 | 604.00 | 34.74% |
| Gisborne / Hawke's Bay | 94,931 | BLANK | BLANK |
| Taranaki | 93,562 | 538.00 | 29.90% |
| Manawatū–Whanganui | 85,006 | 489.00 | 29.91% |
| Wellington | 120,017 | 566.00 | 24.52% |
| Tasman / Nelson / Marlborough / West Coast | 85,095 | BLANK | BLANK |
| Canterbury | 100,586 | 501.00 | 25.90% |
| Otago | 98,116 | 539.00 | 28.57% |
| Southland | 84,869 | 393.00 | 24.08% |
| New Zealand | 103,995 | 569.00 | 28.45% |

Official national average housing-cost / average disposable-income ratio: **22.4%**. National non-owner share spending at least 30%: **46.3%**. These are different statistics.

All native checks are in USER_VERIFICATION.csv. USER-VERIFIED is the execution responsibility; PENDING/PASS/FAIL is the result. Do not mark PENDING as PASS without observed evidence.
