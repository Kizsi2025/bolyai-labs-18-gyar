"""Feladatkártya #18 – 1. állomás: a specifikáció beolvasása és a tesztek előállítása (modell nélkül)."""
from pathlib import Path

import pytest

from hurok import futtat_teszteket
from spec import spec_olvas, teszt_general

SPECEK = Path(__file__).resolve().parent.parent / "specek"

MINTA = """# Dupla

**Függvény:** `duplaz(x: float) -> float`

Kétszerezi a számot.
Szöveget nem fogad el.

## Példák

- `duplaz(2)` → `4`
- `duplaz(-1.5)` → `-3.0`
- ez a sor nem példa

## Hibák

- `duplaz("a")` → `TypeError`
"""

VART_TESZT = '''"""Generált tesztek: duplaz – a specifikációból, kézzel ne szerkeszd."""
import pytest

from megoldas import duplaz


def test_pelda_1():
    assert duplaz(2) == 4


def test_pelda_2():
    assert duplaz(-1.5) == pytest.approx(-3.0)


def test_hiba_1():
    with pytest.raises(TypeError):
        duplaz("a")
'''


def test_beolvasas():
    assert spec_olvas(MINTA) == {
        "nev": "duplaz", "fejlec": "duplaz(x: float) -> float", "leiras": "Kétszerezi a számot.\nSzöveget nem fogad el.",
        "peldak": [{"hivas": "duplaz(2)", "vart": "4"}, {"hivas": "duplaz(-1.5)", "vart": "-3.0"}],
        "hibak": [{"hivas": 'duplaz("a")', "kivetel": "TypeError"}]}


def test_hibak_szakasz_nelkul():
    assert spec_olvas(MINTA.split("## Hibák")[0])["hibak"] == []


@pytest.mark.parametrize("csere", [
    ("**Függvény:**", "Függvény:"),                       # nincs Függvény-sor
    ("- `duplaz(2)` → `4`\n- `duplaz(-1.5)` → `-3.0`", ""),  # nincs példa
    ("`duplaz(2)` → `4`", "`triplaz(2)` → `6`"),           # másik függvényt hív
    ("`duplaz(2)` → `4`", "`duplaz(__import__(\"os\"))` → `4`"),  # nem literál argumentum
    ("`duplaz(2)` → `4`", "`duplaz(2` → `4`"),             # szintaktikai hiba
    ("`duplaz(2)` → `4`", "`duplaz(2)` → `negy`"),         # a várt érték nem literál
    ("`TypeError`", "`SystemExit`"),                       # ismeretlen kivétel
])
def test_hibas_specifikacio(csere):
    with pytest.raises(ValueError):
        spec_olvas(MINTA.replace(*csere))


def test_a_harom_megrendeles():
    s = {f.stem: spec_olvas(f.read_text(encoding="utf-8")) for f in SPECEK.glob("*.md")}
    assert s["kedvezmeny"]["nev"] == "kedvezmeny" and len(s["kedvezmeny"]["peldak"]) == 5
    assert s["tokenbecsles"]["hibak"] == [{"hivas": "tokenbecsles(42)", "kivetel": "TypeError"}]


def test_generalt_tesztfajl():
    assert teszt_general(spec_olvas(MINTA)) == VART_TESZT


def test_generalt_tesztek_futnak():
    spec = spec_olvas(MINTA)
    jo = "def duplaz(x):\n    if isinstance(x, str):\n        raise TypeError\n    return 2 * x\n"
    rossz = "def duplaz(x):\n    return x + 2\n"
    assert futtat_teszteket(jo, teszt_general(spec))["siker"]
    assert not futtat_teszteket(rossz, teszt_general(spec))["siker"]
