"""
Runs the analysis queries against the netflix_analysis PostgreSQL database and
exports results as CSV into results/ for use in the dashboard. Genre columns
are exploded properly (the raw column is a Python-list-as-string, e.g.
"['crime', 'drama']").

Reads the connection password from the PGPASSWORD environment variable -
set it before running:
    PowerShell:  $env:PGPASSWORD = "your_password"; python run_analysis.py
"""
import ast
import csv
import os
from collections import Counter
from pathlib import Path

import psycopg2

BASE = Path(__file__).parent
OUT = BASE / "results"
OUT.mkdir(exist_ok=True)

PASSWORD = os.environ.get("PGPASSWORD")
if not PASSWORD:
    raise SystemExit("Set the PGPASSWORD environment variable before running this script.")

conn = psycopg2.connect(
    host="localhost", port=5432, dbname="netflix_analysis",
    user="postgres", password=PASSWORD,
)
cur = conn.cursor()


def parse_list(s):
    if not s:
        return []
    try:
        v = ast.literal_eval(s)
        return v if isinstance(v, list) else []
    except (ValueError, SyntaxError):
        return []


def write_csv(name, header, rows):
    path = OUT / f"{name}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name}.csv  ({len(rows)} rows)")


print("Running analysis queries...")

# 1/2 top rated
for t, label in [("MOVIE", "top10_movies"), ("SHOW", "top10_shows")]:
    cur.execute(
        "SELECT title, release_year, imdb_score FROM titles "
        "WHERE type=%s AND imdb_score>=8.0 ORDER BY imdb_score DESC LIMIT 10", (t,)
    )
    write_csv(label, ["title", "release_year", "imdb_score"], cur.fetchall())

# 3/4 bottom rated
for t, label in [("MOVIE", "bottom10_movies"), ("SHOW", "bottom10_shows")]:
    cur.execute(
        "SELECT title, release_year, imdb_score FROM titles "
        "WHERE type=%s AND imdb_score IS NOT NULL ORDER BY imdb_score ASC LIMIT 10", (t,)
    )
    write_csv(label, ["title", "release_year", "imdb_score"], cur.fetchall())

# 5 avg score by type
cur.execute(
    "SELECT type, ROUND(AVG(imdb_score)::numeric,2), ROUND(AVG(tmdb_score)::numeric,2) FROM titles GROUP BY type"
)
write_csv("avg_score_by_type", ["type", "avg_imdb_score", "avg_tmdb_score"], cur.fetchall())

# 6 content by decade
cur.execute(
    "SELECT (release_year/10)*10 AS decade, COUNT(*) FROM titles "
    "WHERE release_year>=1940 GROUP BY decade ORDER BY decade"
)
write_csv("titles_by_decade", ["decade", "title_count"], cur.fetchall())

# 7 avg score by country (exploded)
cur.execute("SELECT production_countries, imdb_score, tmdb_score FROM titles")
country_scores = {}
for row in cur.fetchall():
    countries_raw, imdb_score, tmdb_score = row
    for country in parse_list(countries_raw):
        d = country_scores.setdefault(country, {"imdb": [], "tmdb": []})
        if imdb_score is not None:
            d["imdb"].append(imdb_score)
        if tmdb_score is not None:
            d["tmdb"].append(tmdb_score)
country_rows = [
    (c, len(d["imdb"]), round(sum(d["imdb"]) / len(d["imdb"]), 2) if d["imdb"] else None,
     round(sum(d["tmdb"]) / len(d["tmdb"]), 2) if d["tmdb"] else None)
    for c, d in country_scores.items()
]
country_rows.sort(key=lambda r: r[1], reverse=True)
write_csv("avg_score_by_country", ["country", "title_count", "avg_imdb_score", "avg_tmdb_score"], country_rows[:20])

# 8/9 certification
cur.execute(
    "SELECT age_certification, ROUND(AVG(imdb_score)::numeric,2), ROUND(AVG(tmdb_score)::numeric,2), COUNT(*) "
    "FROM titles WHERE age_certification IS NOT NULL AND age_certification!='' "
    "GROUP BY age_certification ORDER BY 2 DESC"
)
write_csv("avg_score_by_certification", ["age_certification", "avg_imdb_score", "avg_tmdb_score", "title_count"], cur.fetchall())

cur.execute(
    "SELECT age_certification, COUNT(*) FROM titles WHERE type='MOVIE' "
    "AND age_certification IS NOT NULL AND age_certification NOT IN ('','N/A') "
    "GROUP BY age_certification ORDER BY 2 DESC LIMIT 5"
)
write_csv("top5_movie_certifications", ["age_certification", "movie_count"], cur.fetchall())

# 10/11 top actors / directors
cur.execute(
    "SELECT name, COUNT(*) FROM credits WHERE role='ACTOR' GROUP BY name ORDER BY 2 DESC LIMIT 20"
)
write_csv("top20_actors", ["name", "appearances"], cur.fetchall())

cur.execute(
    "SELECT name, COUNT(*) FROM credits WHERE role='DIRECTOR' GROUP BY name ORDER BY 2 DESC LIMIT 20"
)
write_csv("top20_directors", ["name", "titles_directed"], cur.fetchall())

