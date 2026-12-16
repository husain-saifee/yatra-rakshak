from datetime import datetime, timedelta, timezone
from geopy.distance import great_circle
from . import crud

INACTIVITY_RADIUS_METERS = 20
INACTIVITY_TIME_HOURS = 4
LOCATION_DROPOUT_HOURS = 2


def detect_prolonged_inactivity(tourist_id: int, db) -> bool:
    """Detect if a tourist's last 10 locations stay within a 20m radius for 4+ hours."""
    recent_locations = crud.get_recent_locations(db, tourist_id=tourist_id, limit=10)
    if len(recent_locations) < 10:
        return False

    first_loc = recent_locations[0]
    last_loc = recent_locations[-1]
    if last_loc.timestamp - first_loc.timestamp < timedelta(hours=INACTIVITY_TIME_HOURS):
        return False

    first_coords = (first_loc.latitude, first_loc.longitude)
    for loc in recent_locations:
        if great_circle(first_coords, (loc.latitude, loc.longitude)).meters > INACTIVITY_RADIUS_METERS:
            return False

    return True


def detect_location_dropout(tourist_id: int, db) -> bool:
    """Detect if no location telemetry has been received within LOCATION_DROPOUT_HOURS."""
    latest_location = crud.get_latest_location(db, tourist_id=tourist_id)
    if not latest_location:
        return True

    now_naive = datetime.now(timezone.utc).replace(tzinfo=None)
    return (now_naive - latest_location.timestamp) > timedelta(hours=LOCATION_DROPOUT_HOURS)
