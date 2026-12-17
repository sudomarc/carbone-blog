+++
slug = "git-github-collaboration-groupe"
title = "Git et GitHub en groupe : travailler à plusieurs sur le même code sans se marcher dessus"
summary = "Envoyer des fichiers par WhatsApp et écraser le travail des autres, c'est le quotidien de beaucoup de projets étudiants. Git et GitHub règlent ce problème : branches, Pull Requests, issues et GitHub Projects pour organiser le travail en équipe, avec les commandes exactes."
category = "technology"
published_at = "2026-12-17T11:13:32Z"
author = "CARBONE Notes"

[[sources]]
title = "Git — Documentation officielle"
url = "https://git-scm.com/doc"

[[sources]]
title = "GitHub Docs — Pull Requests"
url = "https://docs.github.com/fr/pull-requests"

[[sources]]
title = "GitHub Docs — Projects"
url = "https://docs.github.com/fr/issues/planning-and-tracking-with-projects"
+++

## Le problème que tout groupe connaît

Vous travaillez à deux ou trois sur un projet. L'un envoie un fichier par WhatsApp, l'autre le modifie, le renvoie avec « version finale 2 », un troisième avait déjà corrigé l'ancienne version de son côté. Résultat : personne ne sait quelle version est la bonne, des corrections disparaissent, et le jour de la présentation, le projet ne marche plus sur l'ordinateur de celui qui présente.

Ce n'est pas un problème de niveau. C'est un problème d'organisation. Et il a une solution que toutes les équipes professionnelles utilisent : Git pour suivre les versions du code, GitHub pour collaborer dessus en ligne.

Cet article explique les deux, pas à pas, avec les commandes exactes : travailler chacun sur sa branche, proposer ses changements en Pull Request, découper le travail en issues, et organiser le tout avec GitHub Projects, le tableau de bord du projet. C'est la méthode que nous utilisons chez CARBONE sur nos projets en duo, et elle marche aussi bien pour un projet d'université que pour un vrai produit.

## Git et GitHub, ce n'est pas la même chose

Git est un logiciel installé sur votre ordinateur. Il enregistre l'historique de votre projet : chaque changement validé devient un point de sauvegarde auquel on peut revenir. Il fonctionne hors ligne, gratuitement, et c'est lui qui fait le vrai travail de suivi des versions.

GitHub est un site web qui héberge des projets Git en ligne. C'est là que l'équipe se retrouve : le code partagé, les discussions, les demandes de relecture, les tâches à faire et le tableau d'organisation. Git est le moteur, GitHub est le garage commun où tout le monde dépose et récupère le travail.

Quelques mots à connaître avant de commencer. Un **dépôt** (repository, ou repo) est le dossier du projet suivi par Git. Un **commit** est un point de sauvegarde : un ensemble de changements avec un message qui explique ce qui a été fait. Une **branche** est une ligne de travail séparée, pour préparer un changement sans toucher à la version principale. La branche principale s'appelle presque toujours **main** : c'est la version de référence, celle qui doit toujours fonctionner.

## Installer et se présenter

Git s'installe depuis git-scm.com, et il est déjà présent sur la plupart des Linux. Une fois installé, on se présente une seule fois, pour que chaque commit porte votre nom :

```bash
git config --global user.name "Votre Nom"
git config --global user.email "votre@email.com"
```

Sur GitHub, créez un compte gratuit, puis le propriétaire du projet vous invite comme collaborateur du dépôt, ou vous créez le dépôt vous-même et invitez les autres : Settings, puis Collaborators, puis Add people. Chacun travaille ensuite avec son propre compte : c'est important, parce que l'historique montre qui a fait quoi.

## Le flux de base : récupérer, travailler, envoyer

Pour récupérer le projet sur votre ordinateur, on le **clone** :

```bash
git clone https://github.com/nom-du-compte/nom-du-projet.git
cd nom-du-projet
```

Avant de commencer à travailler, on récupère toujours les derniers changements des autres :

```bash
git pull
```

C'est le réflexe numéro un du travail en groupe : **pull avant de commencer**. La plupart des conflits viennent de quelqu'un qui a travaillé toute la journée sur une version vieille de deux jours.

Pendant le travail, trois commandes reviennent sans arrêt. Voir où on en est :

```bash
git status
```

Préparer les fichiers modifiés pour le prochain commit :

```bash
git add .
```

Et enregistrer le point de sauvegarde, avec un message clair :

```bash
git commit -m "Ajoute le formulaire de contact"
```

Le message de commit n'est pas une formalité : c'est ce que vos collègues liront dans l'historique pour comprendre ce qui s'est passé. « Fix » ou « update » ne dit rien. « Corrige le bouton de réservation sur mobile » dit tout.

