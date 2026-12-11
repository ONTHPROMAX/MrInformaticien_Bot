import os
import asyncio
import random
from dotenv import load_dotenv
import threading
from flask import Flask

# Mini serveur web pour Render gratuit
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot en ligne !"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

from telegram._inline.inlinekeyboardbutton import InlineKeyboardButton
from telegram._inline.inlinekeyboardmarkup import InlineKeyboardMarkup
from telegram._update import Update
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters

load_dotenv()
TOKEN = os.getenv("TOKEN")

import json

users = {}
FICHIER_USERS = "users_bot.json"
MON_ID = 7549204921

def sauver_users():
    try:
        with open(FICHIER_USERS, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
    except:
        pass

def charger_users():
    try:
        with open(FICHIER_USERS, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

users = charger_users()
def get_user(uid):
    uid = str(uid)
    if uid not in users:
        users[uid] = {"points": 0, "finis": [], "module": None, "leçon": 0, "quiz_score": 0, "examen_idx": 0, "examen_bon": 0, "nom": "", "username": ""}
    return users[uid]

# ============ AIDE POUR CRÉER LES COURS : LEÇON = (titre, texte) / QUIZ = (question, [options], bonne) ============
# Chaque parcours = 15 leçons + 15 quiz (1 quiz après chaque leçon) + 10 questions d'examen

PROGRAMME = {
    "initiation": {
        "nom": "🖥️ 1. INITIATION & INFORMATIQUE",
        "langues": "📚 *Ce parcours contient :*\n\n1. *Composants d'un ordinateur* : Processeur, Mémoire Vive (RAM), Stockage, Périphériques\n2. *Système d'exploitation* : Dossiers, fichiers, raccourcis, gestion de base\n3. *Outils bureautiques* : Traitement de texte, Tableur\n4. *Internet & Navigateurs* : Comment ça marche, comment chercher",
        "leçons": [
            ("L1 : C'est quoi un ordinateur ?", "🖥️ *L1/15 : C'est quoi un ordinateur ?*\n\nUn ordinateur = 3 choses :\n1. *Matériel* = Ce que tu touches : écran, clavier, souris.\n2. *Logiciel* = Ce que tu vois : Windows, WhatsApp.\n3. *Toi* = Le chef qui donne les ordres.\n\n💡 Exemple : Ton téléphone est un ordinateur. Écran = matériel, WhatsApp = logiciel, toi = chef.\n✍️ Exercice : Cite 3 matériels et 3 logiciels."),
            ("L2 : Le Processeur (CPU) - Le cerveau", "🧠 *L2/15 : Le Processeur, le cerveau*\n\nLe processeur = Le cerveau de l'ordinateur.\nC'est lui qui réfléchit, qui calcule, qui décide.\n\nPlus il est rapide (ex: 3 GHz), plus ton ordinateur est rapide.\n\n💡 Exemple : Si tu dois calculer 100 + 100, c'est ton cerveau qui le fait. Pour l'ordinateur, c'est le processeur.\n✍️ Exercice : Trouve le nom de ton processeur : Paramètres -> Système -> Informations."),
            ("L3 : La Mémoire Vive (RAM) - La table de travail", "🧠 *L3/15 : La RAM, la table de travail*\n\nLa RAM = Ta table de travail.\nQuand tu travailles, tu mets tes cahiers sur la table (RAM).\nQuand tu éteins, tu ranges tout, la table est vide.\n\nPlus tu as de RAM (4Go, 8Go, 16Go), plus tu peux ouvrir beaucoup d'applis en même temps sans que ça rame.\n\n💡 Différence : RAM = Temporaire, elle s'efface. Stockage = Permanent, ça reste."),
            ("L4 : Le Stockage - L'armoire", "🗄️ *L4/15 : Le Stockage*\n\nLe stockage = L'armoire où tu ranges pour toujours.\n2 types :\n- *Disque Dur (HDD)* : Moins cher, plus lent, plus grand.\n- *SSD* : Plus cher, 10x plus rapide, c'est ce qu'il faut aujourd'hui.\n\n💡 Exemple : Ton téléphone 64Go, 128Go, c'est son stockage. Tes photos restent même si tu éteins."),
            ("L5 : Les Périphériques", "⌨️ *L5/15 : Les Périphériques*\n\nPériphérique = Tout ce qui se branche à l'ordinateur.\n- *Entrée* : Clavier, Souris, Micro, Webcam -> Tu donnes des infos.\n- *Sortie* : Écran, Haut-parleur, Imprimante -> L'ordinateur te donne des infos.\n- *Entrée/Sortie* : Clé USB, Téléphone.\n\n✍️ Exercice : Chez toi, cite 2 périphériques d'entrée et 2 de sortie."),
            ("L6 : Le Codage des données - Binaire", "🔢 *L6/15 : Le Binaire, la langue de l'ordinateur*\n\nL'ordinateur ne comprend que 2 chiffres : 0 et 1.\nC'est comme Oui / Non, Allumé / Éteint.\n\nExemple :\n- La lettre A = 01000001\n- Le chiffre 5 = 00000101\n\nTout ce que tu vois (photo, vidéo, musique) n'est que des 0 et des 1 très longs.\n\nTu n'as pas besoin de tout calculer, mais tu dois comprendre que l'ordinateur ne parle que binaire."),
            ("L7 : Le Système d'exploitation (OS)", "💻 *L7/15 : Le Système d'Exploitation*\n\nL'OS = Le patron qui gère tout.\nSans lui, ton ordinateur ne sait rien faire.\n\nExemples : Windows (PC), Android (Téléphone), iOS (iPhone), Linux (Pros).\n\nC'est lui qui gère : l'écran, le clavier, les fichiers, le WiFi.\n\n💡 Si Windows est le patron, les logiciels (Word, Chrome) sont les employés."),
            ("L8 : Dossiers, Fichiers, Bureau", "📁 *L8/15 : Dossiers & Fichiers*\n\nImagine ta maison :\n- Dossier = Armoire\n- Fichier = Cahier dans l'armoire\n- Bureau = Ta table\n\nPour créer : Clic droit -> Nouveau -> Dossier\nPour renommer : Clic droit -> Renommer\nPour supprimer : Clic droit -> Supprimer (ça va dans la Corbeille)\n\n✍️ Exercice : Crée `Mes_Cours_Info` sur ton Bureau, dedans `Leçon_1`."),
            ("L9 : Les Raccourcis Clavier PRO", "⌨️ *L9/15 : Raccourcis*\n\nCtrl+C = Copier | Ctrl+V = Coller | Ctrl+X = Couper\nCtrl+Z = Annuler | Ctrl+S = Sauvegarder (le plus important !)\nCtrl+A = Tout sélectionner | Alt+Tab = Changer de fenêtre\nWindows+. = Emojis | Ctrl+T = Nouvel onglet\n\nUn pro ne touche presque jamais à la souris. Il fait tout au clavier, 10x plus vite."),
            ("L10 : Traitement de texte (Word)", "📝 *L10/15 : Traitement de texte*\n\nWord / Google Docs = Pour écrire des lettres, CV, devoirs.\n\nLes bases :\n- Gras (Ctrl+B), Italique (Ctrl+I), Souligné (Ctrl+U)\n- Taille de police, Couleur\n- Alignement : Gauche, Centre, Droite, Justifié\n- Enregistrer en PDF pour envoyer sans que ça bouge\n\n✍️ Exercice : Écris ton CV en 1 page sur Word et enregistre-le en PDF."),
            ("L11 : Tableur (Excel / Google Sheets)", "📊 *L11/15 : Le Tableur*\n\nExcel = Pour calculer, faire des tableaux, gérer l'argent.\n\nExemple :\nA1 = 1000 (ton argent)\nA2 = 500 (garba)\nA3 = =A1-A2 -> Ça affiche 500 automatiquement !\n\nFormules de base :\n- =SOMME(A1:A10) = Additionne tout\n- =MOYENNE(A1:A10) = La moyenne\n- =SI(A1>500;\"Riche\";\"Pauvre\") = Condition\n\nSi tu maîtrises Excel, tu peux déjà travailler dans un bureau !"),
            ("L12 : Internet, c'est quoi ?", "🌐 *L12/15 : Internet*\n\nInternet = Des millions d'ordinateurs connectés dans le monde.\nNavigateur = La porte : Chrome, Edge, Firefox.\n\nQuand tu tapes google.com, ton ordinateur demande au serveur de Google : \"Envoie-moi ta page\", et Google l'envoie.\n\nC'est comme commander au maquis : Tu demandes, on te sert."),
            ("L13 : Bien chercher sur Google", "🔍 *L13/15 : Bien chercher*\n\n❌ Mauvais : `comment on fait`\n✅ Bon : `comment créer un dossier sur Windows 11`\n\nPlus ta question est précise, plus la réponse est bonne. C'est pareil avec les IA !\n\nAstuce : Mets des guillemets pour une phrase exacte : `\"comment installer Python\"`\n\n✍️ Exercice : Cherche `Comment changer le fond d'écran Windows` et fais-le."),
            ("L14 : Les Navigateurs & Onglets", "🌐 *L14/15 : Navigateurs*\n\nUn navigateur a :\n- Barre d'adresse (en haut, là où tu mets google.com)\n- Onglets (pour ouvrir plusieurs sites)\n- Historique (pour retrouver les sites visités)\n- Favoris (pour garder tes sites préférés)\n\nConseil : Ne laisse jamais 20 onglets ouverts, ça rame. Ferme ceux que tu n'utilises pas."),
            ("L15 : Sécurité de base & Révision", "🛡️ *L15/15 : Sécurité + Révision*\n\n3 règles d'or :\n1. Ne clique JAMAIS sur \"Tu as gagné 1 million, clique ici !\"\n2. Ne donne JAMAIS ton mot de passe ou code OTP.\n3. Vérifie le lien : faceb00k.com = FAUX, facebook.com = Vrai.\n\n🎉 Tu as fini les 15 leçons ! Tu connais déjà : composants, OS, bureautique, Internet. Maintenant, passe l'EXAMEN FINAL pour avoir ton diplôme !"),
        ],
        "quiz": [
            ("L'ordinateur, c'est quoi ?", ["A) Que du matériel", "B) Matériel + Logiciel + Toi", "C) Que des fils"], 1),
            ("Le processeur, c'est ?", ["A) Le cerveau", "B) L'armoire", "C) La table"], 0),
            ("La RAM, c'est ?", ["A) Permanente", "B) La table de travail, temporaire", "C) L'imprimante"], 1),
            ("Le stockage, c'est ?", ["A) L'armoire, ça reste", "B) La table, ça s'efface", "C) Le clavier"], 0),
            ("Un périphérique d'entrée ?", ["A) Écran", "B) Clavier", "C) Haut-parleur"], 1),
            ("L'ordinateur ne comprend que ?", ["A) 0 et 1", "B) Le français", "C) 1 à 10"], 0),
            ("L'OS, c'est ?", ["A) Le patron qui gère tout", "B) Un jeu", "C) Un câble"], 0),
            ("Un dossier, c'est ?", ["A) Un cahier", "B) Une armoire", "C) Une table"], 1),
            ("Pour sauvegarder vite ?", ["A) Ctrl+S", "B) Ctrl+P", "C) Alt+F4"], 0),
            ("Word, c'est pour ?", ["A) Calculer", "B) Écrire des lettres, CV", "C) Jouer"], 1),
            ("Dans Excel, =SOMME(A1:A10) fait quoi ?", ["A) Additionne", "B) Efface", "C) Dessine"], 0),
            ("Internet, c'est ?", ["A) Un seul ordinateur", "B) Des millions d'ordinateurs connectés", "C) Un câble"], 1),
            ("Pour bien chercher, on fait ?", ["A) Question vague", "B) Question précise", "C) On ne cherche pas"], 1),
            ("Le navigateur, c'est ?", ["A) La porte pour aller sur Internet", "B) Un antivirus", "C) Un clavier"], 0),
            ("On te demande ton code OTP, tu fais quoi ?", ["A) Je donne", "B) Je ne donne JAMAIS", "C) Je demande à mon ami"], 1),
        ],
        "examen": [
            ("Le cerveau de l'ordinateur, c'est ?", ["A) RAM", "B) Processeur", "C) Stockage"], 1),
            ("La RAM s'efface quand on éteint ?", ["A) Oui", "B) Non", "C) Parfois"], 0),
            ("SSD, c'est ?", ["A) Plus rapide que HDD", "B) Plus lent", "C) Pareil"], 0),
            ("Le clavier est un périphérique de ?", ["A) Sortie", "B) Entrée", "C) Ni l'un ni l'autre"], 1),
            ("Windows est un ?", ["A) Logiciel", "B) Système d'exploitation", "C) Matériel"], 1),
            ("Pour créer un dossier ?", ["A) Clic droit -> Nouveau -> Dossier", "B) Ctrl+P", "C) Alt+F4"], 0),
            ("Ctrl+Z, c'est ?", ["A) Sauvegarder", "B) Annuler", "C) Copier"], 1),
            ("Excel sert à ?", ["A) Écrire des lettres", "B) Calculer et faire des tableaux", "C) Regarder des films"], 1),
            ("faceb00k.com, c'est ?", ["A) Vrai", "B) Faux, c'est une arnaque", "C) Le nouveau Facebook"], 1),
            ("Le binaire, c'est ?", ["A) 0 et 1", "B) A et B", "C) 1 à 100"], 0),
        ]
    },
    "web": {
        "nom": "🌐 2. DÉVELOPPEMENT WEB",
        "langues": "📚 *Ce parcours contient :*\n\n1. *HTML5* : Balises sémantiques, titres, listes, liens, images, tableaux, formulaires\n2. *CSS3* : Couleurs, polices, marges, positionnement, responsive mobile\n3. *JavaScript* : Variables, fonctions, événements, DOM\n4. *PHP & MySQL* : Serveur, formulaires, base de données, PDO (anti-injection SQL)",
        "leçons": [
            ("L1 : C'est quoi un site web ?", "🌐 *L1/15 : C'est quoi un site ?*\n\nUn site = 3 couches :\n- HTML = Squelette (les os)\n- CSS = Peau + Habits (le beau)\n- JS = Muscles (ça bouge)\n\nQuand tu vas sur Facebook, tu vois un site web complet.\n\n💡 Exemple : Maison = Briques (HTML), Peinture (CSS), Électricité (JS)."),
            ("L2 : HTML5 - Les bases", "🌐 *L2/15 : HTML5 bases*\n\n```\n<h1>Gros titre</h1>\n<p>Paragraphe</p>\n<a href='google.com'>Lien</a>\n<img src='photo.jpg'>\n<button>Bouton</button>\n```\n\nChaque balise s'ouvre <h1> et se ferme </h1>. Comme une parenthèse.\n\n✍️ Exercice : Crée test.html dans Bloc-notes, colle ce code, double-clic."),
            ("L3 : HTML5 - Balises sémantiques", "🌐 *L3/15 : HTML Sémantique*\n\nAvant on mettait que des <div>. Maintenant on est précis :\n- <header> = En-tête\n- <nav> = Menu\n- <main> = Contenu principal\n- <footer> = Pied de page\n- <section> = Une partie\n- <article> = Un article\n\nGoogle aime ça, il comprend mieux ton site. C'est du HTML5 PRO."),
            ("L4 : HTML5 - Listes, Tableaux, Formulaires", "🌐 *L4/15 : Listes, Tableaux, Formulaires*\n\nListe : <ul><li>Garba</li><li>Alloco</li></ul>\nTableau : <table><tr><td>Nom</td><td>Ville</td></tr></table>\nFormulaire : <form><input type='text' placeholder='Ton nom'><button>Envoyer</button></form>\n\nC'est avec les formulaires qu'on se connecte à Facebook !"),
            ("L5 : CSS3 - Les bases", "🎨 *L5/15 : CSS bases*\n\nCSS = Rendre beau.\n\n```\nh1 { color: orange; text-align: center; font-size: 40px; }\n```\n\nTu choisis l'élément, puis tu lui donnes des ordres : couleur, taille, position.\n\n💡 Astuce : Clic droit -> Inspecter sur un site, tu vois le CSS des pros."),
            ("L6 : CSS3 - Couleurs, Polices, Marges", "🎨 *L6/15 : CSS design*\n\n- Couleur : color: red; / background: yellow;\n- Police : font-family: Arial; font-size: 18px;\n- Marges : margin: 20px; (dehors) / padding: 10px; (dedans)\n- Bordure : border: 2px solid black;\n\nExemple : margin = L'espace entre toi et ton voisin. padding = L'espace entre toi et ton habit."),
            ("L7 : CSS3 - Positionnement", "🎨 *L7/15 : Positionnement*\n\n- display: flex; = Mettre côte à côte facilement (le plus utilisé)\n- display: grid; = Mettre en grille comme un tableau\n- position: absolute; = Mettre exactement où tu veux\n- text-align: center; = Centrer\n\nAvec flex, tu peux centrer un bouton en 2 lignes, avant il fallait 20 lignes !"),
            ("L8 : CSS3 - Responsive Mobile", "📱 *L8/15 : Responsive*\n\nResponsive = Ton site s'adapte au téléphone ET à l'ordinateur.\n\n```\n@media (max-width: 600px) {\n  h1 { font-size: 20px; }\n}\n```\n\nÇa veut dire : Si l'écran est petit (téléphone), mets le titre plus petit.\n\nAujourd'hui, 80% des gens vont sur Internet avec leur téléphone. Si ton site n'est pas responsive, tu as perdu."),
            ("L9 : JavaScript - Variables", "⚡ *L9/15 : JS Variables*\n\n```\nlet nom = 'Othniel';\nlet age = 20;\nlet ville = 'Bouaké';\nconsole.log('Salut ' + nom);\n```\n\nVariable = Une boîte où tu ranges une info.\nlet = Tu peux changer plus tard. const = Tu ne changes plus."),
            ("L10 : JavaScript - Fonctions", "⚡ *L10/15 : JS Fonctions*\n\nFonction = Une recette que tu peux réutiliser.\n\n```\nfunction direBonjour(nom) {\n  alert('Salut ' + nom);\n}\ndireBonjour('Awa');\n```\n\nAu lieu d'écrire 10 fois la même chose, tu écris la fonction 1 fois et tu l'appelles 10 fois."),
            ("L11 : JavaScript - Événements", "⚡ *L11/15 : JS Événements*\n\nÉvénement = Quand l'utilisateur fait quelque chose.\n\n```\n<button onclick='direBonjour()'>Clique-moi</button>\n```\n\n- onclick = Quand on clique\n- onmouseover = Quand on passe la souris\n- onsubmit = Quand on envoie un formulaire\n\nC'est comme ça que Facebook sait que tu as cliqué sur J'aime."),
            ("L12 : JavaScript - DOM", "⚡ *L12/15 : JS DOM*\n\nDOM = Le site web vu comme un arbre.\nTu peux changer le site sans recharger la page.\n\n```\ndocument.getElementById('titre').innerHTML = 'Nouveau titre';\n```\n\nExemple : Tu cliques sur un bouton, le titre change tout seul. C'est du DOM."),
            ("L13 : PHP - Logique serveur", "🐘 *L13/15 : PHP*\n\nPHP = Le langage qui tourne sur le serveur (derrière).\n\n```\n<?php\n$nom = $_POST['nom'];\necho 'Salut ' . $nom;\n?>\n```\n\nQuand tu te connectes à Facebook, c'est PHP qui vérifie ton mot de passe dans la base de données."),
            ("L14 : MySQL + PDO - Anti-injection", "🗄️ *L14/15 : PHP + MySQL + PDO*\n\n❌ DANGEREUX : \"SELECT * FROM users WHERE nom = '\" . $nom . \"'\" -> Un hacker peut mettre `' OR 1=1` et voir tout !\n\n✅ SÉCURISÉ avec PDO (requêtes préparées) :\n```\n$stmt = $pdo->prepare('SELECT * FROM users WHERE nom = ?');\n$stmt->execute([$nom]);\n```\n\nAvec PDO, le hacker ne peut plus injecter. C'est OBLIGATOIRE pour un pro."),
            ("L15 : Projet Web Complet + Révision", "🏗️ *L15/15 : Projet Complet*\n\nTon projet : Un site pour vendre des habits.\n1. HTML = Structure : Titre, Photos, Bouton Commander\n2. CSS = Beau : Orange, Centré, Responsive\n3. JS = Quand on clique Commander, ça dit 'Merci !'\n4. PHP + MySQL = Enregistre la commande dans la base avec PDO\n\n🎉 Tu sais faire un vrai site ! Passe l'EXAMEN !"),
        ],
        "quiz": [
            ("Site web = ?", ["A) Que HTML", "B) HTML + CSS + JS", "C) Que CSS"], 1),
            ("Balise gros titre ?", ["A) <p>", "B) <button>", "C) <h1>"], 2),
            ("Balise sémantique pour pied de page ?", ["A) <footer>", "B) <header>", "C) <div>"], 0),
            ("Pour faire une liste ?", ["A) <table>", "B) <ul><li>", "C) <form>"], 1),
            ("CSS, c'est pour ?", ["A) Squelette", "B) Rendre beau", "C) Faire bouger"], 1),
            ("margin, c'est ?", ["A) Dedans", "B) Dehors, entre toi et voisin", "C) Couleur"], 1),
            ("Pour mettre côte à côte ?", ["A) display: flex", "B) color: red", "C) font-size"], 0),
            ("Responsive, c'est ?", ["A) S'adapte au téléphone", "B) Que pour PC", "C) Que pour TV"], 0),
            ("En JS, variable ?", ["A) let nom = 'Othniel'", "B) print(nom)", "C) echo nom"], 0),
            ("Fonction, c'est ?", ["A) Une recette réutilisable", "B) Un jeu", "C) Une image"], 0),
            ("onclick, c'est ?", ["A) Quand on clique", "B) Quand on dort", "C) Quand on éteint"], 0),
            ("DOM, c'est ?", ["A) Changer le site sans recharger", "B) Un antivirus", "C) Un câble"], 0),
            ("PHP tourne où ?", ["A) Sur ton téléphone", "B) Sur le serveur", "C) Nulle part"], 1),
            ("PDO, c'est pour ?", ["A) Éviter l'injection SQL", "B) Faire beau", "C) Faire bouger"], 0),
            ("Ordre pro ?", ["A) Laravel -> HTML", "B) HTML -> CSS -> JS -> PHP", "C) PHP -> HTML"], 1),
        ],
        "examen": [
            ("<header>, c'est ?", ["A) Pied de page", "B) En-tête", "C) Menu"], 1),
            ("<form>, c'est pour ?", ["A) Les formulaires", "B) Les images", "C) Les vidéos"], 0),
            ("En CSS, color: red fait quoi ?", ["A) Texte en rouge", "B) Fond rouge", "C) Rien"], 0),
            ("@media, c'est pour ?", ["A) Responsive", "B) Musique", "C) Vidéo"], 0),
            ("En JS, const, c'est ?", ["A) On ne change plus", "B) On change tout le temps", "C) Un jeu"], 0),
            ("function, c'est ?", ["A) Une recette", "B) Une image", "C) Un lien"], 0),
            ("Pour changer le titre avec JS ?", ["A) getElementById", "B) print", "C) echo"], 0),
            ("PHP, $_POST, c'est ?", ["A) Données du formulaire", "B) Une image", "C) Un style"], 0),
            ("Injection SQL, c'est ?", ["A) Un hacker qui met du code dans le formulaire", "B) Un virus", "C) Un jeu"], 0),
            ("PDO, on l'utilise pour ?", ["A) Sécurité", "B) Beauté", "C) Vitesse"], 0),
        ]
    },
    "prog_db": {
        "nom": "🖥️ 3. PROGRAMMATION & BDD",
        "langues": "📚 *Ce parcours contient :*\n\n1. *Algorithmique & Logique* : Décomposer, variables, if/else, boucles, tableaux, fonctions, récursivité\n2. *Python 3 / C* : Programmes complets, fichiers, POO\n3. *Bases de données & SQL* : Modèle relationnel, CREATE TABLE, SELECT, WHERE, JOIN, INSERT, UPDATE, DELETE",
        "leçons": [
            ("L1 : Algorithmique - Décomposer", "🧩 *L1/15 : Algorithmique*\n\nAlgorithmique = Découper un gros problème en petits problèmes.\n\nProblème : Faire du garba.\nDécomposition :\n1. Acheter attiéké\n2. Frire le poisson\n3. Couper les oignons\n4. Servir\n\nSi tu ne découpes pas, tu es perdu. Si tu découpes, c'est facile.\n\nC'est la compétence N°1 d'un développeur."),
            ("L2 : Variables", "📦 *L2/15 : Variables*\n\nVariable = Une boîte avec un nom.\n\n```python\nnom = 'Othniel'\nage = 20\nville = 'Bouaké'\n```\n\nTu ranges, et plus tard tu peux reprendre : print(nom) -> Affiche Othniel."),
            ("L3 : Conditions if/else", "🔀 *L3/15 : Conditions*\n\n```python\nargent = 1000\nif argent >= 500:\n    print('Tu peux acheter garba')\nelse:\n    print('Travaille encore')\n```\n\nif = Si, else = Sinon. C'est avec ça qu'on fait les bots : Si l'utilisateur tape /start, alors on dit Bonjour."),
            ("L4 : Boucles for", "🔁 *L4/15 : Boucle for*\n\n```python\nfor i in range(5):\n    print('Bonjour', i)\n```\n\nAu lieu d'écrire 5 fois Bonjour, tu dis 'Répète 5 fois'. Ne jamais répéter, faire répéter la machine."),
            ("L5 : Boucles while", "🔁 *L5/15 : Boucle while*\n\n```python\nargent = 0\nwhile argent < 1000:\n    print('Je travaille...')\n    argent += 100\nprint('J’ai 1000 !')\n```\n\nwhile = Tant que. Tant que tu n'as pas 1000, tu continues. Attention à ne pas faire une boucle infinie !"),
            ("L6 : Tableaux / Listes", "📋 *L6/15 : Tableaux*\n\n```python\namis = ['Awa', 'Koffi', 'Yao']\nprint(amis[0]) # Awa\nprint(amis[1]) # Koffi\namis.append('Aya') # Ajoute Aya\n```\n\nTableau = Une armoire avec plusieurs cases. Case 0, Case 1, Case 2. On commence toujours à 0 !"),
            ("L7 : Fonctions", "⚙️ *L7/15 : Fonctions*\n\n```python\ndef dire_bonjour(nom):\n    return 'Salut ' + nom\nprint(dire_bonjour('Awa'))\n```\n\nFonction = Recette. Tu l'écris 1 fois, tu l'utilises 100 fois. def = Définir."),
            ("L8 : Récursivité", "🪞 *L8/15 : Récursivité*\n\nRécursivité = Une fonction qui s'appelle elle-même.\n\n```python\ndef factorielle(n):\n    if n == 0:\n        return 1\n    return n * factorielle(n-1)\n```\n\nExemple : Pour compter 5,4,3,2,1, tu dis 'Compte 5, puis recommence avec 4'. C'est puissant, mais il faut toujours une condition d'arrêt, sinon ça ne s'arrête jamais !"),
            ("L9 : Python 3 - Les bases", "🐍 *L9/15 : Python 3*\n\nPython = Le langage le plus facile pour commencer.\n\n```python\nprint('Bonjour')\nnom = input('Ton nom ? ')\nprint('Salut', nom)\n```\n\nPython est utilisé pour : Bots Telegram, IA, Sites web, Automatisation."),
            ("L10 : Python - Lire/Écrire des fichiers", "📄 *L10/15 : Fichiers en Python*\n\n```python\n# Écrire\nwith open('notes.txt', 'w') as f:\n    f.write('J’ai appris Python')\n# Lire\nwith open('notes.txt', 'r') as f:\n    print(f.read())\n```\n\nC'est comme ça qu'on sauvegarde les données d'un programme."),
            ("L11 : Python - POO", "🏗️ *L11/15 : POO*\n\nPOO = Programmation Orientée Objet. On crée des modèles.\n\n```python\nclass Eleve:\n    def __init__(self, nom):\n        self.nom = nom\n    def saluer(self):\n        print('Salut, je suis', self.nom)\n\nawa = Eleve('Awa')\nawa.saluer()\n```\n\nClasse = Le moule (pour faire des gâteaux). Objet = Le gâteau lui-même."),
            ("L12 : Langage C - Les bases", "🔧 *L12/15 : Langage C*\n\nC = Le langage des pros, très rapide, très proche de la machine.\n\n```c\n#include <stdio.h>\nint main() {\n    printf('Bonjour Bouaké');\n    return 0;\n}\n```\n\nC'est avec C qu'on fait les systèmes d'exploitation, les jeux, les logiciels rapides. C'est plus dur que Python, mais ça te rend très fort."),
            ("L13 : BDD - Modèle relationnel", "🗄️ *L13/15 : Modèle relationnel*\n\nUne base de données = Plusieurs tableaux liés.\n\nTable Eleves : id (clé primaire), nom, ville\nTable Notes : id, eleve_id (clé étrangère), note\n\nClé primaire = La carte d'identité, unique.\nClé étrangère = Le lien qui dit 'Cette note appartient à cet élève'.\n\nSans clés, c'est le désordre. Avec clés, c'est propre."),
            ("L14 : SQL - CREATE & INSERT", "🗄️ *L14/15 : CREATE & INSERT*\n\n```sql\nCREATE TABLE eleves (\n  id INT PRIMARY KEY,\n  nom VARCHAR(100),\n  ville VARCHAR(100)\n);\nINSERT INTO eleves VALUES (1, 'Othniel', 'Bouaké');\n```\n\nCREATE = Créer la table. INSERT = Ajouter quelqu'un."),
            ("L15 : SQL - SELECT, JOIN, UPDATE, DELETE", "🗄️ *L15/15 : SQL Avancé*\n\n```sql\n-- Voir tout\nSELECT * FROM eleves;\n-- Filtrer\nSELECT * FROM eleves WHERE ville = 'Bouaké';\n-- Joindre 2 tables\nSELECT eleves.nom, notes.note FROM eleves JOIN notes ON eleves.id = notes.eleve_id;\n-- Modifier\nUPDATE eleves SET ville='Abidjan' WHERE nom='Othniel';\n-- Supprimer\nDELETE FROM eleves WHERE id=1;\n```\n\n🎉 Tu sais coder + gérer une BDD ! Passe l'EXAMEN !"),
        ],
        "quiz": [
            ("Algorithmique, c'est ?", ["A) Découper un problème", "B) Jouer", "C) Dessiner"], 0),
            ("Variable, c'est ?", ["A) Une boîte", "B) Un jeu", "C) Un câble"], 0),
            ("if, c'est ?", ["A) Sinon", "B) Si", "C) Toujours"], 1),
            ("for i in range(5), ça répète ?", ["A) 1 fois", "B) 5 fois", "C) 100 fois"], 1),
            ("while, c'est ?", ["A) Tant que", "B) Si", "C) Jamais"], 0),
            ("Dans un tableau, on commence à ?", ["A) 1", "B) 0", "C) 10"], 1),
            ("Fonction, c'est ?", ["A) Recette réutilisable", "B) Image", "C) Jeu"], 0),
            ("Récursivité, c'est ?", ["A) Fonction qui s'appelle elle-même", "B) Fonction qui dort", "C) Fonction qui mange"], 0),
            ("En Python, pour afficher ?", ["A) echo", "B) print", "C) show"], 1),
            ("Pour écrire dans un fichier ?", ["A) open('f','w')", "B) open('f','r')", "C) open('f','x')"], 0),
            ("POO, Classe, c'est ?", ["A) Le moule", "B) Le gâteau", "C) La farine"], 0),
            ("En C, pour afficher ?", ["A) print", "B) printf", "C) echo"], 1),
            ("Clé primaire, c'est ?", ["A) Unique, carte d'identité", "B) Un mot de passe", "C) Un jeu"], 0),
            ("CREATE TABLE, c'est pour ?", ["A) Créer une table", "B) Supprimer", "C) Voir"], 0),
            ("Pour voir les élèves de Bouaké ?", ["A) SELECT * WHERE ville='Bouaké'", "B) DELETE", "C) INSERT"], 0),
        ],
        "examen": [
            ("Décomposer, c'est ?", ["A) Couper en petits morceaux", "B) Mélanger", "C) Jeter"], 0),
            ("else, c'est ?", ["A) Si", "B) Sinon", "C) Toujours"], 1),
            ("for, c'est pour ?", ["A) Répéter un nombre connu", "B) Dormir", "C) Manger"], 0),
            ("while, il faut ?", ["A) Une condition d'arrêt", "B) Rien", "C) Un jeu"], 0),
            ("Tableau, amis[0], c'est ?", ["A) Le 1er", "B) Le 2ème", "C) Le dernier"], 0),
            ("def, c'est pour ?", ["A) Définir une fonction", "B) Supprimer", "C) Afficher"], 0),
            ("En Python, input, c'est pour ?", ["A) Demander à l'utilisateur", "B) Afficher", "C) Fermer"], 0),
            ("En POO, objet, c'est ?", ["A) Le gâteau", "B) Le moule", "C) La farine"], 0),
            ("Clé étrangère, c'est ?", ["A) Le lien entre 2 tables", "B) Un mot de passe", "C) Une clé de maison"], 0),
            ("JOIN, c'est pour ?", ["A) Joindre 2 tables", "B) Supprimer", "C) Créer"], 0),
        ]
    },
    "cyber": {
        "nom": "🔐 4. CYBERSÉCURITÉ",
        "langues": "📚 *Ce parcours contient :*\n\n1. *Hygiène numérique* : Mots de passe, MFA, mises à jour, phishing\n2. *Protection systèmes & données* : Sauvegardes 3-2-1, pare-feu, cloisonnement, comptes admin\n3. *Gestion de crise* : Ransomware, premiers réflexes",
        "leçons": [
            ("L1 : C'est quoi la cybersécurité ?", "🔐 *L1/15 : C'est quoi la cyber ?*\n\nCybersécurité = Protéger ton téléphone, ton PC, ton argent, tes photos contre les voleurs sur Internet.\n\nUn hacker = Un voleur qui ne casse pas ta porte, il passe par Internet.\n\nTu n'as pas besoin d'être un génie pour te protéger. Tu as juste besoin de bonnes habitudes."),
            ("L2 : Mots de passe robustes", "🔐 *L2/15 : Mots de passe*\n\n❌ 123456, othniel2005\n✅ Bouaké#2026!JadoreCoder\n\nRègles : 12 caractères min, Maj + min + chiffre + symbole, un différent par site.\n\nAstuce : Prends une phrase : 'J'aime coder à Bouaké en 2026' -> JaCàB#2026"),
            ("L3 : MFA / Double Authentification", "🛡️ *L3/15 : MFA*\n\nMFA = 2 serrures au lieu d'1.\nSerrure 1 = Mot de passe\nSerrure 2 = Code SMS / WhatsApp\n\nMême si on vole ton mot de passe, on ne peut pas entrer sans ton téléphone.\n\n✍️ Exercice : Active la 2FA sur WhatsApp + Facebook + Gmail AUJOURD'HUI."),
            ("L4 : Mises à jour", "🔄 *L4/15 : Mises à jour*\n\nQuand ton téléphone dit 'Mise à jour', ce n'est pas pour t'embêter.\nC'est pour boucher les trous que les hackers ont trouvés.\n\nSi tu ne fais pas tes mises à jour, tu laisses ta porte ouverte.\n\nFais-les toujours, vite."),
            ("L5 : Phishing - Hameçonnage", "🎣 *L5/15 : Phishing*\n\nPhishing = Pêcheur. Appât = 'Tu as gagné 1 million !'\nTu mord, tu cliques, il vole ton mot de passe.\n\nSignes : Lien bizarre faceb00k.com, pression 'Vite !', on te demande ton code OTP.\n\n⚠️ NE DONNE JAMAIS TON CODE OTP."),
            ("L6 : Reconnaître une arnaque", "👀 *L6/15 : Reconnaître une arnaque*\n\n- Fautes d'orthographe partout\n- On te met la pression\n- On te demande de l'argent vite\n- Le numéro est bizarre, pas officiel\n- Le lien ne correspond pas au vrai site\n\nSi tu as un doute, appelle la personne directement, ne réponds pas au message."),
            ("L7 : Sauvegardes - Règle 3-2-1", "💾 *L7/15 : Sauvegardes 3-2-1*\n\nRègle des pros :\n- 3 copies de tes fichiers importants\n- 2 sur des supports différents (PC + Clé USB)\n- 1 ailleurs (Google Drive, ailleurs)\n\nExemple : Tes photos de famille : 1 sur ton téléphone, 1 sur ton PC, 1 sur Google Drive.\n\nSi ton téléphone tombe dans l'eau, tu n'as rien perdu."),
            ("L8 : Cloisonner les réseaux", "🌐 *L8/15 : Cloisonner*\n\nCloisonner = Séparer.\n\n- WiFi Maison = Pour toi et ta famille\n- WiFi Invités = Pour les visiteurs, séparé\n- WiFi Pro = Pour le travail\n\nSi un invité a un virus, il ne contamine pas ton réseau pro.\n\nNe fais JAMAIS de Mobile Money sur un WiFi gratuit au marché."),
            ("L9 : Pare-feu (Firewall)", "🧱 *L9/15 : Pare-feu*\n\nPare-feu = Le vigile à l'entrée de ta maison.\nIl regarde qui veut entrer, et il bloque les inconnus.\n\nWindows a déjà un pare-feu. Ne le désactive JAMAIS.\n\nSi un logiciel te demande de désactiver le pare-feu pour l'installer, c'est un VIRUS."),
            ("L10 : Comptes utilisateurs / Admin", "👤 *L10/15 : Comptes Admin*\n\nNe navigue JAMAIS en Admin tous les jours.\n\n- Compte Admin = Le patron, il peut tout faire, tout installer, tout supprimer.\n- Compte Utilisateur = L'employé, il peut travailler mais pas tout casser.\n\nUtilise un compte Utilisateur pour aller sur Internet. Utilise Admin seulement pour installer.\n\nSi un virus arrive sur ton compte Utilisateur, il ne peut pas tout casser."),
            ("L11 : Ransomware - Rançongiciel", "🦠 *L11/15 : Ransomware*\n\nRansomware = Un virus qui bloque tous tes fichiers et qui te dit : 'Paye 500.000F sinon je supprime tout !'\n\nComment il arrive ? Tu cliques sur une pièce jointe bizarre, tu télécharges sur un site bizarre.\n\nNE PAYE JAMAIS. Si tu payes, ils vont te redemander encore."),
            ("L12 : Premiers réflexes en cas d'incident", "🚨 *L12/15 : Réflexes incident*\n\n1. Débranche Internet (coupe le WiFi / données)\n2. Ne paye rien, ne panique pas\n3. Change tes mots de passe depuis un autre appareil propre\n4. Préviens tes amis : 'C'était pas moi qui vous a envoyé ce lien !'\n5. Vérifie ton Mobile Money, appelle Orange/MTN/Wave si de l'argent est parti\n\nAgir VITE = Limiter les dégâts."),
            ("L13 : Protéger ses données personnelles", "🔒 *L13/15 : Données personnelles*\n\nNe mets JAMAIS sur Facebook/TikTok :\n- Ta carte d'identité\n- Ton numéro de compte\n- Ton adresse exacte\n- Ton mot de passe\n\nCe que tu mets sur Internet, même si tu supprimes, quelqu'un a peut-être déjà fait une capture d'écran. Réfléchis avant de poster."),
            ("L14 : Sécurité sur Mobile", "📱 *L14/15 : Sécurité Mobile*\n\n- Verrouille ton téléphone avec code + empreinte\n- N'installe que depuis Play Store / App Store officiel\n- Vérifie les autorisations : Pourquoi une appli de lampe torche veut accéder à tes contacts ? C'est bizarre !\n- Ne branche pas ton téléphone sur un port USB public pour charger, ça peut voler tes données. Prends ton chargeur."),
            ("L15 : Devenir un pro de la cyber + Révision", "🏆 *L15/15 : Devenir pro*\n\nPour devenir pro :\n1. Apprends les bases (ce cours)\n2. Pratique : Protège ton entourage, aide ta famille\n3. Continue : Apprends Linux, Réseaux, Python\n4. Passe des certifications gratuites sur Internet\n\n🎉 Tu es déjà plus protégé que 90% des gens ! Passe l'EXAMEN !"),
        ],
        "quiz": [
            ("Cybersécurité, c'est ?", ["A) Protéger contre les voleurs sur Internet", "B) Jouer", "C) Dessiner"], 0),
            ("Bon mot de passe ?", ["A) 123456", "B) Bouaké#2026!JadoreCoder", "C) Mon nom"], 1),
            ("MFA, c'est ?", ["A) 2 serrures", "B) 2 téléphones", "C) 2 mots de passe"], 0),
            ("Mise à jour, c'est pour ?", ["A) Boucher les trous de sécurité", "B) T'embêter", "C) Ralentir"], 0),
            ("Phishing, c'est ?", ["A) Un pêcheur qui vole ton mot de passe", "B) Un poisson", "C) Un jeu"], 0),
            ("Signe d'arnaque ?", ["A) On te met la pression", "B) On te parle calmement", "C) On te dit bonjour"], 0),
            ("Règle 3-2-1, c'est ?", ["A) 3 copies, 2 supports, 1 ailleurs", "B) 3 mots de passe", "C) 3 téléphones"], 0),
            ("Cloisonner, c'est ?", ["A) Séparer les réseaux", "B) Mélanger", "C) Supprimer"], 0),
            ("Pare-feu, c'est ?", ["A) Le vigile à l'entrée", "B) Un jeu", "C) Un antivirus"], 0),
            ("Pour naviguer, on utilise ?", ["A) Compte Admin", "B) Compte Utilisateur", "C) Pas de compte"], 1),
            ("Ransomware, c'est ?", ["A) Virus qui bloque tes fichiers et demande de l'argent", "B) Un jeu", "C) Un antivirus"], 0),
            ("En cas d'incident, 1er réflexe ?", ["A) Payer", "B) Couper Internet", "C) Dormir"], 1),
            ("Sur Facebook, on ne met pas ?", ["A) Sa carte d'identité", "B) Sa photo de profil", "C) Son prénom"], 0),
            ("Sur mobile, on installe depuis ?", ["A) Play Store officiel", "B) N'importe quel site", "C) WhatsApp"], 0),
            ("Pour devenir pro ?", ["A) Apprendre + Pratiquer + Aider", "B) Ne rien faire", "C) Regarder TikTok"], 0),
        ],
        "examen": [
            ("Bon mot de passe = ?", ["A) 12 caractères + Maj + min + chiffre + symbole", "B) 1234", "C) Mon nom"], 0),
            ("MFA, 2ème serrure = ?", ["A) Code SMS", "B) Ton nom", "C) Ta photo"], 0),
            ("Phishing, on te demande ?", ["A) Ton code OTP", "B) Ton âge", "C) Ta ville"], 0),
            ("3-2-1, 1 ailleurs = ?", ["A) Google Drive", "B) Ton téléphone", "C) Ton PC"], 0),
            ("WiFi gratuit pour Mobile Money ?", ["A) Oui", "B) Non, jamais", "C) Parfois"], 1),
            ("Pare-feu, on le désactive ?", ["A) Oui", "B) Jamais", "C) Pour installer"], 1),
            ("Compte Admin, c'est ?", ["A) Le patron, tout faire", "B) L'employé", "C) Un invité"], 0),
            ("Ransomware, on paye ?", ["A) Oui vite", "B) Non, jamais", "C) Parfois"], 1),
            ("En cas de piratage, on fait ?", ["A) On change mot de passe depuis un autre appareil", "B) On attend", "C) On paye"], 0),
            ("Données personnelles, on ne met pas ?", ["A) Son numéro de compte", "B) Son prénom", "C) Sa ville"], 0),
        ]
    },
    "astuces": {
        "nom": "🛠️ 5. ASTUCES & RESSOURCES (MÉMENTOS)",
        "langues": "📚 *Ce parcours contient :*\n\n1. *Terminal Linux / Bash* : Navigation, recherche, redirections\n2. *Git* : add, commit, merge, rebase, sauvegarder ton code\n3. *Mémentos Python 3 & SQL* : Syntaxe rapide sans tout mémoriser",
        "leçons": [
            ("L1 : C'est quoi le Terminal ?", "💻 *L1/15 : Terminal*\n\nLe Terminal = Tu parles directement à l'ordinateur avec des mots, sans souris.\n\nSur Windows : Cherche 'cmd' ou 'PowerShell'.\nSur Linux / Mac : Cherche 'Terminal'.\n\nAu début ça fait peur, mais c'est 10x plus rapide que la souris.\n\nLes pros utilisent le terminal tous les jours."),
            ("L2 : Navigation - pwd, ls, cd", "💻 *L2/15 : Navigation*\n\n```bash\npwd -> Où je suis ? (Montre-moi mon dossier)\nls -> Qu'est-ce qu'il y a ici ? (Liste)\ncd Mes_Cours -> Va dans le dossier Mes_Cours\ncd .. -> Remonte d'un dossier\n```\n\nC'est comme te déplacer dans ta maison : Tu demandes où tu es, tu regardes ce qu'il y a, tu vas dans une autre pièce."),
            ("L3 : Créer, Copier, Déplacer", "💻 *L3/15 : Créer, Copier*\n\n```bash\nmkdir MonProjet -> Crée un dossier\ntouch notes.txt -> Crée un fichier vide\ncp notes.txt copie.txt -> Copie\nmv notes.txt MonProjet/ -> Déplace\nrm notes.txt -> Supprime (attention, pas de corbeille !)\n```\n\n⚠️ rm, c'est définitif. Vérifie 2 fois avant."),
            ("L4 : Recherche de fichiers", "🔍 *L4/15 : Recherche*\n\n```bash\nfind . -name '*.py' -> Trouve tous les fichiers Python\n grep 'Bonjour' notes.txt -> Cherche le mot Bonjour dans le fichier\n```\n\nC'est comme demander à quelqu'un de chercher pour toi dans toute ta maison, en 2 secondes."),
            ("L5 : Redirections", "➡️ *L5/15 : Redirections*\n\n```bash\necho 'Bonjour' > notes.txt -> Écris Bonjour dans notes.txt (écrase)\necho 'Suite' >> notes.txt -> Ajoute Suite à la fin\ncat notes.txt -> Affiche le contenu\n```\n\n> = Écrase, >> = Ajoute. Ne confonds pas, sinon tu perds tout !"),
            ("L6 : Permissions & sudo", "🔐 *L6/15 : Permissions*\n\n```bash\nsudo apt update -> Je suis le patron, mets à jour\nchmod +x mon_script.py -> Rends-le exécutable\n```\n\nsudo = 'Je suis le patron, laisse-moi faire'. À utiliser avec prudence, le patron peut tout casser."),
            ("L7 : C'est quoi Git ?", "🌿 *L7/15 : Git*\n\nGit = La machine à remonter le temps pour ton code.\n\nTu codes, tu sauvegardes une version. Tu casses tout, tu reviens à la version d'avant.\n\nSans Git, si tu casses ton code, tu pleures.\nAvec Git, tu reviens en arrière en 1 commande."),
            ("L8 : Git - add & commit", "🌿 *L8/15 : Git add & commit*\n\n```bash\ngit init -> Je commence à suivre ce projet\ngit add . -> Je prépare tout à sauvegarder\ngit commit -m 'J’ai fini la Leçon 1' -> Je sauvegarde avec un message\n```\n\ncommit = Une photo de ton code à un moment donné. Mets toujours un message clair."),
            ("L9 : Git - log & status", "🌿 *L9/15 : Git log*\n\n```bash\ngit status -> Où j'en suis ? Qu'est-ce qui a changé ?\ngit log -> Montre-moi toutes mes sauvegardes\n```\n\nC'est comme ton historique WhatsApp, tu vois tout ce que tu as fait."),
            ("L10 : Git - Branches & merge", "🌿 *L10/15 : Branches*\n\nBranche = Une copie de ton projet pour tester sans casser le vrai.\n\n```bash\ngit branch nouvelle-fonction -> Crée une branche\ngit checkout nouvelle-fonction -> Va dessus\ngit merge nouvelle-fonction -> Ramène dans le vrai projet\n```\n\nC'est comme avoir 2 cahiers : Un propre, un brouillon. Quand le brouillon est bon, tu recopies dans le propre."),
            ("L11 : Git - rebase", "🌿 *L11/15 : Rebase*\n\nRebase = Ranger ton historique pour qu'il soit propre.\n\nmerge = Tu gardes tout l'historique, même le bazar.\nrebase = Tu ranges, tu mets tout en ligne droite, propre.\n\nPour débuter, utilise merge. Quand tu seras pro, tu apprendras rebase."),
            ("L12 : GitHub - Mettre en ligne", "🌐 *L12/15 : GitHub*\n\nGitHub = Le Facebook des codeurs. Tu mets ton code en ligne, tout le monde peut le voir.\n\n```bash\ngit remote add origin https://github.com/ton_nom/mon_projet\ngit push -u origin main -> Envoie en ligne\n```\n\nC'est comme ça que tu as mis tes 5 sites en ligne. C'est ton CV de développeur !"),
            ("L13 : Mémento Python 3", "🐍 *L13/15 : Mémento Python*\n\nGarde ça sous les yeux, pas besoin de tout mémoriser :\n\n```python\nprint('Bonjour')\nnom = input('Nom ? ')\nif age >= 18: print('Majeur')\nelse: print('Mineur')\nfor i in range(5): print(i)\ndef ma_fonction(): return 'Salut'\n```\n\nUn pro ne mémorise pas tout. Il a des mémentos, comme toi maintenant."),
            ("L14 : Mémento SQL", "🗄️ *L14/15 : Mémento SQL*\n\nGarde ça :\n\n```sql\nSELECT * FROM eleves;\nSELECT * FROM eleves WHERE ville='Bouaké';\nINSERT INTO eleves VALUES (1,'Awa','Abidjan');\nUPDATE eleves SET ville='Abidjan' WHERE nom='Awa';\nDELETE FROM eleves WHERE id=1;\nSELECT eleves.nom, notes.note FROM eleves JOIN notes ON eleves.id=notes.eleve_id;\n```\n\nAvec juste ça, tu peux faire 90% des requêtes."),
            ("L15 : Organiser son PC + Révision", "📂 *L15/15 : Organisation*\n\nRange ton PC :\nMes_Projets / Mes_Sites_Web / Mes_Bots / Mes_Cours\n\nNomme bien : Cours_Python_Leçon1.docx, pas Nouveau document (1).docx\n\nSauvegarde : PC + Clé USB + Google Drive (règle 3-2-1)\n\n🎉 Tu as les mémentos des pros ! Passe l'EXAMEN !"),
        ],
        "quiz": [
            ("Terminal, c'est ?", ["A) Parler à l'ordinateur avec des mots", "B) Un jeu", "C) Un antivirus"], 0),
            ("pwd, c'est ?", ["A) Où je suis ?", "B) Qui je suis ?", "C) Quoi faire ?"], 0),
            ("mkdir, c'est ?", ["A) Créer un dossier", "B) Supprimer", "C) Copier"], 0),
            ("find, c'est pour ?", ["A) Chercher des fichiers", "B) Jouer", "C) Dessiner"], 0),
            ("> et >>, différence ?", ["A) > écrase, >> ajoute", "B) Pareil", "C) >> écrase"], 0),
            ("sudo, c'est ?", ["A) Je suis le patron", "B) Je suis invité", "C) Je dors"], 0),
            ("Git, c'est ?", ["A) Machine à remonter le temps pour le code", "B) Un jeu", "C) Un site de films"], 0),
            ("git add, c'est ?", ["A) Préparer à sauvegarder", "B) Supprimer", "C) Envoyer"], 0),
            ("git log, c'est ?", ["A) Voir les sauvegardes", "B) Supprimer", "C) Créer"], 0),
            ("Branche, c'est ?", ["A) Copie pour tester sans casser", "B) Un arbre", "C) Un câble"], 0),
            ("rebase, c'est ?", ["A) Ranger l'historique propre", "B) Supprimer tout", "C) Jouer"], 0),
            ("GitHub, c'est ?", ["A) Le Facebook des codeurs", "B) Un jeu", "C) Un antivirus"], 0),
            ("En Python, pour demander ?", ["A) input", "B) print", "C) echo"], 0),
            ("En SQL, pour voir ?", ["A) SELECT", "B) DELETE", "C) INSERT"], 0),
            ("Pour bien ranger, on fait ?", ["A) Dossiers + bons noms + 3 copies", "B) Tout sur le Bureau", "C) Rien"], 0),
        ],
        "examen": [
            ("cd .., c'est ?", ["A) Remonter d'un dossier", "B) Aller dans un dossier", "C) Supprimer"], 0),
            ("touch, c'est ?", ["A) Créer un fichier vide", "B) Supprimer", "C) Copier"], 0),
            ("grep, c'est ?", ["A) Chercher un mot dans un fichier", "B) Jouer", "C) Dessiner"], 0),
            ("cat, c'est ?", ["A) Afficher le contenu", "B) Supprimer", "C) Créer"], 0),
            ("git commit, c'est ?", ["A) Sauvegarder avec un message", "B) Supprimer", "C) Envoyer"], 0),
            ("git status, c'est ?", ["A) Où j'en suis ?", "B) Supprimer", "C) Créer"], 0),
            ("merge, c'est ?", ["A) Ramener une branche dans le vrai projet", "B) Supprimer", "C) Créer"], 0),
            ("git push, c'est ?", ["A) Envoyer en ligne", "B) Supprimer", "C) Télécharger"], 0),
            ("En Python, if, c'est ?", ["A) Si", "B) Sinon", "C) Toujours"], 0),
            ("En SQL, UPDATE, c'est ?", ["A) Modifier", "B) Supprimer", "C) Voir"], 0),
        ]
    },
    "conseils": {
        "nom": "📚 6. CONSEILS & EXERCICES",
        "langues": "📚 *Ce parcours contient :*\n\n1. *Pratique réelle* : Passer de la lecture passive à la pratique, problèmes progressifs (listes, chaînes, boucles, SQL complexes, mise en page web)\n2. *Débogage & Corrigés* : Comprendre tes erreurs, corrigés détaillés, bons réflexes",
        "leçons": [
            ("L1 : Lecture passive VS Pratique", "📖 *L1/15 : Passive VS Pratique*\n\nLecture passive = Tu lis, tu regardes, tu crois que tu sais. 2 jours après, tu as tout oublié.\n\nPratique réelle = Tu codes, tu te trompes, tu corriges, tu retiens.\n\nRègle : 20% lecture, 80% pratique. Regarde 2 min, code 10 min."),
            ("L2 : La méthode 30 minutes", "⏰ *L2/15 : 30 min*\n\nNe dis pas 'Je code 5h'. Tu vas abandonner.\nDis '30 min chaque jour, sans exception'.\n\n30 min x 30 jours = 15h. C'est comme ça qu'on devient pro.\n\nMets une alarme à 18h00 : 'Mon 30 min de code'."),
            ("L3 : Exercice - Listes", "📋 *L3/15 : Exercice Listes*\n\nProblème : Tu as une liste de notes : [10, 15, 8, 20, 12]. Trouve la moyenne.\n\nSolution en Python :\n```python\nnotes = [10, 15, 8, 20, 12]\nmoyenne = sum(notes) / len(notes)\nprint(moyenne) # 13.0\n```\n\n✍️ À toi : Fais la même chose avec tes propres notes."),
            ("L4 : Exercice - Chaînes", "🔤 *L4/15 : Exercice Chaînes*\n\nProblème : Compte combien de fois la lettre 'a' est dans 'Bouaké'.\n\n```python\nmot = 'Bouaké'\nprint(mot.count('a')) # 1\nprint(mot.upper()) # BOUAKÉ\nprint(mot.lower()) # bouaké\n```\n\nLes chaînes, c'est juste du texte. Tu peux les couper, les compter, les transformer."),
            ("L5 : Exercice - Boucles", "🔁 *L5/15 : Exercice Boucles*\n\nProblème : Affiche les nombres de 1 à 10, mais seulement les pairs.\n\n```python\nfor i in range(1, 11):\n    if i % 2 == 0:\n        print(i)\n```\n\n% = Reste de la division. Si le reste est 0, c'est pair."),
            ("L6 : Exercice - Mise en page Web", "🌐 *L6/15 : Exercice Web*\n\nProblème : Fais une carte de visite en HTML + CSS.\n\n```html\n<div style='border:2px solid orange; padding:20px; text-align:center;'>\n  <h1>Othniel</h1>\n  <p>Développeur à Bouaké</p>\n  <button>Me contacter</button>\n</div>\n```\n\n✍️ À toi : Change le nom, la couleur, mets ta ville."),
            ("L7 : Exercice - SQL Simple", "🗄️ *L7/15 : Exercice SQL Simple*\n\nProblème : Trouve tous les élèves de Bouaké qui ont plus de 10.\n\n```sql\nSELECT nom, note FROM eleves WHERE ville='Bouaké' AND note > 10;\n```\n\nAND = Et. OR = Ou. WHERE = Filtre."),
            ("L8 : Exercice - SQL Complexe", "🗄️ *L8/15 : Exercice SQL Complexe*\n\nProblème : Trouve le nom de l'élève + sa moyenne, pour chaque élève.\n\n```sql\nSELECT eleves.nom, AVG(notes.note) as moyenne\nFROM eleves JOIN notes ON eleves.id = notes.eleve_id\nGROUP BY eleves.nom;\n```\n\nJOIN = Joindre, GROUP BY = Grouper, AVG = Moyenne. C'est du niveau PRO."),
            ("L9 : Comprendre ses erreurs - Erreur de syntaxe", "❌ *L9/15 : Erreur de syntaxe*\n\nExemple :\n```python\nprint('Bonjour' # Oups, il manque )\n```\n\nPython te dit : SyntaxError. Ça veut dire : Tu as oublié une parenthèse, une guillemet, un deux-points.\n\nCorrigé : print('Bonjour')\n\nNe panique pas. Lis la dernière ligne en rouge, elle te dit où est l'erreur."),
            ("L10 : Erreur - Variable non définie", "❌ *L10/15 : NameError*\n\n```python\nprint(nom) # Erreur ! nom n'existe pas encore\nnom = 'Othniel'\n```\n\nPython te dit : NameError: name 'nom' is not defined.\n\nCorrigé : Définis d'abord, utilise après.\n```python\nnom = 'Othniel'\nprint(nom)\n```"),
            ("L11 : Erreur - Indentation", "❌ *L11/15 : Indentation*\n\nEn Python, les espaces comptent !\n\n```python\nif True:\nprint('Salut') # Erreur ! Il manque 4 espaces\n```\n\nCorrigé :\n```python\nif True:\n    print('Salut')\n```\n\nC'est comme un escalier, il faut toujours mettre les marches au bon endroit."),
            ("L12 : Les bons réflexes de débogage", "🔍 *L12/15 : Débogage*\n\nQuand ça ne marche pas :\n1. Lis l'erreur en rouge, la dernière ligne.\n2. Copie-la sur Google.\n3. Vérifie les parenthèses, guillemets, deux-points.\n4. Mets des print() partout pour voir où ça bloque.\n5. Demande à Meta AI / ChatGPT en copiant ton code + l'erreur.\n\nUn pro passe 80% de son temps à corriger des erreurs. C'est normal !"),
            ("L13 : Le mental - Ne te compare pas", "🧠 *L13/15 : Mental*\n\nTu vois un gars sur TikTok qui code vite ? Il a commencé il y a 5 ans.\nToi, il y a 1 semaine. C'est normal d'être lent.\n\nLe seul concurrent, c'est toi d'hier. Hier tu ne savais pas ce qu'est HTML, aujourd'hui tu sais. Tu as gagné."),
            ("L14 : Trouver des idées de projets", "💡 *L14/15 : Idées de projets*\n\nNe cherche pas une idée géniale. Cherche un problème autour de toi :\n- Ta maman oublie ses rendez-vous ? -> Bot qui rappelle.\n- Ton ami vend des habits ? -> Site pour lui.\n- Ton école veut annoncer les notes ? -> Petite appli.\n\nLes meilleurs projets aident quelqu'un que tu connais."),
            ("L15 : Ton plan 3 mois + Révision", "🚀 *L15/15 : Plan 3 mois*\n\nMois 1 : Initiation + HTML + CSS -> Premier site.\nMois 2 : Python + JS + SQL -> Premier bot.\nMois 3 : PHP + Laravel + Cyber -> Premier vrai projet client.\n\nTu es déjà en avance : Tu as 5 sites et 2 bots !\n\n🎉 Tu as fini tous les parcours ! Passe l'EXAMEN FINAL !"),
        ],
        "quiz": [
            ("Lecture passive, c'est ?", ["A) Lire sans coder, on oublie", "B) Coder beaucoup", "C) Jouer"], 0),
            ("Méthode pour progresser ?", ["A) 30 min chaque jour", "B) 5h une fois", "C) Ne pas coder"], 0),
            ("Pour la moyenne d'une liste ?", ["A) sum(liste)/len(liste)", "B) print(liste)", "C) len(liste)"], 0),
            ("Pour compter 'a' dans un mot ?", ["A) mot.count('a')", "B) mot.add('a')", "C) mot.delete"], 0),
            ("Pour les nombres pairs ?", ["A) i % 2 == 0", "B) i % 2 == 1", "C) i + 2"], 0),
            ("Pour faire une carte de visite ?", ["A) HTML + CSS", "B) Que Python", "C) Que SQL"], 0),
            ("Pour filtrer en SQL ?", ["A) WHERE", "B) JOIN", "C) GROUP BY"], 0),
            ("Pour la moyenne en SQL ?", ["A) AVG", "B) SUM", "C) COUNT"], 0),
            ("SyntaxError, c'est ?", ["A) Oubli de parenthèse/guillemet", "B) Ordinateur cassé", "C) Internet coupé"], 0),
            ("NameError, c'est ?", ["A) Variable utilisée avant d'être définie", "B) Internet coupé", "C) Clavier cassé"], 0),
            ("En Python, indentation, c'est ?", ["A) Les espaces comptent", "B) Ça ne compte pas", "C) C'est pour la beauté"], 0),
            ("1er réflexe débogage ?", ["A) Lire l'erreur en rouge", "B) Éteindre le PC", "C) Pleurer"], 0),
            ("Pour progresser, on se compare à ?", ["A) Soi d'hier", "B) Un pro de 5 ans", "C) Personne"], 0),
            ("Pour trouver une idée ?", ["A) Chercher un problème autour de soi", "B) Attendre une idée géniale", "C) Copier"], 0),
            ("Plan 3 mois, Mois 1 ?", ["A) Initiation + HTML + CSS", "B) Laravel", "C) Cyber avancée"], 0),
        ],
        "examen": [
            ("20% lecture, 80% ?", ["A) Pratique", "B) Dormir", "C) Jouer"], 0),
            ("30 min x 30 jours = ?", ["A) 15h", "B) 1h", "C) 100h"], 0),
            ("Pour la moyenne ?", ["A) sum/len", "B) print", "C) len"], 0),
            ("upper(), c'est ?", ["A) En majuscules", "B) En minuscules", "C) Supprimer"], 0),
            ("Pour les pairs, on utilise ?", ["A) %", "B) +", "C) -"], 0),
            ("En SQL, AND, c'est ?", ["A) Et", "B) Ou", "C) Non"], 0),
            ("En SQL, JOIN, c'est ?", ["A) Joindre 2 tables", "B) Supprimer", "C) Créer"], 0),
            ("SyntaxError, on fait ?", ["A) On vérifie parenthèses", "B) On éteint", "C) On pleure"], 0),
            ("Débogage, un pro passe ?", ["A) 80% de son temps à corriger", "B) 0%", "C) 100% à jouer"], 0),
            ("Meilleur projet, c'est ?", ["A) Celui qui aide quelqu'un", "B) Celui qui est compliqué", "C) Celui qui est cher"], 0),
        ]
    },
}

# ============ RÉEXPLICATIONS SUPER SIMPLES ============
REEXPLICATIONS = {
    ("initiation", 0): "Version simple : Ton ordi = Tes mains (matériel) + Tes pensées (logiciel) + Toi le chef.",
    ("web", 0): "Version simple : Site = Maison. HTML = Briques, CSS = Peinture, JS = Électricité.",
    ("prog_db", 0): "Version simple : Algorithmique = Découper un gros problème en petits morceaux.",
    ("cyber", 0): "Version simple : Cyber = Protéger ton téléphone et ton argent contre les voleurs sur Internet.",
    ("astuces", 0): "Version simple : Terminal = Parler à l'ordinateur avec des mots, sans souris.",
    ("conseils", 0): "Version simple : Ne lis pas seulement, code ! 20% lecture, 80% pratique.",
}

LISTE_COMMANDES = (
    "📋 *LISTE DES COMMANDES*\n\n"
    "/start - Présentation\n"
    "/apprendre - Choisir un parcours\n"
    "/progression - Voir tes points\n"
    "/score - Voir ton score\n"
    "/astuce - Astuce pro\n"
    "/aide - Liste des commandes\n"
    "/contact - Contacter le developpeur  Othniel Nathan 😎\n\n"
    "🏆 *Points :* ✅ Quiz = +5 | ❌ Mauvaise = -15 | 🎓 Cours validé = +10\n"
    "📝 *Examen :* 10 questions, il faut 7/10 (70%) pour valider"
)

# ============ CONTACT OTHNIEL NATHAN 😎 ============
TELEGRAM_DEV = "OnthPromax"
WHATSAPP_DEV = "2250574964990"

async def contacter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        q = update.callback_query
        await q.answer()
        await q.message.reply_text(
            "📞 *CONTACTER LE DÉVELOPPEUR*\n\n"
            "Tu veux parler à *Othniel Nathan* ?\n\n"
            "👨‍💻 Nom : Othniel Nathan\n"
            "📱 Telegram : @OnthPromax\n"
            "💬 WhatsApp : 0574964990\n\n"
            "Clique sur un bouton pour lui écrire !",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💬 Écrire sur WhatsApp", url="https://wa.me/2250574964990?text=Salut Othniel Nathan!")],
                [InlineKeyboardButton("📱 Écrire sur Telegram", url="https://t.me/OnthPromax")],
                [InlineKeyboardButton("🏠 Retour au menu", callback_data="retour_menu")]
            ]),
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            "📞 *CONTACTER OTHNIEL NATHAN*\n\n"
            "Telegram : @OnthPromax\n"
            "WhatsApp : 0574964990",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💬 WhatsApp", url="https://wa.me/2250574964990")],
                [InlineKeyboardButton("📱 Telegram", url="https://t.me/OnthPromax")],
            ]),
            parse_mode="Markdown"
        )

