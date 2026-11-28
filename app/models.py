from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)

from app.db import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    hashed_password = Column(String(255), nullable=True)

    role = Column(String(20), default="user", nullable=False)

    created_at = Column(DateTime(timezone=True), default=utc_now)


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
    )

    make = Column(String(100), nullable=False)

    model = Column(String(100), nullable=False)

    battery_capacity = Column(Float, nullable=False)

    current_soc = Column(Float, default=50.0)

    estimated_range = Column(Float, default=200.0)

    battery_temperature = Column(Float, default=25.0)

    created_at = Column(DateTime(timezone=True), default=utc_now)


class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    location = Column(String(255), nullable=False, index=True)

    connector_type = Column(String(50), nullable=False)

    power_kw = Column(Float, nullable=False)

    price_per_kwh = Column(Float, nullable=False)

    rating = Column(Float, default=0.0)

    available = Column(Boolean, default=True)

    latitude = Column(Float, nullable=True)

    longitude = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), default=utc_now)


class ChargingSession(Base):
    __tablename__ = "charging_sessions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
    )

    vehicle_id = Column(
        Integer,
        ForeignKey("vehicles.id"),
        nullable=True,
    )

    station_id = Column(
        Integer,
        ForeignKey("stations.id"),
        nullable=True,
    )

    start_soc = Column(Float, nullable=False)

    target_soc = Column(Float, nullable=False)

    energy_kwh = Column(Float, nullable=False)

    charging_cost = Column(Float, nullable=False)

    charging_duration_minutes = Column(Float, nullable=False)

    created_at = Column(DateTime(timezone=True), default=utc_now)