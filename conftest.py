import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

@pytest.fixture
def sample_values():
    return [12.5, 15.3, 14.8, 100.0, 13.9, 14.2, 15.1, 13.5]

@pytest.fixture
def clean_values():
    return [12.5, 15.3, 14.8, 13.9, 14.2, 15.1, 13.5]

@pytest.fixture
def empty_values():
    return []

@pytest.fixture
def single_value():
    return [42.0]