"""Tests de algo.modele : Graphe, AlgorithmeParcours et import CSV.

L'interface Tkinter n'est pas testée ici, seulement la logique.
Les valeurs attendues sont vérifiées à la main sur le petit réseau
de 5 routeurs ci-dessous (le même que dans test/tests.py) :
    R1 - R2 (2), R1 - R3 (5), R2 - R3 (1), R2 - R4 (4), R3 - R4 (1), R4 - R5 (3)
"""

import math
from pathlib import Path

import pytest

from algo.modele import AlgorithmeParcours, AlgorithmeRoutage, Graphe


@pytest.fixture()
def graphe():
    """Petit réseau de test : 5 routeurs, 6 liens."""
    g = Graphe()
    g.ajouter_noeud("R1", 0, 0, "Routeur 1")
    g.ajouter_noeud("R2", 2, 1, "Routeur 2")
    g.ajouter_noeud("R3", 4, 0, "Routeur 3")
    g.ajouter_noeud("R4", 6, 1, "Routeur 4")
    g.ajouter_noeud("R5", 8, 0, "Routeur 5")
    g.ajouter_lien("R1", "R2", 2)
    g.ajouter_lien("R1", "R3", 5)
    g.ajouter_lien("R2", "R3", 1)
    g.ajouter_lien("R2", "R4", 4)
    g.ajouter_lien("R3", "R4", 1)
    g.ajouter_lien("R4", "R5", 3)
    return g


@pytest.fixture()
def algo():
    return AlgorithmeParcours()


# --- Graphe : noeuds et liens -------------------------------------------------

def test_ajouter_noeud_enregistre_les_attributs():
    g = Graphe()
    g.ajouter_noeud("R1", 10, 20, "Routeur 1")
    assert g.noeud_existe("R1") is True
    assert g.noeud_actif("R1") is True
    assert g.get_coordonnees("R1") == (10.0, 20.0)
    assert g.noeuds_attr["R1"]["nom"] == "Routeur 1"


def test_ajouter_noeud_sans_nom_utilise_l_identifiant():
    g = Graphe()
    g.ajouter_noeud("R1", 0, 0)
    assert g.noeuds_attr["R1"]["nom"] == "R1"


def test_noeud_inexistant():
    g = Graphe()
    assert g.noeud_existe("R99") is False
    assert g.noeud_actif("R99") is False
    assert g.get_coordonnees("R99") is None


def test_ajouter_lien_enregistre_dans_les_deux_sens(graphe):
    assert graphe.adjacence["R1"]["R2"] == 2.0
    assert graphe.adjacence["R2"]["R1"] == 2.0


def test_ajouter_lien_cout_nul_ou_negatif_ignore(graphe):
    graphe.ajouter_lien("R1", "R5", 0)
    graphe.ajouter_lien("R1", "R5", -3)
    assert "R5" not in graphe.adjacence["R1"]


def test_ajouter_lien_noeud_inexistant_ignore(graphe):
    graphe.ajouter_lien("R1", "R99", 5)
    assert "R99" not in graphe.adjacence["R1"]
    assert "R99" not in graphe.adjacence


def test_supprimer_lien(graphe):
    graphe.supprimer_lien("R1", "R2")
    assert "R2" not in graphe.adjacence["R1"]
    assert "R1" not in graphe.adjacence["R2"]


def test_supprimer_lien_inexistant_ne_fait_rien(graphe):
    graphe.supprimer_lien("R1", "R5")  # ne doit pas lever d'exception
    assert graphe.adjacence["R1"] == {"R2": 2.0, "R3": 5.0}


def test_changer_etat_noeud(graphe):
    graphe.changer_etat_noeud("R1", False)
    assert graphe.noeud_actif("R1") is False
    graphe.changer_etat_noeud("R1", True)
    assert graphe.noeud_actif("R1") is True


def test_get_voisins_exclut_les_noeuds_en_panne(graphe):
    graphe.changer_etat_noeud("R2", False)
    assert "R2" not in graphe.get_voisins("R1")
    assert graphe.get_voisins("R1") == {"R3": 5.0}


def test_get_voisins_noeud_en_panne_renvoie_vide(graphe):
    graphe.changer_etat_noeud("R1", False)
    assert graphe.get_voisins("R1") == {}


def test_get_noeuds(graphe):
    assert graphe.get_noeuds() == ["R1", "R2", "R3", "R4", "R5"]


# --- Import CSV ---------------------------------------------------------------

