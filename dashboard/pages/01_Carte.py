import streamlit as st
import pandas as pd
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.map_plot import render_map

st.title("🗺️ Carte des Pompes à Eau")
st.markdown("Visualisation spatiale de l'ensemble du parc.")

@st.cache_data
def load_static_map_data():
    try:
        df_val = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "train_values.csv")
        df_lab = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "train_labels.csv")
        df = df_val.merge(df_lab, on="id")
        df = df[['id', 'latitude', 'longitude', 'status_group', 'region', 'basin']]
        # Retirer les coordonnées nulles
        df = df[(df['latitude'] != 0) & (df['longitude'] != 0)]
        return df
    except Exception:
        return pd.DataFrame()

df = load_static_map_data()

if df.empty:
    st.error("Données statiques (train_values.csv / train_labels.csv) introuvables.")
else:
    # Filtres
    col1, col2 = st.columns(2)
    with col1:
        regions = ["Toutes"] + sorted(df['region'].dropna().unique().tolist())
        region_filter = st.selectbox("Région", regions)
    with col2:
        status_filter = st.selectbox("Statut", ["Tous", "functional", "functional needs repair", "non functional"])
    
    if region_filter != "Toutes":
        df = df[df['region'] == region_filter]
    if status_filter != "Tous":
        df = df[df['status_group'] == status_filter]

    st.markdown(f"**Affichage de {len(df):,} pompes**")
    
    with st.spinner("Génération de la carte..."):
        fig = render_map(df)
        st.plotly_chart(fig, use_container_width=True)
