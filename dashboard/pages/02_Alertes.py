import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

st.title("🚨 Alertes & Interventions")
st.markdown("Liste des pompes nécessitant une intervention préventive rapide.")

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "telemetry.db"

def get_alerts():
    if not DB_PATH.exists():
        return pd.DataFrame()
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT pump_id, MAX(timestamp) as last_update, prediction, confidence 
        FROM telemetry 
        WHERE prediction = 'functional needs repair'
        GROUP BY pump_id 
        ORDER BY confidence DESC
    """
    try:
        df = pd.read_sql_query(query, conn)
    except:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df

df_alerts = get_alerts()

if df_alerts.empty:
    st.success("✅ Aucune alerte critique (needs repair) détectée.")
else:
    st.warning(f"⚠️ {len(df_alerts)} pompes nécessitent une réparation préventive.")
    
    st.dataframe(df_alerts, use_container_width=True, hide_index=True)
    
    st.markdown("### Actions")
    col1, col2 = st.columns([1, 3])
    with col1:
        pump_to_assign = st.selectbox("Sélectionner la pompe :", df_alerts['pump_id'])
    with col2:
        st.write("")
        st.write("")
        if st.button("Assigner un technicien"):
            st.success(f"Opération de maintenance planifiée pour {pump_to_assign} !")
            st.balloons()
