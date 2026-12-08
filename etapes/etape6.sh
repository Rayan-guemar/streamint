#!/bin/sh
# Etape 6 : pages d'erreur 404 et 500 avec le GIF en fond
# A lancer depuis la racine du projet : sh etapes/etape6.sh

mkdir -p templates

ecrire_page() {
    fichier=$1
    numero=$2
    titre=$3
    texte=$4
    cat > "$fichier" <<HTML
{% load static %}
<!DOCTYPE html>
<html lang="fr">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Stream'int - $titre</title>
    <style>
        body {
            margin: 0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: Arial, sans-serif;
            color: white;
            text-align: center;
            background: black url("{% static 'img/erreur.gif' %}") center / cover no-repeat;
        }

        .message {
            background: rgba(0, 0, 0, 0.6);
            padding: 2rem 3rem;
            border-radius: 12px;
        }

        .numero {
            font-size: 5rem;
            font-weight: bold;
            margin: 0;
        }

        a {
            display: inline-block;
            margin-top: 1rem;
            padding: 0.6rem 1.2rem;
            border-radius: 8px;
            background: white;
            color: black;
            text-decoration: none;
        }
    </style>
</head>

<body>
    <main class="message">
        <p class="numero">$numero</p>
        <h1>$titre</h1>
        <p>$texte</p>
        <a href="/">Retour à l'accueil</a>
    </main>
</body>

</html>
HTML
    echo "$fichier écrit"
}

ecrire_page templates/404.html 404 "Page introuvable" "Cette page n'existe pas ou la séance est terminée."
ecrire_page templates/500.html 500 "Erreur du serveur" "Un problème est survenu de notre côté. Réessaie dans un instant."
