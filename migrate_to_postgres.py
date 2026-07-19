"""
Migrates data/titles.csv and data/credits.csv into the PostgreSQL database
`netflix_analysis` (schema created via schema_postgres.sql).

Reads the connection password from the PGPASSWORD environment variable -
set it before running:
    PowerShell:  $env:PGPASSWORD = "your_password"; python migrate_to_postgres.py
"""
import csv
import os
from pathlib import Path

import psycopg2

BASE = Path(__file__).parent
TITLES_CSV = BASE / "data" / "titles.csv"
CREDITS_CSV = BASE / "data" / "credits.csv"

PASSWORD = os.environ.get("PGPASSWORD")
if not PASSWORD:
    raise SystemExit("Set the PGPASSWORD environment variable before running this script.")

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="netflix_analysis",
    user="postgres",
    password=PASSWORD,
)
cur = conn.cursor()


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


print("Loading titles...")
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

cur.executemany(
    """INSERT INTO titles VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
    rows,
)
print(f"  inserted {len(rows)} titles")

print("Loading credits...")
with open(CREDITS_CSV, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = [
        (to_int(r["person_id"]), r["id"], r["name"], r["character"], r["role"])
        for r in reader
    ]

cur.executemany(
    """INSERT INTO credits VALUES (%s,%s,%s,%s,%s)""",
    rows,
)
print(f"  inserted {len(rows)} credits")

conn.commit()

cur.execute("SELECT COUNT(*) FROM titles")
print("titles rows in DB:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM credits")
print("credits rows in DB:", cur.fetchone()[0])

cur.close()
conn.close()
print("\nMigration complete.")
