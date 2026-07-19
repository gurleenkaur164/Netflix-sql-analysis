"""Builds shows_movies.db (SQLite) from data/titles.csv and data/credits.csv."""
import csv
import sqlite3
from pathlib import Path

BASE = Path(__file__).parent
DB_PATH = BASE / "shows_movies.db"
TITLES_CSV = BASE / "data" / "titles.csv"
CREDITS_CSV = BASE / "data" / "credits.csv"

if DB_PATH.exists():
    DB_PATH.unlink()

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE titles (
    id TEXT PRIMARY KEY,
    title TEXT,
    type TEXT,
    description TEXT,
    release_year INTEGER,
    age_certification TEXT,
    runtime INTEGER,
    genres TEXT,
    production_countries TEXT,
    seasons REAL,
    imdb_id TEXT,
    imdb_score REAL,
    imdb_votes REAL,
    tmdb_popularity REAL,
    tmdb_score REAL
)
""")

cur.execute("""
CREATE TABLE credits (
    person_id INTEGER,
    id TEXT,
    name TEXT,
    character TEXT,
    role TEXT
)
""")

def to_float(v):
    try:
        return float(v) if v not in (None, "") else None
    except ValueError:
        return None

def to_int(v):
    try:
        return int(float(v)) if v not in (None, "") else None
    except ValueError:
        return None

with open(TITLES_CSV, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = [
        (
            r["id"], r["title"], r["type"], r["description"],
            to_int(r["release_year"]), r["age_certification"],
            to_int(r["runtime"]), r["genres"], r["production_countries"],
            to_float(r["seasons"]), r["imdb_id"], to_float(r["imdb_score"]),
            to_float(r["imdb_votes"]), to_float(r["tmdb_popularity"]), to_float(r["tmdb_score"]),
        )
        for r in reader
    ]
cur.executemany("INSERT INTO titles VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)

with open(CREDITS_CSV, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = [
        (to_int(r["person_id"]), r["id"], r["name"], r["character"], r["role"])
        for r in reader
    ]
cur.executemany("INSERT INTO credits VALUES (?,?,?,?,?)", rows)

conn.commit()

cur.execute("SELECT COUNT(*) FROM titles")
print("titles rows:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM credits")
print("credits rows:", cur.fetchone()[0])

conn.close()
print(f"Database written to {DB_PATH}")
