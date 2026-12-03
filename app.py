from pathlib import Path
import pandas as pd
import streamlit as st
root=Path(__file__).resolve().parent
st.set_page_config(page_title="Music Data Pipeline",layout="wide")
st.title("Spotify-style Music Catalog Analytics")
st.caption("Synthetic portfolio demonstration | No live Spotify data")
p=root/"data/genre_metrics.csv"
if not p.exists():
    from run import main
    with st.spinner("Generating synthetic demonstration data"):
        main()
df=pd.read_csv(p)
bad=pd.read_csv(root/"data/quarantine.csv")
a,b,c=st.columns(3)
a.metric("Unique tracks",int(df.track_count.sum()))
b.metric("Genres",len(df))
c.metric("Quarantined records",len(bad))
selected=st.multiselect("Genre",df.genre.tolist(),default=df.genre.tolist())
view=df[df.genre.isin(selected)]
st.bar_chart(view,x="genre",y="avg_popularity")
st.bar_chart(view,x="genre",y="track_count")
st.dataframe(view,use_container_width=True)
st.download_button("Download analytics",view.to_csv(index=False),"genre_metrics.csv")