# 12 avg runtime by type
cur.execute(
    "SELECT type, ROUND(AVG(runtime)::numeric,1) FROM titles WHERE type IN ('MOVIE','SHOW') GROUP BY type"
)
write_csv("avg_runtime_by_type", ["type", "avg_runtime"], cur.fetchall())

# 13 movies 2010+ with directors
cur.execute(
    "SELECT t.title, t.release_year, t.imdb_score, c.name FROM titles t "
    "JOIN credits c ON t.id=c.id WHERE t.type='MOVIE' AND t.release_year>=2010 "
    "AND c.role='DIRECTOR' ORDER BY t.release_year DESC LIMIT 500"
)
write_csv("movies_2010plus_directors", ["title", "release_year", "imdb_score", "director"], cur.fetchall())

# 14 shows most seasons
cur.execute(
    "SELECT title, SUM(seasons) FROM titles WHERE type='SHOW' AND seasons IS NOT NULL "
    "GROUP BY title ORDER BY 2 DESC LIMIT 20"
)
write_csv("shows_most_seasons", ["title", "total_seasons"], cur.fetchall())

# 15/16/21/23 genres (exploded)
cur.execute("SELECT type, genres FROM titles")
movie_genres, show_genres, all_genres = Counter(), Counter(), Counter()
for row_type, genres_raw in cur.fetchall():
    genres = parse_list(genres_raw)
    for g in genres:
        all_genres[g] += 1
        if row_type == "MOVIE":
            movie_genres[g] += 1
        elif row_type == "SHOW":
            show_genres[g] += 1

write_csv("top_genres_movies", ["genre", "movie_count"], movie_genres.most_common(15))
write_csv("top_genres_shows", ["genre", "show_count"], show_genres.most_common(15))
write_csv("top3_genres_overall", ["genre", "total_count"], all_genres.most_common(3))
write_csv("genre_popularity_overall", ["genre", "total_count"], all_genres.most_common(20))

# 17 high rated movies with directors
cur.execute(
    "SELECT t.title, t.imdb_score, t.tmdb_popularity, c.name FROM titles t "
    "JOIN credits c ON t.id=c.id WHERE t.type='MOVIE' AND t.imdb_score>7.5 "
    "AND t.tmdb_popularity>80 AND c.role='DIRECTOR' ORDER BY t.imdb_score DESC"
)
write_csv("high_rated_movies_directors", ["title", "imdb_score", "tmdb_popularity", "director"], cur.fetchall())

# 18 titles by year
cur.execute(
    "SELECT release_year, COUNT(*) FROM titles WHERE release_year IS NOT NULL GROUP BY release_year ORDER BY release_year"
)
write_csv("titles_by_year", ["release_year", "title_count"], cur.fetchall())

# 19 prolific actors in high rated content
cur.execute(
    "SELECT c.name, COUNT(*) FROM credits c JOIN titles t ON c.id=t.id "
    "WHERE c.role='ACTOR' AND t.imdb_score>8.0 AND t.tmdb_score>8.0 "
    "GROUP BY c.name ORDER BY 2 DESC LIMIT 20"
)
write_csv("prolific_actors_high_rated", ["name", "high_rated_appearances"], cur.fetchall())

# 20 recurring characters
cur.execute(
    "SELECT name, character, COUNT(*) FROM credits WHERE role='ACTOR' "
    "AND character IS NOT NULL AND character!='' GROUP BY name, character "
    "HAVING COUNT(*)>1 ORDER BY 3 DESC LIMIT 20"
)
write_csv("recurring_characters", ["name", "character", "times_played"], cur.fetchall())

# 22 avg score for actors with >=5 appearances (lead-heavy proxy)
cur.execute(
    "SELECT c.name, ROUND(AVG(t.imdb_score)::numeric,2), COUNT(*) FROM credits c "
    "JOIN titles t ON c.id=t.id WHERE c.role='ACTOR' AND t.imdb_score IS NOT NULL "
    "GROUP BY c.name HAVING COUNT(*)>=5 ORDER BY 2 DESC LIMIT 20"
)
write_csv("top_actors_avg_score", ["name", "avg_imdb_score", "appearances"], cur.fetchall())

# KPIs for dashboard header
cur.execute("SELECT COUNT(*) FROM titles")
total_titles = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM titles WHERE type='MOVIE'")
total_movies = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM titles WHERE type='SHOW'")
total_shows = cur.fetchone()[0]
cur.execute("SELECT ROUND(AVG(imdb_score)::numeric,2) FROM titles")
avg_imdb = cur.fetchone()[0]
cur.execute("SELECT COUNT(DISTINCT name) FROM credits")
total_people = cur.fetchone()[0]

write_csv(
    "kpi_summary",
    ["metric", "value"],
    [
        ("total_titles", total_titles),
        ("total_movies", total_movies),
        ("total_shows", total_shows),
        ("avg_imdb_score", avg_imdb),
        ("total_cast_crew", total_people),
    ],
)

conn.close()
print(f"\nAll results exported to {OUT}")
