from pathlib import Path
import subprocess
import sys
import pandas as pd


def test_generator_is_labelled_and_referentially_consistent(tmp_path: Path) -> None:
    output = tmp_path / "synthetic"
    subprocess.run([sys.executable, "scripts/generate_data.py", "--events", "100", "--seed", "360", "--output", str(output)], check=True)
    customers = pd.read_csv(output / "customers.csv")
    orders = pd.read_csv(output / "orders.csv")
    assert set(customers["data_origin"]) == {"SYNTHETIC"}
    assert set(orders["data_origin"]) == {"SYNTHETIC"}
    assert set(orders["customer_unique_id"]).issubset(set(customers["customer_unique_id"]))
    assert orders["order_id"].is_unique

