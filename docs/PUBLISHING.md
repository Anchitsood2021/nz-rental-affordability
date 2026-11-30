# Publish and present the reviewed portfolio

This publication copy targets the public Anchitsood2021/nz-rental-affordability repository. The commands below document the workflow; no social posts or messages are sent.

## Suggested repository

Name: `nz-rental-affordability`. Description: `Reproducible NZ rental-market analysis with Python, T-SQL, DuckDB and Power BI; Auckland focus and explicit uncertainty.` Topics: `new-zealand`, `auckland`, `data-analysis`, `power-bi`, `sql-server`, `duckdb`, `python`, `housing`, `public-data`, `portfolio`.

From the project folder, initialise only if it is not already a Git repository:

```powershell
git init -b main
git status --short
git add README.md LICENSE THIRD_PARTY_NOTICES.md .gitignore .env.example requirements.txt pyproject.toml run_pipeline.py config src sql tests notebooks scripts docs powerbi reports data/sample data/source_snapshot.zip .github outputs/project2/Project_2_Interview_Bank.xlsx outputs/project2/Project_2_Interview_Guide.pdf outputs/project2/Project_2_Stakeholder_Brief.pdf
git diff --cached --stat
git commit -m "Build verified NZ rental affordability portfolio baseline"
```

Create an empty repository in GitHub yourself, then:

```powershell
git remote add origin https://github.com/Anchitsood2021/nz-rental-affordability.git
git push -u origin main
```

Alternatively, after installing/signing into GitHub CLI, `gh repo create nz-rental-affordability --public --source . --remote origin --push` creates and publishes it. Do this only after review. Add topics with `gh repo edit --add-topic new-zealand,auckland,data-analysis,power-bi,sql-server,duckdb,python,housing,public-data,portfolio`. Do not publish local .venv, node_modules, raw extraction, .pbi caches, logs, credentials or unrelated project files.

The curated source snapshot is redistributable under its source licences with attribution; it is distinct from the ignored raw extraction. Generated processed data is reproduced by the pipeline. Attach the reviewed full ZIP/checksum as a GitHub release asset if desired, rather than committing nested release ZIPs.

After native verification, a second truthful commit could be `Record observed Power BI acceptance evidence`. Later source changes should be separate commits naming the vintage and KPI changes. Do not fabricate a long historical commit sequence or backdate work.

## CV bullets (use only after you understand the work)

- Built an AI-assisted, reproducible NZ rental-market portfolio using seven pinned public-source payloads, Python, T-SQL, DuckDB and a six-page Power BI project.
- Reconciled 1,581 regional month records, 31 rent-income benchmark rows and 527 quarterly real-rent rows between Python and SQL, preserving suppression and unmatched geographies.
- Designed 16 analytic tables with explicit grains, source attribution and a regional RLS learning example; supplied exact native Power BI acceptance checks.
- Analysed Auckland–Canterbury relative rent growth with HAC uncertainty and communicated a non-causal, decision-focused brief distinguishing rent levels, inflation and household affordability measures.

Do not claim completed native acceptance until you run it. Do not add employer savings, policy outcomes or production deployments that did not happen.

## LinkedIn draft

I have built a New Zealand rental-market and housing-affordability portfolio with an Auckland focus, using official MBIE and Stats NZ releases.

One useful lesson: a rent-income benchmark is not a household hardship rate. I kept monthly rents, quarterly CPI and annual survey statistics at their proper grains, preserved grouped geographies and checked Python results against SQL.

For September 2026, Auckland's published new-tenancy geometric-mean weekly rent was NZ$619. The analysis separates nominal and real changes and reports uncertainty instead of claiming a policy effect.

The repository includes a native Power BI project, reproducible pipeline, source licences, validation evidence and a study guide. Built with AI assistance; I am working through the native report checks and explaining each technical decision myself.

[Add your reviewed repository URL and your own verified screenshot.] #DataAnalytics #PowerBI #SQL #Python #NewZealand
