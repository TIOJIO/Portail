📄 docs/SETUP.md
# 📌 GeoTasks - Documentation complète d'installation et configuration

## 1) Présentation du projet

GeoTasks est une application web permettant de gérer des projets (CRUD) avec :

- **Backend** : FastAPI (API REST)
- **Base de données** : PostgreSQL
- **Interface admin DB** : pgAdmin
- **Frontend** : HTML / CSS / JavaScript (via Nginx)
- **Authentification** : Authentik (SSO OAuth2 / OIDC)
- **Cache / broker** : Redis (nécessaire pour Authentik)
- **Orchestration** : Docker + Docker Compose

Objectif :
- Construire une application complète en environnement conteneurisé
- Comprendre et maîtriser l’intégration **SSO Authentik + OIDC**
- Mettre en place un système d’authentification moderne basé sur tokens JWT

---

## 2) Architecture du projet

Structure recommandée :


geotasks/
│
├── backend/
│ ├── Dockerfile
│ ├── requirements.txt
│ └── app/
│ ├── main.py
│ ├── database.py
│ ├── models.py
│ ├── crud.py
│ ├── schemas.py
│ └── security.py
│
├── frontend/
│ ├── index.html
│ ├── callback.html
│ ├── app.js
│ └── style.css
│
├── db/
│ └── init.sql
│
├── docs/
│ └── SETUP.md
│
├── docker-compose.yml
└── README.md


---

## 3) Objectifs techniques

Le projet couvre les compétences suivantes :

### Backend (FastAPI)
- API REST CRUD
- Connexion PostgreSQL
- Sécurisation des routes via JWT

### PostgreSQL
- tables, index
- scripts init.sql
- optimisation via indexes

### Authentik (SSO)
- Fournisseur OAuth2 / OIDC
- Application liée à un Provider
- Redirection frontend via authorization code flow

### Frontend (HTML/JS/CSS)
- Redirection login vers Authentik
- Callback OIDC
- Stockage token en localStorage
- Appels API sécurisés

### DevOps
- Docker / Docker Compose
- pgAdmin
- Redis
- gestion des volumes persistants

---

## 4) Lancement du projet avec Docker Compose

### Commande principale

Dans le dossier racine :

