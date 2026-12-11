import importlib.util
from pathlib import Path


def load_download_module():
    path = Path("scripts/download_data.py")
    spec = importlib.util.spec_from_file_location("download_data", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def test_olist_contract_lists_all_nine_csv_files() -> None:
    module = load_download_module()
    assert len(module.EXPECTED) == 9
    assert "olist_orders_dataset.csv" in module.EXPECTED
    assert "product_category_name_translation.csv" in module.EXPECTED

