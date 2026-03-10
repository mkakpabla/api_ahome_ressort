from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from .database import engine, Base
from .routers import auth, properties, bookings, media, favorites

# Création automatique des dossiers de stockage
os.makedirs("uploads/media", exist_ok=True)

# Création automatique des tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ahome API", description="API pour application de location saisonnière")

# Monter le dossier static pour servir les images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routes
app.include_router(auth.router, tags=["Authentication"])
app.include_router(media.router, tags=["Media"])
app.include_router(properties.router, prefix="/properties", tags=["Properties"])
app.include_router(favorites.router)
app.include_router(bookings.router, tags=["Bookings"])

@app.get("/")
def read_root():
    return {"message": "Welcome to ahome API"}
