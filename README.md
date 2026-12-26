# Premier League Team Dashboard

An interactive dashboard to explore and compare Premier League teams from the 2000/01 season to May 2025, built with Python and Streamlit.

![Dashboard preview](<dashboard.png>)

> The dashboard interface is in Portuguese.

## Features

- **Filters** by team, season range and venue (home, away or all)
- **Summary table** with results, points, goals, cards and win-rate of available points
- **Attacking efficiency:** share of shots on target and goals per shot on target
- **Season-by-season evolution** of the selected metric
- **Head-to-head record** and match list when exactly two teams are selected
- **Last 10 matches** of each selected team within the filters

## Tech stack

Python, pandas, Streamlit and Plotly. The exploratory analysis uses Matplotlib and Seaborn.

## Getting started

```bash
git clone https://github.com/Ranulfo42/EPL-Data-Analysis.git
cd EPL-Data-Analysis
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

To generate the static charts of the exploratory analysis:

```bash
python Analise.py
```

## Project structure

```
├── app.py                    # interactive dashboard
├── Analise.py                # league-wide exploratory analysis
├── epl_final.csv             # match data (semicolon-separated)
├── dashboard.png             # preview used in this README
└── requirements.txt
```

## Data

9,380 matches involving 46 teams, taken from a [Kaggle dataset](https://www.kaggle.com/datasets/marcohuiii/english-premier-league-epl-match-data-2000-2025?resource=download).

Across the whole dataset, home teams won 45.8% of matches, away teams won 29.5% and 24.7% ended in a draw.

## Data limitations

- **Shots on target:** the discrepancy from the 2013/14 season onwards is due to a change in the methodology and data collection criteria of the official providers. Do not compare shot-on-target metrics across that boundary.
- **Missing matches:** 2003/04 and 2004/05 have 335 of 380 matches.
- **Partial season:** 2024/25 runs until 5 May 2025 (350 matches).
- **Points:** calculated from match results only, so points deductions are not reflected.
