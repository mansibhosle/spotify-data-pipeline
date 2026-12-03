from pathlib import Path
import json
import random
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"

def sample_batches():
    rng = random.Random(42)
    genres = ["Pop", "Jazz", "Hip-Hop", "Rock", "Electronic"]
    rows = [{"track_id": f"T{i:03}", "artist": f"Artist {i%12+1}", "genre": genres[i%5],
             "popularity": rng.randint(20, 95), "updated_at": "2026-01-01T00:00:00Z"} for i in range(100)]
    updates = [dict(r, popularity=min(100, r["popularity"]+5), updated_at="2026-01-02T00:00:00Z") for r in rows[:20]]
    return rows + updates + [rows[0], dict(rows[1], popularity=150)]

def load(records, db):
    invalid=[]
    with sqlite3.connect(db) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS tracks (track_id TEXT PRIMARY KEY, artist TEXT NOT NULL, genre TEXT NOT NULL, popularity INTEGER CHECK(popularity BETWEEN 0 AND 100), updated_at TEXT NOT NULL)")
        for r in records:
            try:
                ts=pd.Timestamp(r["updated_at"])
                if pd.isna(ts) or ts.tzinfo is None: raise ValueError("missing timezone")
                if not all(isinstance(r[k], str) and r[k].strip() for k in ("track_id","artist","genre")): raise ValueError("invalid key")
                if not isinstance(r["popularity"],int) or not 0 <= r["popularity"] <= 100: raise ValueError("invalid popularity")
                conn.execute("""INSERT INTO tracks VALUES (?,?,?,?,?)
                    ON CONFLICT(track_id) DO UPDATE SET artist=excluded.artist, genre=excluded.genre,
                    popularity=excluded.popularity, updated_at=excluded.updated_at
                    WHERE excluded.updated_at > tracks.updated_at""",
                    (r["track_id"],r["artist"],r["genre"],r["popularity"],ts.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S.%fZ")))
            except (ValueError, KeyError, TypeError) as e:
                invalid.append({"record":json.dumps(r),"reason":str(e)})
    return invalid

def main():
    DATA.mkdir(exist_ok=True); ASSETS.mkdir(exist_ok=True)
    rows=sample_batches()
    (DATA/"raw.json").write_text(json.dumps(rows,indent=2))
    db=DATA/"warehouse.db"
    invalid=load(rows,db)
    pd.DataFrame(invalid,columns=["record","reason"]).to_csv(DATA/"quarantine.csv",index=False)
    with sqlite3.connect(db) as conn:
        result=pd.read_sql_query((ROOT/"sql/analytics.sql").read_text(),conn)
    result.to_csv(DATA/"genre_metrics.csv",index=False)
    fig,ax=plt.subplots(figsize=(9,4))
    ax.bar(result.genre,result.avg_popularity)
    ax.set(title="Synthetic music catalog | Mean popularity by genre",ylabel="Popularity (0–100)",ylim=(0,100))
    fig.tight_layout(); fig.savefig(ASSETS/"genre-preview.png",dpi=160); plt.close(fig)
    print(result.to_string(index=False))
    print("Quarantined:",len(invalid))
if __name__=="__main__": main()
