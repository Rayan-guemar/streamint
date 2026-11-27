# Stream'int : reste à faire selon la grille

État au 25/11/2026, sur la branche locale `mvp-python` (rien n'est encore commité).
Les [x] sont codés et testés ; il reste à les relire, les commiter et les pousser.
Légende : [x] fait, [ ] à faire. Responsable entre crochets.

## Code (40 pts)

- [ ] Commiter `mvp-python` en plusieurs commits par thème, puis PR vers `main`. Messages de commit pertinents : un commit = un changement, verbe d'action (« Ajoute la page 404 ») [Tous]
- [x] Code formaté isort + black : config dans `pyproject.toml`, passer sur tout le projet [Wary]
- [ ] Noms parlants, variables utiles, objet [Tous, chacun sur sa partie]
- [ ] Code clair et concis, pas de commentaire inutile [Tous]
- [x] Supprimer le code mort : `streamint/views.py` (vues test et create_stream), `get_all_video_folders` et le code commenté de `videos/views.py`, `from .views import *` dans `streamint/urls.py` [Rayan]
- [x] Synchro découpée en 3 modules avec leurs tests (`consumers.py`, `lecture.py`, `presence.py`)

## Gestion de projet (20 pts)

### Suivi du projet
- [x] Cahier des charges (PDF dans le dépôt)
- [ ] Mettre à jour le cahier des charges : PostgreSQL au lieu de SQLite, Celery, Docker [Wary]
- [ ] Issues GitHub tenues au fil du projet (cahier de labo) : une issue par tâche de ce fichier [Wary crée, chacun commente les siennes]
- [ ] Répartition visible : chaque issue assignée à une personne [Tous]

### Documentation (README)
- [x] Roadmap : ce qui marche déjà [Wary]
- [x] Roadmap : ce qui reste à faire [Wary]
- [x] Installation en local (venv, requirements, FFmpeg, PostgreSQL, Redis) et avec Docker [Wary]
- [x] Login par défaut `admin` / `projetinfo1A` pour toute nouvelle base, créé par une migration [Marine]
- [x] Graphe des modèles à jour (User, Video, StreamSession, StreamParticipant) [Marine]

## Docker (20 pts) et Django dans Docker

- [x] Dockerfile : image Python avec FFmpeg, lancée avec daphne (pas runserver) [Marine]
- [ ] Lancer `docker compose up --build` une première fois et vérifier le scénario complet [Marine]
- [x] docker-compose : caddy, web, worker, redis, db [Marine]
- [x] Service PostgreSQL de base (branche `feature/postgresql`) [Marine]
- [x] Fusionner `feature/postgresql` (seul `requirements.txt` est en conflit) [Marine]
- [x] Réglages par variables d'environnement : SECRET_KEY, DEBUG, ALLOWED_HOSTS, base, Redis [Marine]
- [x] Statiques et médias servis par Caddy (`STATIC_ROOT`, `collectstatic`) [Marine]
- [x] Médias persistants : volume partagé entre web, worker et caddy [Marine]
- [x] Migrations appliquées automatiquement au lancement (script de démarrage) [Marine]
- [x] Migrations dans git, jamais générées dans Docker
- [x] Aucune migration manquante (`makemigrations --check` vide)

## Appli web Django (20 pts)

- [x] Site accessible sur /
- [x] Pages d'erreur 404 et 500 personnalisées [Wary]
- [x] L'utilisateur peut s'authentifier
- [x] Pages sous contrôle d'accès (connexion obligatoire, vidéos du propriétaire seulement)
- [x] Contrôle d'accès de l'upload et fermeture de salle réservée au diffuseur [Rayan]
- [x] Admin exposée pour tous les modèles (Video, StreamSession, StreamParticipant) [Marine]
- [x] Pas de N+1 : vérifier l'accueil et l'admin (`list_select_related`) [Rayan]
- [x] Aucune erreur de `manage.py check`

## Fonctionnel (cahier des charges et cours S03)

- [x] Créer une séance, rejoindre avec un code, rôles diffuseur / participant
- [x] Synchro lecture, pause, avance, retour par WebSocket
- [x] HLS en 720p, 480p, 360p avec le son d'origine
- [x] Conversion FFmpeg en tâche Celery à la place du thread [Rayan]
- [x] Channel layer Redis à la place de la mémoire [Rayan]
- [x] Dossier HLS nommé par id de vidéo (deux fichiers du même nom s'écrasent) [Rayan]
- [x] Message « conversion en cours » tant que la vidéo n'est pas prête [Wary]
- [ ] Tester la baisse de qualité sur réseau faible pour la démo [Wary]

## CI/CD (bonus +5)

- [x] GitHub Actions : isort et black en vérification, `manage.py check`, `makemigrations --check`, pytest [Rayan]
- [x] Construction de l'image Docker dans la CI [Rayan]

## Soutenance (note séparée)

- [ ] Marine : architecture Docker et base de données
- [ ] Rayan : chaîne vidéo (upload, Celery, FFmpeg, HLS) et synchro côté serveur
- [ ] Wary : démo du scénario complet, interface et lecture synchronisée
- [ ] Répétition à trois avec la démo dans Docker
