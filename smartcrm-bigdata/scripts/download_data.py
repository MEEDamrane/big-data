#!/usr/bin/env python3
"""Download Olist through Kaggle CLI when credentials are available."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

EXPECTED = {
    "olist_customers_dataset.csv", "olist_orders_dataset.csv", "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv", "olist_order_reviews_dataset.csv", "olist_products_dataset.csv",
    "olist_sellers_dataset.csv", "olist_geolocation_dataset.csv", "product_category_name_translation.csv",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-zip", type=Path, help="Manually downloaded Kaggle ZIP")
    parser.add_argument("--output", type=Path, default=Path("data/raw/olist"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.input_zip
    if archive is None:
        if not shutil.which("kaggle"):
            raise SystemExit("Kaggle CLI absent. Install it or pass --input-zip PATH_TO_ARCHIVE.zip")
        subprocess.run(["kaggle", "datasets", "download", "-d", "olistbr/brazilian-ecommerce", "-p", str(args.output), "--force"], check=True)
        archive = args.output / "brazilian-ecommerce.zip"
    if not archive.is_file() or not zipfile.is_zipfile(archive):
        raise SystemExit(f"Invalid or missing ZIP: {archive}")
    with zipfile.ZipFile(archive) as zipped:
        bad = zipped.testzip()
        if bad:
            raise SystemExit(f"Corrupted ZIP member: {bad}")
        zipped.extractall(args.output)
    csv_files = sorted(args.output.rglob("*.csv"))
    names = {path.name for path in csv_files}
    missing = sorted(EXPECTED - names)
    manifest = {"source": "Olist/Kaggle", "archive_sha256": sha256(archive), "files": [{"name": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)} for path in csv_files], "missing_expected_files": missing}
    Path("data/manifests").mkdir(parents=True, exist_ok=True)
    Path("data/manifests/olist.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())

