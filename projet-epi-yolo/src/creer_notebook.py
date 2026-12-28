"""Genere notebook_colab.ipynb a partir des scripts de src/ (une seule source de verite)."""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


def md(texte):
    return {"cell_type": "markdown", "metadata": {}, "source": texte.strip("\n").splitlines(True)}


def code(texte):
    return {
        "cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
        "source": texte.strip("\n").splitlines(True),
    }


def script(nom):
    return code(f"%%writefile src/{nom}\n" + (RACINE / "src" / nom).read_text())


cellules = [
    md("""
# Détection des EPI (personne, casque, gilet) avec YOLO11

**Avant de commencer :** menu `Exécution` > `Modifier le type d'exécution` > **GPU T4**.
Puis exécuter les cellules dans l'ordre.
"""),
    md("## 0. Installation"),
    code("""
!pip install -q ultralytics
!mkdir -p /content/projet-epi-yolo/src
%cd /content/projet-epi-yolo
"""),
    md("""
## 1. Dataset et annotations
Source : Construction-PPE (Ultralytics), licence CC BY 4.0, déjà annoté au format YOLO.
On garde 3 classes (`personne`, `casque`, `gilet`) et on découpe en 800 train / 100 val / 100 test.
"""),
    script("prepare_dataset.py"),
    code("!python src/prepare_dataset.py"),
    script("verifier_annotations.py"),
    code("""
!python src/verifier_annotations.py
from IPython.display import Image, display
display(Image("resultats/exemples_annotations.jpg", width=900))
"""),
    md("""
## 2. Entraînement
YOLO11n pré-entraîné sur COCO, images 640 px, batch 16, 40 époques, arrêt anticipé (patience 15).
"""),
    script("train.py"),
    code("!python src/train.py"),
    code("""
from IPython.display import SVG
def montrer(motif):
    for f in sorted(glob.glob(motif)):
        print(f)
        display(SVG(filename=f) if f.endswith(".svg") else Image(f, width=900))
import glob
montrer("runs/epi/results.*[g]")
"""),
    md("## 3. Évaluation : précision, rappel, mAP, réussites et échecs"),
    script("evaluate.py"),
    code("!python src/evaluate.py"),
    code("""
import pandas as pd
display(pd.read_csv("resultats/metriques.csv"))
for motif in ["reussites.jpg", "echecs.jpg", "confusion_matrix_normalized.*", "BoxPR_curve.*"]:
    montrer("resultats/" + motif)
"""),
    md("""
## 4. Démonstration
D'abord sur les images de test (jamais vues à l'entraînement), puis sur votre propre image ou vidéo.
"""),
    script("detect.py"),
    code("""
!python src/detect.py --source data/epi/images/test
import glob
for f in sorted(glob.glob("runs/detect/*.jpg"))[:4]:
    display(Image(f, width=600))
"""),
    script("video_demo.py"),
    code("!python src/video_demo.py"),
    code("""
# Importer une image ou une courte vidéo depuis votre ordinateur
from google.colab import files
for nom in files.upload():
    !python src/detect.py --source "{nom}"
# Les résultats sont dans runs/detect/ (panneau Fichiers à gauche)
"""),
    md("## 5. Télécharger les livrables (dataset, code, modèle, résultats)"),
    code("""
!zip -qr /content/livrables_epi.zip data src models resultats runs/epi
from google.colab import files
files.download("/content/livrables_epi.zip")
"""),
]

notebook = {
    "cells": cellules,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"provenance": []},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}
(RACINE / "notebook_colab.ipynb").write_text(json.dumps(notebook, ensure_ascii=False, indent=1))
print("notebook_colab.ipynb :", len(cellules), "cellules")
