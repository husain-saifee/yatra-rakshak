"""
Scoring engine for tourist safety scores.
This module handles the logic for adjusting tourist safety scores based on various events.
"""
from . import models

SCORE_EVENTS = {
    'ZONE_BREACH': -25,  # Entering a high-risk zone
    'ROUTE_DEVIATION': -15,  # Significant deviation from planned route
    'PROLONGED_INACTIVITY': -20,  # No location updates for extended period
    'PANIC_BUTTON': -30,  # Tourist activated panic button
    'SAFE_CHECK_IN': 10,  # Tourist checked in at a safe location
    'RETURN_TO_SAFE_ZONE': 15,  # Tourist returned to safe zone from high-risk area
}

def update_safety_score(tourist_id: int, event: str) -> int:
    """
    Updates a tourist's safety score based on a detected event.
    
    Args:
        tourist_id (int): The ID of the tourist
        event (str): The type of event that occurred
        
    Returns:
        int: The new safety score, or -1 if tourist not found
    """
    try:
        tourist = models.Tourist.get_by_id(tourist_id)
    except models.Tourist.DoesNotExist:
        return -1

    score_change = SCORE_EVENTS.get(event, 0)
    new_score = max(0, min(100, tourist.safety_score + score_change))  # Keep score between 0 and 100
    
    tourist.safety_score = new_score
    tourist.save()
    
    return new_score

def calculate_initial_score(tourist_id: int) -> int:
    """
    Calculates initial safety score for a new tourist based on various factors.
    Currently returns default score, but can be enhanced with more sophisticated logic.
    
    Args:
        tourist_id (int): The ID of the tourist
        
    Returns:
        int: The calculated initial score
    """
    return 100  # Default perfect score for new tourists

def get_score_thresholds():
    """
    Returns the thresholds for different safety levels.
    These thresholds can be used for alerts and visual indicators.
    
    Returns:
        dict: Dictionary containing threshold values for different safety levels
    """
    return {
        'CRITICAL': 30,  # Score below 30 is critical
        'WARNING': 50,   # Score below 50 triggers warnings
        'CAUTION': 70,   # Score below 70 suggests caution
        'SAFE': 90       # Score above 90 is considered very safe
    }