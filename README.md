# Stream'Int

Stream'Int est une application web permettant de partager et de visionner des vidéos à plusieurs dans des salles de streaming.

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

L'application est accessible sur [http://localhost:8000](http://localhost:8000).

## Arrêt de l'application

```bash
docker compose down
```

Les données et les vidéos sont conservées dans les volumes Docker. Ne pas utiliser l'option `-v` pour les conserver.

## Redémarrage de l'application

```bash
docker compose up -d
```

En cas de modification du code ou des dépendances, utiliser `docker compose up --build -d`.