Enfin, on envoie ses commits sur GitHub :

```bash
git push
```

Et pour relire l'historique du projet :

```bash
git log --oneline
```

Retenez le cycle : **pull, travailler, status, add, commit, push**. C'est 90 % de l'utilisation quotidienne de Git. Mais en groupe, il manque une pièce essentielle : les branches.

## Une branche par tâche, jamais directement sur main

Si tout le monde pousse directement sur main, chaque erreur casse le projet pour tout le monde. La règle d'or du travail en groupe : **personne ne travaille directement sur main**. Chacun crée une branche pour sa tâche, y travaille tranquillement, puis propose de fusionner dans main quand c'est prêt.

Créer une branche et basculer dessus :

```bash
git switch -c feat/formulaire-contact
```

Sur les anciennes versions de Git, la même chose s'écrit `git checkout -b feat/formulaire-contact`. Les deux fonctionnent.

Le nom de la branche dit ce qu'on y fait. Une convention simple suffit : `feat/` pour une nouveauté, `fix/` pour une correction, `docs/` pour la documentation, suivi d'un nom court. Par exemple `feat/page-menu`, `fix/bouton-reservation`, `docs/guide-installation`.

Pour voir les branches existantes et savoir sur laquelle on est :

```bash
git branch
```

Pour revenir sur main ou passer sur une autre branche :

```bash
git switch main
```

Sur votre branche, le cycle habituel s'applique : travailler, `git add`, `git commit`, puis envoyer la branche sur GitHub :

```bash
git push -u origin feat/formulaire-contact
```

Le `-u` n'est nécessaire que la première fois : il relie votre branche locale à celle de GitHub. Ensuite, un simple `git push` suffit.

Pendant ce temps, main n'a pas bougé. Votre collègue continue sur sa propre branche. Personne n'écrase personne.

## La Pull Request : proposer, relire, fusionner

Quand votre tâche est terminée sur votre branche, vous ne la fusionnez pas vous-même dans votre coin. Vous ouvrez une **Pull Request** (PR) sur GitHub : une demande officielle de fusionner votre branche dans main, que l'équipe peut relire avant d'accepter.

Sur la page du dépôt, GitHub propose automatiquement « Compare & pull request » après un push. Sinon : onglet Pull requests, New pull request, choisir votre branche comme source et main comme destination.

Une bonne Pull Request contient trois choses. Un titre clair, comme un message de commit. Une description courte : ce qui change, pourquoi, et comment le vérifier. Et le lien vers la tâche concernée, dont on parle plus bas.

La relecture est le cœur du système. Votre collègue ouvre la PR, voit exactement les lignes ajoutées et supprimées, peut commenter une ligne précise, poser une question, demander une correction. Vous corrigez sur votre branche, vous poussez à nouveau, la PR se met à jour toute seule. Quand tout le monde est d'accord, on clique **Merge pull request** : la branche fusionne dans main, et on supprime la branche devenue inutile.

Deux règles protègent le projet. D'abord, **on ne merge que du code relu par quelqu'un d'autre**, même entre amis, même pour « un petit changement » : c'est là que les erreurs se voient. Ensuite, si le projet a des tests automatiques (la CI, intégration continue), **on ne merge que si les tests sont verts**. Une PR avec des tests rouges ne rentre pas dans main, point.

Pour les projets sérieux, GitHub permet de protéger main : Settings, Branches, Add branch protection rule. On peut exiger une Pull Request et une relecture avant tout merge, et interdire les push directs. Même à deux, cette protection évite les accidents.

## Les issues : découper le travail avant de coder

Une **issue** est une tâche écrite sur GitHub : un bug à corriger, une fonction à construire, une question à trancher. C'est la liste de travail officielle du projet, visible par toute l'équipe, au lieu de demandes perdues dans une conversation WhatsApp.

Une bonne issue contient un titre précis, le contexte en quelques phrases, et surtout des **critères d'acceptation** : la liste vérifiable de ce qui doit être vrai pour dire « c'est terminé ». Par exemple, pour « Ajouter un formulaire de contact » : le formulaire s'affiche sur mobile, l'envoi arrive par email, un message de confirmation s'affiche, les champs vides sont refusés avec un message clair. Sans critères, « terminé » veut dire quelque chose de différent pour chacun.

Chaque issue s'**assigne** à une personne : c'est elle qui s'en occupe, les autres savent qu'ils ne doivent pas travailler dessus en double. Les **labels** (étiquettes) classent les issues : par priorité (`P0` urgent, `P1` important, `P2` plus tard), par type (`bug`, `fonctionnalité`, `documentation`), et, très utile en duo, par niveau de risque. Chez CARBONE, nous distinguons par exemple les tâches **critiques** — base de données, paiements, sécurité, déploiements — des tâches **faible impact** — textes, visuels, documentation, écrans d'affichage. Celui qui débute ou le collaborateur qui découvre le projet prend les tâches faible impact, réversibles et sans danger. Celui qui connaît le cœur du système garde le critique. Ce n'est pas une question de confiance, c'est une question de risque : une erreur sur un texte se corrige en une minute, une erreur sur les paiements peut coûter de l'argent.

