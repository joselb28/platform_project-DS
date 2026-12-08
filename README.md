
# Projet final : Jeu de mémoire

**Membres de l'équipe :**
- Jose Luis Branco
- Yassine Ani

---

## 1. Objectif du projet

L'objectif de ce projet est de développer un jeu de mémoire interactif à l'aide d'un Arduino Nano ESP32, programmé en MicroPython.

Le jeu consiste à mémoriser et à reproduire des séquences de directions affichées sur une matrice LED 8×8. Chaque direction correspond à une couleur et à un bouton physique situé dans l'un des quatre coins du dispositif : blanc, jaune, vert et rouge.

Le joueur doit observer la séquence affichée, la mémoriser, puis appuyer sur les boutons correspondants dans le bon ordre.

Le jeu comprend également trois niveaux de difficulté, des indications lumineuses et des confirmations sonores.

---

## 2. Matériel et composants

| Composant | Quantité | Statut |
|:---|:---:|:---:|
| Arduino Nano ESP32 | 1 | Prêt |
| Breadboard | 4 | Prêt |
| Fils de connexion | Plusieurs | Prêt |
| Boutons-poussoirs (blanc, jaune, vert, rouge) | 4 | Prêt |
| Bouton ON/OFF (2 broches) | 1 | Prêt |
| LED blanche | 1 | Prêt |
| Module LED RGB | 1 | Prêt |
| Buzzer passif | 1 | Prêt |
| Matrice LED 8×8 | 1 | Prêt |
| Potentiomètre | 1 | Prêt |

---

## 3. Livrables du projet

### Livrable 1 – Choix de projet et plan de projet

- Créer la structure de base du code.
- Préparer l'environnement de développement MicroPython et les instructions d'installation.
- Faire approuver la proposition de projet.

### Corrections après le Livrable 1

**Commentaire reçu :** « Quelle est votre sortie analogique? » — suggestion d'utiliser un buzzer passif pour produire un son distinct pour chaque couleur.

**Changements apportés :**
- Le buzzer actif est remplacé par un **buzzer passif**, commandé en **PWM**.
- Chaque couleur a sa **propre note** (fréquence différente):

| Couleur | Note | Fréquence |
|:---|:---:|:---:|
| Rouge | Do | 262 Hz |
| Vert | Mi | 330 Hz |
| Jaune | Sol | 392 Hz |
| Blanc | Do (aigu) | 523 Hz |

- La **LED RGB** est aussi commandée en PWM (intensité de 0 à 65535 par couleur).
- La **LED blanche** devient la sortie numérique ON/OFF.

**Résumé des entrées et sorties :**

| Exigence | Composant |
|:---|:---|
| Capteur analogique | Potentiomètre (A0) |
| Capteur numérique | Boutons-poussoirs (D2 à D5) |
| Sortie analogique (PWM) | Buzzer passif (D9) + LED RGB (D6 à D8) |
| Sortie numérique (ON/OFF) | LED blanche (A1) |

### Livrable 2 – Prototype des entrées et sorties

- Créer une base de la structure de l'Arduino.
- Créer une première version du code :
  - Façon de commencer le jeu.
  - Avoir la LED RGB en marche.

### Livrable 3 – Intégration

Les objectifs et les tâches de ce livrable seront définis en fonction de l'évolution du projet et des exigences finales.

### Livrable 4 – Stabilisation et remise finale

À déterminer.

---

## Design

![Design du projet](Deuxieme_Designe.png)

---

## 4. Idées et fonctionnalités

### Fonctionnement du jeu

- La matrice LED 8×8 affiche des flèches indiquant les directions à mémoriser.
- Chaque direction correspond à l'un des quatre boutons colorés situés dans les coins du dispositif.
- Les couleurs utilisées sont blanc, jaune, vert et rouge.
- Le joueur doit mémoriser la séquence affichée et la reproduire en appuyant sur les boutons dans le bon ordre.
- Une erreur entraîne un signal sonore indiquant que la séquence est incorrecte.

### Système de difficulté

Le jeu proposera trois niveaux de difficulté sélectionnables à l'aide d'un potentiomètre.

| Niveau | Couleur de la LED RGB |
|:---|:---:|
| Facile | Vert |
| Moyen | Jaune |
| Difficile | Rouge |

La difficulté pourra varier selon deux paramètres :

#### Mode vitesse
- Réduire le temps d'affichage entre chaque direction.
- Donner moins de temps au joueur pour mémoriser la séquence.

#### Mode séquence
- Augmenter progressivement le nombre de directions à mémoriser.
- Rendre les séquences de plus en plus longues selon le niveau choisi.

### Indications lumineuses et sonores

**LED RGB :**
- Vert : niveau facile sélectionné.
- Jaune : niveau moyen sélectionné.
- Rouge : niveau difficile sélectionné.

**Buzzer passif :**
- Jouer une note différente pour chaque couleur affichée.
- Confirmer la sélection du niveau de difficulté.
- Confirmer une séquence correctement reproduite.
- Signaler une erreur lorsque le joueur appuie sur le mauvais bouton.

