"""Paths for manuscript reproduction from a checkout or extracted supplements."""

import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PACKAGED_SOURCE = ROOT / "05_Research_Code/Original_Project"
DEFAULT_SOURCE = ROOT if (ROOT / "02_Code").is_dir() else PACKAGED_SOURCE
SOURCE = Path(os.environ.get("MEP_SOURCE_ROOT", str(DEFAULT_SOURCE)))
DATA = Path(os.environ.get("MEP_DATA_ROOT", str(ROOT / "raw_data")))
OUT = Path(os.environ.get("MEP_OUTPUT_DIR", str(ROOT / "06_Research_Results/Reproduction_Run")))
FROZEN_CACHE = ROOT / "06_Research_Results/MEP_Revision/af_signal_cache.csv.gz"
PROTOCOL_PATH = Path(__file__).with_name("analysis_protocol.json")
BASELINE_RELATIVE = Path("04_Results/P9_full_20261011_v1/af_afl_classical_full")
AF_BASELINE = SOURCE / BASELINE_RELATIVE
if not AF_BASELINE.is_dir():
    AF_BASELINE = PACKAGED_SOURCE / BASELINE_RELATIVE
