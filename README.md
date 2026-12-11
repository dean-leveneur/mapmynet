# MapMyNet : simulateur de routage réseau interactif

> Projet étudiant (INSA Lyon, avril 2026) : visualiser un graphe de routeurs, comparer les algorithmes de parcours et de plus court chemin, et observer la reconvergence des routes quand une panne survient.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/Tkinter-000000?style=flat-square)

## Fonctionnalités

- **Éditeur de graphe interactif** : création de topologies, ajout/suppression de routeurs, modification des métriques de liaisons.
- **Comparaison d'algorithmes** : BFS, DFS, Dijkstra et A*, avec visualisation du chemin calculé.
- **Simulation de pannes** : suppression d'un routeur ou d'une liaison, avec recalcul des chemins.
- **Topologies fournies** : un réseau local et un réseau « monde » (`data/`).
- **Tests** du modèle de graphe et des algorithmes (`test/tests.py`).

![Interface MapMyNet](assets/mapmynet-interface.png)

## Démo

Topologie chargée depuis un fichier CSV, calcul d'un itinéraire par Dijkstra (R2 vers R6, coût 277), puis coupure du lien R2-R1 et recalcul du chemin (nouvel itinéraire, coût 322).

![Démo MapMyNet](assets/mapmynet-demo.gif)

## Lancement

```bash
python main.py
```

Python 3 uniquement, aucune dépendance externe (Tkinter, bibliothèque standard).

## Structure

```
main.py            # Point d'entrée : lance l'interface Tkinter
├── algo/
│   └── modele.py  # Graphe, algorithmes (BFS, DFS, Dijkstra, A*), gestion des pannes
├── gui/
│   └── gui.py     # Interface graphique (édition du graphe, visualisation, simulation)
├── data/          # Topologies : noeuds/aretes (local) et noeuds/aretes « monde »
└── test/
    └── tests.py   # Tests du modèle de graphe et des algorithmes
```

## Stack

Python 3 · Tkinter · Algorithmique des graphes (BFS, DFS, Dijkstra, A*)

## Contexte

Projet étudiant (INSA Lyon). L'objectif : comprendre concrètement comment les tables de routage se reconstruisent face à des pannes imprévues, au lieu de rester sur la théorie.
