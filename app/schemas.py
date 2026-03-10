from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Optional
from datetime import date, datetime
from enum import Enum

class PropertyType(str, Enum):
    apartment = "apartment"
    villa = "villa"
    hotel_room = "hotel_room"
    guest_house = "guest_house"

class Category(str, Enum):
    trending = "trending"
    beachfront = "beachfront"
    city = "city"
    luxury = "luxury"

class PropertyStatus(str, Enum):
    draft = "draft"
    available = "available"
    maintenance = "maintenance"
    archived = "archived"

class BookingStatus(str, Enum):
    pending = "pending"
    upcoming = "upcoming"
    completed = "completed"
    cancelled = "cancelled"

# Authentication Schémas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str
    is_verified: bool

    class Config:
        from_attributes = True

class VerifyEmailRequest(BaseModel):
    email: EmailStr
    otp_code: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    email: EmailStr
    otp_code: str
    new_password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None

class PasswordUpdate(BaseModel):
    old_password: str
    new_password: str

class Token(BaseModel) :
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# Property Schémas
class PropertyBase(BaseModel):
    title: str
    type: PropertyType
    location: str
    price: float
    period: str = "nuit"
    description: Optional[str] = None
    bedrooms: int
    bathrooms: int
    guests: int
    wifi: bool = False
    pool: bool = False
    category: Category
    cover: str
    gallery: List[str]

class PropertyCreate(PropertyBase):
    pass

class PropertyUpdate(BaseModel):
    title: Optional[str] = None
    type: Optional[PropertyType] = None
    location: Optional[str] = None
    price: Optional[float] = None
    period: Optional[str] = "nuit"
    description: Optional[str] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    guests: Optional[int] = None
    wifi: Optional[bool] = None
    pool: Optional[bool] = None
    category: Optional[Category] = None
    cover: Optional[str] = None
    gallery: Optional[List[str]] = None
    status: Optional[PropertyStatus] = None

class PropertyOut(PropertyBase):
    id: str
    user_id: str
    owner: User
    status: PropertyStatus

    @validator('gallery', pre=True)
    def parse_gallery(cls, v):
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except:
                return v.split(',')
        return v

    class Config:
        from_attributes = True

# Favorite Schémas
class FavoriteOut(BaseModel):
    id: str
    property_id: str
    user_id: str
    created_at: datetime
    property: PropertyOut

    class Config:
        from_attributes = True

# Booking Schémas
class BookingCreate(BaseModel):
    property_id: str
    check_in: date
    check_out: date

class BookingUpdate(BaseModel):
    status: BookingStatus

class BookingOut(BaseModel):
    id: str
    property_id: str
    user_id: str
    check_in: date
    check_out: date
    total_price: float
    status: BookingStatus
    property: PropertyOut

    class Config:
        from_attributes = True
