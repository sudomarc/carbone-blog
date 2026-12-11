+++
slug = "vibe-coding-debutants"
title = "Vibe coding pour débutants : coder avec l'IA sans se perdre"
summary = "Le vibe coding permet de créer un site ou une petite application en décrivant ce qu'on veut à une IA. C'est rapide et motivant, à condition de commencer petit et de vérifier ce que la machine produit."
category = "technology"
published_at = "2026-12-11T17:00:00Z"
author = "CARBONE Notes"

[[sources]]
title = "Andrej Karpathy on vibe coding"
url = "https://x.com/karpathy/status/1886192184808149383"

[[sources]]
title = "Not all AI-assisted programming is vibe coding — Simon Willison"
url = "https://simonwillison.net/2025/Mar/19/vibe-coding/"
+++

## C'est quoi, le vibe coding ?

Cet article s'adresse à quelqu'un qui n'a jamais fait de développement : zéro code, aucun prérequis. Le code, c'est le texte d'instructions qui dit à un ordinateur quoi afficher et quoi faire. Le vibe coding, c'est obtenir ce code en décrivant ce qu'on veut à une intelligence artificielle, au lieu de l'écrire soi-même ligne par ligne. On explique l'idée en phrases simples — « fais-moi une page avec un titre, un bouton et un formulaire de contact » — et l'IA génère le code. On regarde le résultat, on demande des ajustements, et on avance par petites conversations.

Le terme a été popularisé en 2025 par Andrej Karpathy, un chercheur connu en intelligence artificielle. L'idée n'est pas nouvelle dans son principe : les programmeurs ont toujours utilisé des outils pour aller plus vite. Ce qui change, c'est que l'outil comprend maintenant des instructions en langage ordinaire, et produit en quelques secondes quelque chose qui a l'air fini.

C'est exactement là que se trouve à la fois la promesse et le piège, surtout quand on débute.

## Pourquoi c'est attirant quand on commence

Pour un débutant, le premier obstacle n'est souvent pas l'idée, c'est la page blanche. Il faut apprendre une syntaxe, installer des outils, comprendre des messages d'erreur écrits dans un langage qu'on ne parle pas encore. Beaucoup abandonnent avant d'avoir vu quoi que ce soit fonctionner.

Le vibe coding casse ce mur. En une soirée, on peut obtenir une page web — ce qui s'affiche quand on ouvre un site dans un navigateur, le logiciel qui sert à visiter les sites —, un petit jeu, un calculateur, une liste de tâches. Voir son idée exister donne une motivation que les tutoriels seuls donnent rarement. C'est un vrai avantage, et il ne faut pas le mépriser : commencer, c'est déjà la moitié du chemin.

Le problème commence quand on confond « ça s'affiche » et « c'est terminé ».

## Le piège : un site qui a l'air fini sans l'être

Une IA produit volontiers des pages qui ont l'air professionnelles : belles couleurs, grandes sections, boutons partout. Mais derrière l'apparence, plusieurs choses peuvent manquer. Le formulaire qui ne reçoit aucun message. Le bouton qui ne mène nulle part. Le texte inventé, avec des chiffres, des témoignages ou des services qui n'existent pas. Les liens cassés. Et surtout, du code que personne — ni l'IA après coup, ni le débutant — ne comprend vraiment.

Quand quelque chose casse ensuite, on est bloqué. On redemande à l'IA, elle réécrit un morceau, en casse un autre, et le projet devient un château de cartes : chaque correction en déplace une autre. C'est le moment où beaucoup de débutants abandonnent un projet qui semblait presque fini.

La bonne nouvelle : ce piège s'évite avec quelques habitudes simples, dès le premier jour.

## Par où commencer, petit

Le meilleur premier projet de vibe coding tient en une phrase et en une page. Une page de présentation pour soi ou pour un petit commerce. Un convertisseur de devises. Un minuteur. Quelque chose qu'on peut décrire entièrement, tester entièrement, et montrer à quelqu'un le soir même.

Trois règles pour choisir ce premier projet :

- **Une seule fonction principale.** Si le projet a besoin d'un compte utilisateur, d'un paiement et d'une base de données, ce n'est pas un premier projet, c'est un troisième.
- **Un résultat visible.** On doit pouvoir ouvrir le résultat dans un navigateur et dire, en le regardant, si ça marche ou non.
- **Un périmètre qu'on peut relire.** Si l'IA produit cinquante fichiers d'un coup, on ne pourra rien vérifier. Mieux vaut un seul fichier — un document de code, comme un document texte — qu'on peut ouvrir et parcourir.

