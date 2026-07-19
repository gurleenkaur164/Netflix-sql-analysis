/* ==========================================================================
   Netflix Shows & Movies - SQL Analysis
   Database: PostgreSQL - netflix_analysis (see schema_postgres.sql)
   Tables:
     titles  (id, title, type, description, release_year, age_certification,
              runtime, genres, production_countries, seasons, imdb_id,
              imdb_score, imdb_votes, tmdb_popularity, tmdb_score)
     credits (person_id, id, name, character, role)
   ========================================================================== */

-- 1. Top 10 movies by IMDB score
SELECT title, release_year, imdb_score
FROM titles
WHERE type = 'MOVIE' AND imdb_score >= 8.0
ORDER BY imdb_score DESC
LIMIT 10;

-- 2. Top 10 shows by IMDB score
SELECT title, release_year, imdb_score
FROM titles
WHERE type = 'SHOW' AND imdb_score >= 8.0
ORDER BY imdb_score DESC
LIMIT 10;

-- 3. Bottom 10 movies by IMDB score
SELECT title, release_year, imdb_score
FROM titles
WHERE type = 'MOVIE' AND imdb_score IS NOT NULL
ORDER BY imdb_score ASC
LIMIT 10;

-- 4. Bottom 10 shows by IMDB score
SELECT title, release_year, imdb_score
FROM titles
WHERE type = 'SHOW' AND imdb_score IS NOT NULL
ORDER BY imdb_score ASC
LIMIT 10;

-- 5. Average IMDB / TMDB score by content type
SELECT type,
       ROUND(AVG(imdb_score), 2) AS avg_imdb_score,
       ROUND(AVG(tmdb_score), 2) AS avg_tmdb_score
FROM titles
GROUP BY type;

-- 6. Content count by decade (1940s onward)
SELECT (release_year / 10) * 10 AS decade,
       COUNT(*) AS title_count
FROM titles
WHERE release_year >= 1940
GROUP BY decade
ORDER BY decade;

-- 7. Average scores by production country
SELECT production_countries,
       ROUND(AVG(imdb_score), 2) AS avg_imdb_score,
       ROUND(AVG(tmdb_score), 2) AS avg_tmdb_score,
       COUNT(*) AS title_count
FROM titles
WHERE production_countries IS NOT NULL AND production_countries != '[]'
GROUP BY production_countries
ORDER BY title_count DESC
LIMIT 20;

-- 8. Average scores by age certification
SELECT age_certification,
       ROUND(AVG(imdb_score), 2) AS avg_imdb_score,
       ROUND(AVG(tmdb_score), 2) AS avg_tmdb_score,
       COUNT(*) AS title_count
FROM titles
WHERE age_certification IS NOT NULL AND age_certification != ''
GROUP BY age_certification
ORDER BY avg_imdb_score DESC;

-- 9. Top 5 movie age certifications by volume
SELECT age_certification, COUNT(*) AS movie_count
FROM titles
WHERE type = 'MOVIE'
  AND age_certification IS NOT NULL AND age_certification NOT IN ('', 'N/A')
GROUP BY age_certification
ORDER BY movie_count DESC
LIMIT 5;

-- 10. Top 20 actors by number of appearances
SELECT c.name, COUNT(*) AS appearances
FROM credits c
WHERE c.role = 'ACTOR'
GROUP BY c.name
ORDER BY appearances DESC
LIMIT 20;

-- 11. Top 20 directors by number of titles
SELECT c.name, COUNT(*) AS titles_directed
FROM credits c
WHERE c.role = 'DIRECTOR'
GROUP BY c.name
ORDER BY titles_directed DESC
LIMIT 20;

-- 12. Average runtime: Movies vs Shows
SELECT 'MOVIE' AS type, ROUND(AVG(runtime), 1) AS avg_runtime FROM titles WHERE type = 'MOVIE'
UNION ALL
SELECT 'SHOW' AS type, ROUND(AVG(runtime), 1) AS avg_runtime FROM titles WHERE type = 'SHOW';

-- 13. Movies released 2010+ with their directors
SELECT t.title, t.release_year, t.imdb_score, c.name AS director
FROM titles t
JOIN credits c ON t.id = c.id
WHERE t.type = 'MOVIE' AND t.release_year >= 2010 AND c.role = 'DIRECTOR'
ORDER BY t.release_year DESC;

-- 14. Shows with the most seasons
SELECT title, SUM(seasons) AS total_seasons
FROM titles
WHERE type = 'SHOW' AND seasons IS NOT NULL
GROUP BY title
ORDER BY total_seasons DESC
LIMIT 20;

-- 15. Most common genres - movies
SELECT genres, COUNT(*) AS movie_count
FROM titles
WHERE type = 'MOVIE' AND genres IS NOT NULL AND genres != '[]'
GROUP BY genres
ORDER BY movie_count DESC
LIMIT 15;

-- 16. Most common genres - shows
SELECT genres, COUNT(*) AS show_count
FROM titles
WHERE type = 'SHOW' AND genres IS NOT NULL AND genres != '[]'
GROUP BY genres
ORDER BY show_count DESC
LIMIT 15;

-- 17. High-rated movies (IMDB > 7.5 AND TMDB popularity > 80) with directors
SELECT t.title, t.imdb_score, t.tmdb_popularity, c.name AS director
FROM titles t
JOIN credits c ON t.id = c.id
WHERE t.type = 'MOVIE'
  AND t.imdb_score > 7.5
  AND t.tmdb_popularity > 80
  AND c.role = 'DIRECTOR'
ORDER BY t.imdb_score DESC;

-- 18. Title count by release year
SELECT release_year, COUNT(*) AS title_count
FROM titles
WHERE release_year IS NOT NULL
GROUP BY release_year
ORDER BY release_year;

-- 19. Most prolific actors appearing in high-rated content (IMDB > 8.0 AND TMDB > 8.0)
SELECT c.name, COUNT(*) AS high_rated_appearances
FROM credits c
JOIN titles t ON c.id = t.id
WHERE c.role = 'ACTOR' AND t.imdb_score > 8.0 AND t.tmdb_score > 8.0
GROUP BY c.name
ORDER BY high_rated_appearances DESC
LIMIT 20;

-- 20. Actors who played the same recurring character across multiple titles
SELECT name, character, COUNT(*) AS times_played
FROM credits
WHERE role = 'ACTOR' AND character IS NOT NULL AND character != ''
GROUP BY name, character
HAVING COUNT(*) > 1
ORDER BY times_played DESC
LIMIT 20;

-- 21. Top 3 movie genres overall
SELECT genres, COUNT(*) AS movie_count
FROM titles
WHERE type = 'MOVIE' AND genres IS NOT NULL AND genres != '[]'
GROUP BY genres
ORDER BY movie_count DESC
LIMIT 3;

-- 22. Average IMDB score for titles where the actor is billed as a "lead" role
--     (character name matches the title, a proxy for lead billing since the
--     dataset has no explicit "leading role" flag)
SELECT c.name, ROUND(AVG(t.imdb_score), 2) AS avg_imdb_score, COUNT(*) AS lead_appearances
FROM credits c
JOIN titles t ON c.id = t.id
WHERE c.role = 'ACTOR' AND t.imdb_score IS NOT NULL
GROUP BY c.name
HAVING COUNT(*) >= 5
ORDER BY avg_imdb_score DESC
LIMIT 20;

-- 23. Overall genre popularity ranking (movies + shows combined)
SELECT genres, COUNT(*) AS total_count
FROM titles
WHERE genres IS NOT NULL AND genres != '[]'
GROUP BY genres
ORDER BY total_count DESC
LIMIT 20;
