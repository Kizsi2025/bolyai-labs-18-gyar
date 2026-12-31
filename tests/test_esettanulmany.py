"""Feladatkártya #18 – esettanulmány: a három megrendelés demóban, és a javított kerekítési specifikáció."""
from pathlib import Path

from gyar import demo_llm, gyart
from spec import spec_olvas

ALAP = Path(__file__).resolve().parent.parent


def test_kedvezmeny(tmp_path):
    assert gyart(ALAP / "specek" / "kedvezmeny.md", demo_llm("kedvezmeny"), tmp_path) == {"allapot": "kesz", "ok": "siker", "korok": 2}


def test_tokenbecsles(tmp_path):
    assert gyart(ALAP / "specek" / "tokenbecsles.md", demo_llm("tokenbecsles"), tmp_path)["korok"] == 2
    assert "Tiltott import: subprocess" in (tmp_path / "tokenbecsles" / "JELENTES.md").read_text(encoding="utf-8")


def test_kerekit_javitott_specifikacio(tmp_path):
    spec = spec_olvas((ALAP / "specek" / "kerekit.md").read_text(encoding="utf-8"))
    assert {"hivas": "kerekit(2.5)", "vart": "3"} in spec["peldak"], "Egészítsd ki a specifikációt a .5-ös határesettel!"
    assert gyart(ALAP / "specek" / "kerekit.md", demo_llm("kerekit"), tmp_path) == {"allapot": "kesz", "ok": "siker", "korok": 2}


def test_gyartas_md_kitoltve():
    md = (ALAP / "GYARTAS.md").read_text(encoding="utf-8")
    assert "TODO" not in md.split("**Élő gyártás")[0], "Töltsd ki a táblázatot és a három kérdést."
