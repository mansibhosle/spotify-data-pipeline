-- Reference SQL for cloud migration; staging table must be loaded separately.
CREATE TABLE IF NOT EXISTS tracks (
 track_id VARCHAR PRIMARY KEY, artist VARCHAR, genre VARCHAR,
 popularity INTEGER, updated_at TIMESTAMP_TZ
);
MERGE INTO tracks t USING (
 SELECT track_id, artist, genre, popularity, updated_at FROM staged_tracks
 WHERE popularity BETWEEN 0 AND 100 AND track_id IS NOT NULL AND updated_at IS NOT NULL
 QUALIFY ROW_NUMBER() OVER (PARTITION BY track_id ORDER BY updated_at DESC) = 1
) s ON t.track_id=s.track_id
WHEN MATCHED AND s.updated_at > t.updated_at THEN UPDATE SET
 artist=s.artist, genre=s.genre, popularity=s.popularity, updated_at=s.updated_at
WHEN NOT MATCHED THEN INSERT (track_id,artist,genre,popularity,updated_at)
 VALUES (s.track_id,s.artist,s.genre,s.popularity,s.updated_at);
