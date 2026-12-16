from pydantic import BaseModel, EmailStr
from typing import List, Dict, Any, Optional
from datetime import datetime, date

# Schemas for Tourist
class TouristBase(BaseModel):
    name: str
    email: EmailStr
    kyc_document_type: str
    kyc_document_number: str

class EmergencyContactBase(BaseModel):
    name: str
    relation: str
    phone: str


class EmergencyContactCreate(EmergencyContactBase):
    pass


class TouristCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    kyc_type: str
    kyc_number: str
    trip_itinerary: str
    emergency_contacts: List[EmergencyContactCreate]
    visit_start_date: date
    visit_end_date: date

class Tourist(TouristBase):
    id: int

    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: EmailStr
    role: str | None = None

# Schemas for Digital ID
class DigitalIDBase(BaseModel):
    itinerary: Dict[str, Any]
    emergency_contacts: List[Dict[str, str]]
    valid_from: datetime
    valid_until: datetime

class DigitalIDCreate(DigitalIDBase):
    pass

class DigitalID(DigitalIDBase):
    id: int
    tourist_id: int
    chain_data: List[Dict[str, Any]]

    class Config:
        from_attributes = True


# Schemas for Tourist Location
class TouristLocationBase(BaseModel):
    latitude: float
    longitude: float


class TouristLocationCreate(TouristLocationBase):
    pass


class TouristLocation(TouristLocationBase):
    id: int
    tourist_id: int
    timestamp: datetime

    class Config:
        from_attributes = True


# New schemas for dashboard actions
class TouristProfile(BaseModel):
    name: str
    email: EmailStr
    itinerary: dict
    emergency_contacts: List[dict]


class TouristSearchResult(BaseModel):
    id: int
    name: str
    email: EmailStr
    last_known_location: Optional[TouristLocation] = None
    safety_score: int = 85  # Mocked


class FIRLogCreate(BaseModel):
    tourist_id: int
    alert_details: dict


class AuthorityUser(BaseModel):
    username: str
    role: str