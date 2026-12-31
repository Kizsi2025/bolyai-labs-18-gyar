"""A tesztek a repó gyökeréből importálnak (spec, kapu, gyar…)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
