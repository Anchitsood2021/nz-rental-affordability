-- Generated schema for the dedicated NZRentalPortfolioP2 database; loader checks ownership first.

CREATE TABLE dbo.[dim_month] ([month_key] bigint NOT NULL,
[date] date NULL,
[year_month] nvarchar(200) NULL,
[year] bigint NULL,
[month_number] bigint NULL,
[quarter] bigint NULL,
[quarter_key] bigint NULL,
[nz_fiscal_year_end] bigint NULL);

ALTER TABLE dbo.[dim_month] ADD CONSTRAINT [PK_dim_month] PRIMARY KEY ([month_key]);

CREATE TABLE dbo.[dim_region] ([region_key] bigint NOT NULL,
[region_name] nvarchar(200) NULL,
[map_code] nvarchar(200) NULL,
[scope] nvarchar(200) NULL);

ALTER TABLE dbo.[dim_region] ADD CONSTRAINT [PK_dim_region] PRIMARY KEY ([region_key]);

CREATE TABLE dbo.[fact_rent] ([month_key] bigint NOT NULL,
[region_key] bigint NOT NULL,
[lodged_bonds] bigint NULL,
[active_bonds] bigint NULL,
[closed_bonds] bigint NULL,
[median_rent] bigint NULL,
[geometric_rent] bigint NULL,
[upper_quartile] bigint NULL,
[lower_quartile] bigint NULL,
[log_std_dev] float NULL,
[prior_year_rent] float NULL,
[rent_yoy] float NULL);

ALTER TABLE dbo.[fact_rent] ADD CONSTRAINT [PK_fact_rent] PRIMARY KEY ([month_key],[region_key]);

CREATE TABLE dbo.[dim_ta] ([ta_key] bigint NOT NULL,
[ta_name] nvarchar(200) NULL);

ALTER TABLE dbo.[dim_ta] ADD CONSTRAINT [PK_dim_ta] PRIMARY KEY ([ta_key]);

CREATE TABLE dbo.[fact_ta] ([month_key] bigint NOT NULL,
[ta_key] bigint NOT NULL,
[lodged_bonds] bigint NULL,
[active_bonds] bigint NULL,
[closed_bonds] bigint NULL,
[median_rent] bigint NULL,
[geometric_rent] bigint NULL,
[upper_quartile] bigint NULL,
[lower_quartile] bigint NULL,
[log_std_dev] float NULL,
[prior_year_rent] float NULL,
[rent_yoy] float NULL);

ALTER TABLE dbo.[fact_ta] ADD CONSTRAINT [PK_fact_ta] PRIMARY KEY ([month_key],[ta_key]);

CREATE TABLE dbo.[dim_quarter] ([quarter_key] bigint NOT NULL,
[cpi_index] float NULL);

ALTER TABLE dbo.[dim_quarter] ADD CONSTRAINT [PK_dim_quarter] PRIMARY KEY ([quarter_key]);

CREATE TABLE dbo.[fact_real_rent] ([month_key] bigint NOT NULL,
[region_key] bigint NOT NULL,
[quarter_key] bigint NULL,
[real_rent_sep2026] float NULL,
[real_rent_yoy] float NULL);

ALTER TABLE dbo.[fact_real_rent] ADD CONSTRAINT [PK_fact_real_rent] PRIMARY KEY ([month_key],[region_key]);

CREATE TABLE dbo.[dim_dwelling] ([cell_key] nvarchar(200) NOT NULL,
[dwelling_type] nvarchar(200) NULL,
[bedrooms] nvarchar(200) NULL);

ALTER TABLE dbo.[dim_dwelling] ADD CONSTRAINT [PK_dim_dwelling] PRIMARY KEY ([cell_key]);

CREATE TABLE dbo.[fact_dwelling] ([month_key] bigint NOT NULL,
[cell_key] nvarchar(200) NOT NULL,
[lodged_bonds] bigint NULL,
[active_bonds] bigint NULL,
[closed_bonds] bigint NULL,
[median_rent] float NULL,
[geometric_rent] float NULL,
[upper_quartile] float NULL,
[lower_quartile] float NULL,
[log_std_dev] float NULL,
[suppressed_rent] bigint NULL);

ALTER TABLE dbo.[fact_dwelling] ADD CONSTRAINT [PK_fact_dwelling] PRIMARY KEY ([month_key],[cell_key]);

CREATE TABLE dbo.[dim_income_geo] ([income_geo] nvarchar(200) NOT NULL,
[income_geo_name] nvarchar(200) NULL,
[matched_region_key] float NULL);

ALTER TABLE dbo.[dim_income_geo] ADD CONSTRAINT [PK_dim_income_geo] PRIMARY KEY ([income_geo]);

CREATE TABLE dbo.[fact_income] ([year] bigint NOT NULL,
[income_geo] nvarchar(200) NOT NULL,
[median_gross_income] float NULL,
[source_lower_bound] float NULL,
[source_upper_bound] float NULL,
[status] nvarchar(200) NULL);

ALTER TABLE dbo.[fact_income] ADD CONSTRAINT [PK_fact_income] PRIMARY KEY ([year],[income_geo]);

CREATE TABLE dbo.[fact_affordability] ([year] bigint NOT NULL,
[income_geo] nvarchar(200) NOT NULL,
[geometric_rent] float NULL,
[median_gross_income] float NULL,
[indicative_ratio] float NULL,
[unmatched_group] bigint NULL,
[status] nvarchar(200) NULL);

