"""Bolyai Labs – szoftvergyár, 1. állomás: a specifikáció beolvasása és a tesztek előállítása.

A teszteket NEM a modell írja: a specifikáció példáiból, determinisztikusan készülnek. Így a modell nem
igazíthatja a tesztet a saját (esetleg hibás) kódjához.
"""
import ast
import re

FEJLEC = re.compile(r"^\*\*Függvény:\*\*\s*`(?P<fejlec>(?P<nev>[A-Za-z_]\w*)\(.*\).*)`\s*$", re.M)
PELDA = re.compile(r"^-\s*`(?P<hivas>[^`]+)`\s*→\s*`(?P<vart>[^`]+)`\s*$")
KIVETELEK = {"ValueError", "TypeError", "KeyError", "IndexError", "ZeroDivisionError"}


def _szakasz(szoveg: str, cim: str) -> str:
    """A "## cim" fejléc és a következő "## " fejléc (vagy a szöveg vége) közötti rész; "" ha nincs ilyen szakasz."""
    m = re.search(rf"^##\s+{cim}\s*$(.*?)(?=^##\s|\Z)", szoveg, re.M | re.S)
    return m.group(1) if m else ""


def _ellenoriz_hivas(hivas: str, nev: str) -> None:
    try:
        kif = ast.parse(hivas, mode="eval").body
    except SyntaxError:
        raise ValueError(f"Hibás hívás a példában: {hivas}") from None
    if not (isinstance(kif, ast.Call) and isinstance(kif.func, ast.Name) and kif.func.id == nev):
        raise ValueError(f"A példa nem a(z) {nev} függvényt hívja: {hivas}")
    for arg in kif.args + [k.value for k in kif.keywords]:
        try:
            ast.literal_eval(arg)
        except ValueError:
            raise ValueError(f"A példában csak literál argumentum lehet: {hivas}") from None


# ---------------------------------------------------------------- F1
def spec_olvas(szoveg: str) -> dict:
    """F1 – A Markdown-specifikáció szótárrá alakítása.

    Formátum (lásd specek/): egy "**Függvény:** `nev(...) -> ...`" sor, alatta szabad szöveges leírás, aztán
    "## Példák" szakasz "- `hívás` → `várt érték`" sorokkal, és opcionálisan "## Hibák" szakasz
    "- `hívás` → `KivetelNeve`" sorokkal. A szakaszok más sorait figyelmen kívül hagyjuk.

    Visszatérés: {"nev": "kedvezmeny", "fejlec": "kedvezmeny(osszeg: float, ...) -> float",
                  "leiras": a Függvény-sor és az első "## " fejléc közötti szöveg, strip()-elve,
                  "peldak": [{"hivas": "...", "vart": "..."}, ...], "hibak": [{"hivas": "...", "kivetel": "..."}, ...]}
    ValueError, ha:
      - nincs Függvény-sor, vagy nincs egyetlen példa sem;
      - egy hívás nem érvényes Python-kifejezés, nem a megadott függvényt hívja, vagy nem literál argumentuma van
        (a tesztekbe kerülő kód nem lehet tetszőleges – ez biztonsági kérdés is!);
      - egy várt érték nem literál (ast.literal_eval), vagy egy kivétel nincs a KIVETELEK között.
    """
    ...  # TODO: FEJLEC.search → nev, fejlec; leírás: a Függvény-sor és az első "## " közötti szöveg (strip);
    #        példák és hibák a _szakasz(...) sorain PELDA.match-csel; ellenőrzések (_ellenoriz_hivas, literal_eval,
    #        KIVETELEK) – hiba esetén ValueError


# ---------------------------------------------------------------- F2
def teszt_general(spec: dict) -> str:
    """F2 – pytest-tesztfájl a specifikáció példáiból (a megoldas.py modult teszteli).

    Pontosan ez a szerkezet (minden blokk között egy üres sor, a fájl végén egy "\\n"):
        \"\"\"Generált tesztek: <nev> – a specifikációból, kézzel ne szerkeszd.\"\"\"
        import pytest

        from megoldas import <nev>


        def test_pelda_1():
            assert <hívás> == <várt>
        ...
        def test_hiba_1():
            with pytest.raises(<Kivétel>):
                <hívás>
    A függvények között két üres sor van. Ha a várt érték float (ast.literal_eval szerint), akkor
    "pytest.approx(<várt>)" kerül a jobb oldalra, különben a várt érték szövege változatlanul.
    """
    ...  # TODO: fejrész (docstring, import pytest, from megoldas import <nev>), aztán test_pelda_i és test_hiba_i
    #        függvények; a részek között "\n\n\n"; float várt értéknél pytest.approx(...)
