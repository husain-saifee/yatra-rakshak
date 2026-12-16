from shapely.geometry import Point, Polygon

# Single source of truth for monitored high-risk zones in Northeast India.
# Coordinates stored as [lat, lng] to align directly with Leaflet polygons.
HIGH_RISK_ZONE_DEFINITIONS = [
    {
        "name": "Kaziranga Buffer Zone",
        "risk_level": 8,
        "polygon": [[26.50, 93.30], [26.62, 93.40], [26.55, 93.50], [26.45, 93.40]],
    },
    {
        "name": "Restricted Forest Area",
        "risk_level": 7,
        "polygon": [[25.57, 91.89], [25.60, 91.92], [25.57, 91.95], [25.54, 91.92]],
    },
    {
        "name": "Wildlife Sanctuary Border",
        "risk_level": 6,
        "polygon": [[26.50, 92.20], [26.52, 92.25], [26.48, 92.28], [26.47, 92.22]],
    },
    {
        "name": "Cherrapunji Steep Gorge",
        "risk_level": 9,
        "polygon": [[25.25, 91.71], [25.29, 91.74], [25.26, 91.77], [25.23, 91.74]],
    },
]

HIGH_RISK_ZONES = {
    zone["name"]: Polygon([(lng, lat) for lat, lng in zone["polygon"]])
    for zone in HIGH_RISK_ZONE_DEFINITIONS
}


def check_zone_breach(latitude: float, longitude: float) -> str | None:
    """Return the breached high-risk zone name, or None if in a safe area."""
    point = Point(longitude, latitude)
    for zone_name, zone_polygon in HIGH_RISK_ZONES.items():
        if zone_polygon.covers(point):
            return zone_name
    return None


def get_zone_centroid(zone_def: dict) -> list[float]:
    """Return [lat, lng] centroid for a zone definition."""
    pts = zone_def["polygon"]
    avg_lat = sum(p[0] for p in pts) / len(pts)
    avg_lng = sum(p[1] for p in pts) / len(pts)
    return [round(avg_lat, 4), round(avg_lng, 4)]
