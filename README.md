# Netflix Shows & Movies - SQL Analysis

A SQL analytics project on Netflix's content catalog (~5,800 titles, ~77,000
cast/crew credits), answering questions about ratings, genres, certifications,
runtime, and the most prolific actors and directors on the platform.

## Dataset

- **Source:** [Netflix TV Shows and Movies](https://www.kaggle.com/datasets/victorsoeiro/netflix-tv-shows-and-movies) (Kaggle, JustWatch-sourced)
- `data/titles.csv` - 5,806 titles with genre, country, runtime, and IMDB/TMDB scores
- `data/credits.csv` - 77,213 actor/director credits

## Project structure

```
Netflix-SQL-Analysis/
├── data/
│   ├── titles.csv
│   └── credits.csv
├── results/                    # 24 CSVs - one per analysis question
├── schema_postgres.sql         # PostgreSQL schema (titles, credits)
├── migrate_to_postgres.py      # loads the CSVs into the netflix_analysis Postgres DB
├── run_analysis.py             # runs every query against Postgres, exports results/*.csv
├── Netflix_SQL_Analysis.sql    # the 23 queries, standalone reference
├── build_db.py                 # (legacy) loads the CSVs into shows_movies.db (SQLite)
├── shows_movies.db             # (legacy) SQLite database, kept for reference
├── dashboard.html               # interactive HTML dashboard - open directly in a browser
├── TABLEAU_GUIDE.md            # step-by-step guide to rebuild this in Tableau Public
└── README.md
```

## Database

This project runs on **PostgreSQL** (`netflix_analysis` database, local instance).
An earlier SQLite version (`shows_movies.db`) is kept for reference but is no
longer the source of truth.

## Setup

Requires a local PostgreSQL server (tested on PostgreSQL 18) and `psycopg2-binary`
(`pip install psycopg2-binary`).

```bash
# 1. create the database (one-time)
psql -U postgres -h localhost -c "CREATE DATABASE netflix_analysis;"

# 2. create the schema
psql -U postgres -h localhost -d netflix_analysis -f schema_postgres.sql

# 3. load the data (reads the PGPASSWORD env var)
$env:PGPASSWORD = "your_password"      # PowerShell
python migrate_to_postgres.py

# 4. run every analysis query, export results/*.csv
python run_analysis.py
```

Then open `dashboard.html` directly in any browser - no server needed.

## Analysis questions answered

1. Top/bottom 10 movies and shows by IMDB score
2. Average IMDB/TMDB score by content type (movie vs show)
3. Content volume by decade (1940s–2020s)
4. Average scores by production country
5. Average scores by age certification, and certification volume
6. Most-credited actors and directors
7. Average runtime: movies vs shows
8. Movies from 2010+ with their directors
9. Shows with the most total seasons
10. Most common genres - separately for movies and shows, and combined
11. High-rated movies (IMDB > 7.5, TMDB popularity > 80) with directors
12. Title count by release year
13. Actors most frequently appearing in high-rated content
14. Actors who reprised the same character across multiple titles
15. Actors with the highest average IMDB score across ≥5 appearances

## Key findings

- **Drama** is the most common genre overall (2,901 titles), followed by comedy (2,269)
- The **2010s** were Netflix's biggest expansion decade - 3,399 titles released
- **TV-14** content has the highest average IMDB score (7.26) of any certification
- **Shows outscore movies** on average (7.02 vs 6.27 IMDB) - but movies run more
  than 2.5x longer per sitting (98.8 vs 38.8 minutes average runtime)
- **South Korean and Japanese** titles post the highest average scores among the
  top 10 production countries by volume (7.22 and 7.00 respectively)
- **Shah Rukh Khan** leads all actors by title count (30), ahead of Kareena Kapoor
  Khan, Boman Irani, and Anupam Kher (25 each)

## Dashboards

- **`dashboard.html`** - a self-contained interactive dashboard (dark theme,
  hover tooltips, table-view toggle, movie/show filter). Open it directly, no
  install required.
- **Tableau Public** - see `TABLEAU_GUIDE.md` for a full walkthrough to rebuild
  the same dashboard in Tableau, using the pre-aggregated CSVs in `results/`.

## Tools

Python 3, PostgreSQL, HTML/CSS/JS (vanilla, no chart library), Tableau Public.
