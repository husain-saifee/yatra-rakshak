from fastapi import APIRouter, Depends
from typing import List
import random
from datetime import datetime, timedelta

from .. import crud
from ..database import get_db
from ..schemas import TouristLocation


router = APIRouter()

# Demo data for comprehensive testing
DEMO_TOURIST_LOCATIONS = [
    {"tourist_id": 1, "tourist_name": "Priya Sharma", "latitude": 28.6139, "longitude": 77.2090, "safety_score": 85, "status": "safe"},
    {"tourist_id": 2, "tourist_name": "Raj Patel", "latitude": 28.6129, "longitude": 77.2295, "safety_score": 92, "status": "safe"},
    {"tourist_id": 3, "tourist_name": "Anita Singh", "latitude": 28.6562, "longitude": 77.2410, "safety_score": 45, "status": "high_risk"},
    {"tourist_id": 4, "tourist_name": "Mohammed Ali", "latitude": 28.5935, "longitude": 77.2507, "safety_score": 78, "status": "safe"},
    {"tourist_id": 5, "tourist_name": "Sarah Johnson", "latitude": 28.6328, "longitude": 77.2197, "safety_score": 25, "status": "panic"},
    {"tourist_id": 6, "tourist_name": "David Chen", "latitude": 28.6692, "longitude": 77.2265, "safety_score": 88, "status": "safe"},
    {"tourist_id": 7, "tourist_name": "Maria Rodriguez", "latitude": 28.5244, "longitude": 77.1855, "safety_score": 67, "status": "medium_risk"},
    {"tourist_id": 8, "tourist_name": "James Wilson", "latitude": 28.6448, "longitude": 77.2167, "safety_score": 91, "status": "safe"},
    {"tourist_id": 9, "tourist_name": "Lisa Anderson", "latitude": 28.6304, "longitude": 77.2177, "safety_score": 35, "status": "high_risk"},
    {"tourist_id": 10, "tourist_name": "Kumar Gupta", "latitude": 28.6517, "longitude": 77.2219, "safety_score": 82, "status": "safe"},
]

DEMO_ALERTS = [
    {"id": 1, "type": "PANIC_SIGNAL", "tourist_name": "Sarah Johnson", "details": "Emergency panic button activated", "timestamp": "2025-09-18T11:45:00", "level": "critical", "location": {"lat": 28.6328, "lng": 77.2197}},
    {"id": 2, "type": "ZONE_BREACH", "tourist_name": "Anita Singh", "details": "Entered high-risk area near Old Delhi", "timestamp": "2025-09-18T11:30:00", "level": "high", "location": {"lat": 28.6562, "lng": 77.2410}},
    {"id": 3, "type": "PROLONGED_INACTIVITY", "tourist_name": "Lisa Anderson", "details": "No movement detected for 2 hours", "timestamp": "2025-09-18T10:15:00", "level": "medium", "location": {"lat": 28.6304, "lng": 77.2177}},
    {"id": 4, "type": "LOCATION_DROPOUT", "tourist_name": "Maria Rodriguez", "details": "GPS signal lost", "timestamp": "2025-09-18T09:45:00", "level": "medium", "location": {"lat": 28.5244, "lng": 77.1855}},
    {"id": 5, "type": "SAFETY_SCORE_DROP", "tourist_name": "Anita Singh", "details": "Safety score dropped below 50", "timestamp": "2025-09-18T09:20:00", "level": "high", "location": {"lat": 28.6562, "lng": 77.2410}},
]

HIGH_RISK_ZONES = [
    {"name": "Old Delhi Market Area", "coordinates": [28.6562, 77.2410], "risk_level": 8, "recent_incidents": 5},
    {"name": "Chandni Chowk", "coordinates": [28.6506, 77.2334], "risk_level": 7, "recent_incidents": 3},
    {"name": "Karol Bagh", "coordinates": [28.6519, 77.1909], "risk_level": 6, "recent_incidents": 2},
    {"name": "Paharganj", "coordinates": [28.6414, 77.2085], "risk_level": 9, "recent_incidents": 7},
]


@router.get("/stats")
def get_dashboard_stats(db = Depends(get_db)):
    """Get comprehensive dashboard statistics with demo data"""
    try:
        # Try to get real data from database
        real_tourists = crud.get_all_tourists(db)
        total_tourists = len(real_tourists) if real_tourists else 0
    except:
        # Fallback to demo data if database is not available
        total_tourists = 0
    
    # Combine real and demo data for comprehensive testing
    demo_stats = {
        "totalActiveTourists": max(total_tourists, len(DEMO_TOURIST_LOCATIONS)),
        "highRiskZoneAlerts": 12,
        "activePanicSignals": 2,
        "safetyScoreAverage": 73.2,
        "totalIncidentsToday": 8,
        "resolvedIncidents": 15,
        "highRiskZones": len(HIGH_RISK_ZONES),
        "emergencyResponseTime": "4.2 min",
        "lastUpdated": datetime.now().isoformat()
    }
    
    return demo_stats