ALTER TABLE dbo.[fact_affordability] ADD CONSTRAINT [PK_fact_affordability] PRIMARY KEY ([year],[income_geo]);

CREATE TABLE dbo.[fact_housing_cost] ([year] bigint NOT NULL,
[income_geo] nvarchar(200) NOT NULL,
[housing_cost_ratio] float NULL,
[source_flag] nvarchar(200) NULL);

ALTER TABLE dbo.[fact_housing_cost] ADD CONSTRAINT [PK_fact_housing_cost] PRIMARY KEY ([year],[income_geo]);

CREATE TABLE dbo.[fact_burden] ([year] bigint NOT NULL,
[nonowner_ge30_share] float NULL);

ALTER TABLE dbo.[fact_burden] ADD CONSTRAINT [PK_fact_burden] PRIMARY KEY ([year]);

CREATE TABLE dbo.[dim_year] ([year] bigint NOT NULL);

ALTER TABLE dbo.[dim_year] ADD CONSTRAINT [PK_dim_year] PRIMARY KEY ([year]);

CREATE TABLE dbo.[security_user_region] ([user_upn] nvarchar(200) NOT NULL,
[region_key] bigint NOT NULL);

ALTER TABLE dbo.[security_user_region] ADD CONSTRAINT [PK_security_user_region] PRIMARY KEY ([user_upn],[region_key]);

CREATE TABLE dbo.[stg_rent_region] ([Time Frame] nvarchar(200) NULL,
[Location Id] nvarchar(200) NULL,
[Location] nvarchar(200) NULL,
[Lodged Bonds] nvarchar(200) NULL,
[Active Bonds] nvarchar(200) NULL,
[Closed Bonds] nvarchar(200) NULL,
[Median Rent] nvarchar(200) NULL,
[Geometric Mean Rent] nvarchar(200) NULL,
[Upper Quartile Rent] nvarchar(200) NULL,
[Lower Quartile Rent] nvarchar(200) NULL,
[Log Std Dev Weekly Rent] nvarchar(200) NULL);

ALTER TABLE dbo.[fact_rent] ADD CONSTRAINT [FK_fact_rent_month_key] FOREIGN KEY ([month_key]) REFERENCES dbo.[dim_month] ([month_key]);

ALTER TABLE dbo.[fact_ta] ADD CONSTRAINT [FK_fact_ta_month_key] FOREIGN KEY ([month_key]) REFERENCES dbo.[dim_month] ([month_key]);

ALTER TABLE dbo.[fact_real_rent] ADD CONSTRAINT [FK_fact_real_rent_month_key] FOREIGN KEY ([month_key]) REFERENCES dbo.[dim_month] ([month_key]);

ALTER TABLE dbo.[fact_dwelling] ADD CONSTRAINT [FK_fact_dwelling_month_key] FOREIGN KEY ([month_key]) REFERENCES dbo.[dim_month] ([month_key]);

ALTER TABLE dbo.[fact_rent] ADD CONSTRAINT [FK_fact_rent_region_key] FOREIGN KEY ([region_key]) REFERENCES dbo.[dim_region] ([region_key]);

ALTER TABLE dbo.[fact_real_rent] ADD CONSTRAINT [FK_fact_real_rent_region_key] FOREIGN KEY ([region_key]) REFERENCES dbo.[dim_region] ([region_key]);

ALTER TABLE dbo.[fact_real_rent] ADD CONSTRAINT [FK_fact_real_rent_quarter_key] FOREIGN KEY ([quarter_key]) REFERENCES dbo.[dim_quarter] ([quarter_key]);

ALTER TABLE dbo.[fact_ta] ADD CONSTRAINT [FK_fact_ta_ta_key] FOREIGN KEY ([ta_key]) REFERENCES dbo.[dim_ta] ([ta_key]);

ALTER TABLE dbo.[fact_dwelling] ADD CONSTRAINT [FK_fact_dwelling_cell_key] FOREIGN KEY ([cell_key]) REFERENCES dbo.[dim_dwelling] ([cell_key]);

ALTER TABLE dbo.[fact_income] ADD CONSTRAINT [FK_fact_income_income_geo] FOREIGN KEY ([income_geo]) REFERENCES dbo.[dim_income_geo] ([income_geo]);

ALTER TABLE dbo.[fact_affordability] ADD CONSTRAINT [FK_fact_affordability_income_geo] FOREIGN KEY ([income_geo]) REFERENCES dbo.[dim_income_geo] ([income_geo]);

ALTER TABLE dbo.[fact_housing_cost] ADD CONSTRAINT [FK_fact_housing_cost_income_geo] FOREIGN KEY ([income_geo]) REFERENCES dbo.[dim_income_geo] ([income_geo]);

ALTER TABLE dbo.[fact_income] ADD CONSTRAINT [FK_fact_income_year] FOREIGN KEY ([year]) REFERENCES dbo.[dim_year] ([year]);

ALTER TABLE dbo.[fact_affordability] ADD CONSTRAINT [FK_fact_affordability_year] FOREIGN KEY ([year]) REFERENCES dbo.[dim_year] ([year]);

ALTER TABLE dbo.[fact_housing_cost] ADD CONSTRAINT [FK_fact_housing_cost_year] FOREIGN KEY ([year]) REFERENCES dbo.[dim_year] ([year]);

ALTER TABLE dbo.[fact_burden] ADD CONSTRAINT [FK_fact_burden_year] FOREIGN KEY ([year]) REFERENCES dbo.[dim_year] ([year]);
