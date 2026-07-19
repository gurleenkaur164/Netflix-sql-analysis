-- PostgreSQL schema for the Netflix Shows & Movies analysis project
-- Run against database: netflix_analysis

DROP TABLE IF EXISTS credits;
DROP TABLE IF EXISTS titles;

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
);

CREATE TABLE credits (
    person_id INTEGER,
    id TEXT REFERENCES titles(id),
    name TEXT,
    character TEXT,
    role TEXT
);

CREATE INDEX idx_credits_id ON credits(id);
CREATE INDEX idx_credits_role ON credits(role);
CREATE INDEX idx_titles_type ON titles(type);
CREATE INDEX idx_titles_release_year ON titles(release_year);
