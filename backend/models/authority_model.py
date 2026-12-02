"""
Simulated local-authority directory.

There is no public API a student project can legally call to dispatch a
real police unit, so this model keeps a seeded directory of local
authorities (police stations, fire stations, hospitals / ambulance
control rooms) per SOS category, picks the nearest one to the user's
GPS position, and *logs* a notification record for it -- this is what
gets shown to the user ("Nearest police station notified: ...") and to
the admin dashboard. It never actually contacts a real station.

Real communication (SMS + email) still goes out for real, but only to
the user's own emergency contacts, via utils/sms_service.py and
utils/email_service.py -- that part is NOT simulated.
"""
import math
from datetime import datetime
from database import get_db


def _distance_m(lat1, lon1, lat2, lon2):
    R = 6371000
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(d_lon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# Maps an SOS classification to which kind(s) of authority station
# should be notified, in priority order.
SOS_TYPE_TO_AUTHORITY = {
    "medical":    ["ambulance", "hospital"],
    "fire":       ["fire"],
    "crime":      ["police"],
    "harassment": ["police"],
    "accident":   ["ambulance", "police"],
    "other":      ["police"],
}

DEFAULT_STATIONS = [
    # ── Police (including Padmanabhanagar / South-West Bangalore corridor) ────
    {"name": "Padmanabhanagar Police Station", "type": "police",
     "phone": "080-26630474", "latitude": 12.9160, "longitude": 77.5580},
    {"name": "Subramanyapura Police Station", "type": "police",
     "phone": "080-26390100", "latitude": 12.9016, "longitude": 77.5487},
    {"name": "Kumaraswamy Layout Police Station", "type": "police",
     "phone": "080-26660100", "latitude": 12.9082, "longitude": 77.5624},
    {"name": "Channammanakere Achukattu Police Station", "type": "police",
     "phone": "080-26790100", "latitude": 12.9271, "longitude": 77.5565},
    {"name": "Girinagar Police Station", "type": "police",
     "phone": "080-26720100", "latitude": 12.9403, "longitude": 77.5453},
    {"name": "Thalaghattapura Police Station", "type": "police",
     "phone": "080-28430100", "latitude": 12.8726, "longitude": 77.5356},
    {"name": "Kaggalipura Police Station", "type": "police",
     "phone": "080-28432100", "latitude": 12.8018, "longitude": 77.5089},
    {"name": "Jayanagar Police Station", "type": "police",
     "phone": "080-26630075", "latitude": 12.9250, "longitude": 77.5830},
    {"name": "KR Market Police Station", "type": "police",
     "phone": "080-26702247", "latitude": 12.9625, "longitude": 77.5770},
    {"name": "Majestic Police Station", "type": "police",
     "phone": "080-22860889", "latitude": 12.9767, "longitude": 77.5713},
    {"name": "Indiranagar Police Station", "type": "police",
     "phone": "080-25292215", "latitude": 12.9784, "longitude": 77.6408},
    {"name": "Koramangala Police Station", "type": "police",
     "phone": "080-25532562", "latitude": 12.9352, "longitude": 77.6245},
    {"name": "Whitefield Police Station", "type": "police",
     "phone": "080-28452240", "latitude": 12.9698, "longitude": 77.7500},
    {"name": "KR Puram Police Station", "type": "police",
     "phone": "080-25610100", "latitude": 13.0050, "longitude": 77.6680},
    {"name": "Electronic City Police Station", "type": "police",
     "phone": "080-28520100", "latitude": 12.8452, "longitude": 77.6602},
    {"name": "HSR Layout Police Station", "type": "police",
     "phone": "080-25722100", "latitude": 12.9121, "longitude": 77.6446},
    {"name": "Marathahalli Police Station", "type": "police",
     "phone": "080-25232100", "latitude": 12.9569, "longitude": 77.7011},
    {"name": "Hebbal Police Station", "type": "police",
     "phone": "080-23332100", "latitude": 13.0358, "longitude": 77.5970},
    {"name": "Yeshwanthpur Police Station", "type": "police",
     "phone": "080-23370100", "latitude": 13.0250, "longitude": 77.5500},
    {"name": "Rajajinagar Police Station", "type": "police",
     "phone": "080-23320100", "latitude": 12.9905, "longitude": 77.5535},
    {"name": "Banashankari Police Station", "type": "police",
     "phone": "080-26710100", "latitude": 12.9250, "longitude": 77.5468},
    {"name": "JP Nagar Police Station", "type": "police",
     "phone": "080-26580100", "latitude": 12.9070, "longitude": 77.5855},
    {"name": "Malleshwaram Police Station", "type": "police",
     "phone": "080-23340100", "latitude": 13.0035, "longitude": 77.5690},
    {"name": "Cubbon Park Police Station (MG Road)", "type": "police",
     "phone": "080-22862100", "latitude": 12.9763, "longitude": 77.5993},
    {"name": "Yelahanka Police Station", "type": "police",
     "phone": "080-28460100", "latitude": 13.1007, "longitude": 77.5963},
    # ── Fire ────────────────────────────────────────────────────────────────
    {"name": "Fire & Emergency Services - Padmanabhanagar", "type": "fire",
     "phone": "101", "latitude": 12.9212, "longitude": 77.5528},
    {"name": "Fire & Emergency Services - Banashankari", "type": "fire",
     "phone": "101", "latitude": 12.9260, "longitude": 77.5480},
    {"name": "Fire & Emergency Services - Anjanapura (Kanakapura Rd)", "type": "fire",
     "phone": "101", "latitude": 12.8665, "longitude": 77.5480},
    {"name": "Fire & Emergency Services - Jayanagar", "type": "fire",
     "phone": "101", "latitude": 12.9280, "longitude": 77.5830},
    {"name": "Fire & Emergency Services - Koramangala", "type": "fire",
     "phone": "101", "latitude": 12.9350, "longitude": 77.6250},
    {"name": "Fire & Emergency Services - Whitefield", "type": "fire",
     "phone": "101", "latitude": 12.9700, "longitude": 77.7490},
    {"name": "Fire & Emergency Services - Rajajinagar", "type": "fire",
     "phone": "101", "latitude": 12.9890, "longitude": 77.5520},
    {"name": "Fire & Emergency Services - Hebbal", "type": "fire",
     "phone": "101", "latitude": 13.0380, "longitude": 77.5950},
    {"name": "Fire & Emergency Services - Electronic City", "type": "fire",
     "phone": "101", "latitude": 12.8430, "longitude": 77.6680},
    # ── Ambulance / Hospitals ───────────────────────────────────────────────
    {"name": "108 Ambulance - Padmanabhanagar / Banashankari Hub", "type": "ambulance",
     "phone": "108", "latitude": 12.9185, "longitude": 77.5568},
    {"name": "108 Ambulance - Kanakapura Road / Konanakunte Hub", "type": "ambulance",
     "phone": "108", "latitude": 12.8780, "longitude": 77.5490},
    {"name": "108 Ambulance Control Room (Central Bangalore)", "type": "ambulance",
     "phone": "108", "latitude": 12.9716, "longitude": 77.5946},
    {"name": "108 Ambulance - Whitefield / East Bangalore Hub", "type": "ambulance",
     "phone": "108", "latitude": 12.9690, "longitude": 77.7480},
    {"name": "108 Ambulance - Hebbal / North Bangalore Hub", "type": "ambulance",
     "phone": "108", "latitude": 13.0355, "longitude": 77.5960},
    {"name": "NU Hospitals (Padmanabhanagar)", "type": "hospital",
     "phone": "080-42489999", "latitude": 12.9177, "longitude": 77.5582},
    {"name": "DG Hospital (Padmanabhanagar)", "type": "hospital",
     "phone": "080-26692000", "latitude": 12.9168, "longitude": 77.5541},
    {"name": "Astra Super Speciality Hospital (Uttarahalli)", "type": "hospital",
     "phone": "080-26395000", "latitude": 12.9038, "longitude": 77.5472},
    {"name": "Vasavi Hospital (Kumaraswamy Layout)", "type": "hospital",
     "phone": "080-71500500", "latitude": 12.9088, "longitude": 77.5635},
    {"name": "Sagar Hospital (Kumaraswamy Layout)", "type": "hospital",
     "phone": "080-42999999", "latitude": 12.9073, "longitude": 77.5675},
    {"name": "Sevakshetra Hospital (Banashankari 2nd Stage)", "type": "hospital",
     "phone": "080-26711472", "latitude": 12.9267, "longitude": 77.5637},
    {"name": "BGS Gleneagles Global Hospital (Kengeri)", "type": "hospital",
     "phone": "080-25086000", "latitude": 12.9032, "longitude": 77.4979},
    {"name": "St. John's Medical College Hospital", "type": "hospital",
     "phone": "080-49467000", "latitude": 12.9280, "longitude": 77.6220},
    {"name": "Manipal Hospital Whitefield", "type": "hospital",
     "phone": "080-25022222", "latitude": 12.9700, "longitude": 77.7510},
    {"name": "Narayana Health City (Electronic City)", "type": "hospital",
     "phone": "080-71222222", "latitude": 12.8156, "longitude": 77.6946},
    {"name": "Manipal Hospital HAL Old Airport Rd", "type": "hospital",
     "phone": "080-25024444", "latitude": 12.9585, "longitude": 77.6489},
    {"name": "Aster CMI Hospital (Hebbal)", "type": "hospital",
     "phone": "080-43420100", "latitude": 13.0543, "longitude": 77.5916},
    {"name": "Manipal Hospital Yeshwanthpur", "type": "hospital",
     "phone": "080-61656666", "latitude": 13.0238, "longitude": 77.5515},
    {"name": "Sakra World Hospital (Bellandur)", "type": "hospital",
     "phone": "080-49694969", "latitude": 12.9279, "longitude": 77.6815},
    {"name": "Fortis Hospital (Bannerghatta Road)", "type": "hospital",
     "phone": "080-66214444", "latitude": 12.8958, "longitude": 77.5988},
]


class AuthorityModel:
    def __init__(self):
        self.db = get_db()
        self.stations = self.db["authority_stations"]
        self.log = self.db["authority_notifications"]
        self._seed_if_empty()

    def _seed_if_empty(self):
        existing = set(self.stations.distinct("name"))
        missing = [dict(s) for s in DEFAULT_STATIONS if s["name"] not in existing]
        if missing:
            self.stations.insert_many(missing)

    def _nearest(self, station_type, lat, lon):
        candidates = list(self.stations.find({"type": station_type}))
        if not candidates:
            return None
        best = min(
            candidates,
            key=lambda s: _distance_m(lat, lon, s["latitude"], s["longitude"])
        )
        best["distance_m"] = round(_distance_m(lat, lon, best["latitude"], best["longitude"]))
        return best

    def notify_for_sos(self, sos_type, lat, lon, user_id, user_name, alert_id):
        """
        Pick the nearest relevant authority station(s) for this SOS type,
        log a (simulated) dispatch record, and return the details so the
        frontend can display "who was notified".
        """
        wanted_types = SOS_TYPE_TO_AUTHORITY.get(sos_type, ["police"])
        notified = []

        for station_type in wanted_types:
            station = self._nearest(station_type, lat, lon)
            if not station:
                continue

            record = {
                "alert_id":     alert_id,
                "user_id":      user_id,
                "user_name":    user_name,
                "sos_type":     sos_type,
                "station_name": station["name"],
                "station_type": station["type"],
                "station_phone": station["phone"],
                "distance_m":   station["distance_m"],
                "latitude":     lat,
                "longitude":    lon,
                "simulated":    True,
                "timestamp":    datetime.utcnow(),
            }
            self.log.insert_one(record)

            notified.append({
                "name":       station["name"],
                "type":       station["type"],
                "phone":      station["phone"],
                "distance_m": station["distance_m"],
                "simulated":  True,
            })

        return notified

    def get_recent_notifications(self, limit=50):
        cursor = self.log.find().sort("timestamp", -1).limit(limit)
        out = []
        for d in cursor:
            out.append({
                "id":            str(d["_id"]),
                "alert_id":      d.get("alert_id"),
                "user_name":     d.get("user_name"),
                "sos_type":      d.get("sos_type"),
                "station_name":  d.get("station_name"),
                "station_type":  d.get("station_type"),
                "station_phone": d.get("station_phone"),
                "distance_m":    d.get("distance_m"),
                "timestamp":     str(d.get("timestamp")),
            })
        return out