async def stats(update, context):
    if update.effective_user.id != MON_ID:
        await update.message.reply_text("⛔ Tu n'as pas le droit de voir ça.")
        return
    total = len(users)
    # On prend TOUS les utilisateurs, pas juste les 10 derniers
    liste = ""
    for i, u in enumerate(users.values(), 1):
        nom = u.get("nom", "-")
        if nom == "" or nom == "-":
            nom = "Utilisateur sans nom"
        liste += f"{i}. {nom}\n"
    
    if liste == "":
        liste = "Aucun utilisateur pour l'instant."

    await update.message.reply_text(
        f"📊 STATISTIQUES DE TON BOT\n\n"
        f"👥 Total d'utilisateurs (anciens + nouveaux) : {total}\n\n"
        f"📋 Liste de TOUS ceux qui ont déjà utilisé ton bot :\n{liste}\n\n"
        f"Ton lien : https://t.me/MrInformaticien_bot"
    )


# ============ HANDLERS ============

async def start(update, context):
    uid = str(update.effective_user.id)
    user = get_user(uid)
    # On force le nom à jour à chaque /start
    prenom = update.effective_user.first_name or "Inconnu"
    pseudo = update.effective_user.username or ""
    user["nom"] = prenom
    if pseudo:
        user["nom"] = f"{prenom} (@{pseudo})"
    sauver_users()
    await update.message.reply_text(f"👋 Salut ! Moi c'est *Mr L'informaticien*.\n\n🏆 Points : {user['points']} | 📚 Finis : {len(user['finis'])} / 6\n\nTape /apprendre pour commencer\nTape / pour voir les commandes", parse_mode="Markdown")

