# Guide des modifications, critère par critère

Ce guide liste tout ce qu'il faut faire, en partant de `main`, pour répondre à chaque critère de la grille. Les étapes sont dans l'ordre : chacune s'appuie sur les précédentes.

La version complète existe déjà sur la branche locale `mvp-python` de Wary. Pour voir le code d'une étape : `git diff main mvp-python -- <fichier>`.

Règles pour toutes les étapes :
- une branche et une issue GitHub par étape, assignée au responsable ;
- des commits courts au verbe d'action (« Ajoute la page 404 ») ;
- `isort . && black .` puis `python -m pytest -q` avant chaque commit.

---

## Étape 0. Préparer le dépôt [Tous]

| Quoi | Où | Pourquoi |
| --- | --- | --- |
| Fusionner la branche de Marine | `git merge origin/feature/postgresql` | La grille impose PostgreSQL. Seul `requirements.txt` est en conflit : garder les lignes des deux côtés. |
| Créer une issue par étape de ce guide | GitHub, onglet Issues | Critères « cahier de labo » et « répartition des tâches » |

---

## Étape 1. Formatage isort + black [Wary]

Critère : Code, « code formaté isort + black ».

1. Ajouter `black` et `isort` dans `requirements.txt`.
2. Créer `pyproject.toml` à la racine :
   ```toml
   [tool.black]
   line-length = 100
   extend-exclude = "migrations"

   [tool.isort]
   profile = "black"
   line_length = 100
   skip_glob = ["*/migrations/*"]
   ```
3. Lancer `isort . && black .` et commiter seul (« Formate le code avec isort et black ») pour que ce gros changement ne se mélange pas au reste.

---

## Étape 2. Réglages par variables d'environnement [Marine]

Critères : Docker, base PostgreSQL ; sécurité de base.

