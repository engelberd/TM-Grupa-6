from pathlib import Path
import gdown
from zipfile import ZipFile
import csv
import numpy as np

def download_data(url, data_dir="data"):
    data_dir = Path(data_dir)

    files = gdown.download_folder(
        url=url,
        output=str(data_dir),
        quiet=True,
        resume=True,
    )

    print(f"Plików: {len(files)}")

    return data_dir

def download_zip(zip_url, extract_dir="data"):
    data_dir = Path(extract_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    zip_path = data_dir / "digits.zip"

    if gdown.download(zip_url, str(zip_path), quiet=False) is None:
        raise RuntimeError("Nie udało się pobrać ZIP-a.")

    with ZipFile(zip_path) as archive:
        archive.extractall(data_dir)

    zip_path.unlink()
    return data_dir

def predict_to_csv(feats_dict, models, out_csv):
    rows = []
    for fname, feat in feats_dict.items():
        best_digit = None
        best_score = -np.inf
        for digit, model in models.items():
            score = float(np.mean(model.score(feat.T)))
            if score > best_score:
                best_score = score
                best_digit = digit
        rows.append([fname.lower(), best_digit, best_score])

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

    print(f"Saved {out_csv}. Rows: {len(rows)}")
