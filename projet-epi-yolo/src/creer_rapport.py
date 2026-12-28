"""Genere le rapport PDF (2 a 3 pages). Usage : python src/creer_rapport.py --nom "Prenom Nom" --classe "..." """
import argparse
import csv
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

RACINE = Path(__file__).resolve().parents[1]
ST = getSampleStyleSheet()
for nom in ("BodyText",):
    ST[nom].fontSize, ST[nom].leading, ST[nom].spaceAfter, ST[nom].alignment = 10, 13, 4, 4


def P(t):
    return Paragraph(t, ST["BodyText"])


def titre(t):
    return Paragraph(t, ST["Heading2"])


def figure(chemin, largeur, legende):
    w, h = ImageReader(str(RACINE / chemin)).getSize()
    return [Image(str(RACINE / chemin), largeur, largeur * h / w), P(f"<i>{legende}</i>")]


def tableau(lignes):
    t = Table(lignes, hAlign="CENTER")
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
    ]))
    return t


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--nom", default="[Prénom Nom]")
    p.add_argument("--classe", default="[Classe] - DIT - [Année]")
    p.add_argument("--sortie", default=str(RACINE / "rapport" / "rapport_epi.pdf"))
    a = p.parse_args()
    with open(RACINE / "resultats" / "metriques.csv") as f:
        metriques = list(csv.reader(f))[1:]
    resultats = [["Jeu", "Classe", "Précision", "Rappel", "mAP50", "mAP50-95"]] + metriques

    h = [
        Paragraph("Détection des équipements de protection individuelle avec YOLO", ST["Title"]),
        P(f"<b>{a.nom}</b> — {a.classe} — Examen de computer vision"),
        titre("1. Objectif"),
        P("Détecter dans une image ou une vidéo trois classes : <b>personne</b>, <b>casque</b> et <b>gilet de "
          "sécurité</b>. Le projet couvre toute la chaîne : données, annotations, entraînement, évaluation et "
          "démonstration."),
        titre("2. Méthode"),
        P("<b>Données.</b> J'ai utilisé le dataset public <i>Construction-PPE</i> d'Ultralytics (licence CC BY 4.0), "
          "1 000 images de chantiers et d'entrepôts. Il mélange des photos collectées et des images générées. Les "
          "annotations sont celles fournies avec le dataset (format YOLO) : je ne les ai pas tracées moi-même. "
          "Mon travail de préparation : garder 3 classes sur 12 et les renuméroter, réduire les images à 640 px, "
          "couper la validation d'origine en validation et test (graine 42), puis contrôler visuellement un "
          "échantillon de boîtes."),
        tableau([["Jeu", "Images", "Personne", "Casque", "Gilet"],
                 ["Entraînement", 800, 1962, 1282, 1476], ["Validation", 100, 235, 148, 170],
                 ["Test", 100, 246, 146, 170]]),
        Spacer(1, 6),
        *figure("resultats/exemples_annotations.jpg", 8 * cm, "Figure 1 — Contrôle des annotations."),
        P("<b>Modèle.</b> YOLO11n (environ 2,6 millions de paramètres), pré-entraîné sur COCO. La version "
          "« nano » est rapide, tient sur une machine modeste et limite le surapprentissage avec seulement "
          "800 images. Le transfert d'apprentissage est utile car COCO contient déjà la classe personne."),
        P("<b>Paramètres d'entraînement et justification.</b>"),
        tableau([["Paramètre", "Valeur", "Justification"],
                 ["Taille d'image", "640", "Taille standard ; les casques sont souvent petits"],
                 ["Batch", "16", "Compromis mémoire / stabilité du gradient"],
                 ["Époques", "40 (patience 15)", "Temps limité sur CPU, avec arrêt anticipé"],
                 ["Optimiseur", "auto (AdamW)", "Choisi par Ultralytics, lr = 0,00143"],
                 ["close_mosaic", "10", "Fin d'entraînement sur des images réalistes"],
                 ["Augmentations", "par défaut", "Mosaïque, HSV, miroir, échelle : plus de variété"],
                 ["Graine", "42", "Reproductibilité"]]),
        P("L'entraînement a été fait sur CPU, en environ 1 h 15."),
        *figure("rapport/courbes.png", 11 * cm, "Figure 2 — Pertes et métriques au fil des époques."),
        titre("3. Résultats"),
        P("Le meilleur modèle (choisi sur la validation) est évalué sur la validation puis sur le test, "
          "jamais utilisé pendant l'entraînement."),
        tableau(resultats),
        Spacer(1, 4),
        P("Sur le test, la précision est très bonne (0,97) : le modèle se trompe rarement quand il détecte. Le "
          "rappel est plus faible (0,80) : il oublie des objets. Le <b>casque</b> est la classe la plus difficile "
          "(rappel 0,71), sans doute parce que c'est le plus petit objet. La baisse entre validation et test "
          "montre aussi qu'avec 100 images par jeu, les chiffres ont une incertitude non négligeable."),
        *figure("rapport/cm.png", 5.5 * cm, "Figure 3 — Matrice de confusion normalisée (test)."),
        P("<b>Analyse par taille</b> (test, confiance 0,25, IoU 0,5 ; seuils COCO 32² et 96² pixels sur les images "
          "en 640 px) :"),
        tableau([["Taille des objets", "Petits", "Moyens", "Grands"], ["Objets retrouvés", "145 / 220", "148 / 154",
                 "186 / 188"], ["Rappel", "0,66", "0,96", "0,99"]]),
        Spacer(1, 4),
        P("Au total : 479 détections correctes, 39 fausses alarmes, 83 oublis, et 71 images de test sur 100 sans "
          "aucune erreur."),
        *figure("resultats/reussites.jpg", 9 * cm,
                "Figure 4 — Réussites : personnes proches ou à distance moyenne, bien éclairées."),
        *figure("resultats/echecs.jpg", 9 * cm,
                "Figure 5 — Échecs (jaune : oubli, rouge : fausse détection) : personnes lointaines ou cachées."),
        P("<b>Démonstration.</b> Le script <font face='Courier'>detect.py</font> traite une image, un dossier, une "
          "vidéo ou la webcam. La vidéo <font face='Courier'>demo.mp4</font> montre les prédictions sur 20 images "
          "de test (diaporama, ce n'est pas une séquence filmée)."),
        titre("4. Difficultés rencontrées"),
        P("• Pas de GPU : le choix du modèle et du nombre d'époques a été guidé par le temps de calcul.<br/>"
          "• Le dataset d'origine a 12 classes et pas de jeu de test : il a fallu filtrer, renuméroter et "
          "redécouper.<br/>• Les petits objets (vues en hauteur, entrepôts) sont souvent manqués.<br/>"
          "• Une partie des images est générée : les scores peuvent être optimistes par rapport à de vraies "
          "caméras de chantier."),
        titre("5. Améliorations possibles"),
        P("• Entraîner sur GPU un modèle plus grand (YOLO11s ou m) avec une taille d'image de 960 ou 1280, ou "
          "découper les images (tuilage, SAHI) pour les petits objets.<br/>"
          "• Ajouter de vraies photos annotées par nos soins (CVAT, Label Studio), avec des images de nuit, floues "
          "ou chargées, et tester sur une vraie vidéo.<br/>"
          "• Associer chaque casque et gilet à une personne pour signaler qui n'est pas équipé.<br/>"
          "• Ajouter un suivi d'objets (ByteTrack) pour stabiliser les détections en vidéo."),
    ]
    doc = SimpleDocTemplate(a.sortie, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.4 * cm, bottomMargin=1.4 * cm)
    doc.build(h)
    print(f"{a.sortie} : {doc.page} pages")


if __name__ == "__main__":
    main()
