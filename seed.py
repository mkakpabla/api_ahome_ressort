import json
import uuid
import random
from datetime import date, timedelta
from app.database import SessionLocal, engine
from app import models, auth

def seed_data():
    db = SessionLocal()
    
    # Nettoyage automatique pour eviter les doublons
    models.Base.metadata.drop_all(bind=engine)
    models.Base.metadata.create_all(bind=engine)

    print("--- Début du peuplement de la base de données (Togo) ---")

    # 1. Création de 10 Utilisateurs
    users = []
    password_hash = auth.get_password_hash("password123")
    
    togo_names = [
        "Michel AKPABLA", "Ama Adzo", "Kokou Agbessi", "Abla Mawuena", 
        "Kodjo Tchegnon", "Akossiwa Gbeblewu", "Yawo Aziafor", 
        "Essi Dzifa", "Folly Kougan", "Sena Afiwa"
    ]
    
    for i in range(10):
        user = models.User(
            email=f"user{i+1}@ahome.com",
            full_name=togo_names[i],
            hashed_password=password_hash,
            is_verified=True
        )
        db.add(user)
        users.append(user)
    
    db.commit()
    for u in users: db.refresh(u)
    print(f"✅ {len(users)} utilisateurs créés avec des noms togolais.")

    # 2. Création de 10 Propriétés par utilisateur (Total 100)
    property_types = list(models.PropertyType)
    categories = list(models.Category)
    togo_cities = ["Lomé", "Kpalimé", "Kara", "Atakpamé", "Aného", "Tsevié", "Sokodé"]
    
    property_adjectives = ["Magnifique", "Superbe", "Charmante", "Luxueuse", "Belle", "Confortable", "Spacieuse", "Moderne", "Authentique", "Accueillante"]
    property_nouns = {
        models.PropertyType.apartment: ["Appartement", "Studio", "Duplex", "Loft"],
        models.PropertyType.villa: ["Villa", "Résidence", "Maison de vacances", "Bungalow"],
        models.PropertyType.hotel_room: ["Chambre", "Suite", "Hébergement", "Espace"],
        models.PropertyType.guest_house: ["Maison d'hôtes", "Gîte", "Auberge", "Étape"]
    }

    # Listes d'images Unsplash VÉRIFIÉES pour éviter les liens brisés
    unsplash_exteriors = [
        "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800&q=80", # Maison luxe
        "https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=800&q=80", # Maison blanche
        "https://images.unsplash.com/photo-1570129477492-45c003edd2be?w=800&q=80", # Petite maison
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800&q=80", # Villa piscine
        "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=800&q=80", # Maison design
        "https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800&q=80", # Maison familiale
        "https://images.unsplash.com/photo-1598228723793-52759bba239c?w=800&q=80"  # Maison bois
    ]

    unsplash_interiors = [
        "https://images.unsplash.com/photo-1616137466211-f939a420be84?w=800&q=80", # Chambre moderne
        "https://images.unsplash.com/photo-1560448075-bb485b067938?w=800&q=80",   # Intérieur luxe
        "https://images.unsplash.com/photo-1554995207-c18c203602cb?w=800&q=80",    # Séjour lumineux
        "https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?w=800&q=80",  # Chambre beige
        "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800&q=80",  # Appartement moderne
        "https://images.unsplash.com/photo-1556228453-efd6c1ff04f6?w=800&q=80"     # Cuisine ouverte
    ]

    all_properties = []

    for user in users:
        for p_idx in range(1, 11):
            p_type = random.choice(property_types)
            p_noun = random.choice(property_nouns[p_type])
            p_adj = random.choice(property_adjectives)
            p_city = random.choice(togo_cities)
            
            p_title = f"{p_adj} {p_noun} à {p_city}"

            # Sélection d'images Unsplash
            cover_url = random.choice(unsplash_exteriors)
            # Sélectionner 3 images uniques pour la galerie
            gallery_urls = random.sample(unsplash_interiors, 3)
            
            prop = models.Property(
                user_id=user.id,
                title=p_title,
                type=p_type,
                location=p_city,
                price=random.uniform(25000, 250000),
                period="nuit",
                description=f"Une description magnifique pour cette propriété située à {p_city}. Idéal pour vos séjours au Togo.",
                bedrooms=random.randint(1, 5),
                bathrooms=random.randint(1, 3),
                guests=random.randint(2, 10),
                wifi=random.choice([True, False]),
                pool=random.choice([True, False]),
                category=random.choice(categories),
                cover=cover_url,
                gallery=json.dumps(gallery_urls),
                status=models.PropertyStatus.available
            )
            db.add(prop)
            all_properties.append(prop)
    
    db.commit()
    print(f"✅ {len(all_properties)} propriétés créées.")

    # 3. Création de 2 Réservations par utilisateur (Total 20)
    # On évite de réserver sa propre propriété
    for user in users:
        # Trouver des propriétés qui ne m'appartiennent pas
        other_props = [p for p in all_properties if p.user_id != user.id]
        
        for b_idx in range(1, 3):
            target_prop = random.choice(other_props)
            
            check_in = date.today() + timedelta(days=random.randint(1, 30))
            check_out = check_in + timedelta(days=random.randint(1, 5))
            
            nights = (check_out - check_in).days
            total_price = nights * target_prop.price
            
            booking = models.Booking(
                property_id=target_prop.id,
                user_id=user.id,
                check_in=check_in,
                check_out=check_out,
                total_price=total_price,
                status=models.BookingStatus.upcoming
            )
            db.add(booking)
    
    db.commit()
    print(f"✅ 20 réservations créées (2 par utilisateur).")
    print("--- Fin du peuplement ---")
    db.close()

if __name__ == "__main__":
    seed_data()
