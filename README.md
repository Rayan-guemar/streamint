# Stream'Int

Stream'Int permet de regarder une vidéo à plusieurs, en même temps. L'hôte crée une séance, partage son code, et la lecture, la pause et les déplacements sont synchronisés chez tous les participants.

## Prérequis

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ou Docker avec Docker Compose

---

## Lancement avec Docker

### 1. Récupérer le projet

```bash
git clone https://github.com/Rayan-guemar/streamint.git
cd streamint
```

### 2. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Renseigner `DB_PASSWORD` et `SECRET_KEY` dans le fichier `.env` avant le premier lancement.

### 3. Démarrer l'application

```bash
docker compose up --build -d
```

Cinq services démarrent :

| Service | Rôle |
| --- | --- |
| `caddy` | reverse proxy, sert les fichiers statiques et les vidéos |
| `django` | application Django lancée avec Daphne |
| `celery` | worker qui convertit les vidéos avec FFmpeg |
| `postgres` | base de données |
| `redis` | messages entre Django, Celery et les WebSockets |

Les migrations et `collectstatic` sont lancés automatiquement au démarrage.

- Application : http://127.0.0.1:8000/
- Administration : http://127.0.0.1:8000/admin/

### Compte par défaut

Toute nouvelle base contient le compte administrateur `admin` / `projetinfo1A`.

### Arrêt

```bash
docker compose down
```

Les données et les vidéos sont conservées dans les volumes Docker. Ne pas utiliser l'option `-v` pour les conserver.

---

## Développement en local

Prérequis en plus : Python 3.13 et FFmpeg.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d postgres redis
python manage.py migrate
python manage.py runserver
```

Dans un deuxième terminal, lancer le worker Celery :

```bash
source .venv/bin/activate
celery -A streamint worker -l info
```

---

## Tests et formatage

Les tests utilisent la base PostgreSQL lancée avec `docker compose up -d postgres`.

```bash
python -m pytest -q
```

Avant chaque commit :

```bash
isort .
black .
```

La CI GitHub Actions vérifie le formatage, `manage.py check`, les migrations manquantes, les tests et la construction de l'image Docker.

---

## Modèles

```mermaid
erDiagram
    User ||--o{ Video : possede
    User ||--o{ StreamSession : anime
    User ||--o{ StreamParticipant : rejoint
    Video ||--o{ StreamSession : diffusee
    StreamSession ||--o{ StreamParticipant : contient
    Video {
        string title
        file file
        string status
        datetime created_at
    }
    StreamSession {
        string code
        string link
        bool is_active
        bool is_playing
        datetime created_at
        datetime ended_at
    }
    StreamParticipant {
        string role
        datetime joined_at
        datetime left_at
    }
```

---

## Roadmap

### Ce qui marche

- Inscription, connexion et déconnexion
- Création d'une séance à partir d'une vidéo existante ou d'un nouvel upload
- Code de séance pour inviter les participants
- Rôles hôte et participant : seul l'hôte contrôle la lecture
- Lecture, pause et déplacement synchronisés par WebSocket (Django Channels et Redis)
- Conversion des vidéos en HLS 720p, 480p et 360p par une tâche Celery
- Message « en cours de conversion » et rechargement automatique de la salle
- Bouton « Terminer la séance » pour l'hôte
- Pages d'erreur 404 et 500 personnalisées
- Administration Django pour tous les modèles
- Docker : Caddy, Django, Celery, PostgreSQL et Redis
- Intégration continue avec GitHub Actions

### Ce qui reste à faire

- Liste des participants connectés en direct
- Tests de la synchronisation par WebSocket

## Roadmap et suivi du projet

La planification du projet, la répartition des tâches et les
différentes étapes de développement sont détaillées dans
notre diagramme de Gantt :  https://docs.google.com/spreadsheets/d/16Tyl4d2gebljHgpSRGohi6xuB1QTRFIqEdyBKBk0VVs/edit?usp=sharing