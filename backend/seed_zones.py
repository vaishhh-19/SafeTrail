"""
Geofence zones for SafeTrail — Bangalore
Run: python seed_zones.py
"""
from datetime import datetime
from database import init_db
from seed_data import ZONES

db = init_db()
collection = db["geofences"]
collection.delete_many({})

now = datetime.utcnow()
zones = [
    {
        **z,
        "is_active": True,
        "created_by": "admin",
        "created_at": now,
        "updated_at": now,
    }
    for z in ZONES
]

result = collection.insert_many(zones)
print(f"✅ Inserted {len(result.inserted_ids)} geofence zones")
for zone in collection.find():
    print(f"  → {zone['zone_type'].upper():<10} {zone['name']}")