"""Cree une courte video de demonstration annotee a partir d'images de test (jamais vues a l'entrainement)."""
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

RACINE = Path(__file__).resolve().parents[1]
L, H = 960, 720


def main() -> None:
    modele = YOLO(str(RACINE / "models" / "best.pt"))
    images = sorted((RACINE / "data" / "epi" / "images" / "test").glob("*.jpg"))[::5]  # 20 images
    sortie = RACINE / "resultats" / "demo.mp4"
    sortie.parent.mkdir(exist_ok=True)
    video = cv2.VideoWriter(str(sortie), cv2.VideoWriter_fourcc(*"mp4v"), 10, (L, H))
    for chemin in images:
        img = modele.predict(str(chemin), conf=0.35, verbose=False)[0].plot()
        h, w = img.shape[:2]
        e = min(L / w, H / h)
        img = cv2.resize(img, (int(w * e), int(h * e)))
        cadre = np.zeros((H, L, 3), np.uint8)
        y, x = (H - img.shape[0]) // 2, (L - img.shape[1]) // 2
        cadre[y : y + img.shape[0], x : x + img.shape[1]] = img
        for _ in range(15):  # 1,5 s par image
            video.write(cadre)
    video.release()
    print(f"Video enregistree : {sortie}")


if __name__ == "__main__":
    main()
