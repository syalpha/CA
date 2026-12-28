"""Evalue models/best.pt : precision, rappel, mAP, puis exemples de reussites et d'echecs."""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

RACINE = Path(__file__).resolve().parents[1]
DATA = RACINE / "data" / "epi"
RES = RACINE / "resultats"
NOMS = ["personne", "casque", "gilet"]
SEUIL_CONF, SEUIL_IOU = 0.25, 0.5


def iou(a, b) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union else 0.0


def verite_terrain(image: Path, w: int, h: int):
    boites = []
    for ligne in (DATA / "labels" / "test" / f"{image.stem}.txt").read_text().split("\n"):
        if ligne:
            c, x, y, bw, bh = map(float, ligne.split())
            boites.append((int(c), [(x - bw / 2) * w, (y - bh / 2) * h, (x + bw / 2) * w, (y + bh / 2) * h]))
    return boites


def dessiner(img, boite, texte, couleur):
    x1, y1, x2, y2 = map(int, boite)
    cv2.rectangle(img, (x1, y1), (x2, y2), couleur, 2)
    cv2.putText(img, texte, (x1, max(y1 - 4, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, couleur, 1, cv2.LINE_AA)


def analyser(modele, image: Path):
    """Associe predictions et verite terrain : vert = correct, rouge = fausse alarme, jaune = oubli."""
    img = cv2.imread(str(image))
    h, w = img.shape[:2]
    gt = verite_terrain(image, w, h)
    res = modele.predict(img, conf=SEUIL_CONF, verbose=False)[0]
    preds = sorted(
        zip(res.boxes.cls.tolist(), res.boxes.xyxy.tolist(), res.boxes.conf.tolist()), key=lambda p: -p[2]
    )
    trouves, fp = set(), 0
    for c, boite, conf in preds:
        c = int(c)
        candidats = [(iou(boite, b), i) for i, (cg, b) in enumerate(gt) if cg == c and i not in trouves]
        meilleur, i = max(candidats, default=(0, None))
        if meilleur >= SEUIL_IOU:
            trouves.add(i)
            dessiner(img, boite, f"{NOMS[c]} {conf:.2f}", (0, 200, 0))
        else:
            fp += 1
            dessiner(img, boite, f"FAUX {NOMS[c]} {conf:.2f}", (0, 0, 255))
    for i, (c, boite) in enumerate(gt):
        if i not in trouves:
            dessiner(img, boite, f"OUBLI {NOMS[c]}", (0, 255, 255))
    return img, len(trouves), fp, len(gt) - len(trouves)


def mosaique(images, chemin: Path):
    """Grille 2x2 sans deformer les images (bandes blanches)."""
    cases = []
    for img in images:
        h, w = img.shape[:2]
        e = min(640 / w, 480 / h)
        petit = cv2.resize(img, (int(w * e), int(h * e)))
        case = np.full((480, 640, 3), 255, np.uint8)
        y, x = (480 - petit.shape[0]) // 2, (640 - petit.shape[1]) // 2
        case[y : y + petit.shape[0], x : x + petit.shape[1]] = petit
        cases.append(case)
    cv2.imwrite(str(chemin), np.vstack([np.hstack(cases[:2]), np.hstack(cases[2:4])]))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default=str(RACINE / "models" / "best.pt"))
    args = p.parse_args()
    RES.mkdir(exist_ok=True)
    modele = YOLO(args.model)

    lignes = [["split", "classe", "precision", "rappel", "mAP50", "mAP50-95"]]
    for split in ("val", "test"):
        m = modele.val(
            data=str(DATA / "data.yaml"), split=split, plots=True,
            project=str(RACINE / "runs"), name=f"eval_{split}", exist_ok=True,
        )
        lignes.append([split, "toutes", *(f"{v:.3f}" for v in m.box.mean_results())])
        for i, c in enumerate(m.box.ap_class_index):
            lignes.append([split, NOMS[c], *(f"{v:.3f}" for v in m.box.class_result(i))])
        if split == "test":
            # .png ou .svg selon la version d'Ultralytics
            for courbe in ("confusion_matrix_normalized", "BoxPR_curve"):
                for source in Path(m.save_dir).glob(f"{courbe}.*"):
                    (RES / source.name).write_bytes(source.read_bytes())
    with open(RES / "metriques.csv", "w", newline="") as f:
        csv.writer(f).writerows(lignes)
    for ligne in lignes:
        print("  ".join(f"{v:>9s}" for v in ligne))

    analyses = [(analyser(modele, im), im.name) for im in sorted((DATA / "images" / "test").glob("*.jpg"))]
    reussites = sorted((a for a in analyses if a[0][2] + a[0][3] == 0), key=lambda a: -a[0][1])
    echecs = sorted(analyses, key=lambda a: -(a[0][2] + a[0][3]))
    print(f"Images de test sans aucune erreur : {len(reussites)}/{len(analyses)}")
    print(f"Total : {sum(a[0][1] for a in analyses)} corrects, {sum(a[0][2] for a in analyses)} fausses alarmes, "
          f"{sum(a[0][3] for a in analyses)} oublis")
    mosaique([a[0][0] for a in reussites[:4]], RES / "reussites.jpg")
    mosaique([a[0][0] for a in echecs[:4]], RES / "echecs.jpg")
    print("Reussites :", [a[1] for a in reussites[:4]])
    print("Echecs :", [a[1] for a in echecs[:4]])


if __name__ == "__main__":
    main()