Le lien entre issue et code se fait dans la Pull Request : écrire `Closes #12` dans la description de la PR fermera automatiquement l'issue numéro 12 au moment du merge. Le travail, la discussion et le code restent connectés, et l'historique du projet se lit comme un journal.

## GitHub Projects : le plan de travail de l'équipe

Les issues disent quoi faire. **GitHub Projects** dit où en est chaque tâche, d'un coup d'œil. C'est un tableau intégré à GitHub, gratuit, qu'on crée depuis l'onglet Projects du dépôt ou du compte : New project, vue Board (tableau).

Le tableau classique a quatre colonnes : **À faire**, **En cours**, **En relecture**, **Terminé**. Chaque issue devient une carte qu'on déplace au fil du travail. Le matin, chacun regarde le tableau et sait exactement quoi faire, ce que fait l'autre, et ce qui attend une relecture. Fini les « tu en es où ? » répétés toute la journée.

On peut ajouter des champs personnalisés : la priorité, la personne assignée, le niveau de risque. Et créer des vues filtrées : « Mes tâches », « Tâches du collaborateur », « Critique uniquement ». Pour un duo, la vue par personne est la plus utile : elle rend la séparation du travail visible et évite que deux personnes prennent la même tâche.

La discipline est simple : une tâche qu'on commence passe en **En cours**, une Pull Request ouverte passe en **En relecture**, un merge passe en **Terminé**. Le tableau ne sert que s'il reflète la réalité ; un tableau pas à jour est pire qu'aucun tableau, parce qu'on lui fait confiance à tort.

C'est exactement comme ça qu'on sépare le travail sur nos projets en duo : les issues sont découpées à l'avance, étiquetées par priorité et par risque, rangées dans le Project, et chacun prend dans sa colonne. Le collaborateur avance sur des tâches faible impact sans pouvoir casser le cœur de l'application, et les tâches critiques restent chez celui qui en porte la responsabilité. Tout le monde voit tout, personne ne se marche dessus.

## Les conflits de merge, et comment les traverser

Un conflit arrive quand deux personnes modifient les mêmes lignes du même fichier sur deux branches différentes. Git ne peut pas deviner laquelle garder, alors il s'arrête et demande à un humain de trancher. Ce n'est pas une catastrophe, c'est un mécanisme de protection.

On évite la plupart des conflits par trois habitudes : des **petites Pull Requests** plutôt qu'un énorme changement d'un coup, **pull souvent** pour rester proche de main, et **se répartir les fichiers** quand c'est possible — si l'un travaille sur la page d'accueil et l'autre sur la page contact, ils ne se croisent presque jamais.

Quand un conflit arrive quand même, par exemple en fusionnant main dans votre branche :

```bash
git switch feat/formulaire-contact
git merge main
```

Git signale les fichiers en conflit. Ouvrez-les : vous verrez des marques comme `<<<<<<<`, `=======` et `>>>>>>>`, avec votre version d'un côté et celle de main de l'autre. Choisissez le bon contenu, ou combinez les deux, puis supprimez toutes les marques. Ensuite :

```bash
git add .
git commit -m "Résout le conflit avec main sur le formulaire"
git push
```

La Pull Request se met à jour et le conflit disparaît. La règle : ne jamais résoudre un conflit au hasard pour « faire passer ». Lisez les deux versions, et si vous ne comprenez pas le changement de votre collègue, demandez-lui avant de l'effacer.

## Les règles d'or d'une équipe

Quelques règles simples évitent 90 % des problèmes en groupe.

**Des commits petits et fréquents.** Un commit par changement logique, avec un message clair. Un commit géant de trois jours est impossible à relire et dangereux à fusionner.

**Jamais de secret dans le code.** Mot de passe, clé d'API, accès à la base de données : rien de tout ça ne doit entrer dans un commit. Un secret poussé sur GitHub doit être considéré comme public, même supprimé ensuite, parce que l'historique le conserve. La seule réaction correcte est de **révoquer le secret et en générer un nouveau**, pas juste de l'effacer du fichier. Les secrets vivent dans des variables d'environnement ou les réglages du service d'hébergement, jamais dans le dépôt.

**Un fichier .gitignore dès le départ.** Il liste ce que Git doit ignorer : dossiers de dépendances comme `node_modules`, fichiers de configuration locale, secrets. GitHub propose des modèles tout prêts à la création du dépôt.

