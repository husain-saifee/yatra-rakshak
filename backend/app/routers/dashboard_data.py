from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends

from .. import crud, geofencing, models
from ..database import get_db

router = APIRouter()


@router.get("/stats")
def get_dashboard_stats(db=Depends(get_db)):
    """Compute real-time authority dashboard metrics from the database."""
    tourists = crud.get_all_tourists(db)
    total_tourists = len(tourists)
    avg_score = round(
        sum(t.safety_score for t in tourists) / total_tourists, 1
    ) if total_tourists else 100.0

    unresolved_alerts = list(
        models.Alert.select().where(models.Alert.resolved == False)  # noqa: E712
    )
    high_risk_alerts = sum(
        1 for a in unresolved_alerts if a.alert_type in ("ZONE_BREACH", "SAFETY_SCORE_DROP") or a.level == "high"
    )
    panic_signals = sum(
        1 for a in unresolved_alerts if a.alert_type == "PANIC_SIGNAL" or a.level == "critical"
    )
    resolved_count = models.Alert.select().where(models.Alert.resolved == True).count()  # noqa: E712

    return {
        "totalActiveTourists": total_tourists,
        "highRiskZoneAlerts": high_risk_alerts,
        "activePanicSignals": panic_signals,
        "safetyScoreAverage": avg_score,
        "totalUnresolvedAlerts": len(unresolved_alerts),
        "resolvedIncidents": resolved_count,
        "highRiskZones": len(geofencing.HIGH_RISK_ZONE_DEFINITIONS),
        "lastUpdated": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/active-tourists/locations")
def get_active_tourist_locations(db=Depends(get_db)):
    """Return latest GPS coordinates, safety score, and status for all tracked tourists."""
    all_tourists = crud.get_all_tourists(db)
    critical_tourist_ids = set(
        a.tourist_id
        for a in models.Alert.select(models.Alert.tourist).where(
            (models.Alert.level == "critical") & (models.Alert.resolved == False)  # noqa: E712
        )
    )

    locations = []
    for tourist in all_tourists:
        loc = crud.get_latest_location(db, tourist_id=tourist.id)
        if not loc:
            continue
        status = crud.derive_tourist_status(
            tourist.safety_score,
            has_critical_alert=(tourist.id in critical_tourist_ids),
        )
        locations.append(
            {
                "tourist_id": tourist.id,
                "tourist_name": tourist.name or f"Tourist #{tourist.id}",
                "latitude": loc.latitude,
                "longitude": loc.longitude,
                "timestamp": loc.timestamp.isoformat(),
                "safety_score": tourist.safety_score,
                "status": status,
            }
        )
    return locations


@router.get("/alerts/recent")
def get_recent_alerts(include_resolved: bool = False, limit: int = 50, db=Depends(get_db)):
    """Return persisted alerts ordered newest first."""
    alerts = crud.get_recent_alerts(limit=limit, include_resolved=include_resolved)
    serialized = []
    for alert in alerts:
        lat, lng = alert.latitude, alert.longitude
        if lat is None or lng is None:
            latest_loc = crud.get_latest_location(db, tourist_id=alert.tourist_id)
            if latest_loc:
                lat, lng = latest_loc.latitude, latest_loc.longitude

        serialized.append(
            {
                "id": alert.id,
                "tourist_id": alert.tourist_id,
                "tourist_name": alert.tourist.name if alert.tourist else "Unknown",
                "type": alert.alert_type,
                "details": alert.details,
                "level": alert.level,
                "resolved": alert.resolved,
                "timestamp": alert.timestamp.isoformat(),
                "location": {"lat": lat, "lng": lng} if lat is not None and lng is not None else None,
            }
        )

    return {
        "alerts": serialized,
        "total": len(serialized),
        "critical": sum(1 for a in serialized if a["level"] == "critical"),
        "high": sum(1 for a in serialized if a["level"] == "high"),
        "medium": sum(1 for a in serialized if a["level"] == "medium"),
    }


@router.get("/high-risk-zones")
def get_high_risk_zones(db=Depends(get_db)):
    """Return monitored geofence zones with live tourist counts and alerts inside each zone."""
    all_tourists = crud.get_all_tourists(db)
    latest_locs = [
        (t, crud.get_latest_location(db, tourist_id=t.id))
        for t in all_tourists
    ]
    unresolved_alerts = list(
        models.Alert.select().where(models.Alert.resolved == False)  # noqa: E712
    )

    zones_payload = []
    for zone_def in geofencing.HIGH_RISK_ZONE_DEFINITIONS:
        name = zone_def["name"]
        tourists_in_zone = sum(
            1
            for _, loc in latest_locs
            if loc and geofencing.check_zone_breach(loc.latitude, loc.longitude) == name
        )
        zone_alerts = sum(
            1
            for alert in unresolved_alerts
            if name.lower() in (alert.details or "").lower()
            or (
                alert.latitude is not None
                and alert.longitude is not None
                and geofencing.check_zone_breach(alert.latitude, alert.longitude) == name
            )
        )
        zones_payload.append(
            {
                "name": name,
                "coordinates": geofencing.get_zone_centroid(zone_def),
                "polygon": zone_def["polygon"],
                "risk_level": zone_def["risk_level"],
                "tourists_in_zone": tourists_in_zone,
                "recent_incidents": zone_alerts,
            }
        )

    return {
        "zones": zones_payload,
        "total_zones": len(zones_payload),
        "average_risk_level": round(
            sum(z["risk_level"] for z in zones_payload) / len(zones_payload), 1
        ),
        "total_incidents": sum(z["recent_incidents"] for z in zones_payload),
    }


@router.get("/incident-timeline")
def get_incident_timeline(db=Depends(get_db)):
    """Compute 24-hour alert histogram from persisted Alert rows."""
    now = datetime.now(timezone.utc).replace(tzinfo=None, minute=0, second=0, microsecond=0)
    buckets = {}
    for offset in range(23, -1, -1):
        slot = now - timedelta(hours=offset)
        buckets[slot] = {"incidents": 0, "resolved": 0}

    cutoff = now - timedelta(hours=23)
    recent_alerts = models.Alert.select().where(models.Alert.timestamp >= cutoff)
    for alert in recent_alerts:
        slot = alert.timestamp.replace(minute=0, second=0, microsecond=0)
        if slot in buckets:
            buckets[slot]["incidents"] += 1
            if alert.resolved:
                buckets[slot]["resolved"] += 1

    timeline_data = [
        {
            "hour": slot.strftime("%H:00"),
            "incidents": counts["incidents"],
            "resolved": counts["resolved"],
            "timestamp": slot.isoformat(),
        }
        for slot, counts in buckets.items()
    ]
    total = sum(item["incidents"] for item in timeline_data)
    resolved_total = sum(item["resolved"] for item in timeline_data)
    return {
        "timeline": timeline_data,
        "total_incidents_24h": total,
        "resolution_rate": round((resolved_total / total) * 100, 1) if total else 100.0,
    }