@router.get("/active-tourists/locations")
def get_active_tourist_locations(db = Depends(get_db)):
    """Get active tourist locations with comprehensive demo data"""
    try:
        # Try to get real data from database
        all_tourists = crud.get_all_tourists(db)
        real_locations = []
        for tourist in all_tourists:
            loc = crud.get_latest_location(db, tourist_id=tourist.id)
            if loc:
                real_locations.append({
                    "tourist_id": tourist.id,
                    "tourist_name": tourist.name,
                    "latitude": loc.latitude,
                    "longitude": loc.longitude,
                    "timestamp": loc.timestamp.isoformat() if hasattr(loc, 'timestamp') else datetime.now().isoformat(),
                    "safety_score": getattr(tourist, 'safety_score', 75),
                    "status": "safe"
                })
    except:
        real_locations = []
    
    # Add demo locations for comprehensive testing
    all_locations = real_locations + DEMO_TOURIST_LOCATIONS
    
    return all_locations


@router.get("/alerts/recent")
def get_recent_alerts():
    """Get recent alerts with demo data"""
    return {
        "alerts": DEMO_ALERTS,
        "total": len(DEMO_ALERTS),
        "critical": len([a for a in DEMO_ALERTS if a["level"] == "critical"]),
        "high": len([a for a in DEMO_ALERTS if a["level"] == "high"]),
        "medium": len([a for a in DEMO_ALERTS if a["level"] == "medium"])
    }


@router.get("/high-risk-zones")
def get_high_risk_zones():
    """Get high-risk zones data for charts and maps"""
    return {
        "zones": HIGH_RISK_ZONES,
        "total_zones": len(HIGH_RISK_ZONES),
        "average_risk_level": sum(zone["risk_level"] for zone in HIGH_RISK_ZONES) / len(HIGH_RISK_ZONES),
        "total_incidents": sum(zone["recent_incidents"] for zone in HIGH_RISK_ZONES)
    }


@router.get("/tourist-search-demo")
def get_tourist_search_demo():
    """Get demo tourist data for search functionality"""
    return [
        {"id": 1, "name": "Priya Sharma", "email": "priya@email.com", "safety_score": 85, "last_location": "India Gate", "status": "safe"},
        {"id": 2, "name": "Raj Patel", "email": "raj@email.com", "safety_score": 92, "last_location": "Red Fort", "status": "safe"},
        {"id": 3, "name": "Anita Singh", "email": "anita@email.com", "safety_score": 45, "last_location": "Old Delhi", "status": "high_risk"},
        {"id": 4, "name": "Mohammed Ali", "email": "mohammed@email.com", "safety_score": 78, "last_location": "Lotus Temple", "status": "safe"},
        {"id": 5, "name": "Sarah Johnson", "email": "sarah@email.com", "safety_score": 25, "last_location": "Connaught Place", "status": "panic"},
        {"id": 6, "name": "David Chen", "email": "david@email.com", "safety_score": 88, "last_location": "Humayun's Tomb", "status": "safe"},
        {"id": 7, "name": "Maria Rodriguez", "email": "maria@email.com", "safety_score": 67, "last_location": "Qutub Minar", "status": "medium_risk"},
        {"id": 8, "name": "James Wilson", "email": "james@email.com", "safety_score": 91, "last_location": "Akshardham", "status": "safe"},
        {"id": 9, "name": "Lisa Anderson", "email": "lisa@email.com", "safety_score": 35, "last_location": "Chandni Chowk", "status": "high_risk"},
        {"id": 10, "name": "Kumar Gupta", "email": "kumar@email.com", "safety_score": 82, "last_location": "Jama Masjid", "status": "safe"},
    ]


@router.get("/incident-timeline")
def get_incident_timeline():
    """Get incident timeline data for dashboard charts"""
    base_time = datetime.now()
    timeline_data = []
    
    for i in range(24):  # Last 24 hours
        hour_time = base_time - timedelta(hours=i)
        incidents = random.randint(0, 5)
        timeline_data.append({
            "hour": hour_time.strftime("%H:00"),
            "incidents": incidents,
            "resolved": max(0, incidents - random.randint(0, 2)),
            "timestamp": hour_time.isoformat()
        })
    
    return {
        "timeline": list(reversed(timeline_data)),
        "total_incidents_24h": sum(item["incidents"] for item in timeline_data),
        "resolution_rate": 85.5
    }


