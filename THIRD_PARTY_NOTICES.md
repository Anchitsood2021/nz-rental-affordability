# Third-party notices

Project code is MIT licensed. That licence does not replace the terms of the supplied public data, schemas or software dependencies.

| Material | Attribution and licence | Source |
|---|---|---|
| Rental bond regional, TA and detailed releases | Ministry of Business, Innovation and Employment / Tenancy Services. CC BY 3.0 NZ. | https://www.tenancy.govt.nz/about-tenancy-services/data-and-statistics/rental-bond-data/ |
| CPI and household income/housing-cost tables | Stats NZ. CC BY 4.0 under its published copyright policy. | https://www.stats.govt.nz/about-us/copyright/ |
| Regional Council 2023 generalised geometry | Stats NZ. CC BY 4.0. | https://datafinder.stats.govt.nz/layer/111182-regional-council-2023-generalised/ |
| Vendored PBIR validation schemas | Microsoft. MIT; full notice retained in tests/schemas/MICROSOFT_LICENSE.txt. | https://github.com/microsoft/json-schemas |

Exact payload URLs, retrieved date, byte lengths and SHA-256 digests are in config/sources.json. The snapshot preserves provider files; processed CSVs and figures transform, filter and combine them as described in METHODOLOGY.md. GeoJSON is reprojected/generalised by the official query endpoint; the project converts rings to TopoJSON and excludes code 99. Display names retain macrons. These transformations do not imply provider endorsement.

Derived outputs should attribute MBIE / Tenancy Services and Stats NZ, identify the source vintage and state the transformations. The source-specific licence applies to its material. Dependency licence notices remain with the installed packages; dependency binaries are not included in the repository ZIP. The optional workbook-authoring script uses the supplied Codex bundled spreadsheet library, which is not redistributed by this repository.
