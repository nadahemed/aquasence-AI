import streamlit as st
import time
from pathlib import Path
import sys

# Configure path for imports
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(page_title="AquaSense AI - Dashboard", page_icon="💧", layout="wide", initial_sidebar_state="expanded")

from dashboard.components.kpis import render_kpis
from dashboard.components.mqtt_client import get_latest_predictions, init_mqtt_client

# Inject Custom CSS
assets_dir = Path(__file__).resolve().parent / "assets"
if (assets_dir / "style.css").exists():
    with open(assets_dir / "style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize Background MQTT
init_mqtt_client()

st.title("💧 AquaSense AI - Centre de Contrôle")
st.markdown("Surveillance en temps réel des forages et prédiction des pannes via Deep Learning & IoT.")

st.sidebar.title("⚙️ Paramètres")
auto_refresh = st.sidebar.checkbox("Rafraîchissement automatique (10s)", value=True)

# Fetch latest data from SQLite
df_live = get_latest_predictions()
total = len(df_live)

if total > 0:
    func = len(df_live[df_live['prediction'] == 'functional'])
    needs = len(df_live[df_live['prediction'] == 'functional needs repair'])
    non = len(df_live[df_live['prediction'] == 'non functional'])
    alerts = needs + non
else:
    func = needs = non = alerts = 0

# Render KPIs
render_kpis(total, func, needs, non, alerts)

st.markdown("---")
st.markdown("### 📡 Dernières Remontées IoT")

if total > 0:
    st.dataframe(
        df_live[['pump_id', 'timestamp', 'pressure', 'vibration', 'flow', 'prediction', 'confidence']].sort_values("timestamp", ascending=False),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("Aucune donnée temps réel dans la base SQLite. Lancez le simulateur et le consumer.")

if auto_refresh:
    time.sleep(10)
    st.rerun()
