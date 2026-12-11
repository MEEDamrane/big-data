#!/usr/bin/env python3
"""Download the pinned Linux NumPy wheel over verified TLS and verify its PyPI hash."""
from __future__ import annotations

import hashlib
import ssl
import urllib.request
from pathlib import Path

FILENAME = "numpy-1.26.4-cp311-cp311-manylinux_2_17_x86_64.manylinux2014_x86_64.whl"
URL = "https://files.pythonhosted.org/packages/3a/d0/edc009c27b406c4f9cbc79274d6e46d634d139075492ad055e3d68445925/" + FILENAME
SHA256 = "666dbfb6ec68962c033a450943ded891bed2d54e6755e35e5835d63f4f6931d5"
SIZE = 18_252_005
DESTINATION = Path(__file__).resolve().parents[1] / "infrastructure" / "spark" / "wheels" / FILENAME


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> int:
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    if DESTINATION.exists() and DESTINATION.stat().st_size == SIZE and digest(DESTINATION) == SHA256:
        print(f"SMARTCRM_WHEEL_VERIFIED={DESTINATION.name} sha256={SHA256}")
        return 0
    temporary = DESTINATION.with_suffix(DESTINATION.suffix + ".part")
    request = urllib.request.Request(URL, headers={"User-Agent": "SmartCRM-wheel-bootstrap/1.0"})
    # create_default_context enforces hostname and CA verification; no insecure fallback exists.
    with urllib.request.urlopen(request, context=ssl.create_default_context(), timeout=60) as response:
        with temporary.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
    actual_size, actual_hash = temporary.stat().st_size, digest(temporary)
    if actual_size != SIZE or actual_hash != SHA256:
        temporary.unlink(missing_ok=True)
        raise RuntimeError(f"Wheel integrity failure: size={actual_size}, sha256={actual_hash}")
    temporary.replace(DESTINATION)
    print(f"SMARTCRM_WHEEL_VERIFIED={DESTINATION.name} sha256={actual_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
