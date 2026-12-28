# Détection des EPI avec YOLO11 (personne, casque, gilet)

## Contenu
| Dossier / fichier | Rôle |
|---|---|
| `data/epi/` | dataset et annotations YOLO (800 train, 100 val, 100 test), voir `SOURCE.md` |
| `src/` | préparation, entraînement, évaluation, détection, vidéo, rapport |
| `models/best.pt` | modèle entraîné |
| `resultats/` | métriques, exemples, courbes, vidéo de démonstration |
| `rapport/rapport_epi.pdf` | rapport (3 pages) |
| `notebook_colab.ipynb` | tout le pipeline sur Google Colab (GPU) |

## Utilisation
```bash
pip install -r requirements.txt
python src/detect.py --source data/epi/images/test   # démo avec le modèle fourni
python src/detect.py --source 0 --show               # webcam
python src/evaluate.py                               # métriques
```
Pour tout refaire (le dataset préparé est déjà fourni) :
```bash
python src/prepare_dataset.py
python src/train.py
```

## Résultats (test)
| Classe | Précision | Rappel | mAP50 | mAP50-95 |
|---|---|---|---|---|
| toutes | 0,968 | 0,801 | 0,872 | 0,686 |
| personne | 0,968 | 0,862 | 0,935 | 0,743 |
| casque | 0,952 | 0,712 | 0,790 | 0,613 |
| gilet | 0,985 | 0,829 | 0,892 | 0,702 |