async def apprendre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton(m["nom"], callback_data=f"mod_{k}")] for k,m in PROGRAMME.items()]
    kb.append([InlineKeyboardButton("📞 Contacter Othniel Nathan 😎", callback_data="contacter")])
    await update.message.reply_text("📚 Choisis un module pour commencer :", reply_markup=InlineKeyboardMarkup(kb))

async def choisir_module(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    mod_key = q.data.replace("mod_", "")
    mod = PROGRAMME[mod_key]
    u = get_user(q.from_user.id); u["module"] = mod_key; u["leçon"] = 0
    kb = [
        [InlineKeyboardButton("▶️ Commencer la Leçon 1/15", callback_data=f"leçon_{mod_key}_0")],
        [InlineKeyboardButton("🏠 Menu", callback_data="retour_menu")]
    ]
    await q.edit_message_text(f"{mod['nom']}\n\n{mod['langues']}\n\n📚 15 leçons + 15 quiz + 1 examen final\n⏱️ Environ 45 minutes\n\nPrêt ?", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def afficher_leçon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, mod_key, idx = q.data.split("_"); idx=int(idx)
    mod = PROGRAMME[mod_key]
    titre, texte = mod["leçons"][idx]
    kb = [
        [InlineKeyboardButton(f"✅ J'ai compris, passer au Quiz {idx+1}/15 🎯", callback_data=f"quiz_{mod_key}_{idx}")],
        [InlineKeyboardButton("❌ Je n'ai pas compris", callback_data=f"pascompris_{mod_key}_{idx}")],
        [InlineKeyboardButton("🏠 Retour au menu", callback_data="retour_menu")]
    ]
    await q.edit_message_text(texte, reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def pas_compris(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, mod_key, idx = q.data.split("_"); idx=int(idx)
    mod = PROGRAMME[mod_key]
    titre = mod["leçons"][idx][0]
    reexpl = REEXPLICATIONS.get((mod_key, idx), f"On reprend doucement : {titre}. Relis la leçon mot par mot, imagine l'exemple dans ta tête. C'est juste ça, rien de compliqué.")
    kb = [
        [InlineKeyboardButton("✅ Oui, c'est compris, on continue !", callback_data=f"compris_{mod_key}_{idx}")],
        [InlineKeyboardButton("🔁 Non, relis encore la leçon", callback_data=f"relire_{mod_key}_{idx}")],
        [InlineKeyboardButton("🏠 Retour au menu", callback_data="retour_menu")],
    ]
    await q.edit_message_text(f"Pas de stress ! 💪\n\n*Tu étais à : {titre}*\n\n{reexpl}\n\n❓ *C'est compris ?!*", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def compris_suite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, mod_key, idx = q.data.split("_"); idx=int(idx)
    # Après avoir compris, on va au quiz de cette leçon
    await lancer_quiz_direct(q, mod_key, idx, is_quiz=True)

async def relire_encore(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, mod_key, idx = q.data.split("_"); idx=int(idx)
    mod = PROGRAMME[mod_key]
    titre = mod["leçons"][idx][0]
    reexpl = REEXPLICATIONS.get((mod_key, idx), "On reprend doucement, mot par mot.")
    kb = [
        [InlineKeyboardButton("✅ Oui, c'est compris maintenant !", callback_data=f"compris_{mod_key}_{idx}")],
        [InlineKeyboardButton("🔁 Non, relis ENCORE", callback_data=f"relire_{mod_key}_{idx}")],
        [InlineKeyboardButton("🏠 Retour au menu", callback_data="retour_menu")],
    ]
    await q.edit_message_text(f"Ok, on relit ENCORE, plus doucement. 💪\n\n*Tu es toujours à : {titre}*\n\n{reexpl}\n\n❓ *C'est compris maintenant ?!*", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def lancer_quiz_direct(q, mod_key, idx, is_quiz=True):
    mod = PROGRAMME[mod_key]
    if is_quiz:
        question, options, bonne = mod["quiz"][idx]
        titre = f"🎯 *QUIZ {idx+1}/15 - {mod['nom']}*"
    else:
        question, options, bonne = mod["examen"][idx]
        titre = f"📝 *EXAMEN FINAL - Question {idx+1}/10 - {mod['nom']}*\n\n⚠️ Il faut 7/10 (70%) pour réussir !"
    kb = [[InlineKeyboardButton(opt, callback_data=f"rep_{mod_key}_{idx}_{i}_{'q' if is_quiz else 'e'}")] for i, opt in enumerate(options)]
    await q.edit_message_text(f"{titre}\n\n{question}\n\n✅ Bonne = +5 points\n❌ Mauvaise = -15 points", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def lancer_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, mod_key, idx = q.data.split("_")
    await lancer_quiz_direct(q, mod_key, int(idx), True)

async def lancer_examen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    mod_key = q.data.replace("examen_", "")
    u = get_user(q.from_user.id); u["examen_idx"] = 0; u["examen_bon"] = 0
    await q.edit_message_text(f"📝 *EXAMEN FINAL - {PROGRAMME[mod_key]['nom']}*\n\n10 questions. Il faut 7/10 (70%) pour réussir.\n\nTu es prêt ? Concentre-toi !", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("▶️ Commencer l'examen", callback_data=f"examen_q_{mod_key}_0")]]), parse_mode="Markdown")

async def examen_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, _, mod_key, idx = q.data.split("_")
    await lancer_quiz_direct(q, mod_key, int(idx), False)

async def reponse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    _, mod_key, idx, choix, typ = q.data.split("_")
    idx=int(idx); choix=int(choix)
    mod = PROGRAMME[mod_key]
    u = get_user(q.from_user.id)

    if typ == "q":
        # QUIZ NORMAL
        question, options, bonne = mod["quiz"][idx]
        if choix == bonne:
            u["points"] += 5
            sauver_users()
            msg = f"✅ *BRAVO ! +5 points !* Total : {u['points']}\n\n"
        else:
            u["points"] = max(0, u["points"] - 15)
            sauver_users()
            msg = f"❌ *Oups... -15 points.* Bonne réponse : *{options[bonne]}*\nTotal : {u['points']}\n\n"
        # Leçon suivante ou examen ?
        if idx < 14:
            kb = [[InlineKeyboardButton(f"➡️ Leçon {idx+2}/15", callback_data=f"leçon_{mod_key}_{idx+1}")]]
            await q.edit_message_text(msg + f"Prêt pour la Leçon {idx+2}/15 ?", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
        else:
            # Fini les 15 leçons + 15 quiz -> Examen
            kb = [[InlineKeyboardButton("📝 Passer l'EXAMEN FINAL (10 questions, 70% pour réussir)", callback_data=f"examen_{mod_key}")]]
            await q.edit_message_text(msg + f"🎉 *Tu as fini les 15 leçons + 15 quiz !*\n\nIl ne reste que l'EXAMEN FINAL !", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
    else:
        # EXAMEN
        question, options, bonne = mod["examen"][idx]
        if choix == bonne:
            u["examen_bon"] += 1
        # Question suivante ou résultat ?
        if idx < 9:
            await lancer_quiz_direct(q, mod_key, idx+1, False)
        else:
            score = u["examen_bon"]
            pourcent = score * 10
            if score >= 7:
                u["points"] += 10
                sauver_users()
                if mod_key not in u["finis"]:
                    u["finis"].append(mod_key)
                await q.edit_message_text(f"🎉 *EXAMEN RÉUSSI !*\n\n📝 Ton score : {score}/10 = {pourcent}%\n✅ Tu as dépassé les 70% !\n\n🎓 Bonus cours fini : +10 points\n🏆 Total : {u['points']} points\n📚 Modules finis : {len(u['finis'])} / 6\n\nTu as validé *{mod['nom']}* ! Tu es un champion !\n\nTape /apprendre pour un autre parcours !", parse_mode="Markdown")
            else:
                await q.edit_message_text(f"❌ *EXAMEN ÉCHOUÉ...*\n\n📝 Ton score : {score}/10 = {pourcent}%\nIl fallait 7/10 (70%) pour réussir.\n\nCe n'est pas grave ! C'est en se trompant qu'on apprend.\n\n👉 Tape /apprendre, choisis à nouveau ce parcours, revois les leçons que tu as ratées, et repasse l'examen. Tu vas réussir ! 💪", parse_mode="Markdown")

async def retour_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    kb = [[InlineKeyboardButton(m["nom"], callback_data=f"mod_{k}")] for k,m in PROGRAMME.items()]
    await q.edit_message_text("🎓 *CHOISIS TON PARCOURS*", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

async def progression(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    await update.message.reply_text(f"📊 *TA PROGRESSION*\n\n🏆 Points : {user['points']}\n📚 Modules finis : {len(user['finis'])} / 6\n\nTape /apprendre pour continuer !", parse_mode="Markdown")

async def score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    await update.message.reply_text(f"🏆 *TON SCORE : {user['points']} points*\n\n✅ Quiz = +5 | ❌ Mauvaise = -15 | 🎓 Cours validé = +10", parse_mode="Markdown")

async def astuce(update: Update, context: ContextTypes.DEFAULT_TYPE):
    astuces = [
        "💡 *ASTUCE PRO*\n\nCopie l'erreur en rouge sur Google. C'est ce que font tous les pros.",
        "💡 *ASTUCE PRO*\n\nRegarde 2 min de tuto, pause, code. Ne regarde jamais 1h sans coder.",
        "💡 *ASTUCE PRO*\n\nCtrl+S toutes les 2 min + GitHub. Si ton PC tombe, ton travail est sauvé.",
        "💡 *ASTUCE PRO*\n\nSi tu es bloqué plus de 15 min, demande à quelqu'un. Rester bloqué 2h, c'est perdre du temps.",
        "💡 *ASTUCE PRO*\n\nNomme bien tes variables. `age` c'est mieux que `a`. Dans 1 mois, tu comprendras encore ton code.",
        "💡 *ASTUCE PRO*\n\nFais d'abord marcher ton code, après tu le rends beau. Un code beau qui ne marche pas, ça ne sert à rien.",
        "💡 *ASTUCE PRO*\n\nTeste ton code après chaque petite modification. Pas à la fin, quand tout est cassé.",
        "💡 *ASTUCE PRO*\n\nApprends à lire l'erreur en rouge. La dernière ligne te dit presque toujours où est le problème.",
        "💡 *ASTUCE PRO*\n\nNe copie-colle pas du code que tu ne comprends pas. Si tu ne peux pas l'expliquer, tu ne peux pas le réparer.",
        "💡 *ASTUCE PRO*\n\n30 min de code chaque jour > 5h une fois par semaine. C'est la régularité qui te rend fort.",
        "💡 *ASTUCE PRO*\n\nQuand ça ne marche pas, mets un `print()` pour voir ce que ton code fait vraiment. Ne devine pas.",
        "💡 *ASTUCE PRO*\n\nFerme les autres onglets. Un seul tuto, un seul projet à la fois. Sinon tu n'avances pas.",
        "💡 *ASTUCE PRO*\n\nÉcris ton code comme si quelqu'un d'autre allait le lire demain. Ce quelqu'un, c'est toi dans 1 mois.",
        "💡 *ASTUCE PRO*\n\nUn bon mot de passe = long, pas compliqué. Une phrase que toi seul connais, c'est le mieux.",
        "💡 *ASTUCE PRO*\n\nNe clique jamais sur un lien bizarre, même si c'est un ami qui l'envoie. Son compte peut être piraté.",
        "💡 *ASTUCE PRO*\n\nFais toujours une sauvegarde avant de supprimer quelque chose. `rm` et `Supprimer définitivement`, ça ne pardonne pas.",
        "💡 *ASTUCE PRO*\n\nPour apprendre HTML, refais le site de ton école ou de ton magasin préféré. Copier un vrai site, c'est le meilleur exercice.",
        "💡 *ASTUCE PRO*\n\nEn Python, l'indentation c'est la loi. Un espace en trop, et tout ton code plante. Vérifie toujours les espaces.",
        "💡 *ASTUCE PRO*\n\nSi ton site est moche, ce n'est pas grave. D'abord il doit marcher sur téléphone, après tu mets les couleurs.",
        "💡 *ASTUCE PRO*\n\nUtilise `Ctrl + Z` sans peur. C'est ton bouton magique pour revenir en arrière quand tu casses tout.",
        "💡 *ASTUCE PRO*\n\nNe compare pas ton jour 1 au jour 1000 d'un autre. Compare-toi à toi d'hier.",
        "💡 *ASTUCE PRO*\n\nQuand tu finis un projet, montre-le à quelqu'un. Un projet que personne ne voit, c'est un projet qui ne sert à rien.",
        "💡 *ASTUCE PRO*\n\nApprends les raccourcis : Ctrl+C, Ctrl+V, Ctrl+Z, Ctrl+S. Tu vas gagner des heures.",
        "💡 *ASTUCE PRO*\n\nSi Internet est lent, ne supprime pas ton code. Attends, enregistre, et réessaie. 90% des bugs, c'est la connexion.",
        "💡 *ASTUCE PRO*\n\nPour retenir, explique la leçon à voix haute comme si tu enseignais à un ami. Si tu bloques, c'est que tu n'as pas compris.",
        "💡 *ASTUCE PRO*\n\nUn projet fini et moche > un projet parfait jamais fini. Termine d'abord, améliore après.",
        "💡 *ASTUCE PRO*\n\nDésactive le Wi-Fi quand tu veux te concentrer. Ton téléphone est le plus grand voleur de temps.",
        "💡 *ASTUCE PRO*\n\nEn SQL, teste toujours ton `SELECT` avant ton `DELETE`. Un `DELETE` sans `WHERE`, et tu effaces toute ta table.",
        "💡 *ASTUCE PRO*\n\nLe meilleur moment pour coder, c'est quand tu es calme, pas fatigué. 30 min reposé > 2h fatigué.",
        "💡 *ASTUCE PRO*\n\nGarde tes idées dans un carnet. Chaque problème autour de toi = une idée de projet.",
    ]
    await update.message.reply_text(random.choice(astuces), parse_mode="Markdown")

async def aide(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(LISTE_COMMANDES, parse_mode="Markdown")

async def parler_normal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texte = update.message.text.strip()
    if texte == "/":
        await update.message.reply_text(LISTE_COMMANDES, parse_mode="Markdown")
        return
    low = texte.lower()
    if "bonjour" in low or "salut" in low:
        await update.message.reply_text("Salut ! 👋 Tape /apprendre pour commencer ! Tape / pour voir les commandes.")
    elif "merci" in low:
        await update.message.reply_text("De rien champion ! 😎 Tape /progression pour voir tes points.")
    elif "comprend pas" in low or "pas compris" in low:
        await update.message.reply_text("Pas de stress ! 💪 Tape /apprendre, et quand tu ne comprends pas, clique sur 'Je n'ai pas compris'.")
    else:
        await update.message.reply_text("Hmm... Tape / pour voir les commandes, ou /apprendre pour un cours.")

if __name__ == "__main__":
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("apprendre", apprendre))
    app.add_handler(CommandHandler("progression", progression))
    app.add_handler(CommandHandler("score", score))
    app.add_handler(CommandHandler("astuce", astuce))
    app.add_handler(CommandHandler("aide", aide))
    app.add_handler(CallbackQueryHandler(choisir_module, pattern="^mod_"))
    app.add_handler(CallbackQueryHandler(afficher_leçon, pattern="^leçon_"))
    app.add_handler(CallbackQueryHandler(pas_compris, pattern="^pascompris_"))
    app.add_handler(CallbackQueryHandler(compris_suite, pattern="^compris_"))
    app.add_handler(CallbackQueryHandler(relire_encore, pattern="^relire_"))
    app.add_handler(CallbackQueryHandler(lancer_quiz, pattern="^quiz_"))
    app.add_handler(CallbackQueryHandler(examen_question, pattern="^examen_q_"))
    app.add_handler(CallbackQueryHandler(lancer_examen, pattern="^examen_(initiation|web|prog_db|cyber|astuces|conseils)"))
    app.add_handler(CallbackQueryHandler(reponse, pattern="^rep_"))
    app.add_handler(CallbackQueryHandler(retour_menu, pattern="^retour_menu"))
    app.add_handler(CommandHandler("contact", contacter))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CallbackQueryHandler(contacter, pattern="^contacter"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, parler_normal))
    asyncio.set_event_loop(asyncio.new_event_loop())
    app.run_polling(poll_interval=5)