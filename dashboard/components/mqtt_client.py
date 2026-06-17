import sqlite3
import pandas as pd
from pathlib import Path
import threading
import paho.mqtt.client as mqtt
import streamlit as st
import json

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "telemetry.db"

def get_latest_predictions():
    if not DB_PATH.exists():
        return pd.DataFrame()
    conn = sqlite3.connect(DB_PATH)
    # Get the latest message for each pump
    query = """
        SELECT t1.*
        FROM telemetry t1
        JOIN (SELECT pump_id, MAX(timestamp) as max_ts FROM telemetry GROUP BY pump_id) t2
        ON t1.pump_id = t2.pump_id AND t1.timestamp = t2.max_ts
    """
    try:
        df = pd.read_sql_query(query, conn)
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df

@st.cache_resource
def init_mqtt_client():
    client = mqtt.Client(client_id="streamlit_dashboard_bg")
    
    def on_connect(client, userdata, flags, rc):
        client.subscribe("aquasense/+/prediction")
        
    def on_message(client, userdata, msg):
        pass # Cache handled by SQLite polling

    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect("localhost", 1883, 60)
        thread = threading.Thread(target=client.loop_forever, daemon=True)
        thread.start()
        return client
    except Exception as e:
        return None