def _ecrire_csv(tmp_path, noeuds, aretes):
    fichier_noeuds = tmp_path / "noeuds.csv"
    fichier_aretes = tmp_path / "aretes.csv"
    fichier_noeuds.write_text(noeuds, encoding="utf-8")
    fichier_aretes.write_text(aretes, encoding="utf-8")
    return str(fichier_noeuds), str(fichier_aretes)


def test_charger_donnees(tmp_path):
    fichiers = _ecrire_csv(
        tmp_path,
        "id,nom,x,y,etat\nR1,Routeur 1,0,0,True\nR2,Routeur 2,2,1,1\n",
        "source,destination,cout\nR1,R2,2\n",
    )
    g = Graphe()
    g.charger_donnees(*fichiers)
    assert g.get_noeuds() == ["R1", "R2"]
    assert g.get_coordonnees("R1") == (0.0, 0.0)
    assert g.adjacence["R1"]["R2"] == 2.0
    assert g.noeud_actif("R2") is True  # etat "1" vaut True


def test_charger_donnees_noeud_inactif(tmp_path):
    fichiers = _ecrire_csv(
        tmp_path,
        "id,nom,x,y,etat\nR1,Routeur 1,0,0,True\nR2,Routeur 2,2,1,0\n",
        "source,destination,cout\nR1,R2,2\n",
    )
    g = Graphe()
    g.charger_donnees(*fichiers)
    assert g.noeud_actif("R2") is False  # etat "0" vaut False
    assert g.get_voisins("R1") == {}  # le seul voisin est en panne


def test_charger_donnees_fichier_manquant(tmp_path):
    g = Graphe()
    with pytest.raises(FileNotFoundError):
        g.charger_donnees(str(tmp_path / "absent.csv"), str(tmp_path / "aretes.csv"))


def test_charger_donnees_format_des_fichiers_livres(tmp_path):
    """Le format d'origine de data/ doit aussi se charger."""
    fichiers = _ecrire_csv(
        tmp_path,
        "ID_Routeur,Nom_Routeur,Coord_X,Coord_Y,Etat\n"
        "1,R1,200,150,actif\n"
        "2,R2,400,450,panne\n",
        "Depart,Arrivee,Cout\n1,2,40\n",
    )
    g = Graphe()
    g.charger_donnees(*fichiers)
    assert g.get_noeuds() == ["1", "2"]
    assert g.noeuds_attr["1"]["nom"] == "R1"
    assert g.get_coordonnees("1") == (200.0, 150.0)
    assert g.noeud_actif("1") is True
    assert g.noeud_actif("2") is False
    assert g.adjacence["1"]["2"] == 40.0
    assert g.get_voisins("1") == {}  # le seul voisin est en panne


@pytest.mark.parametrize(
    "etat,actif",
    [
        ("1", True),
        ("True", True),
        ("true", True),
        ("actif", True),
        ("0", False),
        ("False", False),
        ("false", False),
        ("panne", False),
    ],
)
def test_charger_donnees_etats_acceptes(tmp_path, etat, actif):
    fichiers = _ecrire_csv(
        tmp_path,
        f"id,nom,x,y,etat\nR1,Routeur 1,0,0,{etat}\n",
        "source,destination,cout\n",
    )
    g = Graphe()
    g.charger_donnees(*fichiers)
    assert g.noeud_actif("R1") is actif


def test_charger_donnees_fichiers_data_du_depot():
    """Les topologies livrées dans data/ se chargent réellement."""
    dossier_data = Path(__file__).resolve().parents[1] / "data"

    g = Graphe()
    g.charger_donnees(
        str(dossier_data / "noeuds.csv"),
        str(dossier_data / "aretes.csv"),
    )
    assert len(g.get_noeuds()) == 50
    assert g.noeuds_attr["1"]["nom"] == "R1"
    assert g.get_coordonnees("1") == (200.0, 150.0)
    assert g.noeud_actif("1") is True
    assert g.noeud_actif("5") is False  # R5 est en panne dans le fichier
    assert g.adjacence["1"]["2"] == 40.0
    assert sum(len(voisins) for voisins in g.adjacence.values()) == 2 * 49


