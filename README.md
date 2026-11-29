# Five Stories from Victoria’s 2026 Election

A desktop Streamlit dashboard with Apache ECharts. The five story rows use the
original K-means groups and show 2026 vote shares, swing since 2022 and an
evidence plot informed by geographic validation. Each scatterplot contains all 87
comparison districts. The remaining sections cover the 2010–26 statewide
history, local vote changes, Census trends and matched preference batches.

## Run locally

Use Python 3.12 and run these commands from this directory.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the URL printed by Streamlit. The dashboard runs on the bundled data and
has no live feed or API credential requirements.

## Data

- `data/districts.csv` holds the original five cluster assignments for 87 districts.
- `data/district_results.csv` and `data/candidate_votes.csv` hold Legislative Assembly
  first preferences from 2010, 2014, 2018, 2022 and 2026. The 2026 vote count is
  fixed at about 3:25 pm AEDT on 29 November 2026. The seat view uses ABC safe or
  likely projections from around the same time.
- `data/census.csv` holds estimates from the 2011, 2016 and 2021 ABS Censuses on
  the 2022 electorate map. `data/stable_districts.csv` lists electorates with
  at least 90% resident overlap in both directions across the 2022 redraw.
- `data/preference_cases.csv` contains the four matched ballot subsets where
  the minimum number of One Nation transfers to a Coalition finalist exceeded
  that finalist’s votes above half. The matched batches cover part of each count.
- `data/validation_predictions.csv` contains forecasts made by holding out each
  region from the training data.

Seat comparisons exclude Narracan. The statewide 2022 primary vote uses the
November poll, while the seat tally includes Narracan’s supplementary result.
The statewide 2026 vote includes all available districts.
