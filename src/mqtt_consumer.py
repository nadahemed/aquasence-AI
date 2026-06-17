import json
import time
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import paho.mqtt.client as mqtt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.database import init_db, insert_message

# --- 1. Préparation Modèle et Données Statiques ---
print("Chargement du modèle champion et des données statiques...")

# Chargement des données statiques (features) pour prédiction
try:
    df_raw = pd.read_csv(PROJECT_ROOT / "data" / "raw" / "train_values.csv")
    raw_dict = df_raw.set_index('id').to_dict('index')
    print(f"Données statiques chargées pour {len(raw_dict)} pompes.")
except Exception as e:
    raw_dict = {}
    print(f"Attention : train_values.csv introuvable ({e}). Les prédictions seront mockées.")

# Chargement du modèle
# Le pipeline XGBoost Sprint 3 contient généralement le préprocesseur ("prep") et le classifieur ("clf")
champion_model = None
try:
    model_path = PROJECT_ROOT / "models" / "xgb_best_v1.joblib"
    champion_model = joblib.load(model_path)
    print("Modèle champion XGBoost chargé avec succès.")
except Exception as e:
    print(f"Attention : Modèle champion introuvable ({e}). Exécutez le Sprint 3/5.")

buffer = defaultdict(list)

# --- 2. Callbacks MQTT ---
def on_connect(client, userdata, flags, rc):
    print("Connecté au broker MQTT ! En attente de la télémétrie...")
    client.subscribe("aquasense/+/telemetry")

def on_message(client, userdata, msg):
    t0 = time.time()
    topic = msg.topic
    pump_id = str(topic.split("/")[1])
    payload = json.loads(msg.payload.decode())
    
    # Agrège les 30 derniers messages (pour l'historique capteur)
    buffer[pump_id].append(payload)
    if len(buffer[pump_id]) > 30:
        buffer[pump_id].pop(0)
    
    # --- 3. Inférer la prédiction ---
    prediction = "unknown"
    confidence = 0.0
    
    if champion_model is not None and pump_id.isdigit():
        pid_int = int(pump_id)
        if pid_int in raw_dict:
            # Récupérer les features statiques de la pompe
            row = raw_dict[pid_int].copy()
            row['id'] = pid_int
            df_to_predict = pd.DataFrame([row])
            
            try:
                # Appelle model.predict() sur le modèle champion
                # Le pipeline gère automatiquement src/preprocessing.py (minmax, onehot, etc.)
                probas = champion_model.predict_proba(df_to_predict)[0]
                pred_idx = np.argmax(probas)
                confidence = float(np.max(probas))
                
                if hasattr(champion_model, "classes_"):
                    prediction = str(champion_model.classes_[pred_idx])
                else:
                    prediction = ["functional", "functional needs repair", "non functional"][pred_idx]
            except Exception as e:
                print(f"Erreur prédiction {pump_id}: {e}")
    elif champion_model is None:
        # Mock de prédiction si modèle introuvable
        prediction = random.choice(["functional", "functional needs repair", "non functional"])
        confidence = 0.85
    
    # --- 4. Publication de la prédiction ---
    res_payload = {
        "timestamp": payload["timestamp"],
        "prediction": prediction,
        "confidence": round(confidence, 3)
    }
    client.publish(f"aquasense/{pump_id}/prediction", json.dumps(res_payload))
    
    # --- 5. Persistance en SQLite ---
    insert_message(
        pump_id=pump_id,
        timestamp=payload["timestamp"],
        pressure=payload.get("pressure", 0.0),
        vibration=payload.get("vibration", 0.0),
        flow=payload.get("flow", 0.0),
        prediction=prediction,
        confidence=confidence
    )
    
    latency = (time.time() - t0) * 1000
    print(f"[{pump_id}] Pression:{payload.get('pressure'):.2f} -> {prediction} ({confidence:.2f}) | Latence:{latency:.1f}ms")

# --- 6. Démarrage ---
if __name__ == "__main__":
    init_db()
    client = mqtt.Client(client_id="aquasense_consumer")
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect("localhost", 1883, 60)
        client.loop_forever()
    except ConnectionRefusedError:
        print("ERREUR : Impossible de se connecter à Mosquitto (port 1883). Est-il démarré ?")