```bash
docker compose up --build

Pour relancer en arrière plan :

docker compose up --build -d

Pour arrêter :

docker compose down

Pour arrêter + supprimer volumes (reset complet) :

docker compose down -v
5) Accès aux services
Service	URL
Frontend	http://localhost:8080
Backend (FastAPI docs)	http://localhost:8000/docs
Authentik	http://localhost:9000
pgAdmin	http://localhost:5050
6) Explication des volumes Docker (important)

Lorsqu'on fait docker compose up, Docker crée des volumes pour stocker les données persistantes :

PostgreSQL stocke ses données dans un volume
Authentik stocke sa configuration dans PostgreSQL
Redis stocke temporairement ses données
Pourquoi des volumes "cryptés" apparaissent ?

Docker peut générer des volumes anonymes si un service déclare un volume sans nom explicite.
Cela n’est pas forcément une erreur, mais c’est mieux de définir des volumes nommés dans le docker-compose.

Pour voir les volumes :

docker volume ls
7) Problème Dockerfile introuvable

Erreur fréquente :

failed to read dockerfile: open Dockerfile: no such file or directory

Cela signifie que :

le chemin build: dans docker-compose est incorrect
ou le Dockerfile n'existe pas au bon endroit
Solution

Vérifier que :

backend/Dockerfile

existe bien.

8) Authentik - Comprendre le fonctionnement (SSO / OIDC)

Authentik est un serveur d'identité (Identity Provider - IdP).
Il gère :

utilisateurs
login/password
MFA
OAuth2 / OIDC / SAML
tokens JWT

Notre application GeoTasks devient un client OAuth2/OIDC.

9) Flow OIDC utilisé dans ce projet
Étapes du processus
L'utilisateur clique sur "Se connecter"
Le frontend redirige vers Authentik /authorize/
Authentik affiche une page login

Une fois authentifié, Authentik renvoie vers :

http://localhost:8080/callback.html?code=XXXX
Le frontend récupère le code et appelle /token/
Authentik renvoie un access_token JWT
Le frontend stocke ce token dans localStorage
Le frontend appelle l'API FastAPI avec :
Authorization: Bearer <token>
Le backend valide le token via JWKS (clé publique Authentik)
10) Endpoints importants OIDC Authentik
OpenID configuration
http://localhost:9000/application/o/.well-known/openid-configuration

Cette URL renvoie un JSON avec :

authorization_endpoint
token_endpoint
jwks_uri
issuer

⚠️ Toujours vérifier cette URL en premier si Authentik ne fonctionne pas.

11) Configuration Authentik (étapes complètes)
Étape 1 : accéder à Authentik

Ouvrir :

http://localhost:9000

Authentik démarre généralement sur une page login.

Étape 2 : créer un Provider OAuth2 / OIDC

Dans Authentik :

Aller dans Applications
Cliquer sur Providers
Créer un provider de type :

✅ OAuth2/OpenID Provider

Renseigner :

Name : geotasks-provider
Client ID : geotasks-client
Client Secret : geotasks-secret

Redirect URIs (très important) :

http://localhost:8080/callback.html

⚠️ Si redirect URI est incorrect => login impossible.

Étape 3 : créer l'Application
Aller dans Applications
Cliquer sur Create
Name : GeoTasks
Slug : geotasks
Provider : geotasks-provider
Étape 4 : vérifier le fonctionnement OIDC

Tester dans navigateur :

http://localhost:9000/application/o/authorize/?client_id=geotasks-client&response_type=code&redirect_uri=http://localhost:8080/callback.html&scope=openid%20profile%20email

Si tout est OK :

tu dois voir une page login Authentik
12) Problèmes Authentik fréquents et solutions
Problème 1 : erreur 404 sur authorize

Exemple mauvais endpoint :

/application/o/geotasks/authorize/

Solution : endpoint correct :

/application/o/authorize/
Problème 2 : Authentik ne démarre pas (Redis Connection failed)

Logs :

Redis Connection failed... connecting to localhost:6379 refused

Cause :

Authentik essaie d’accéder à Redis en localhost au lieu du container Redis.

Solution docker-compose :

AUTHENTIK_REDIS__HOST=redis
Problème 3 : impossible de se connecter (Invalid password)

Authentik stocke ses utilisateurs dans PostgreSQL.
Si Authentik a déjà été lancé une fois, il garde la base via volume.

➡️ Pour reset Authentik complètement :

docker compose down -v
docker compose up --build
13) Créer ou modifier un utilisateur Authentik en ligne de commande
Création d’un super admin
docker exec -it authentik python -m manage shell -c "from authentik.core.models import User; u=User.objects.create(username='akadmin', name='Admin'); u.is_superuser=True; u.is_staff=True; u.set_password('Admin1234'); u.save(); print('Created admin:', u.username)"

⚠️ Important : éviter ! dans le mot de passe car bash interprète !.

Modifier le mot de passe d’un user existant
docker exec -it authentik python -m manage shell -c "from authentik.core.models import User; u=User.objects.get(username='akadmin'); u.set_password('Admin1234'); u.save(); print('Password updated for:', u.username)"
Supprimer un utilisateur
docker exec -it authentik python -m manage shell -c "from authentik.core.models import User; User.objects.filter(username='akadmin').delete(); print('User deleted')"
14) Configuration Frontend (login + callback)
Objectif
rediriger vers Authentik authorize endpoint
récupérer le code
échanger le code contre un token
stocker le token
frontend/index.html

Le bouton login doit appeler loginWithAuthentik().

frontend/app.js

L’URL utilisée doit être :

const AUTH_BASE = "http://localhost:9000/application/o/";

Endpoint authorize :

AUTH_BASE + "authorize/"
frontend/callback.html

Ce fichier :

lit code dans l’URL
appelle /token/
stocke access_token
redirige vers /
15) Problème CORS Backend

Erreur :

Access to fetch has been blocked by CORS policy
No 'Access-Control-Allow-Origin'

Cela signifie que FastAPI refuse les requêtes du frontend.

Correction FastAPI

Dans backend/app/main.py :

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Puis rebuild backend :

docker compose up --build backend
16) Backend - Validation du token JWT
Principe

Authentik fournit une URL JWKS contenant les clés publiques.
Le backend récupère ces clés et valide la signature du token.

JWKS URL exemple :

http://localhost:9000/application/o/jwks/
17) Checklist finale de fonctionnement
Authentik

✅ Authentik accessible sur http://localhost:9000
✅ Provider OAuth2 créé
✅ Redirect URI correct
✅ Application créée et liée au provider

Frontend

✅ bouton login redirige vers /authorize/
✅ callback.html récupère code
✅ callback échange code contre token
✅ token stocké dans localStorage

Backend

✅ CORS autorise http://localhost:8080
✅ API fonctionne sur http://localhost:8000/docs
✅ routes sécurisées vérifient Bearer token

18) Commandes utiles Docker

Voir les containers :

docker ps

Voir logs authentik :

docker logs authentik -f

Voir logs backend :

docker logs geotasks_backend -f

Stop complet :

docker compose down

Reset complet (supprime toutes les données) :

docker compose down -v
docker compose up --build
19) Conclusion

Ce projet met en place une architecture complète et moderne avec :

API REST FastAPI
PostgreSQL + pgAdmin
Authentik comme serveur SSO
OIDC Authorization Code Flow
Frontend simple HTML/JS
Docker Compose pour orchestration

Ce projet permet de maîtriser :

authentification SSO moderne
gestion de tokens JWT
sécurisation d’API
configuration d’un fournisseur OIDC
déploiement conteneurisé complet