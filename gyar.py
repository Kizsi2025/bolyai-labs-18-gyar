"""Bolyai Labs – szoftvergyár: specifikációból kész, tesztelt függvény.

    python gyar.py specek/kedvezmeny.md            élőben, a 10. blokk .env fájljával
    python gyar.py specek/kedvezmeny.md --demo     kulcs nélkül, a demo/ mappa előre megírt modellválaszaival
    python gyar.py specek/kedvezmeny.md --ujra     a korábbi gyártás törlése (pl. ha a specifikáció változott)

Az állomások: specifikáció → tesztek (modell nélkül!) → első kód a modelltől → biztonsági kapu → önjavító hurok
→ kész vagy elakadt. Minden lépés után mentjük az állapotot (gyartas/<név>/allapot.json).
"""
import shutil
import sys
from pathlib import Path

from allapot import Gyartas
from hurok import MAX_KOR, javito_hurok, kod_kinyer
from kapu import biztonsagi_kapu
from spec import spec_olvas, teszt_general

ALAP = Path(__file__).resolve().parent
GYARTAS = ALAP / "gyartas"

GENERALO = ("Python-fejlesztő vagy. A specifikáció alapján írd meg a kért függvényt, docstringgel. Csak a standard "
            "könyvtár biztonságos moduljait használhatod (pl. math, re, datetime); fájlt, hálózatot, operációs "
            "rendszert (os, sys, subprocess, open…) nem. A példákra ne írj külön esetet: az általános szabályt "
            "valósítsd meg. Csak a kódot add vissza, egyetlen ```python kódblokkban.")


def generalo_uzenetek(spec: dict) -> list[dict]:
    """Az első kódváltozat kérése: a fejléc, a leírás, a példák és az elvárt hibák."""
    sorok = [f"Fejléc: {spec['fejlec']}", "", spec["leiras"], "", "Példák:"]
    sorok += [f"- {p['hivas']} → {p['vart']}" for p in spec["peldak"]]
    if spec["hibak"]:
        sorok += ["", "Hibák:"] + [f"- {h['hivas']} → {h['kivetel']} kivételt dob" for h in spec["hibak"]]
    return [{"role": "system", "content": GENERALO}, {"role": "user", "content": "\n".join(sorok)}]


def jelentes(spec: dict, g: Gyartas, eredmeny: dict) -> str:
    """A gyártás jelentése Markdownban (gyartas/<név>/JELENTES.md)."""
    sorok = [f"# Gyártási jelentés: `{spec['fejlec']}`", "", f"**Eredmény:** {g.allapot} ({eredmeny['ok']}), "
             f"{len(eredmeny['korok'])} tesztfuttatás, {len(spec['peldak']) + len(spec['hibak'])} teszt.", "",
             "## Állapotnapló", "", "| Honnan | Hová | Megjegyzés | Idő |", "| --- | --- | --- | --- |"]
    sorok += [f"| {n['honnan']} | {n['hova']} | {n['megjegyzes']} | {n['ido']} |" for n in g.naplo]
    sorok += ["", "## Körök", ""]
    for k in eredmeny["korok"]:
        sorok.append(f"### {k['kor']}. kör: {'ZÖLD' if k['siker'] else 'PIROS'}")
        if k["hiba"]:
            sorok += ["", "```text", k["hiba"], "```"]
        sorok.append("")
    sorok += ["## A végső kód", "", "```python", eredmeny["kod"].rstrip(), "```", ""]
    return "\n".join(sorok)


# ---------------------------------------------------------------- F4
def gyart(spec_fajl: Path, llm_hivas, gyartas_mappa: Path = GYARTAS, max_kor: int = MAX_KOR) -> dict:
    """F4 – A teljes gyártósor, folytatható módon. A mappa: gyartas_mappa / spec["nev"].

    1. spec = spec_olvas(a fájl szövege) – hibás specifikációnál a ValueError továbbmegy, és mappa sem jön létre.
    2. g = Gyartas(mappa). Ha g.allapot == "uj": a test_megoldas.py = teszt_general(spec), és atmenet("tesztek").
       (Ha már van tesztfájl, az a szerződés: soha nem generáljuk újra.)
    3. Ha g.allapot "tesztek" vagy "elakadt": kod = kod_kinyer(llm_hivas(generalo_uzenetek(spec))), a megoldas.py-ba,
       és atmenet("kod"). Ha a kod_kinyer ValueError-t dob: "tesztek"-ből atmenet("elakadt", <hibaüzenet>),
       és visszatérés {"allapot": g.allapot, "ok": "ervenytelen_valasz", "korok": 0}.
    4. Ha g.allapot == "kod": e = javito_hurok(a megoldas.py tartalma, a tesztfájl tartalma, llm_hivas, max_kor,
       kapu=lambda k: biztonsagi_kapu(k, spec["nev"])); e["kod"] a megoldas.py-ba; atmenet("kesz" ha e["siker"],
       különben "elakadt"; megjegyzés: f"{e['ok']}, {len(e['korok'])} kör"); JELENTES.md = jelentes(spec, g, e);
       visszatérés {"allapot": g.allapot, "ok": e["ok"], "korok": len(e["korok"])}.
    5. Ha g.allapot == "kesz" volt már az elején: {"allapot": "kesz", "ok": "mar_kesz", "korok": 0}, modellhívás nélkül.
    Minden fájl UTF-8.
    """
    ...  # TODO: a docstring 1–5. lépése: spec → Gyartas → tesztek (ha "uj") → első kód (ha "tesztek"/"elakadt")
    #        → javito_hurok a biztonsági kapuval (ha "kod") → állapot, jelentés, visszatérési szótár


def demo_llm(nev: str):
    """Ál-modell: a demo/<nev>/ mappa válaszait adja vissza sorban; ha elfogytak, az utolsót ismétli."""
    valaszok = [f.read_text(encoding="utf-8") for f in sorted((ALAP / "demo" / nev).glob("*.md"))]
    if not valaszok:
        raise SystemExit(f"Nincs demóválasz ehhez: demo/{nev}/")
    hivasok = []

    def hivas(uzenetek: list[dict]) -> str:
        hivasok.append(uzenetek)
        return valaszok[min(len(hivasok), len(valaszok)) - 1]
    hivas.hivasok = hivasok
    return hivas


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    spec_fajl = Path(sys.argv[1])
    nev = spec_olvas(spec_fajl.read_text(encoding="utf-8"))["nev"]
    if "--ujra" in sys.argv:
        shutil.rmtree(GYARTAS / nev, ignore_errors=True)
    if "--demo" in sys.argv:
        llm = demo_llm(nev)
    else:
        from llm_kliens import chat
        llm = lambda uz: chat(uz, homerseklet=0.2)
    eredmeny = gyart(spec_fajl, llm)
    for n in Gyartas(GYARTAS / nev).naplo:
        print(f"{n['honnan']:>8} → {n['hova']:<8} {n['megjegyzes']}")
    print(f"\nEredmény: {eredmeny['allapot']} ({eredmeny['ok']}), {eredmeny['korok']} kör")
    if (GYARTAS / nev / "JELENTES.md").exists():
        print(f"Jelentés: gyartas/{nev}/JELENTES.md")
