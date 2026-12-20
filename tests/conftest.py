import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "src"))

import pytest

DATA_ROOT = os.path.abspath(os.path.join(ROOT, "novartis-breastcancer"))


def pytest_configure(config):
    config.addinivalue_line("markers", "data: requires competition data on disk")


@pytest.fixture
def data_root():
    if not os.path.exists(os.path.join(DATA_ROOT, "train.csv")):
        pytest.skip("competition data not available")
    return DATA_ROOT