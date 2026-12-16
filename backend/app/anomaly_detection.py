from datetime import datetime, timedelta
from geopy.distance import great_circle
from . import crud

INACTIVITY_RADIUS_METERS = 20  # A small radius to detect inactivity
INACTIVITY_TIME_HOURS = 4      # Time threshold for prolonged inactivity
LOCATION_DROPOUT_HOURS = 2     # Time threshold for signal loss


def detect_prolonged_inactivity(tourist_id: int, db) -> bool:
    """
    Detects if a tourist has been inactive for a prolonged period.
    Checks if the last 10 locations are within a small radius over a long time.
    """
    recent_locations = crud.get_recent_locations(db, tourist_id=tourist_id, limit=10)

    if len(recent_locations) < 10:
        return False  # Not enough data

    first_loc = recent_locations[0]
    last_loc = recent_locations[-1]

    time_delta = last_loc.timestamp - first_loc.timestamp
    if time_delta < timedelta(hours=INACTIVITY_TIME_HOURS):
        return False  # Not inactive for long enough

    # Check if all points are within a small radius of the first point
    first_point_coords = (first_loc.latitude, first_loc.longitude)
    for loc in recent_locations:
        loc_coords = (loc.latitude, loc.longitude)
        distance = great_circle(first_point_coords, loc_coords).meters
        if distance > INACTIVITY_RADIUS_METERS:
            return False  # Tourist has moved significantly

    return True  # Flag as prolonged inactivity


def detect_location_dropout(tourist_id: int, db) -> bool:
    """
    Detects if the system has lost signal from the tourist's device.
    """
    latest_location = crud.get_latest_location(db, tourist_id=tourist_id)
    if not latest_location:
        return True  # No location data at all

    time_since_last_update = datetime.utcnow() - latest_location.timestamp

    if time_since_last_update > timedelta(hours=LOCATION_DROPOUT_HOURS):
        return True  # Signal lost

    return False


def conceptual_detect_route_deviation() -> str:
    """
    This function describes the logic for detecting route deviation.
    """
    return (
        "Route deviation detection would involve comparing the tourist's actual location history "
        "against their planned itinerary (stored in the DigitalID model). We could use the "
        "Haversine distance formula (available in libraries like geopy) to calculate the "
        "shortest distance from their current location point to the nearest point on their planned "
        "route (represented as a line or series of waypoints). If this distance exceeds a "
        "pre-defined threshold (e.g., 5 kilometers), an alert would be triggered, indicating a "
        "significant and potentially unplanned deviation from their itinerary."
    )