# Learning notes: three weeks at 20–25 hours per week

## Week 1: follow the evidence

Read README, METHODOLOGY and the source manifest. Trace a September 2026 Auckland source row into FactRent and reproduce 619/621−1. Explain why keep_default_na=False matters, why unknown geography is counted, and why a matched join is not sufficient proof of comparable populations. Run tests, intentionally give numeric() an unknown token in a scratch session, and explain the failure. Complete L01–L05 in the interview bank.

Deliver your own two-minute explanation of every fact's grain and draw the relationships from memory. Be able to explain the 93-month window, 1,581 regional rows, 6,053 sparse TA rows and 1,110 national dwelling cells. Read an actual raw source warning, not just this project's summary.

## Week 2: connect SQL, statistics and Power BI

Run the optional SQL Server loader and inspect primary/foreign keys in the dedicated database. Read all three reconciliation formulas and explain which checks independently parse raw data and which share clean components. Reproduce −3.89% real growth and 27.00% Auckland's 2024 indicative benchmark. Complete L06–L12.

Open the PBIP manually and execute USER_VERIFICATION.csv one check at a time. Learn CALCULATE, SELECTEDVALUE, HASONEVALUE and KEEPFILTERS by predicting the outcome before clicking. Explain why two regions produce a blank card, why real measures only use quarter ends, and why a national survey burden card stays national under a region selection. Check RLS with an unknown identity as well as a permitted identity.

## Week 3: communicate and own the work

Explain the statistical estimand, the 12-lag HAC interval and the six-lag sensitivity without saying that p=0.125 proves equality. Present the one-page brief in five minutes. Have someone ask why the report cannot answer an individual household's affordability question. Rehearse the six cases and three STAR outlines, changing them to reflect what you personally understood and verified.

Review the publishing guide, inspect the ZIP contents and licences, and capture native report screenshots only after the checks pass. Use the workbook as active recall: answer first, reveal the model answer second, run the referenced code third. Add personal notes to a separate copy so regeneration does not erase them.

## Core concepts in plain language

- **Grain:** exactly what one row represents. Wrong grain creates duplicates and misleading totals.
- **Non-additive statistic:** a value such as median rent that cannot be summed into a meaningful total.
- **Geometric mean:** exp(mean(log(value))); distinct from a median and sensitive to composition.
- **Conformed dimension:** a shared definition that filters compatible facts; it does not magically make incompatible populations comparable.
- **HAC:** an uncertainty estimate allowing heteroskedasticity and serial correlation under specified assumptions.
- **Estimand:** the precise quantity a statistical analysis is trying to estimate.
- **Vintage:** the particular publication/revision of a source, separate from its observation period.
- **Suppression:** deliberate non-publication of a cell, which must not be interpreted as zero.
- **PBIP/PBIR:** source-controlled project/report files; syntactic validity does not establish native behaviour.
- **RLS:** filters determining which rows a role may see; measure logic does not replace access control.

## Good follow-up experiments

Use a copy of the project. Compare a later source release and quantify revisions. Validate an official SA2-2019 crosswalk before building Auckland small-area views. Explore within-cell patterns without claiming a full quality adjustment. Test an alternative pre-declared inference window and report all results. Do not remove caveats, impute grouped incomes or tune inference choices merely to produce a preferred story.