**Pas de force push sur les branches partagées.** `git push --force` réécrit l'historique et peut effacer le travail des autres. Sur main, c'est interdit. Sur votre branche personnelle, seulement si vous savez exactement ce que vous faites.

**Demander avant de supprimer.** Supprimer une branche, un fichier ou une issue des autres sans prévenir crée des tensions et des pertes. En groupe, on annonce, on discute, on supprime.

**Relire avant de merger, merger seulement si c'est vert.** La relecture et les tests automatiques sont les deux filets de sécurité de l'équipe. Les contourner « juste cette fois » est exactement comme ça que les projets cassent la veille d'une livraison.

## Exemple complet : deux développeurs, une tâche

Concrètement, voici le déroulé complet. Awa et Moussa construisent le site d'un restaurant. L'issue numéro 7, « Ajouter la page menu », est dans le Project, colonne À faire, assignée à Awa, label faible impact. Moussa travaille sur l'issue 8, critique : le système de réservation.

Awa récupère le projet à jour et crée sa branche :

```bash
git switch main
git pull
git switch -c feat/page-menu
```

Elle construit la page, en commits petits :

```bash
git add .
git commit -m "Ajoute la structure de la page menu"
git add .
git commit -m "Ajoute les plats et les prix du menu"
git push -u origin feat/page-menu
```

Elle déplace sa carte en En relecture dans le Project et ouvre une Pull Request vers main, avec la description : « Page menu complète, plats et prix, affichage vérifié sur mobile. Closes #7 ».

Moussa relit la PR entre deux tâches. Il commente une ligne : un prix est écrit en dur dans le code au lieu d'être dans le fichier de données. Awa corrige, pousse à nouveau :

```bash
git add .
git commit -m "Déplace les prix du menu dans le fichier de données"
git push
```

La PR se met à jour, les tests automatiques passent au vert, Moussa approuve. Awa clique Merge, supprime la branche, l'issue 7 se ferme automatiquement grâce au `Closes #7`, et la carte passe en Terminé. Moussa, de son côté, récupère la nouveauté le lendemain matin avec un simple `git pull` sur main avant de continuer sa réservation. Personne n'a écrasé le travail de personne, et tout est tracé.

## Les erreurs fréquentes des débutants

**Commiter directement sur main.** Si vous vous en apercevez avant de pousser, créez une branche à partir de là et revenez en arrière proprement, ou demandez à un collègue expérimenté. Le plus simple reste la prévention : vérifier sa branche avec `git branch` avant de commencer, et protéger main sur GitHub.

**Oublier de pull.** Vous poussez, GitHub refuse parce que main a avancé. Ce n'est pas un bug : récupérez d'abord avec `git pull`, résolvez l'éventuel conflit, puis poussez. Le refus de Git vous protège d'écraser le travail des autres.

**Un commit énorme avec le message « final ».** Impossible à relire, impossible à annuler proprement. Découpez : un changement, un commit, un message qui dit quoi et pourquoi.

**Committer un secret.** Révoquez-le immédiatement dans le service concerné, générez-en un nouveau, ajoutez le fichier au `.gitignore`, et prévenez l'équipe. Supprimer la ligne ne suffit pas : l'historique Git garde tout.

**Travailler deux sur la même tâche sans se le dire.** C'est exactement ce que les issues assignées et le Project empêchent : si une carte est en En cours avec un nom dessus, elle est prise.

**Avoir peur de casser.** Avec Git, presque tout se répare : l'historique est là, les branches isolent les expériences, et main reste propre tant qu'on ne merge pas n'importe quoi. La vraie erreur, c'est de travailler sans filet, par fichiers envoyés en pièce jointe.

## En résumé

Git suit les versions, GitHub organise la collaboration. Le flux qui marche en groupe tient en quelques habitudes : pull avant de commencer, une branche par tâche, jamais de travail direct sur main, des commits petits avec des messages clairs, une Pull Request relue avant chaque merge, et seulement si les tests sont verts. Les issues découpent le travail avec des critères d'acceptation, les labels séparent le critique du faible impact pour que chacun touche à ce qu'il peut porter, et GitHub Projects rend l'avancement visible pour toute l'équipe, colonne par colonne.

Ce n'est pas de la bureaucratie : c'est ce qui permet à deux étudiants de construire un vrai produit sans se marcher dessus, et à un client de savoir que son projet est entre des mains organisées. Chez CARBONE, chaque projet en duo suit exactement cette méthode, du premier commit à la livraison. Si vous construisez un site ou une application et que vous voulez ce niveau d'organisation sur votre projet, parlons-en : le premier échange ne coûte rien, et vous saurez exactement comment votre projet sera suivi.
