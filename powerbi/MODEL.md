# Semantic model

Arrows indicate dimension-to-fact filtering. All relationships are many-to-one from fact to dimension, single direction. Income geography and rental region are deliberately separate.

```mermaid
flowchart LR
    DimMonth -->|month_key| FactRent
    DimMonth -->|month_key| FactTa
    DimMonth -->|month_key| FactRealRent
    DimMonth -->|month_key| FactDwelling
    DimRegion -->|region_key| FactRent
    DimRegion -->|region_key| FactRealRent
    DimQuarter -->|quarter_key| FactRealRent
    DimTa -->|ta_key| FactTa
    DimDwelling -->|cell_key| FactDwelling
    DimIncomeGeo -->|income_geo| FactIncome
    DimIncomeGeo -->|income_geo| FactAffordability
    DimIncomeGeo -->|income_geo| FactHousingCost
    DimYear -->|year| FactIncome
    DimYear -->|year| FactAffordability
    DimYear -->|year| FactHousingCost
    DimYear -->|year| FactBurden
```

SecurityUserRegion is disconnected and used in the role expression. RentMetric is a disconnected field parameter. DimMonth is monthly, not a marked daily date table.
