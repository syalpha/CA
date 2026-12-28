"""Construit le dataset EPI (3 classes) a partir de Construction-PPE (Ultralytics).

Etapes : telechargement, filtrage/renumerotation des classes, redimensionnement,
decoupage train/val/test, verification visuelle des annotations.
"""
import argparse
import random
import shutil
import urllib.request
import zipfile
from pathlib import Path

import cv2

URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/construction-ppe.zip"
RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "data" / "epi"

NOMS = ["personne", "casque", "gilet"]
# id d'origine -> nouvel id (Person=5, helmet=0, vest=2). Les autres classes sont ignorees.
CORRESPONDANCE = {5: 0, 0: 1, 2: 2}
TAILLE_MAX = 640  # cote le plus long : egal a la taille d'entree du reseau
GRAINE = 42


def telecharger(dossier: Path) -> Path:
    dossier.mkdir(parents=True, exist_ok=True)
    archive = dossier / "construction-ppe.zip"
    if not archive.exists():
        print("Telechargement (~650 Mo)...")
        urllib.request.urlretrieve(URL, archive)
    with zipfile.ZipFile(archive) as z:
        z.extractall(dossier / "brut")
    return dossier / "brut" / "construction-ppe"


def convertir(image: Path, source: Path, split: str) -> None:
    img = cv2.imread(str(image))
    h, w = img.shape[:2]
    echelle = TAILLE_MAX / max(h, w)
    if echelle < 1:
        img = cv2.resize(img, (round(w * echelle), round(h * echelle)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(SORTIE / "images" / split / f"{image.stem}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])

    # Les coordonnees YOLO sont normalisees : le redimensionnement ne les change pas.
    lignes = []
    annotation = source / "labels" / image.parent.name / f"{image.stem}.txt"
    if annotation.exists():
        for ligne in annotation.read_text().splitlines():
            valeurs = ligne.split()
            if valeurs and int(valeurs[0]) in CORRESPONDANCE:
                lignes.append(" ".join([str(CORRESPONDANCE[int(valeurs[0])]), *valeurs[1:5]]))
    (SORTIE / "labels" / split / f"{image.stem}.txt").write_text("\n".join(lignes) + "\n" if lignes else "")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, help="dossier construction-ppe deja extrait")
    args = p.parse_args()
    source = args.source or telecharger(RACINE / "telechargement")

    train = sorted((source / "images" / "train").iterdir())
    reste = sorted((source / "images" / "val").iterdir())
    # Le dataset d'origine n'a pas de jeu de test : on coupe sa validation en deux.
    random.Random(GRAINE).shuffle(reste)
    splits = {"train": train, "val": reste[: len(reste) // 2], "test": reste[len(reste) // 2 :]}

    if SORTIE.exists():
        shutil.rmtree(SORTIE)
    for split, images in splits.items():
        (SORTIE / "images" / split).mkdir(parents=True)
        (SORTIE / "labels" / split).mkdir(parents=True)
        for image in images:
            convertir(image, source, split)

        boites = [0] * len(NOMS)
        for f in (SORTIE / "labels" / split).glob("*.txt"):
            for ligne in f.read_text().split("\n"):
                if ligne:
                    boites[int(ligne.split()[0])] += 1
        print(f"{split:5s} : {len(images):4d} images | " + " | ".join(f"{n}={b}" for n, b in zip(NOMS, boites)))

    (SORTIE / "data.yaml").write_text(
        "# chemins relatifs a ce fichier\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n"
        + "".join(f"  {i}: {n}\n" for i, n in enumerate(NOMS))
    )
    shutil.copy(source / "LICENSE.txt", SORTIE / "LICENSE.txt")
    (SORTIE / "SOURCE.md").write_text(
        "Derive de **Ultralytics Construction-PPE Dataset** (Ultralytics team, 2026), licence "
        "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).\n"
        "https://docs.ultralytics.com/datasets/detect/construction-ppe\n\n"
        "Modifications : 3 classes conservees sur 12 et renumerotees, images reduites a 640 px, "
        "validation d'origine coupee en validation et test.\n"
    )


if __name__ == "__main__":
    main()
