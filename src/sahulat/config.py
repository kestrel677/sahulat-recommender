"""Project paths and the fixed recommender constants."""
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "Sahulat_Data_Pack" / "clean"
DOCS_DIR = PROJECT_ROOT / "docs"
LOG_FILE = PROJECT_ROOT / "sahulat_reco.log"
DB_FILE = PROJECT_ROOT / "sahulat_reco.db"
EVALUATION_RESULTS_FILE = DOCS_DIR / "evaluation_results.csv"

WEIGHTS = {"reviews": 0.30, "reliability": 0.20, "profile": 0.15, "verified": 0.10,
           "availability": 0.10, "personal": 0.10, "experience": 0.05}
PRIOR_M = 5
RESOLVED = ["Completed", "Cancelled", "No-show"]
CUTOFF = pd.Timestamp("2026-08-01")

assert abs(sum(WEIGHTS.values()) - 1) < 1e-9
