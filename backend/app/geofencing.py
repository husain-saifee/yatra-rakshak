from shapely.geometry import Point, Polygon

# Coordinates from frontend Phase 3, representing high-risk zones in Northeast India
HIGH_RISK_ZONES = {
    "Restricted Forest Area": Polygon([
        (91.89, 25.57), (91.92, 25.6), (91.95, 25.57), (91.92, 25.54)
    ]),
    "Wildlife Sanctuary Border": Polygon([
        (92.2, 26.5), (92.25, 26.52), (92.28, 26.48)
    ]),
}


def check_zone_breach(latitude: float, longitude: float) -> str | None:
    """
    Checks if a given coordinate point is inside any of the high-risk zones.
    Returns the name of the breached zone, or None if no breach.
    """
    point = Point(longitude, latitude)  # Note: Shapely uses (lng, lat)
    for zone_name, zone_polygon in HIGH_RISK_ZONES.items():
        if zone_polygon.contains(point):
            return zone_name
    return None

from shapely.geometry import Point, Polygon

# Coordinates from frontend Phase 3, representing high-risk zones in Northeast India
HIGH_RISK_ZONES = {
    "Restricted Forest Area": Polygon([
        (91.89, 25.57), (91.92, 25.6), (91.95, 25.57), (91.92, 25.54)
    ]),
    "Wildlife Sanctuary Border": Polygon([
        (92.2, 26.5), (92.25, 26.52), (92.28, 26.48)
    ]),
}

def check_zone_breach(latitude: float, longitude: float) -> str | None:
    """
    Checks if a given coordinate point is inside any of the high-risk zones.
    Returns the name of the breached zone, or None if no breach.
    """
    point = Point(longitude, latitude) # Note: Shapely uses (lng, lat)
    for zone_name, zone_polygon in HIGH_RISK_ZONES.items():
        if zone_polygon.contains(point):
            return zone_name
    return None