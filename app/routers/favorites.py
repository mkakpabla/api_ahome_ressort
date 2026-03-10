from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import schemas, models, auth
from ..database import get_db

router = APIRouter(
    tags=["Favorites"]
)

@router.get("/my-favoris", response_model=List[schemas.FavoriteOut])
def get_my_favorites(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Récupère la liste des favoris de l'utilisateur connecté.
    """
    favorites = db.query(models.Favorite).filter(models.Favorite.user_id == current_user.id).all()
    return favorites

@router.post("/add-favoris/{property_id}", status_code=status.HTTP_201_CREATED)
def add_favorite(
    property_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Ajoute une propriété aux favoris de l'utilisateur.
    """
    # Vérifier si la propriété existe
    property = db.query(models.Property).filter(models.Property.id == property_id).first()
    if not property:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Propriété non trouvée")

    # Vérifier si déjà en favori
    existing_favorite = db.query(models.Favorite).filter(
        models.Favorite.user_id == current_user.id,
        models.Favorite.property_id == property_id
    ).first()
    
    if existing_favorite:
        return {"message": "Déjà dans les favoris"}

    new_favorite = models.Favorite(
        user_id=current_user.id,
        property_id=property_id
    )
    db.add(new_favorite)
    db.commit()
    db.refresh(new_favorite)
    
    return {"message": "Ajouté aux favoris"}

@router.delete("/remove-favoris/{property_id}")
def remove_favorite(
    property_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Supprime une propriété des favoris de l'utilisateur.
    """
    favorite = db.query(models.Favorite).filter(
        models.Favorite.user_id == current_user.id,
        models.Favorite.property_id == property_id
    ).first()

    if not favorite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Favori non trouvé")

    db.delete(favorite)
    db.commit()
    
    return {"message": "Retiré des favoris"}
