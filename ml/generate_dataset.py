"""
Generates a realistic synthetic crime dataset for Bangalore.
Based on NCRB Karnataka crime statistics and real area coordinates.
Run: python generate_dataset.py
"""
import pandas as pd
import numpy as np
import os

np.random.seed(42)

areas = [
    # ── Danger Areas ───────────────────────────────────────────────────────────
    ("KR_Market",        12.9625, 77.5770, 0.008, 0.85, "danger"),
    ("Majestic",         12.9767, 77.5713, 0.007, 0.90, "danger"),
    ("Chickpet",         12.9680, 77.5750, 0.006, 0.80, "danger"),
    ("KR_Puram",         13.0050, 77.6680, 0.010, 0.72, "danger"),
    ("Silk_Board",       12.9177, 77.6238, 0.006, 0.78, "danger"),
    ("Tin_Factory",      12.9926, 77.6606, 0.006, 0.74, "danger"),
    ("Yeshwanthpur",     13.0280, 77.5510, 0.008, 0.73, "danger"),
    ("Kalasipalya",      12.9612, 77.5754, 0.005, 0.82, "danger"),
    ("Kengeri",          12.9077, 77.4820, 0.007, 0.71, "danger"),
    ("Turahalli",        12.8817, 77.5250, 0.004, 0.76, "danger"),
    # ── Moderate Areas ─────────────────────────────────────────────────────────
    ("Shivajinagar",     12.9850, 77.6010, 0.009, 0.54, "moderate"),
    ("Koramangala",      12.9352, 77.6245, 0.012, 0.50, "moderate"),
    ("Jayanagar",        12.9250, 77.5938, 0.011, 0.45, "moderate"),
    ("Rajajinagar",      12.9900, 77.5530, 0.010, 0.52, "moderate"),
    ("Hebbal",           13.0350, 77.5970, 0.012, 0.51, "moderate"),
    ("Electronic_City",  12.8399, 77.6770, 0.015, 0.42, "moderate"),
    ("Marathahalli",     12.9591, 77.6972, 0.014, 0.48, "moderate"),
    ("BTM_Layout",       12.9166, 77.6101, 0.009, 0.49, "moderate"),
    ("MG_Road",          12.9755, 77.6066, 0.007, 0.47, "moderate"),
    ("Yelahanka",        13.1007, 77.5963, 0.012, 0.44, "moderate"),
    ("JIT_Tataguni",     12.8439, 77.5118, 0.004, 0.43, "moderate"),
    # ── Safe Areas ─────────────────────────────────────────────────────────────
    ("Padmanabhanagar",  12.9163, 77.5593, 0.008, 0.14, "safe"),
    ("Whitefield",       12.9698, 77.7500, 0.020, 0.15, "safe"),
    ("Indiranagar",      12.9784, 77.6408, 0.013, 0.20, "safe"),
    ("HSR_Layout",       12.9116, 77.6389, 0.014, 0.18, "safe"),
    ("Bellandur",        12.9255, 77.6761, 0.015, 0.17, "safe"),
    ("Jyothy_Institute", 12.9165, 77.5590, 0.005, 0.10, "safe"),
    ("Bannerghatta",     12.8600, 77.5970, 0.018, 0.19, "safe"),
    ("Banashankari",     12.9255, 77.5468, 0.010, 0.16, "safe"),
    ("JP_Nagar",         12.9063, 77.5857, 0.011, 0.17, "safe"),
    ("Malleshwaram",     13.0031, 77.5643, 0.010, 0.15, "safe"),
    ("Basavanagudi",     12.9406, 77.5738, 0.009, 0.14, "safe"),
    ("Sadashivanagar",   13.0068, 77.5813, 0.009, 0.12, "safe"),
]

incident_types = {
    "danger":   ["theft", "assault", "robbery", "chain_snatching", "harassment"],
    "moderate": ["theft", "vandalism", "trespassing", "minor_assault"],
    "safe":     ["minor_dispute", "noise_complaint", "traffic_violation"],
}

records = []

for area in areas:
    name, clat, clon, spread, crime_rate, risk = area

    n_samples = 400 if risk == "danger" else 250 if risk == "moderate" else 150

    for _ in range(n_samples):
        lat = np.random.normal(clat, spread)
        lon = np.random.normal(clon, spread)

        if risk == "danger":
            hour_probs = [0.02]*6 + [0.01]*6 + [0.02]*4 + [0.05]*4 + [0.08]*4
            hour_probs = [p / sum(hour_probs) for p in hour_probs]
            hour = int(np.random.choice(list(range(24)), p=hour_probs))
        elif risk == "moderate":
            hour = int(np.random.choice(list(range(24))))
        else:
            hour = int(np.random.normal(12, 4)) % 24

        day_of_week  = int(np.random.randint(0, 7))
        crime_count  = int(max(0, np.random.normal(crime_rate * 100, 10)))
        incident_type = np.random.choice(incident_types[risk])

        if risk == "danger":
            feedback = round(np.random.uniform(1.0, 2.5), 2)
        elif risk == "moderate":
            feedback = round(np.random.uniform(2.5, 3.5), 2)
        else:
            feedback = round(np.random.uniform(3.5, 5.0), 2)

        records.append({
            "latitude":       round(lat, 6),
            "longitude":      round(lon, 6),
            "area_name":      name,
            "hour":           hour,
            "day_of_week":    day_of_week,
            "crime_count":    crime_count,
            "incident_type":  incident_type,
            "feedback_score": feedback,
            "risk_label":     risk,
        })

df = pd.DataFrame(records)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

os.makedirs("datasets", exist_ok=True)
path = "datasets/bangalore_crime.csv"
df.to_csv(path, index=False)

print(f"✅ Dataset created: {path}")
print(f"   Total rows: {len(df)}")
print(f"\n   Distribution:")
print(df["risk_label"].value_counts())
print(f"\n   Sample rows:")
print(df.head(5).to_string())