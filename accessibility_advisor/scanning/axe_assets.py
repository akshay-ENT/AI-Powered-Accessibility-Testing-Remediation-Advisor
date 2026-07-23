"""Downloads and caches the axe-core browser script used to run WCAG scans."""
from __future__ import annotations

from pathlib import Path

import requests

from ..config import settings

AXE_VERSION = "4.10.2"
AXE_CDN_URL = f"https://unpkg.com/axe-core@{AXE_VERSION}/axe.min.js"


def ensure_axe_core() -> Path:
    """Downloads axe.min.js on first use and caches it locally under assets/."""
    settings.assets_dir.mkdir(parents=True, exist_ok=True)
    local_path = settings.assets_dir / f"axe-{AXE_VERSION}.min.js"
    if local_path.exists() and local_path.stat().st_size > 0:
        return local_path

    response = requests.get(AXE_CDN_URL, timeout=30)
    response.raise_for_status()
    local_path.write_bytes(response.content)
    return local_path
