import datetime
from peewee import (
    Model,
    AutoField,
    BooleanField,
    CharField,
    DateTimeField,
    ForeignKeyField,
    FloatField,
    TextField,
    IntegerField,
)
from playhouse.sqlite_ext import JSONField
from .database import db


def utcnow_naive() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class BaseModel(Model):
    class Meta:
        database = db


class Tourist(BaseModel):
    id = AutoField()
    name = CharField(null=True, index=True)
    email = CharField(unique=True, index=True)
    password_hash = CharField(null=True)
    kyc_document_type = CharField(null=True)
    kyc_document_number = CharField(unique=True, null=True)
    safety_score = IntegerField(default=100, null=False)


class DigitalID(BaseModel):
    id = AutoField()
    tourist = ForeignKeyField(Tourist, backref="digital_id", on_delete="CASCADE")
    itinerary = JSONField(null=True)
    emergency_contacts = JSONField(null=True)
    chain_data = JSONField()
    valid_from = DateTimeField()
    valid_until = DateTimeField()


class AuthorityUser(BaseModel):
    id = AutoField()
    username = CharField(unique=True, index=True)
    hashed_password = CharField()
    department = CharField(null=True)
    role = CharField(null=True)


class TouristLocation(BaseModel):
    id = AutoField()
    tourist = ForeignKeyField(Tourist, backref="locations", on_delete="CASCADE")
    latitude = FloatField()
    longitude = FloatField()
    timestamp = DateTimeField(default=utcnow_naive)


class Alert(BaseModel):
    id = AutoField()
    tourist = ForeignKeyField(Tourist, backref="alerts", on_delete="CASCADE")
    alert_type = CharField()
    details = TextField()
    level = CharField()  # 'critical', 'high', 'medium'
    latitude = FloatField(null=True)
    longitude = FloatField(null=True)
    resolved = BooleanField(default=False)
    timestamp = DateTimeField(default=utcnow_naive)


class FIRLog(BaseModel):
    id = AutoField()
    tourist = ForeignKeyField(Tourist, backref="fir_logs", on_delete="CASCADE")
    logged_by = CharField()
    details = JSONField()
    timestamp = DateTimeField(default=utcnow_naive)
