# 🏠 ahome API - Guide d'Intégration Mobile (Togo)

Cette API REST propulse l'application de location saisonnière **ahome**. Elle est conçue pour être performante, sécurisée et facile à intégrer dans des frameworks comme **Flutter**, **React Native** ou **Swift/Kotlin**.

## 🚀 Informations de base
- **Base URL** : `http://127.0.0.1:8000` (Remplacez par votre IP locale pour test sur appareil réel)
- **Documentation Interactive** : [Swagger UI](http://127.0.0.1:8000/docs)
- **Format d'échange** : JSON

---

## 🔐 Authentification (JWT)

L'API utilise des tokens JWT. Pour les routes protégées, ajoutez le header suivant :
`Authorization: Bearer <votre_token>`

### 1. Inscription
**POST** `/register`
Crée un compte utilisateur. Un code OTP sera envoyé par mail pour validation.
```json
{
  "email": "koffi.mensah@email.tg",
  "full_name": "Koffi Mensah",
  "password": "votre_mot_de_passe"
}
```
**Réponse** : `{ "id": "...", "email": "...", "full_name": "...", "is_verified": false }`

### 1.1 Vérification OTP
**POST** `/verify-otp`  
Validez le compte utilisateur avec le code reçu par mail.
```json
{
  "email": "koffi.mensah@email.tg",
  "otp_code": "123456"
}
```
**Réponse** : `{ "message": "Email verified successfully" }`

### 1.2 Renvoyer OTP
**POST** `/resend-otp?email=koffi.mensah@email.tg`  
Renvoie un nouveau code OTP si le précédent a expiré.
**Réponse** : `{ "message": "OTP resent successfully" }`

### 1.3 Mot de passe oublié (Demande OTP)
**POST** `/forgot-password`
Génère un OTP pour réinitialiser le mot de passe.
```json
{
  "email": "koffi.mensah@email.tg"
}
```
**Réponse** : `{ "message": "OTP for password reset sent." }`

### 1.4 Réinitialiser le mot de passe
**POST** `/reset-password`
Change le mot de passe en utilisant l'OTP reçu.
```json
{
  "email": "koffi.mensah@email.tg",
  "otp_code": "123456",
  "new_password": "nouveau_mot_de_passe"
}
```
**Réponse** : `{ "message": "Password reset successfully" }`

### 2. Connexion
**POST** `/login`
*Note : L'utilisateur doit avoir vérifié son email via l'OTP pour se connecter.*
```json
{
  "email": "koffi.mensah@email.tg",
  "password": "votre_mot_de_passe"
}
```
**Réponse** : `{ "access_token": "...", "token_type": "bearer" }`

### 3. Profil Utilisateur (Connecté)
**GET** `/me` (Login requis)
Récupère les informations de l'utilisateur actuellement authentifié via le token.
**Réponse** : 
```json
{
  "email": "koffi.mensah@email.tg",
  "full_name": "Koffi Mensah",
  "id": "uuid-v4-...",
  "is_verified": true
}
```

### 4. Modifier Profil
**PUT** `/me` (Login requis)
```json
{
  "full_name": "Koffi Mensah Modifié",
  "email": "koffi.new@email.tg"
}
```
*Note : Tous les champs sont optionnels.*

### 5. Changer Mot de Passe
**PUT** `/me/password` (Login requis)
```json
{
  "old_password": "votre_ancien_mdp",
  "new_password": "votre_nouveau_mdp"
}
```

---

## 🖼️ Gestion des Médias (Architecture Mobile)

Le flux d'upload est optimisé pour le mobile :
1. Envoyez votre fichier image (binaire) à `/upload`.
2. Récupérez les URLs (`baseUrl` pour l'affichage, `path` pour la DB).
3. Envoyez le `path` lors de la création de la propriété.

**POST** `/upload` (multipart/form-data)
- Champ : `file` (Image)
**Réponse** : 
```json
{
    "baseUrl": "http://127.0.0.1:8000/uploads/media/uuid.png",
    "path": "/uploads/media/uuid.png"
}
```

---

## 🏡 Propriétés

### Liste des propriétés (Togo)
**GET** `/properties/`
Retourne les villas, appartements et maisons d'hôtes à Lomé, Kpalimé, Kara, etc.

**Paramètres (Optionnels)** :
- `category` : Filtre par catégorie (ex: `trending`, `beachfront`, `city`, `luxury`)
- `search` : Recherche textuelle sur le titre ou la localisation (ex: `Lomé`)
- `bedrooms` : Nombre minimum de chambres (ex: 2)
- `bathrooms` : Nombre minimum de salles de bain (ex: 1)
- `guests` : Capacité d'accueil minimum (ex: 4)
- `wifi` : Filtrer par wifi (true/false)
- `pool` : Filtrer par piscine (true/false)

Exemple : `/properties/?category=trending&search=Lomé&pool=true&guests=2`

- Inclus l'objet `owner` (Propriétaire).
- `gallery` est renvoyé sous forme de `List<String>`.

### Mes Propriétés
**GET** `/properties/my-properties` (Login requis)
Retourne la liste des propriétés dont l'utilisateur connecté est le propriétaire.

### Détail d'une propriété
**GET** `/properties/{property_id}`
Retourne les détails complets d'une propriété spécifique.

**Paramètres de chemin** :
- `property_id` : L'identifiant unique de la propriété (UUID).

Exemple : `/properties/uuid-v4-...`

### Créer une propriété (Login requis)
**POST** `/properties/`
```json
{
  "title": "Magnifique Villa à Lomé",
  "type": "villa",
  "location": "Lomé, Quartier Agbalépédogan",
  "price": 45000.0,
  "bedrooms": 3,
  "bathrooms": 2,
  "guests": 6,
  "wifi": true,
  "pool": true,
  "category": "luxury",
  "cover": "/uploads/media/cover_uuid.jpg",
  "gallery": ["/uploads/media/gal1.jpg", "/uploads/media/gal2.jpg"]
}
```

### Modifier une propriété (Login requis)
**PUT** `/properties/{property_id}`
Permet de mettre à jour partiellement ou totalement une propriété existante.

```json
{
  "price": 50000.0,
  "status": "maintenance"
}
```
*Note : Tous les champs sont optionnels.*

### Changer la visibilité (Quick Action)
**PUT** `/properties/{property_id}/toggle-visibility` (Login requis)
Bascule automatiquement le statut de la propriété :
- Si `available` -> devient `maintenance` (Masqué)
- Si `maintenance/draft` -> devient `available` (Visible)

---

## ❤️ Favoris (Nouveauté)

### Mes favoris
**GET** `/my-favoris` (Login requis)  
Récupère la liste des propriétés que l'utilisateur connecté a mises en favoris.  
**Réponse** : `List<FavoriteOut>` (Inclus l'objet `property` complet).

### Ajouter aux favoris
**POST** `/add-favoris/{property_id}` (Login requis)  
Ajoute la propriété spécifiée à la liste des favoris de l'utilisateur.  
**Paramètres de chemin** :  
- `property_id` : L'identifiant unique de la propriété (UUID).

### Retirer des favoris
**DELETE** `/remove-favoris/{property_id}` (Login requis)  
Supprime la propriété spécifiée de la liste des favoris de l'utilisateur.  
**Paramètres de chemin** :  
- `property_id` : L'identifiant unique de la propriété (UUID).

---

## 📅 Réservations

### Créer une réservation
**POST** `/bookings`
L'API calcule automatiquement le prix total et vérifie les conflits de dates.
**Règles métiers** :
- Impossible de réserver son propre bien.
- Vérification automatique de l'Overlap (chevauchement).

**Request** :
```json
{
  "property_id": "uuid_de_la_propriete",
  "check_in": "2024-12-20",
  "check_out": "2024-12-25"
}
```

### Mes réservations
**GET** `/my-bookings` (Login requis) : Liste vos réservations passées et futures.

### Détail d'une réservation
**GET** `/bookings/{booking_id}` (Login requis)
Retourne les détails d'une réservation spécifique.
*Seul le voyageur ou le propriétaire peut voir la réservation.*

---

## 🛠 Données de Test (Togo Context)
Pour remplir votre application mobile avec 10 utilisateurs togolais et 100 propriétés d'exception style "Pinterest" :
```bash
source .venv/bin/activate
export PYTHONPATH=$PYTHONPATH:.
python3 seed.py
```

---
*Développé avec ❤️ par l'équipe ahome.*