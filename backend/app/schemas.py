from datetime import datetime, date
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, ConfigDict, EmailStr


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
    model_config = ConfigDict(from_attributes=True)
    id: int
    safety_score: int = 100


class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    user_id: int | str
    name: Optional[str] = None


class DemoLoginRequest(BaseModel):
    role: Literal["tourist", "authority"]
    email: Optional[EmailStr] = None


class DigitalIDBase(BaseModel):
    itinerary: Dict[str, Any]
    emergency_contacts: List[Dict[str, Any]]
    valid_from: datetime
    valid_until: datetime


class DigitalIDCreate(DigitalIDBase):
    pass


class DigitalID(DigitalIDBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tourist_id: int
    chain_data: List[Dict[str, Any]]


class TouristLocationBase(BaseModel):
    latitude: float
    longitude: float


class TouristLocationCreate(TouristLocationBase):
    notes: Optional[str] = None


class TouristLocation(TouristLocationBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tourist_id: int
    timestamp: datetime


class TouristProfile(BaseModel):
    id: int
    name: str
    email: EmailStr
    kyc_type: str
    kyc_masked: str
    safety_score: int
    itinerary: Dict[str, Any]
    emergency_contacts: List[Dict[str, Any]]
    valid_from: datetime
    valid_until: datetime
    chain_valid: bool
    latest_location: Optional[TouristLocation] = None


class TouristSearchResult(BaseModel):
    id: int
    name: str
    email: EmailStr
    safety_score: int
    status: str
    last_known_location: Optional[TouristLocation] = None


class FIRLogCreate(BaseModel):
    tourist_id: int
    alert_details: Dict[str, Any]
    logged_by: str = "Authority Officer"
    alert_id: Optional[int] = None


class AuthorityUser(BaseModel):
    username: str
    role: str
