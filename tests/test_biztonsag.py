"""Feladatkártya #18 – nem került titok a repóba."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_nincs_titok_a_repoban():
    minta = re.compile(r"(sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gsk_[A-Za-z0-9]{20,})")
    for f in ROOT.rglob("*"):
        if f.is_file() and ".venv" not in f.parts and ".git" not in f.parts and f.suffix in {".py", ".md", ".txt", ".toml", ".yml", ".json", ".pelda"}:
            assert not minta.search(f.read_text(encoding="utf-8", errors="ignore")), f"API-kulcs gyanú: {f.name}"
    ki = subprocess.run(["git", "ls-files", ".env"], cwd=ROOT, capture_output=True, text=True)
    assert ki.stdout.strip() == "", "A .env fájl bekerült a repóba! Töröld (git rm --cached .env), és cseréld le a kulcsot."
