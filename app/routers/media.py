from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Request
from typing import List
import os
import uuid
from .. import auth

router = APIRouter()

UPLOAD_DIR = "uploads/media"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_media_file(
    request: Request,
    file: UploadFile = File(...),
    current_user: str = Depends(auth.get_current_user)
):
    try:
        # Extraire l'extension du fichier original
        file_extension = os.path.splitext(file.filename)[1]
        if not file_extension:
            file_extension = ".jpg" # Par défaut si pas d'extension
            
        # Générer un nom de fichier unique
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        # Sauvegarder le fichier binaire
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Construire la réponse structurée
        base_url = str(request.base_url).rstrip("/")
        path = f"/uploads/media/{unique_filename}"
        
        return {
            "baseUrl": f"{base_url}{path}",
            "path": path
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File upload failed: {str(e)}")
