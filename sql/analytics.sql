SELECT genre, COUNT(*) AS track_count, ROUND(AVG(popularity),2) AS avg_popularity FROM tracks GROUP BY genre ORDER BY avg_popularity DESC;
