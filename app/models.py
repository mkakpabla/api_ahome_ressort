from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, Date, DateTime, Enum, Text
from sqlalchemy.orm import relationship
import enum
import uuid
from datetime import datetime
from .database import Base

def generate_uuid():
    return str(uuid.uuid4())

class PropertyType(enum.Enum):
    apartment = "apartment"
    villa = "villa"
    hotel_room = "hotel_room"
    guest_house = "guest_house"

class Category(enum.Enum):
    trending = "trending"
    beachfront = "beachfront"
    city = "city"
    luxury = "luxury"

class PropertyStatus(enum.Enum):
    draft = "draft"
    available = "available"
    maintenance = "maintenance"
    archived = "archived"

class BookingStatus(enum.Enum):
    pending = "pending"
    upcoming = "upcoming"
    completed = "completed"
    cancelled = "cancelled"

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    full_name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_verified = Column(Boolean, default=False)
    otp_code = Column(String, nullable=True)
    otp_expires_at = Column(DateTime, nullable=True)

    properties = relationship("Property", back_populates="owner")
    bookings = relationship("Booking", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")

class Property(Base):
    __tablename__ = "properties"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    title = Column(String, index=True)
    type = Column(Enum(PropertyType))
    location = Column(String)
    price = Column(Float)
    period = Column(String, default="nuit")
    description = Column(Text)
    bedrooms = Column(Integer)
    bathrooms = Column(Integer)
    guests = Column(Integer)
    wifi = Column(Boolean, default=False)
    pool = Column(Boolean, default=False)
    category = Column(Enum(Category))
    status = Column(Enum(PropertyStatus), default=PropertyStatus.draft)
    
    # Médias
    cover = Column(String)
    gallery = Column(Text) # JSON string or comma separated

    owner = relationship("User", back_populates="properties")
    bookings = relationship("Booking", back_populates="property")
    favorites = relationship("Favorite", back_populates="property")

class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"))
    property_id = Column(String, ForeignKey("properties.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="favorites")
    property = relationship("Property", back_populates="favorites")

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(String, primary_key=True, default=generate_uuid)
    property_id = Column(String, ForeignKey("properties.id"))
    user_id = Column(String, ForeignKey("users.id"))
    check_in = Column(Date)
    check_out = Column(Date)
    total_price = Column(Float)
    status = Column(Enum(BookingStatus), default=BookingStatus.pending)

    property = relationship("Property", back_populates="bookings")
    user = relationship("User", back_populates="bookings")
