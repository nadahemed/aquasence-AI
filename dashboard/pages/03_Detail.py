import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from pathlib import Path

st.title("🔍 Détail d'une Pompe")

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "telemetry.db"

def get_all_pumps():
    if not DB_PATH.exists(): return []
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("SELECT DISTINCT pump_id FROM telemetry", conn)
        return df['pump_id'].tolist()
    except:
        return []
    finally:
        conn.close()

all_pumps = get_all_pumps()

if not all_pumps:
    st.info("Aucune donnée dans la base. Le simulateur doit être en cours d'exécution.")
    st.stop()

# Gestion des Query Params pour redirection (via st.query_params en Streamlit récent)
query_params = st.query_params
default_pump = query_params.get("pump_id", all_pumps[0])
if default_pump not in all_pumps:
    default_pump = all_pumps[0]

pump_id = st.selectbox("Rechercher un ID de pompe", all_pumps, index=all_pumps.index(default_pump))

if pump_id:
    conn = sqlite3.connect(DB_PATH)
    df_pump = pd.read_sql_query(f"SELECT * FROM telemetry WHERE pump_id = '{pump_id}' ORDER BY timestamp", conn)
    conn.close()
    
    if not df_pump.empty:
        latest = df_pump.iloc[-1]
        st.subheader(f"Statut Actuel : `{latest['prediction']}`")
        st.progress(float(latest['confidence']), text=f"Confiance : {latest['confidence']*100:.1f}%")
        
        # Plots Historique
        df_pump['timestamp'] = pd.to_datetime(df_pump['timestamp'])
        
        st.markdown("### Télémétrie en temps réel")
        col1, col2 = st.columns(2)
        with col1:
            fig_p = px.line(df_pump, x='timestamp', y='pressure', title="Pression (bar)", template="plotly_dark")
            st.plotly_chart(fig_p, use_container_width=True)
        with col2:
            fig_f = px.line(df_pump, x='timestamp', y='flow', title="Débit (L/min)", template="plotly_dark")
            st.plotly_chart(fig_f, use_container_width=True)
            
        fig_v = px.line(df_pump, x='timestamp', y='vibration', title="Vibration (g)", template="plotly_dark")
        fig_v.update_traces(line_color="#ec4899")
        st.plotly_chart(fig_v, use_container_width=True)
        
        st.markdown("---")
        st.markdown("### 🛠 Historique des Interventions")
        st.info("Aucune intervention récente répertoriée dans le système.")
