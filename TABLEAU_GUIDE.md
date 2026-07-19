# Building the Tableau Public Dashboard

This guide walks you through building the real Tableau dashboard from the exported
query results in `results/`. It's written so the finished dashboard matches the
HTML version in `dashboard.html` - same charts, same story, in Tableau's own tools.

## 1. Install Tableau Public

Download from https://public.tableau.com/en-us/s/download (free, no license needed).

## 2. Connect your data

You have two options:

**Option A - one connection, many sheets (recommended):**
Connect directly to `shows_movies.db` via Tableau's SQLite connector
(Data → Connect to Data → More... → search "SQLite" - if it's not listed, install
the free SQLite ODBC driver first, or use Option B).

**Option B - CSV files (simpler, no driver needed):**
Connect to the CSVs in `results/` individually, or connect to the raw
`data/titles.csv` and `data/credits.csv` and rebuild the calculations as
Tableau calculated fields (closer to the "explore live" project this dataset
is meant for). This guide assumes Option B with the raw files, since Tableau's
own aggregation is more flexible than pre-baked CSVs for a dashboard you'll keep
exploring.

- Connect to `data/titles.csv` and `data/credits.csv`
- Join them on `titles.id = credits.id` (left join from titles, since not every
  title has a credited role in this dataset) - or keep them as separate data
  sources and blend on `id` per-sheet, which avoids row multiplication when a
  sheet doesn't need the credits grain.

## 3. Genres need to be split first

`genres` and `production_countries` are stored as Python-list strings, e.g.
`['drama', 'comedy']`. Tableau can't group by these directly. Two ways to fix it:

**Easiest:** use the pre-split CSVs already exported for you -
`results/top_genres_movies.csv`, `results/top_genres_shows.csv`,
`results/genre_popularity_overall.csv`, `results/avg_score_by_country.csv` - each
already has one row per genre/country. Connect to these directly for the genre
and country sheets.

**If you want it live in Tableau:** create a calculated field that strips the
brackets/quotes, then use **Split** (Data menu → a field → "Split") or a
custom SQL view with `json_each` (SQLite) to explode the list into one row per
genre before it reaches Tableau.

## 4. Build each sheet

| Sheet name | Chart type | Rows / Columns | Notes |
|---|---|---|---|
| Titles by Decade | Bar chart | Columns: `release_year` (binned by 10) · Rows: `COUNT(id)` | Create a calculated field `Decade = FLOOR([release_year]/10)*10` |
| Genre Split | Bar-in-bar or grouped bar | Rows: genre · Columns: count, colored by `type` | Use the exploded genre CSVs |
| Avg Score by Certification | Horizontal bar | Rows: `age_certification` · Columns: `AVG(imdb_score)` | Sort descending by the measure |
| Top 10 Movies / Shows | Text table | Filter `type`, Top 10 by `imdb_score` | Use a Top N filter on the measure |
| Most-Credited Actors/Directors | Horizontal bar | Rows: `name` · Columns: `COUNT(id)`, filter `role` | From the `credits` source |
| Avg Runtime by Type | Bar chart | Rows: `type` · Columns: `AVG(runtime)` | |
| Titles by Country | Horizontal bar or map | Rows: `country` (exploded) · Columns: `COUNT` | Use `avg_score_by_country.csv`; enable Tableau's built-in geographic role on the country field for a map view |

## 5. Assemble the dashboard

1. **New Dashboard** → set size to "Automatic" or a fixed 1400×1000 to match the
   HTML version's proportions.
2. Drag sheets in this order (mirrors `dashboard.html`):
   - Top row: 4-5 KPI **text tiles** (Total Titles, Movies, Shows, Avg IMDB Score,
     Cast & Crew) - build these as worksheets showing a single big number
     (Format → font size 36+, no gridlines, no axis).
   - Full-width: **Titles by Decade** bar chart
   - Two columns: **Genre Split** | **Avg Score by Certification**
   - Three columns: **Top Movies** | **Top Shows** | **Top Actors**
   - Three columns: **Avg Runtime** | **Titles by Country** | **Top Directors**
3. Add a **dashboard filter**: right-click the `type` field on any sheet →
   "Use as Filter" → apply to all worksheets that use it. This gives you the
   Movies/Shows toggle the HTML dashboard has.
4. Match the palette (optional, for visual parity with the HTML version):
   - Background: `#0d0d0d` (Format → Dashboard → Shading)
   - Sheet/card background: `#1a1a19`
   - Accent (Netflix red, for titles/highlights only): `#e50914`
   - Categorical series: blue `#3987e5`, green `#008300`, magenta `#d55181`,
     yellow `#c98500`, aqua `#199e70`, orange `#d95926`, violet `#9085e9`,
     red `#e66767` - set this as a custom categorical palette in
     Preferences.tps or per-field color legend.

## 6. Add interactivity

- Enable **tooltips** (on by default) - customize each sheet's tooltip to show
  the title/name plus the metric, matching what the HTML dashboard shows on hover.
- Add a **Top N parameter** (e.g. "Show Top ___ Actors") so viewers can adjust
  the actor/director/genre lists themselves.
- Use **dashboard actions** (Dashboard → Actions → Filter) so clicking a genre
  bar filters the Top Movies/Shows table to that genre.

## 7. Publish

File → Save to Tableau Public → sign in (free account) → it publishes to a
shareable URL you can drop straight into your portfolio, README, or LinkedIn.

---

### Files you'll need (already generated)

- `data/titles.csv`, `data/credits.csv` - raw source
- `results/*.csv` - 24 pre-aggregated query results, ready to connect to directly
  if you don't want to rebuild every calculation in Tableau
- `Netflix_SQL_Analysis.sql` - the 23 queries, for reference or to re-run against
  your own SQLite/MySQL instance
