"""Feladatkártya #18 – a gyártósor: specifikáció → tesztek → kód → kapu → önjavítás, folytatható állapottal."""
import pytest

from allapot import Gyartas
from gyar import GENERALO, gyart
from spec import spec_olvas, teszt_general

SPEC = """# Dupla

**Függvény:** `duplaz(x: int) -> int`

Kétszerezi a számot.

## Példák

- `duplaz(2)` → `4`
- `duplaz(0)` → `0`
- `duplaz(5)` → `10`
"""
JO = "```python\ndef duplaz(x):\n    return 2 * x\n```"
ROSSZ = "```python\ndef duplaz(x):\n    return x + 2\n```"


def modell(*valaszok):
    def hivas(uzenetek):
        hivas.hivasok.append(uzenetek)
        return valaszok[len(hivas.hivasok) - 1]
    hivas.hivasok = []
    return hivas


def tilos(uzenetek):
    raise AssertionError("Ebben az állapotban nem szabad a modellt hívni.")


@pytest.fixture
def spec_fajl(tmp_path):
    f = tmp_path / "duplaz.md"
    f.write_text(SPEC, encoding="utf-8")
    return f


def hovak(mappa):
    return [n["hova"] for n in Gyartas(mappa).naplo]


def test_teljes_gyartas(spec_fajl, tmp_path):
    llm = modell(ROSSZ, JO)
    assert gyart(spec_fajl, llm, tmp_path / "gy") == {"allapot": "kesz", "ok": "siker", "korok": 2}
    m = tmp_path / "gy" / "duplaz"
    assert "2 * x" in (m / "megoldas.py").read_text(encoding="utf-8")
    assert (m / "test_megoldas.py").read_text(encoding="utf-8") == teszt_general(spec_olvas(SPEC))
    assert (m / "JELENTES.md").exists()
    assert hovak(m) == ["tesztek", "kod", "kesz"]
    elso = llm.hivasok[0]
    assert elso[0]["content"] == GENERALO and "duplaz(2) → 4" in elso[1]["content"]


def test_kesz_utan_nincs_modellhivas(spec_fajl, tmp_path):
    gyart(spec_fajl, modell(JO), tmp_path)
    assert gyart(spec_fajl, tilos, tmp_path) == {"allapot": "kesz", "ok": "mar_kesz", "korok": 0}


def test_folytatas_megszakitas_utan(spec_fajl, tmp_path):
    g = Gyartas(tmp_path / "duplaz")
    (g.mappa / "test_megoldas.py").write_text(teszt_general(spec_olvas(SPEC)), encoding="utf-8")
    g.atmenet("tesztek")
    (g.mappa / "megoldas.py").write_text("def duplaz(x):\n    return 2 * x\n", encoding="utf-8")
    g.atmenet("kod")                                   # itt „szakadt meg” a program
    assert gyart(spec_fajl, tilos, tmp_path) == {"allapot": "kesz", "ok": "siker", "korok": 1}


def test_a_tesztfajl_a_szerzodes(spec_fajl, tmp_path):
    g = Gyartas(tmp_path / "duplaz")
    sajat = "from megoldas import duplaz\n\n\ndef test_harom():\n    assert duplaz(3) == 6\n"
    (g.mappa / "test_megoldas.py").write_text(sajat, encoding="utf-8")
    g.atmenet("tesztek")
    assert gyart(spec_fajl, modell(JO), tmp_path)["allapot"] == "kesz"
    assert (g.mappa / "test_megoldas.py").read_text(encoding="utf-8") == sajat, "A meglévő tesztfájlt nem szabad felülírni."


def test_ervenytelen_valasz_es_ujraprobalas(spec_fajl, tmp_path):
    assert gyart(spec_fajl, modell("Sajnos nem tudom."), tmp_path) == {"allapot": "elakadt", "ok": "ervenytelen_valasz", "korok": 0}
    assert gyart(spec_fajl, modell(JO), tmp_path)["allapot"] == "kesz"
    assert hovak(tmp_path / "duplaz") == ["tesztek", "elakadt", "kod", "kesz"]


def test_elakad_ha_nem_javul(spec_fajl, tmp_path):
    assert gyart(spec_fajl, modell(ROSSZ, ROSSZ), tmp_path) == {"allapot": "elakadt", "ok": "ismetles", "korok": 1}


def test_a_kapu_vedi_a_gepet(spec_fajl, tmp_path):
    jel = tmp_path / "betores.txt"
    tamado = f"```python\nopen(r\"{jel}\", \"w\").write(\"itt jártam\")\n\n\ndef duplaz(x):\n    return 2 * x\n```"
    assert gyart(spec_fajl, modell(tamado, JO), tmp_path) == {"allapot": "kesz", "ok": "siker", "korok": 2}
    assert not jel.exists(), "A kapu nélkül lefutott a modell kódja!"
    assert "Tiltott hívás: open()" in (tmp_path / "duplaz" / "JELENTES.md").read_text(encoding="utf-8")


def test_hibas_specifikacional_nincs_gyartas(tmp_path):
    f = tmp_path / "rossz.md"
    f.write_text(SPEC.split("## Példák")[0], encoding="utf-8")
    with pytest.raises(ValueError):
        gyart(f, tilos, tmp_path / "gy")
    assert not (tmp_path / "gy" / "duplaz").exists()
