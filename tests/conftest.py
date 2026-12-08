import json
from pathlib import Path

import pytest

from hallmatch.imports import parse_csv


@pytest.fixture
def example():
    folder = Path(__file__).resolve().parents[1] / "data/synthetic"
    settings = json.loads((folder / "settings.json").read_text())
    settings["applicants"] = [
        p.model_dump() for p in parse_csv((folder / "applicants.csv").read_text())
    ]
    return settings
