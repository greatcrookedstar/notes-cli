__version__ = "1.0.0"

from .analyzers import Dataset, compute_statistics
from .logger import setup_logging
from .pipeline import StatsPipeline

__all__ = [
    "setup_logging",
    "Dataset",
    "compute_statistics",
    "StatsPipeline",
    "__version__",
]