Fichier `streamint/settings.py` :
- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` lus avec `os.getenv` (valeurs de développement par défaut).
- `DATABASES` : PostgreSQL si `DB_NAME` est défini, sinon SQLite. Les tests et un premier essai marchent alors sans base à installer.
- `STATIC_ROOT = BASE_DIR / "staticfiles"`, pour `collectstatic`.

Fichier `.env.example` (commité) : toutes les variables avec des valeurs d'exemple. Le vrai `.env` reste ignoré par git.

---

## Étape 3. Synchro en temps réel [Wary, Marine, Rayan]

Critères : fonctionnel du cahier des charges, qualité « objet ».

Déjà prêt sur `mvp-python`, découpé en trois parties : voir la section « Les 3 parties de la synchro » du doc partagé.

| Partie | Fichiers | Responsable |
| --- | --- | --- |
| Connexion à la salle | `rooms/consumers.py`, `rooms/routing.py`, `streamint/asgi.py` | Rayan |
| État de lecture | `rooms/lecture.py`, champs `position` et `position_updated_at` dans `rooms/models.py`, `static/js/salle.js` | Wary |
| Présence | `rooms/presence.py`, champ `is_connected` dans `rooms/models.py` | Marine |

Dans `settings.py` : `daphne` en premier dans `INSTALLED_APPS`, puis `channels`, et `ASGI_APPLICATION`.

---

## Étape 4. Conversion vidéo avec Celery [Rayan]

Critère : cours S03 (travail long dans un worker) ; qualité du code.

1. `requirements.txt` : `celery[redis]` et `channels-redis`.
2. Créer `streamint/celery.py` (application Celery qui lit les réglages `CELERY_*`) et l'importer dans `streamint/__init__.py`.
3. `settings.py` :
   - `REDIS_URL = os.getenv("REDIS_URL")` ;
   - si `REDIS_URL` est défini, `CHANNEL_LAYERS` passe en `channels_redis`, sinon il reste en mémoire ;
   - `CELERY_BROKER_URL = REDIS_URL` et `CELERY_TASK_ALWAYS_EAGER = not REDIS_URL` (sans Redis, la tâche s'exécute tout de suite).
4. `videos/models.py` : utiliser le champ `file` existant et ajouter les propriétés `hls_dir`, `hls_url` et `est_prete`. Le dossier HLS porte l'identifiant de la vidéo, pour que deux fichiers du même nom ne s'écrasent plus.
5. `videos/services.py` : `enregistrer_video`, `commande_ffmpeg` (720p, 480p et 360p, garder le son d'origine) et `convertir_en_hls` (statuts En traitement, Prête, Erreur).
6. Créer `videos/tasks.py` avec la tâche `convertir_video(video_id)`. Passer un id, pas l'objet.
7. `rooms/views.py`, dans `create_room` : remplacer le `threading.Thread` par
   `transaction.on_commit(lambda: convertir_video.delay(video.pk))`.

---

## Étape 5. Nettoyage du code [Rayan]

Critère : Code, « clair et concis, pas de commentaire inutile », « noms parlants ».

- Supprimer `streamint/views.py`, `videos/views.py`, `videos/urls.py` et `videos/templates/video/upload.html` : ils ne sont plus utilisés.
- `streamint/urls.py` : retirer `from .views import *`, la route `videos/` et le code commenté.
- Retirer les commentaires générés par Django (« Create your views here », etc.).
- `rooms/views.py` : `@require_POST` au lieu du test manuel de méthode, et des messages d'erreur à la place de `HttpResponse("Bad request")`.

---

## Étape 6. Appli web : pages d'erreur [Wary]

Critère : Appli web, « pages d'erreur 404 et 500 ».

- Créer `templates/404.html` et `templates/500.html` avec le style du site et un lien vers l'accueil.
- Elles ne s'affichent qu'avec `DEBUG=0`. Test : `settings.DEBUG = False` puis une URL inconnue doit renvoyer 404 et le texte de la page.

---

## Étape 7. Appli web : contrôle d'accès [Rayan]

Critère : Appli web, « pages sous contrôle d'accès (authentification, droits) ».

- Toutes les vues de `rooms/views.py` ont `@login_required`.
- `create_room` : `get_object_or_404(Video, pk=..., owner=request.user)`, pour ne diffuser que ses propres vidéos.
- Ajouter la vue `close_room` (POST, réservée au diffuseur) et sa route `rooms/<code>/close`.
- Dans `consumers.py` : refuser les anonymes, et seul le diffuseur envoie des commandes.

---

## Étape 8. Appli web : admin et compte par défaut [Marine]

Critères : Appli web, « admin exposée pour tous les modèles » ; README, « login par défaut admin / projetinfo1A ».

- `videos/admin.py` : enregistrer `Video` avec `list_display`, `list_filter` et `list_select_related = ("owner",)`.
- `rooms/admin.py` : `StreamSession` (participants en ligne dans la fiche) et `StreamParticipant`, chacun avec `list_select_related`.
- Créer la migration `users/migrations/0003_admin_par_defaut.py` : un `RunPython` qui crée `admin` / `projetinfo1A` (superuser) s'il n'existe pas. Toute nouvelle base l'a donc dès `migrate`.

---

## Étape 9. Appli web : pas de N+1 [Rayan]

Critère : Appli web, « pas de requêtes N+1 ».

- `detail` : `StreamSession.objects.select_related("video")`.
- `presence.liste_participants` : `.select_related("user")`.
- Admin : `list_select_related` (étape 8).
- Test avec `django_assert_max_num_queries` sur l'accueil.

---

## Étape 10. Interface : vidéo en cours de conversion [Wary]

Critère : fonctionnel ; expérience pendant la tâche Celery.

`templates/rooms/room.html` :
- utiliser `{{ video.hls_url }}` au lieu de construire le chemin à la main ;
- si la vidéo n'est pas prête : message « en cours de conversion » et `<meta http-equiv="refresh" content="5">` (le polling du cours) ;
- si elle est en erreur : un message d'erreur ;
- un bouton « Terminer la séance » pour le diffuseur ;
- `templates/rooms/index.html` : afficher les messages (`messages`) en haut de l'accueil ;
- `static/css/style.css` : appliquer le style des champs texte aux champs mot de passe, fichier et liste.

---

## Étape 11. Docker [Marine]

Critères : Docker (20 pts) et « Django dans Docker ».

| Fichier | Contenu | Critère couvert |
| --- | --- | --- |
| `Dockerfile` | `python:3.13-slim`, installation de FFmpeg, `pip install -r requirements.txt`, lancement avec `daphne -b 0.0.0.0 -p 8000 streamint.asgi:application` | runserver n'est pas utilisé |
| `docker/entrypoint.sh` | pour le service web : `migrate --noinput` puis `collectstatic --noinput`, puis `exec "$@"` | migrations automatiques au lancement |
| `docker/Caddyfile` | `/static/*` et `/media/*` servis depuis les volumes, le reste vers `web:8000` | statiques et médias par reverse proxy |
| `docker-compose.yaml` | services `proxy` (caddy, port 8080), `web`, `worker` (même image, commande `celery -A streamint worker`), `redis`, `db` (postgres:17 avec healthcheck) ; volumes `media`, `static`, `postgres_data` | PostgreSQL, médias persistants |
| `.dockerignore` | `.git`, `.venv`, `.env`, `media`, `db.sqlite3` | image propre |

Ne jamais lancer `makemigrations` dans Docker : les migrations se génèrent en local et se commitent.

Vérification : `cp .env.example .env`, `docker compose up --build`, puis le scénario complet sur http://localhost:8080 avec deux navigateurs.

---

## Étape 12. Tests [chacun sur sa partie]

Critère : cahier des charges (pytest) ; base de la CI.

| Fichier | Ce qu'il teste | Responsable |
| --- | --- | --- |
| `pytest.ini`, `rooms/conftest.py` | configuration et fixtures communes | Wary |
| `rooms/tests.py` | création, code, rôles, upload, fermeture, 404, N+1 | Wary |
| `rooms/test_salle.py` | connexion WebSocket, scénario de synchro | Rayan |
| `rooms/test_lecture.py` | commandes, état, retardataire | Wary |
| `rooms/test_presence.py` | entrée, sortie, liste | Marine |
| `videos/tests.py` | commande FFmpeg, conversion, échec | Rayan |
| `users/tests.py` | compte admin par défaut, pages d'admin | Marine |

---

## Étape 13. CI GitHub Actions, bonus +5 [Rayan]

Créer `.github/workflows/ci.yml`, lancé sur chaque push vers `main` et chaque PR :
1. service PostgreSQL ;
2. installation de Python 3.13, de FFmpeg et des dépendances ;
3. `isort --check .` et `black --check .` ;
4. `python manage.py check` et `python manage.py makemigrations --check --dry-run` (aucune migration manquante) ;
5. `python -m pytest -q` ;
6. second job : `docker build`.

---

## Étape 14. Documentation [Wary, graphe par Marine]

Critères : Gestion de projet, documentation (README).

Dans `README.md` :
- Roadmap : ce qui marche, ce qui reste à faire ;
- lancement avec Docker ;
- installation en local (Python 3.13, FFmpeg, venv, `migrate`) ;
- compte par défaut `admin` / `projetinfo1A` ;
- graphe des modèles en bloc `mermaid erDiagram` (GitHub l'affiche), à mettre à jour à chaque changement de modèle [Marine] ;
- commandes de test et de formatage ;
- organisation des dossiers.

Mettre aussi à jour le cahier des charges : PostgreSQL au lieu de SQLite, Celery et Docker [Wary].

---

## Étape 15. Suivi et soutenance [Tous]

Critères : Gestion de projet, suivi ; soutenance (note séparée).

- Fermer chaque issue avec la PR correspondante (`Closes #12` dans la description).
- Commenter les issues au fil de l'eau : problèmes rencontrés, décisions prises (c'est le cahier de labo).
- Soutenance : Marine présente Docker et la base, Rayan la chaîne vidéo et la synchro côté serveur, Wary la démo complète et l'interface. Répéter à trois avec la démo dans Docker.

---

## Récapitulatif par personne

| Wary | Marine | Rayan |
| --- | --- | --- |
| 1. isort + black | 0. Fusion PostgreSQL | 4. Celery et Redis |
| 3. Synchro : état de lecture | 2. Variables d'environnement | 3. Synchro : connexion |
| 6. Pages 404 et 500 | 3. Synchro : présence | 5. Nettoyage du code |
| 10. Interface de la salle | 8. Admin et compte par défaut | 7. Contrôle d'accès |
| 12. Tests de l'appli web | 11. Docker | 9. N+1 |
| 14. README et cahier des charges | 14. Graphe des modèles | 13. CI |
