"""Dessine les annotations sur un echantillon d'images pour les controler a l'oeil."""
import random
from pathlib import Path

import cv2
import numpy as np

RACINE = Path(__file__).resolve().parents[1]
DATA = RACINE / "data" / "epi"
NOMS = ["personne", "casque", "gilet"]
COULEURS = [(0, 200, 0), (0, 0, 255), (255, 120, 0)]


def main() -> None:
    images = sorted((DATA / "images" / "train").glob("*.jpg"))
    vignettes = []
    for chemin in random.Random(0).sample(images, 9):
        img = cv2.imread(str(chemin))
        h, w = img.shape[:2]
        for ligne in (DATA / "labels" / "train" / f"{chemin.stem}.txt").read_text().split("\n"):
            if not ligne:
                continue
            c, x, y, bw, bh = ligne.split()
            c = int(c)
            x, y, bw, bh = float(x) * w, float(y) * h, float(bw) * w, float(bh) * h
            p1 = (int(x - bw / 2), int(y - bh / 2))
            cv2.rectangle(img, p1, (int(x + bw / 2), int(y + bh / 2)), COULEURS[c], 2)
            cv2.putText(img, NOMS[c], (p1[0], max(p1[1] - 3, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COULEURS[c], 1)
        vignettes.append(cv2.resize(img, (480, 360)))
    grille = np.vstack([np.hstack(vignettes[i : i + 3]) for i in range(0, 9, 3)])
    (RACINE / "resultats").mkdir(exist_ok=True)
    cv2.imwrite(str(RACINE / "resultats" / "exemples_annotations.jpg"), grille)


if __name__ == "__main__":
    main()
