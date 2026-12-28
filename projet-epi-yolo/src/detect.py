"""Demonstration : detection sur une image, un dossier, une video ou la webcam (--source 0).

Exemples :
    python src/detect.py --source data/epi/images/test
    python src/detect.py --source ma_video.mp4
    python src/detect.py --source 0 --show
"""
import argparse
from pathlib import Path

from ultralytics import YOLO

RACINE = Path(__file__).resolve().parents[1]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", required=True, help="image, dossier, video, URL ou 0 (webcam)")
    p.add_argument("--model", default=str(RACINE / "models" / "best.pt"))
    p.add_argument("--conf", type=float, default=0.35, help="seuil de confiance")
    p.add_argument("--show", action="store_true", help="afficher les predictions a l'ecran")
    args = p.parse_args()

    resultats = YOLO(args.model).predict(
        source=int(args.source) if args.source.isdigit() else args.source,
        conf=args.conf, save=True, show=args.show, stream=True, verbose=False,
        project=str(RACINE / "runs"), name="detect", exist_ok=True,
    )
    for i, r in enumerate(resultats):
        compte = {n: 0 for n in r.names.values()}
        for c in r.boxes.cls.tolist():
            compte[r.names[int(c)]] += 1
        print(f"[{i}] {Path(r.path).name} : " + ", ".join(f"{n}={v}" for n, v in compte.items()))
    print(f"Sorties enregistrees dans {RACINE / 'runs' / 'detect'}")


if __name__ == "__main__":
    main()
