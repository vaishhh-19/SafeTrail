"""
Idempotent startup seeding.

Called once from app.py on every boot. If the geofences collection (or
the authority-station directory) is already populated, this does
nothing — so it's always safe to leave enabled, in dev and prod alike.
This is what guarantees the map's zones are never simply "missing"
because nobody remembered to run seed_zones.py by hand.
"""
from datetime import datetime
from database import get_db

ZONES = [
    {"name": "Padmanabhanagar Safe Zone", "description": "Residential area — low crime",
     "zone_type": "safe", "center": {"latitude": 12.9163, "longitude": 77.5593}, "radius": 800},
    {"name": "DEMO Danger Zone (Examiner)", "description": "Simulated danger zone — for project demonstration",
     "zone_type": "danger", "center": {"latitude": 12.9300, "longitude": 77.5650}, "radius": 1000},
    {"name": "DEMO Moderate Zone (Examiner)", "description": "Simulated moderate zone — for project demonstration",
     "zone_type": "moderate", "center": {"latitude": 12.9220, "longitude": 77.5620}, "radius": 600},
    {"name": "KR Market High Risk", "description": "High theft and robbery incidents",
     "zone_type": "danger", "center": {"latitude": 12.9625, "longitude": 77.5770}, "radius": 500},
    {"name": "Majestic Bus Stand", "description": "High crime — chain snatching, theft",
     "zone_type": "danger", "center": {"latitude": 12.9767, "longitude": 77.5713}, "radius": 400},
    {"name": "Chickpet Market", "description": "Moderate to high risk area",
     "zone_type": "danger", "center": {"latitude": 12.9680, "longitude": 77.5750}, "radius": 400},
    {"name": "Shivajinagar", "description": "Moderate crime density",
     "zone_type": "moderate", "center": {"latitude": 12.9850, "longitude": 77.6010}, "radius": 600},
    {"name": "Koramangala", "description": "Moderate risk residential area",
     "zone_type": "moderate", "center": {"latitude": 12.9352, "longitude": 77.6245}, "radius": 700},
    {"name": "Whitefield Tech Park", "description": "Safe — gated tech community",
     "zone_type": "safe", "center": {"latitude": 12.9698, "longitude": 77.7500}, "radius": 1000},
    {"name": "Indiranagar", "description": "Safe residential area",
     "zone_type": "safe", "center": {"latitude": 12.9784, "longitude": 77.6408}, "radius": 800},
    {"name": "Jyothy Institute of Technology", "description": "Safe college campus",
     "zone_type": "safe", "center": {"latitude": 12.9165, "longitude": 77.5590}, "radius": 300},
    {"name": "JIT", "description": "Jyothy Institute of Technology — Tataguni / Kanakapura Rd campus",
     "zone_type": "moderate", "center": {"latitude": 12.8439, "longitude": 77.5118}, "radius": 200},
    {"name": "Turahalli", "description": "Turahalli Forest perimeter — isolated stretches & low night lighting",
     "zone_type": "danger", "center": {"latitude": 12.8817, "longitude": 77.5250}, "radius": 250},
    # ── Additional Bangalore Coverage Areas ─────────────────────────
    {"name": "KR Puram Railway & Bus Hub", "description": "High congestion transit hub — theft & late-night caution",
     "zone_type": "danger", "center": {"latitude": 13.0050, "longitude": 77.6680}, "radius": 550},
    {"name": "Silk Board Junction", "description": "Busy flyover interchange — isolated stretches at night",
     "zone_type": "danger", "center": {"latitude": 12.9177, "longitude": 77.6238}, "radius": 450},
    {"name": "Tin Factory / Benniganahalli", "description": "Dimly lit transit interchange — late-night commuter risk",
     "zone_type": "danger", "center": {"latitude": 12.9926, "longitude": 77.6606}, "radius": 450},
    {"name": "Yeshwanthpur Railway Station", "description": "High-footfall transit hub — pickpocketing & snatching risk",
     "zone_type": "danger", "center": {"latitude": 13.0280, "longitude": 77.5510}, "radius": 500},
    {"name": "Kalasipalya Bus Stand", "description": "Crowded terminal with poorly lit adjacent lanes",
     "zone_type": "danger", "center": {"latitude": 12.9612, "longitude": 77.5754}, "radius": 400},
    {"name": "Kengeri Satellite Bus Terminal", "description": "Outer highway transit hub — low lighting after dark",
     "zone_type": "danger", "center": {"latitude": 12.9077, "longitude": 77.4820}, "radius": 450},
    {"name": "Jayanagar 4th Block", "description": "Busy shopping district — moderate evening crowd caution",
     "zone_type": "moderate", "center": {"latitude": 12.9250, "longitude": 77.5938}, "radius": 600},
    {"name": "Rajajinagar", "description": "Mixed commercial and residential corridors",
     "zone_type": "moderate", "center": {"latitude": 12.9900, "longitude": 77.5530}, "radius": 600},
    {"name": "Hebbal Flyover & Ring Road", "description": "Major highway junction — sparse pedestrian lighting",
     "zone_type": "moderate", "center": {"latitude": 13.0350, "longitude": 77.5970}, "radius": 650},
    {"name": "Electronic City Phase 1", "description": "Sparse late-night foot traffic outside tech campuses",
     "zone_type": "moderate", "center": {"latitude": 12.8399, "longitude": 77.6770}, "radius": 750},
    {"name": "Marathahalli Bridge", "description": "Heavy traffic bottleneck & evening commuter caution",
     "zone_type": "moderate", "center": {"latitude": 12.9591, "longitude": 77.6972}, "radius": 650},
    {"name": "BTM Layout", "description": "Dense PG and student lanes — moderate late-night caution",
     "zone_type": "moderate", "center": {"latitude": 12.9166, "longitude": 77.6101}, "radius": 550},
    {"name": "MG Road & Brigade Road", "description": "Bustling nightlife corridor — crowd & pickpocket caution",
     "zone_type": "moderate", "center": {"latitude": 12.9755, "longitude": 77.6066}, "radius": 500},
    {"name": "Yelahanka New Town", "description": "Outer residential & transit corridors — moderate night caution",
     "zone_type": "moderate", "center": {"latitude": 13.1007, "longitude": 77.5963}, "radius": 650},
    {"name": "HSR Layout Sector 2", "description": "Safe — well-lit residential grid & active patrolling",
     "zone_type": "safe", "center": {"latitude": 12.9116, "longitude": 77.6389}, "radius": 750},
    {"name": "Bellandur EcoSpace Corridor", "description": "Safe — patrolled tech park perimeter & 24/7 security",
     "zone_type": "safe", "center": {"latitude": 12.9255, "longitude": 77.6761}, "radius": 700},
    {"name": "Bannerghatta Road Safe Hub", "description": "Safe — patrolled main avenue near residential townships",
     "zone_type": "safe", "center": {"latitude": 12.8600, "longitude": 77.5970}, "radius": 750},
    {"name": "Banashankari 2nd Stage", "description": "Safe — well-lit residential neighborhood & metro corridor",
     "zone_type": "safe", "center": {"latitude": 12.9255, "longitude": 77.5468}, "radius": 650},
    {"name": "JP Nagar 3rd Phase", "description": "Safe — active community watch & bright street lighting",
     "zone_type": "safe", "center": {"latitude": 12.9063, "longitude": 77.5857}, "radius": 650},
    {"name": "Malleshwaram 8th Cross", "description": "Safe — busy heritage commercial & residential zone",
     "zone_type": "safe", "center": {"latitude": 13.0031, "longitude": 77.5643}, "radius": 650},
    {"name": "Basavanagudi", "description": "Safe — well-patrolled residential hub & bright avenues",
     "zone_type": "safe", "center": {"latitude": 12.9406, "longitude": 77.5738}, "radius": 650},
    {"name": "Sadashivanagar", "description": "Safe — high-security residential zone & lit avenues",
     "zone_type": "safe", "center": {"latitude": 13.0068, "longitude": 77.5813}, "radius": 650},
]


def ensure_seeded():
    db = get_db()
    geofences = db["geofences"]

    existing_names = set(geofences.distinct("name"))
    missing = [z for z in ZONES if z["name"] not in existing_names]

    if missing:
        now = datetime.utcnow()
        docs = [
            {
                **z,
                "is_active":  True,
                "created_by": "auto-seed",
                "created_at": now,
                "updated_at": now,
            }
            for z in missing
        ]
        geofences.insert_many(docs)
        print(f"✅ Auto-seeded {len(docs)} geofence zones")

    # Importing AuthorityModel seeds the simulated police/fire/ambulance
    # directory if any default stations are missing, via its own constructor.
    from models.authority_model import AuthorityModel
    AuthorityModel()
