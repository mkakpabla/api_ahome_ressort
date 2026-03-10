from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
import json
from .. import schemas, models, auth
from ..database import get_db

router = APIRouter()

@router.get("/", response_model=List[schemas.PropertyOut])
def get_properties(
    category: Optional[str] = None,
    search: Optional[str] = None,
    bedrooms: Optional[int] = None,
    bathrooms: Optional[int] = None,
    guests: Optional[int] = None,
    wifi: Optional[bool] = None,
    pool: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    # Only show available properties for public listing
    query = db.query(models.Property).filter(models.Property.status == models.PropertyStatus.available)
    
    if category:
        query = query.filter(models.Property.category == category)
        
    if search:
        query = query.filter(
            or_(
                models.Property.title.ilike(f"%{search}%"),
                models.Property.location.ilike(f"%{search}%")
            )
        )
    
    if bedrooms:
        query = query.filter(models.Property.bedrooms >= bedrooms)
        
    if bathrooms:
        query = query.filter(models.Property.bathrooms >= bathrooms)
        
    if guests:
        query = query.filter(models.Property.guests >= guests)
        
    if wifi is not None:
        query = query.filter(models.Property.wifi == wifi)
        
    if pool is not None:
        query = query.filter(models.Property.pool == pool)
        
    return query.all()

@router.post("/", response_model=schemas.PropertyOut)
def create_property(
    property: schemas.PropertyCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    # Les URLs des images sont déjà transmises via le JSON (schemas.PropertyCreate)
    # L'application mobile envoie les URLs renvoyées par l'endpoint d'upload dédiée
    
    gallery_str = json.dumps(property.gallery)
    
    new_property = models.Property(
        title=property.title,
        type=property.type,
        location=property.location,
        price=property.price,
        period=property.period,
        description=property.description,
        bedrooms=property.bedrooms,
        bathrooms=property.bathrooms,
        guests=property.guests,
        wifi=property.wifi,
        pool=property.pool,
        category=property.category,
        cover=property.cover,
        gallery=gallery_str,
        user_id=current_user.id,
        status=models.PropertyStatus.available # Auto-publish for MVP
    )
    db.add(new_property)
    db.commit()
    db.refresh(new_property)
    return new_property

@router.get("/my-properties", response_model=List[schemas.PropertyOut])
def get_my_properties(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return db.query(models.Property).filter(models.Property.user_id == current_user.id).all()

@router.get("/{property_id}", response_model=schemas.PropertyOut)
def get_property(property_id: str, db: Session = Depends(get_db)):
    property = db.query(models.Property).filter(models.Property.id == property_id).first()
    if not property:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")
    return property

@router.put("/{property_id}", response_model=schemas.PropertyOut)
def update_property(
    property_id: str,
    property_update: schemas.PropertyUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # 1. Retrieve the property
    db_property = db.query(models.Property).filter(models.Property.id == property_id).first()
    if not db_property:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

    # 2. Check ownership
    if db_property.user_id != current_user.id:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this property")

    # 3. Update fields
    # Exclude unset fields (nulls) from the update
    # Use model_dump for Pydantic v2
    update_data = property_update.dict(exclude_unset=True)
    
    # Handle Gallery separately because it needs JSON serialization
    if "gallery" in update_data:
         gallery_list = update_data.pop("gallery")
         setattr(db_property, "gallery", json.dumps(gallery_list))

    for key, value in update_data.items():
        setattr(db_property, key, value)

    db.commit()
    db.refresh(db_property)
    return db_property

@router.post("/{property_id}/toggle-visibility", response_model=schemas.PropertyOut)
def toggle_property_visibility(
    property_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # 1. Retrieve the property
    db_property = db.query(models.Property).filter(models.Property.id == property_id).first()
    if not db_property:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

    # 2. Check ownership
    if db_property.user_id != current_user.id:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this property")

    # 3. Toggle Logic
    # If available -> maintenance (hide)
    # If anything else (draft, maintenance, archived) -> available (show)
    
    if db_property.status == models.PropertyStatus.available:
        db_property.status = models.PropertyStatus.maintenance
    else:
        db_property.status = models.PropertyStatus.available
        
    db.commit()
    db.refresh(db_property)
    return db_property