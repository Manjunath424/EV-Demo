from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import get_settings

settings = get_settings()

DATABASE_URL = settings.DATABASE_URL

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    """Provide a database session to API endpoints."""
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all registered database tables."""
    from app import models

    Base.metadata.create_all(bind=engine)


def seed_demo_data():
    """Insert sample charging stations if the database is empty."""
    from app.models import Station

    db = SessionLocal()

    try:
        existing = db.query(Station).first()

        if existing:
            return

        demo_stations = [
            Station(
                name="ChargeWise Central",
                location="Bengaluru Central",
                connector_type="CCS2",
                power_kw=60,
                price_per_kwh=18.0,
                rating=4.8,
                available=True,
            ),
            Station(
                name="Green Energy Hub",
                location="Whitefield",
                connector_type="CCS2",
                power_kw=120,
                price_per_kwh=20.0,
                rating=4.7,
                available=True,
            ),
            Station(
                name="EV Fast Charge Point",
                location="Electronic City",
                connector_type="Type 2",
                power_kw=22,
                price_per_kwh=15.0,
                rating=4.5,
                available=False,
            ),
        ]

        db.add_all(demo_stations)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()