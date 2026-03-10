from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, and_
from typing import List
from .. import schemas, models, auth
from ..database import get_db

router = APIRouter()

@router.post("/bookings", response_model=schemas.BookingOut)
def create_booking(
    booking: schemas.BookingCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    # 1. Get Property
    property = db.query(models.Property).filter(models.Property.id == booking.property_id).first()
    if not property:
        raise HTTPException(status_code=404, detail="Property not found")

    # Constraint: Cannot book own property
    if property.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot book your own property")

    # If using pending, we might NOT want to block overlap yet, or block it differently
    # For now, let's assume 'pending' doesn't block, but 'upcoming' does. 
    overlap = db.query(models.Booking).filter(
        models.Booking.property_id == booking.property_id,
        models.Booking.status.in_([models.BookingStatus.upcoming, models.BookingStatus.completed]),
        and_(
            booking.check_in < models.Booking.check_out,
            booking.check_out > models.Booking.check_in
        )
    ).first()

    if overlap:
        raise HTTPException(status_code=400, detail="Dates are already booked")

    # 3. Calculate Price
    delta = booking.check_out - booking.check_in
    nights = delta.days
    if nights <= 0:
        raise HTTPException(status_code=400, detail="Check-out must be after Check-in")
        
    total_price = nights * property.price

    # 4. Create Booking
    new_booking = models.Booking(
        **booking.dict(),
        user_id=current_user.id,
        total_price=total_price,
        status=models.BookingStatus.pending # Default to pending
    )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    
    # Assigner la propriété pour la réponse Pydantic (optimisation pour éviter une requête DB)
    new_booking.property = property
    
    return new_booking

@router.get("/my-bookings", response_model=List[schemas.BookingOut])
def get_user_bookings(
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    return db.query(models.Booking).options(
        joinedload(models.Booking.property).joinedload(models.Property.owner)
    ).filter(models.Booking.user_id == current_user.id).all()

@router.get("/bookings/{booking_id}", response_model=schemas.BookingOut)
def get_booking(
    booking_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    booking = db.query(models.Booking).options(
        joinedload(models.Booking.property).joinedload(models.Property.owner)
    ).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Vérification des droits : l'utilisateur doit être soit le voyageur, soit le propriétaire
    # Note: cela nécessite que la relation property soit chargée ou accessible
    if booking.user_id != current_user.id and booking.property.user_id != current_user.id:
         raise HTTPException(status_code=403, detail="Not authorized to view this booking")

    return booking

@router.put("/bookings/{booking_id}/status", response_model=schemas.BookingOut)
def update_booking_status(
    booking_id: str,
    status_update: schemas.BookingUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Charger la propriété pour vérifier l'owner
    booking = db.query(models.Booking).options(
        joinedload(models.Booking.property)
    ).filter(models.Booking.id == booking_id).first()
    
    if not booking:
         raise HTTPException(status_code=404, detail="Booking not found")

    # Initialiser property
    property = booking.property
    
    is_owner = property.user_id == current_user.id
    is_guest = booking.user_id == current_user.id
    
    if not is_owner and not is_guest:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    new_status = status_update.status
    
    # 1. Règles pour le Voyageur
    if is_guest and not is_owner:
        if new_status != models.BookingStatus.cancelled:
            raise HTTPException(status_code=400, detail="Guests can only cancel bookings")
        if booking.status == models.BookingStatus.completed:
             raise HTTPException(status_code=400, detail="Cannot cancel a completed booking")

    # 2. Règles pour le Propriétaire
    if is_owner:
        # Pas de restriction spécifique pour l'instant, le propriétaire a le contrôle principal
        pass
        
    booking.status = status_update.status
    db.commit()
    db.refresh(booking)
    return booking
