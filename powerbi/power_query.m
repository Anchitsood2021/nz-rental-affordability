// DimMonth
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_month.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_month"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"month_key", Int64.Type}, {"date", type date}, {"year_month", type text}, {"year", Int64.Type}, {"month_number", Int64.Type}, {"quarter", Int64.Type}, {"quarter_key", Int64.Type}, {"nz_fiscal_year_end", Int64.Type}}, "en-NZ")
in
    Typed

// DimRegion
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_region.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_region"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"region_key", Int64.Type}, {"region_name", type text}, {"map_code", type text}, {"scope", type text}}, "en-NZ")
in
    Typed

// FactRent
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_rent.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_rent"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"month_key", Int64.Type}, {"region_key", Int64.Type}, {"lodged_bonds", Int64.Type}, {"active_bonds", Int64.Type}, {"closed_bonds", Int64.Type}, {"median_rent", Int64.Type}, {"geometric_rent", Int64.Type}, {"upper_quartile", Int64.Type}, {"lower_quartile", Int64.Type}, {"log_std_dev", type number}, {"prior_year_rent", type number}, {"rent_yoy", type number}}, "en-NZ")
in
    Typed

// DimTa
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_ta.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_ta"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"ta_key", Int64.Type}, {"ta_name", type text}}, "en-NZ")
in
    Typed

// FactTa
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_ta.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_ta"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"month_key", Int64.Type}, {"ta_key", Int64.Type}, {"lodged_bonds", Int64.Type}, {"active_bonds", Int64.Type}, {"closed_bonds", Int64.Type}, {"median_rent", Int64.Type}, {"geometric_rent", Int64.Type}, {"upper_quartile", Int64.Type}, {"lower_quartile", Int64.Type}, {"log_std_dev", type number}, {"prior_year_rent", type number}, {"rent_yoy", type number}}, "en-NZ")
in
    Typed

// DimQuarter
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_quarter.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_quarter"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"quarter_key", Int64.Type}, {"cpi_index", type number}}, "en-NZ")
in
    Typed

// FactRealRent
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_real_rent.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_real_rent"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"month_key", Int64.Type}, {"region_key", Int64.Type}, {"quarter_key", Int64.Type}, {"real_rent_sep2026", type number}, {"real_rent_yoy", type number}}, "en-NZ")
in
    Typed

// DimDwelling
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_dwelling.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_dwelling"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"cell_key", type text}, {"dwelling_type", type text}, {"bedrooms", type text}}, "en-NZ")
in
    Typed

// FactDwelling
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_dwelling.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_dwelling"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"month_key", Int64.Type}, {"cell_key", type text}, {"lodged_bonds", Int64.Type}, {"active_bonds", Int64.Type}, {"closed_bonds", Int64.Type}, {"median_rent", type number}, {"geometric_rent", type number}, {"upper_quartile", type number}, {"lower_quartile", type number}, {"log_std_dev", type number}, {"suppressed_rent", Int64.Type}}, "en-NZ")
in
    Typed

// DimIncomeGeo
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_income_geo.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_income_geo"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"income_geo", type text}, {"income_geo_name", type text}, {"matched_region_key", type number}}, "en-NZ")
in
    Typed

// FactIncome
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_income.csv"), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_income"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"year", Int64.Type}, {"income_geo", type text}, {"median_gross_income", type number}, {"source_lower_bound", type number}, {"source_upper_bound", type number}, {"status", type text}}, "en-NZ")
in
    Typed

// FactAffordability
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_affordability.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_affordability"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"year", Int64.Type}, {"income_geo", type text}, {"geometric_rent", type number}, {"median_gross_income", type number}, {"indicative_ratio", type number}, {"unmatched_group", Int64.Type}, {"status", type text}}, "en-NZ")
in
    Typed

// FactHousingCost
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_housing_cost.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_housing_cost"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"year", Int64.Type}, {"income_geo", type text}, {"housing_cost_ratio", type number}, {"source_flag", type text}}, "en-NZ")
in
    Typed

// FactBurden
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/fact_burden.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="fact_burden"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"year", Int64.Type}, {"nonowner_ge30_share", type number}}, "en-NZ")
in
    Typed

// DimYear
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/dim_year.csv"), [Delimiter=",", Columns=1, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="dim_year"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"year", Int64.Type}}, "en-NZ")
in
    Typed

// SecurityUserRegion
let
    Csv = () => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/security_user_region.csv"), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Source = if DataBackend = "SQLServer" then Sql.Database(SqlServer, SqlDatabase){[Schema="dbo", Item="security_user_region"]}[Data] else Csv(),
    Nulls = Table.ReplaceValue(Source, "", null, Replacer.ReplaceValue, Table.ColumnNames(Source)),
    Typed = Table.TransformColumnTypes(Nulls, {{"user_upn", type text}, {"region_key", Int64.Type}}, "en-NZ")
in
    Typed
