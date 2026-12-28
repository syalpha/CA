"""Entrainement de YOLO11n (transfert d'apprentissage depuis COCO) sur le dataset EPI."""
import argparse
import shutil
from pathlib import Path

from ultralytics import YOLO

RACINE = Path(__file__).resolve().parents[1]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--epochs", type=int, default=40)
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--device", default=None, help="'cpu', 0 (GPU)... automatique par defaut")
    args = p.parse_args()

    modele = YOLO("yolo11n.pt")  # poids pre-entraines COCO, telecharges automatiquement
    modele.train(
        data=str(RACINE / "data" / "epi" / "data.yaml"),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        patience=15,      # arret anticipe si la validation ne progresse plus
        close_mosaic=10,  # mosaique desactivee sur les 10 dernieres epoques
        seed=42,
        project=str(RACINE / "runs"),
        name="epi",
        exist_ok=True,
    )
    (RACINE / "models").mkdir(exist_ok=True)
    shutil.copy(Path(modele.trainer.best), RACINE / "models" / "best.pt")


if __name__ == "__main__":
    main()
