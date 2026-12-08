# Stream'Int

## Prérequis

- **Python 3.12 ou supérieur** (testé avec Python 3.13.5)
- **Git**
- **Docker**
- **Docker Compose**
- **FFmpeg** (conversion des vidéos)

---

## Prérequis

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ou Docker avec Docker Compose

## Installation et lancement

### 1. Récupérer le projet

```bash
git clone https://github.com/Rayan-guemar/streamint.git
cd streamint
```

### 2. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Renseigner un mot de passe dans la variable `DB_PASSWORD` du fichier `.env` avant le premier lancement.

### 3. Démarrer l'application

S'assurer que Docker est démarré, puis exécuter :

```bash
docker compose up --build -d
```

Les quatre services (Django, PostgreSQL, Redis et Celery) démarrent et les migrations Django sont appliquées automatiquement.

```bash
python manage.py migrate
```

Cette commande crée les tables nécessaires au fonctionnement de l'application dans la base PostgreSQL.

### 6. Créer un compte administrateur (facultatif)

```bash
python manage.py createsuperuser
```

### 7. Lancer le serveur Django

```bash
python manage.py runserver
```

- Application : http://127.0.0.1:8000/
- Administration : http://127.0.0.1:8000/admin/

### 8. Lancer le worker Celery

Dans un deuxième terminal, avec l'environnement virtuel activé :

```bash
celery -A streamint worker -l info
```

Le worker convertit les vidéos envoyées en HLS (1080p, 720p, 480p). Sans lui, une vidéo reste « en cours de conversion ».

---

## Arrêt de l'application

```bash
docker compose down
```

Les données et les vidéos sont conservées dans les volumes Docker. Ne pas utiliser l'option `-v` pour les conserver.

## Redémarrage de l'application

```bash
docker compose up -d
```

Une fois PostgreSQL prêt :

```bash
python manage.py migrate
python manage.py runserver
```

---

## Tests et formatage

Les tests utilisent la base PostgreSQL lancée avec `docker compose up -d`.

```bash
python -m pytest -q
```

Avant chaque commit :

```bash
isort .
black .
```

---

## Roadmap

### Ce qui marche

- Inscription, connexion et déconnexion
- Création d'une séance à partir d'une vidéo existante ou d'un nouvel upload
- Code de séance pour inviter les participants
- Rôles hôte et participant : seul l'hôte contrôle la lecture
- Lecture, pause et déplacement synchronisés par WebSocket (Django Channels et Redis)
- Conversion des vidéos en HLS par une tâche Celery
- Message « en cours de conversion » et rechargement automatique de la salle
- Bouton « Terminer la séance » pour l'hôte
- Pages d'erreur 404 et 500 personnalisées
- Base PostgreSQL

### Ce qui reste à faire

- Dockerfile et services web, worker et reverse proxy dans `docker-compose.yaml`
- Administration Django pour tous les modèles
- Compte administrateur par défaut `admin` / `projetinfo1A`
- Intégration continue avec GitHub Actions
- Graphe des modèles
- Tests de la conversion vidéo et de la synchronisation
