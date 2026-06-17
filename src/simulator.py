import time
import json
import random
import datetime
import paho.mqtt.client as mqtt
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# --- 1. Génération des 50 pompes et Scénarios ---
scenarios = {}
try:
    df = pd.read_csv(RAW_DIR / "train_values.csv")
    # On récupère 50 ID réels pour que le Consumer puisse retrouver les features
    pump_ids = df['id'].head(50).astype(str).tolist()
except Exception as e:
    print("Attention: train_values.csv introuvable, utilisation d'ID factices.")
    pump_ids = [f"pump_{i}" for i in range(1, 51)]

for i, pid in enumerate(pump_ids):
    if i < 25:
        scenarios[pid] = "saine"
    elif i < 40:
        scenarios[pid] = "degradation"
    else:
        scenarios[pid] = "failure"

print(f"Simulateur configuré pour {len(pump_ids)} pompes.")

# --- 2. Configuration MQTT ---
client = mqtt.Client(client_id="aquasense_simulator")
try:
    client.connect("localhost", 1883, 60)
    print("Connecté au broker Mosquitto local.")
except ConnectionRefusedError:
    print("ERREUR : Impossible de se connecter à Mosquitto (port 1883). Est-il démarré ?")
    exit(1)

# --- 3. Boucle de simulation ---
day_counter = 0

try:
    while True:
        now = datetime.datetime.now()
        # Effet saisonnier : flow réduit de 15% en juin-septembre (mois 6 à 9)
        seasonal_factor = 0.85 if 6 <= now.month <= 9 else 1.0

        for pid in pump_ids:
            scenario = scenarios[pid]
            
            if scenario == "saine":
                pressure = random.gauss(4.2, 0.1)
                vibration = random.gauss(0.05, 0.01)
                flow = random.gauss(12, 0.5) * seasonal_factor
                
            elif scenario == "degradation":
                # pressure -0.3 bar/jour, vibration +0.02/jour, flow -0.5 L/min/jour sur 14 jours
                # Pour simuler, on suppose qu'un tick (5s) = 1 jour simulé
                progress = min(day_counter, 14)
                pressure = max(0, random.gauss(4.2, 0.1) - 0.3 * progress)
                vibration = random.gauss(0.05, 0.01) + 0.02 * progress
                flow = max(0, random.gauss(12, 0.5) - 0.5 * progress) * seasonal_factor
                
            elif scenario == "failure":
                pressure = 0.0
                flow = 0.0
                vibration = random.uniform(0.1, 0.5) # Spikes aléatoires

            payload = {
                "timestamp": now.isoformat(),
                "pressure": round(pressure, 3),
                "vibration": round(vibration, 3),
                "flow": round(flow, 3),
                "scenario_simule": scenario
            }
            
            topic = f"aquasense/{pid}/telemetry"
            client.publish(topic, json.dumps(payload))
            
        print(f"Tick {day_counter} publié pour {len(pump_ids)} pompes.")
        day_counter += 1
        time.sleep(5)
except KeyboardInterrupt:
    print("Simulation arrêtée.")
    client.disconnect()