def test_charger_donnees_fichiers_monde_du_depot():
    """La topologie « monde » livrée dans data/ se charge aussi."""
    dossier_data = Path(__file__).resolve().parents[1] / "data"

    g = Graphe()
    g.charger_donnees(
        str(dossier_data / "noeuds_monde.csv"),
        str(dossier_data / "aretes_monde.csv"),
    )
    assert len(g.get_noeuds()) == 6
    assert g.noeuds_attr["FR_PA"]["nom"] == "Paris"
    # x vaut la longitude et y vaut la latitude dans ce format
    assert g.get_coordonnees("FR_PA") == (2.35, 48.85)
    assert g.noeud_actif("AU_SY") is False
    assert g.adjacence["US_NY"]["FR_PA"] == 5800.0


# --- Algorithmes : résultats attendus connus ----------------------------------

def test_bfs_chemin_le_moins_de_bonds(graphe, algo):
    chemin, bonds = algo.bfs(graphe, "R1", "R5")
    assert chemin == ["R1", "R2", "R4", "R5"]
    assert bonds == 3


def test_dfs_atteint_la_destination(graphe, algo):
    chemin, bonds = algo.dfs(graphe, "R1", "R5")
    assert chemin == ["R1", "R2", "R4", "R5"]
    assert bonds == 3


def test_dijkstra_chemin_optimal(graphe, algo):
    chemin, cout = algo.dijkstra(graphe, "R1", "R5")
    assert chemin == ["R1", "R2", "R3", "R4", "R5"]
    assert cout == 7.0


def test_astar_meme_resultat_que_dijkstra(graphe, algo):
    chemin, cout = algo.astar(graphe, "R1", "R5")
    assert chemin == ["R1", "R2", "R3", "R4", "R5"]
    assert cout == 7.0


def test_dijkstra_et_astar_memes_couts(graphe, algo):
    _, cout_dijkstra = algo.dijkstra(graphe, "R1", "R5")
    _, cout_astar = algo.astar(graphe, "R1", "R5")
    assert cout_dijkstra == cout_astar


# --- Pannes et cas limites ----------------------------------------------------

def test_panne_noeud_dijkstra_contourne(graphe, algo):
    graphe.changer_etat_noeud("R3", False)
    chemin, cout = algo.dijkstra(graphe, "R1", "R5")
    assert "R3" not in chemin
    assert chemin == ["R1", "R2", "R4", "R5"]
    assert cout == 9.0


def test_panne_lien_plus_de_chemin(graphe, algo):
    graphe.supprimer_lien("R4", "R5")
    chemin, cout = algo.dijkstra(graphe, "R1", "R5")
    assert chemin == []
    assert cout == float("inf")


def test_destination_inexistante(graphe, algo):
    chemin, cout = algo.dijkstra(graphe, "R1", "R99")
    assert chemin == []
    assert cout == float("inf")


def test_depart_en_panne(graphe, algo):
    graphe.changer_etat_noeud("R1", False)
    chemin, cout = algo.dijkstra(graphe, "R1", "R5")
    assert chemin == []
    assert cout == float("inf")


def test_depart_egal_destination(graphe, algo):
    chemin, cout = algo.dijkstra(graphe, "R1", "R1")
    assert chemin == ["R1"]
    assert cout == 0


# --- Méthodes utilitaires ------------------------------------------------------

def test_calculer_bonds(algo):
    assert algo.calculer_bonds([]) == float("inf")
    assert algo.calculer_bonds(["R1"]) == 0
    assert algo.calculer_bonds(["R1", "R2", "R3"]) == 2


def test_reconstruire_chemin(algo):
    parents = {"R1": None, "R2": "R1", "R3": "R2"}
    assert algo.reconstruire_chemin(parents, "R3") == ["R1", "R2", "R3"]
    assert algo.reconstruire_chemin(parents, "R5") == []


def test_distance_euclidienne(graphe, algo):
    assert algo.distance_euclidienne(graphe, "R1", "R5") == 8.0
    assert algo.distance_euclidienne(graphe, "R1", "R2") == pytest.approx(math.sqrt(5))
    assert algo.distance_euclidienne(graphe, "R1", "R99") == 0


def test_trouver_min(algo):
    assert algo._trouver_min(["R1", "R2", "R3"], {"R1": 5, "R2": 2, "R3": 8}) == "R2"
    assert algo._trouver_min([], {}) is None


def test_verifier_entrees(graphe, algo):
    assert algo.verifier_entrees(graphe, "R1", "R5") is True
    assert algo.verifier_entrees(None, "R1", "R5") is False
    assert algo.verifier_entrees(graphe, "R99", "R5") is False
    assert algo.verifier_entrees(graphe, "R1", "R99") is False
    graphe.changer_etat_noeud("R5", False)
    assert algo.verifier_entrees(graphe, "R1", "R5") is False