Ensuite, on avance par petits pas : une demande à la fois, un résultat vérifié à la fois. « Ajoute un bouton » puis on regarde. « Change la couleur » puis on regarde. La vitesse du vibe coding ne sert à rien si on empile dix changements avant de vérifier le premier.

## Les erreurs classiques des débutants

**Croire l'IA sur parole.** L'IA répond avec assurance, même quand elle se trompe. Elle peut inventer une fonction qui n'existe pas, une adresse, un prix, une statistique. Tout ce qu'elle affirme doit être vérifié : ouvrir la page, cliquer sur chaque bouton, envoyer un vrai message dans le formulaire.

**Demander trop gros, trop tôt.** « Fais-moi le prochain réseau social » produit une maquette impressionnante et inutilisable. Les projets qui aboutissent commencent par un usage précis, pour une personne précise.

**Ne jamais lire le code produit.** Pas besoin de tout comprendre dès le début, mais il faut ouvrir les fichiers, repérer où se trouvent les textes, les couleurs, les liens. Le jour où quelque chose casse, cette familiarité fait la différence entre réparer en dix minutes et tout recommencer.

**Publier sans tester sur téléphone.** La plupart des visiteurs arriveront sur un écran de téléphone. Une page magnifique sur ordinateur peut être illisible sur mobile. C'est un test de deux minutes, à faire avant de partager le lien.

**Mettre de vraies informations sensibles dans le code.** Mots de passe, clés d'accès, adresses personnelles : l'IA peut les recopier dans des fichiers publics sans prévenir. Quand on débute, on utilise des exemples fictifs, et on demande explicitement à l'IA de ne jamais écrire de secret dans le code.

## Les garde-fous qui marchent

Quelques habitudes simples transforment le vibe coding en vrai apprentissage :

- **Vérifier au lieu de croire.** Chaque résultat se teste : la page s'ouvre, le bouton fonctionne, le formulaire envoie, le texte est exact.
- **Garder des versions.** Git est un outil qui sauvegarde l'historique d'un projet, comme des points de sauvegarde dans un jeu vidéo ; GitHub est le site où l'on range ces sauvegardes en ligne. Dès le début, même simplement : chaque étape qui marche est sauvegardée, et on peut revenir en arrière quand une modification casse tout. C'est le filet de sécurité le plus important.
- **Relire les changements.** Quand l'IA modifie des fichiers, regarder ce qui a changé avant d'accepter. Au début, on ne comprendra pas tout, mais on apprendra à repérer ce qui semble anormal.
- **Laisser les tests décider.** Quand le projet grandit, des vérifications automatiques — on les appelle des tests, et la CI, c'est le robot qui les lance tout seul à chaque changement — disent objectivement si le site se construit encore. Vert ne veut pas dire parfait, mais rouge veut dire stop.
- **Garder la main sur les décisions.** L'IA propose, l'humain décide : ce qu'on construit, pour qui, ce qu'on publie, c'est-à-dire ce qu'on met en ligne pour que d'autres le voient, et ce qu'on refuse. Un projet dont on ne peut pas expliquer les choix n'est pas vraiment le nôtre.

## Apprendre en codant avec l'IA

Le vibe coding n'empêche pas d'apprendre, à condition de s'en servir comme d'un professeur plutôt que comme d'un remplaçant. Demander à l'IA d'expliquer le code qu'elle vient d'écrire, en phrases simples. Lui demander pourquoi elle a choisi cette approche plutôt qu'une autre. Refaire soi-même, à la main, un petit morceau qu'elle a généré. Ces gestes transforment chaque session en leçon.

Simon Willison, programmeur qui écrit beaucoup sur ces outils, fait une distinction utile : utiliser l'IA en vérifiant et en comprenant ce qu'elle produit, ce n'est plus du vibe coding au sens strict, c'est du développement assisté. La frontière n'est pas l'outil, c'est l'attention qu'on y met.

## Commencer ce soir

Un premier projet, une page, une fonction, vérifiée de bout en bout et sauvegardée. C'est petit, et c'est exactement pour cela que ça marche. Le vibe coding donne la vitesse ; les garde-fous donnent la direction. Les débutants qui durent ne sont pas ceux qui génèrent le plus de code, mais ceux qui savent ce que leur code fait, et pourquoi il est là.