### Bouton ON/OFF

Un petit bouton à deux broches sera installé sur le côté du dispositif.

Il permettra d'allumer et d'éteindre le système.

---

## 5. Configuration électronique

### Attribution préliminaire des broches

| Composant | Broches Arduino Nano ESP32 |
|:---|:---|
| Matrice LED 8×8 | A4 (SDA), A5 (SCL), VBUS (5V), GND |
| Bouton-poussoir blanc | D2, 3V3, GND |
| Bouton-poussoir jaune | D3, 3V3, GND |
| Bouton-poussoir vert | D4, 3V3, GND |
| Bouton-poussoir rouge | D5, 3V3, GND |
| Module LED RGB | D6, D7, D8, alimentation, GND |
| Buzzer passif | D9 (PWM), V, GND |
| Potentiomètre | A0, 3V3, GND |
| LED blanche | A1, GND (avec résistance) |
| Bouton ON/OFF | En série avec l'alimentation générale |
| Breadboard | 3V3, VBUS (5V selon les modules), GND |
| Fils de connexion | Selon les connexions de chaque composant |

**Remarques :**
- Toutes les masses (GND) doivent être reliées ensemble.
- La breadboard servira à distribuer l'alimentation et à faciliter les connexions.
- Les broches proposées sont préliminaires et pourront être modifiées pendant le développement.
- La compatibilité électrique des composants devra être vérifiée avant le branchement.

---

## 6. Installation et exécution

1. Installer le micrologiciel MicroPython sur l'Arduino Nano ESP32.
3. Brancher l'Arduino à l'ordinateur avec un câble USB-C.
4. Copier les fichiers du projet sur la carte (`main.py` et les fichiers associés).
5. Redémarrer la carte : le jeu démarre automatiquement.

*À compléter selon l'évolution du projet.*

---

## 7. Développement

Cette section sera utilisée pour documenter le code, les modifications et les différentes étapes du développement du projet.

### Structure du projet

```text
On n'a pas encore décidé
```

---

## 8. Limites connues

*À compléter au fil des tests.*

---

## 9. Répartition des tâches du projet

**Remarque :** La répartition des tâches présentée ci-dessous est provisoire. Elle pourra être modifiée selon l'avancement du projet, les besoins et les difficultés rencontrées.

### 9.1 Yassine Ani – Affichage et programmation principale

**Responsable de la logique du jeu et de l'affichage sur la matrice LED 8×8.**

#### Matrice LED 8×8

- Connecter la matrice LED à l'Arduino Nano ESP32.
- Programmer l'affichage des flèches directionnelles.
- Créer les animations et les différents affichages.
- Gérer le temps d'affichage des directions.
- Programmer l'affichage des séquences.

#### Logique du jeu

- Générer des séquences aléatoires.
- Enregistrer les séquences à mémoriser.
- Vérifier les réponses du joueur.
- Gérer les erreurs et les bonnes réponses.
- Programmer la progression du jeu.
- Gérer les conditions de victoire et de défaite.

### 9.2 Jose Luis Branco – Contrôles et composants électroniques

**Responsable des composants électroniques, des contrôles et de la sélection de la difficulté.**

#### Boutons-poussoirs

- Connecter les quatre boutons blanc, jaune, vert et rouge.
- Programmer la détection des pressions.
- Associer chaque bouton à une direction.
- Transmettre les réponses au programme principal.

#### Potentiomètre et difficulté

- Connecter le potentiomètre.
- Lire sa valeur avec l'Arduino.
- Programmer la sélection des trois niveaux de difficulté.
- Définir les paramètres de chaque niveau.

#### LED RGB

- Connecter et programmer la LED RGB.
- Vert : niveau facile.
- Jaune : niveau moyen.
- Rouge : niveau difficile.

#### Buzzer

- Connecter le buzzer passif.
- Programmer une note différente pour chaque couleur (PWM).
- Programmer le son de confirmation.
- Programmer le son d'erreur.

#### Autres composants

- Connecter et programmer la LED blanche.
- Installer le bouton ON/OFF.
- Vérifier le fonctionnement de ces composants.

### 9.3 Travail à effectuer ensemble

- L'intégration de toutes les fonctionnalités.
- La connexion finale des différents composants.
- Les tests du jeu complet.
- La correction des erreurs électroniques et logicielles.
- L'amélioration du design physique.
- La préparation de la présentation finale.

*** Note : Les responsabilités ne sont pas définitives et pourront être ajustées ou redistribuées entre les deux membres au cours du développement.

---

## 10. Journal de contribution

| Membre | Travaux principaux réalisés |
|:---|:---|
| Yassine Ani | *À compléter* |
| Jose Luis Branco | *À compléter* |

---

## 11. Utilisation de l'IA

| Outil | Usage principal |
|:---|:---|
| // | // |

*À compléter au fil du projet (ex. : explication d'une bibliothèque, débogage, structure du code).*
