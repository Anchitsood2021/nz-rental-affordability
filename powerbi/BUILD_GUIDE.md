# Open and verify the native report

The supplied PBIP contains a TMSL semantic model and an enhanced PBIR report with six pages, including two hidden context pages. It has not been opened or operated by this build. **USER-VERIFIED / PENDING** checks in USER_VERIFICATION.csv require your observation. Static schema validation is useful but does not prove native rendering or DAX behaviour.

## First opening

1. Close any older Project 2 report. Run `python run_pipeline.py` from this repository so the DataFolder parameter points to your copy.
2. Open `powerbi/NZRental.pbip` yourself. If Power BI asks to apply changes, apply them; if the tables are empty, use Home → Refresh. CSV sources require no service sign-in.
3. If a semantic-format upgrade is offered, **Don't upgrade** keeps the delivered TMSL format. An upgrade is optional, not the data refresh. Back up the complete project folder before choosing to convert formats later.
4. Expect four visible tabs: Rental overview, Auckland focus, Affordability | 2024, National dwelling mix. Region detail and Rent context are hidden context pages.
5. Clear selections on Rental overview. Expect NZ$571 weekly geometric mean, 2.33% YoY, 12,828 lodged bonds and −1.34% real YoY. If cards use abbreviated units, select the card → Format visual → Callout value/Data label → Display units → None; compare the exact value in the table or DAX query.
6. Open Auckland focus. Expect NZ$619, −0.32%, 4,653 and −3.89%. Complete the remaining checks one at a time using USER_VERIFICATION.csv. `VERIFY.dax` contains query-view checks; run one EVALUATE block at a time.

## Pages and analytical behaviour

Rental overview defaults to the published New Zealand aggregate when no region is filtered. Choosing one region changes the result. Explicitly selecting multiple regions returns blank aggregate rent measures; their individual rows remain valid. The date slicer selects a window; cards use its latest available month. Real measures use its latest available quarter-end observation. They can be blank if the selection contains no quarter-end month.

Auckland focus has a fixed region_key=2 page filter. The trend field parameter switches geometric mean and median. The headline remains geometric mean. The report-page tooltip explicitly shows geometric mean and lodged bonds regardless of the trend metric; use Show as a table to inspect the selected metric's exact point value.

Affordability | 2024 has an explicit year=2024 filter and separate income-geography slicer. Default NZ indicative ratio is 28.45%; Auckland 27.00%. Combined income groups return blank benchmark ratios while retaining available source survey statistics. The national 46.3% threshold share remains national when a region is selected. The model retains 2025 context but the main measures exclude it.

National dwelling mix requires a single published cell. Choose **House | 3** for Q3 2026 rent **NZ$640/week**. No cell or multiple cells produce blank. ALL margins and detailed categories overlap; never sum them. Quarter values cover the whole quarter, unlike the separate real-rent table's quarter-end month values.

## Map, drill-through, tooltips and bookmarks

The shape map has a bundled TopoJSON. If your Desktop version requires manual import: select the map → Format visual → Map settings → Custom map → Add a map type → select `nz_regions_2023.topojson`. Use `DimRegion[map_code]` as Location/key and `[Weekly Rent]` as Color saturation/Value. Inspect View map type key: 01–09 and 12–18 are the 16 regions. Leading zeros must remain text. No national or code-99 shape belongs in this map. Auckland/02 = NZ$619; Canterbury/13 = NZ$536. The supplied static reference figure is independently generated, not a Desktop screenshot. Microsoft documents custom imports at https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-shape-map.

Right-click Auckland in the regional table → Drill through → Region detail. Expect Auckland context and NZ$619. The trend tooltip is bound to Rent context; if necessary reattach it under Format → General → Tooltips → Report page. Navigate with View → Bookmarks → NationalOverview or IncomeContext. These bookmarks deliberately preserve filters; they are navigation, not reset actions.

## Security demonstration

Modeling → View as → RegionalRentAnalyst → Other user:

- `auckland.analyst@example.invalid`: Auckland regional rents only, 93 rows, latest NZ$619.
- `national.analyst@example.invalid`: all 17 rental geographies, 1,581 rows.
- `unknown@example.invalid`: no permitted rental rows; blank rent cards.

The teaching role explicitly denies unrelated TA, dwelling and income facts for all these identities. It is a regional-rent role, not a complete organisational entitlement model. Stop View as before baseline checks. Service role assignment, tenant policies and workspace behaviour are not deployed or verified by this project; public-data demo RLS does not substitute for production security review.

## Save, portability and editing

After verification save, close and reopen. Expect the same pages and values. Keep the `.pbip`, `.Report` and `.SemanticModel` paths together. `.pbi` caches/local settings are excluded from distribution. Normal pipeline reruns preserve report edits and update DataFolder. To intentionally regenerate authored report JSON from source, back up user edits and call `build_powerbi(..., rebuild=True)` in a controlled development step; this is not needed for ordinary refresh.

Do not put wrapper version 4.0 into `definition/version.json`; the delivered report-definition version is 2.0.0. A schema-valid version string alone does not guarantee compatibility. Log failures with page name, visual name, exact filter context, error text and observed value. Do not change reference values solely to match unexplained UI results.

## Build it manually as a learning exercise

In a new blank report, import each processed CSV using the supplied M expressions. Add relationships from MODEL.md, set all fact metrics to Do not summarise, create the explicit measures in measures.dax, and keep DimMonth at monthly grain. Apply theme.json. Lay out pages using wireframes.json. Add the region/date slicers, four cards, trend and exact-value table, then the custom shape map. Add the income and national dwelling pages with their distinct dimensions. Create the field parameter, drill-through page, tooltip page, navigation bookmarks and role as described above. Compare every result to EXPECTED_VALUES.md before treating the manual recreation as accepted.
