import sys
import time
import math
import json
import os
import statistics
import requests

PORT = sys.argv[1] if len(sys.argv) > 1 else "8100"

URL = f"http://127.0.0.1:{PORT}/invocations"

CORPS = {
    "dataframe_records": [
        {
            "montant": 8500.0,
            "anciennete": 3,
            "freq_24h": 9,
            "nuit": 1
        }
    ]
}

print("API :", URL)

# Premiere prediction
r = requests.post(URL, json=CORPS, timeout=30)
print("Code HTTP :", r.status_code)
print("Reponse :", r.text)
r.raise_for_status()

# Mesure sur 50 appels
latences = []

for i in range(50):
    debut = time.perf_counter()

    r = requests.post(URL, json=CORPS, timeout=30)
    r.raise_for_status()

    duree = (time.perf_counter() - debut) * 1000
    latences.append(duree)

latences.sort()

mediane = statistics.median(latences)
p95 = latences[math.ceil(0.95 * len(latences)) - 1]

print("Mediane :", round(mediane, 2), "ms")
print("P95 :", round(p95, 2), "ms")

# Sauvegarder les mesures
os.makedirs("reports", exist_ok=True)

resultats = {
    "port": PORT,
    "nombre_appels": len(latences),
    "mediane_ms": round(mediane, 2),
    "p95_ms": round(p95, 2)
}

with open(f"reports/latence_{PORT}.json", "w") as f:
    json.dump(resultats, f, indent=2)

print("Mesures sauvegardees dans reports")
