"""Bolyai Labs – szoftvergyár, önjavító hurok (a 16. blokk Senior mérésének megoldása, biztonsági kapuval bővítve).

Kész modul: a gyar.py használja.
"""
import ast
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

IDOKORLAT_MP = 10
MAX_KOR = 4


# ---------------------------------------------------------------- futtatás elkülönítve
def futtat_teszteket(kod: str, tesztek: str, idokorlat: float = IDOKORLAT_MP) -> dict:
    """A kódot és a teszteket egy ideiglenes mappában, külön folyamatban futtatja.

    A kód a megoldas.py, a tesztek a test_megoldas.py nevű fájlba kerülnek (a tesztek "from megoldas import ..."-t
    használnak). Parancs: [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_megoldas.py"],
    cwd = az ideiglenes mappa, capture_output, text, timeout = idokorlat.
    Biztonság: a gyerekfolyamat környezetéből hiányozzon minden LLM_ kezdetű változó (a kulcs ne szivároghasson ki).

    Visszatérés: {"siker": bool (returncode == 0), "kimenet": stdout + stderr, "idotullepes": bool}
    Időtúllépésnél: {"siker": False, "kimenet": "Időtúllépés: ... mp", "idotullepes": True}
    """
    with tempfile.TemporaryDirectory() as mappa:
        Path(mappa, "megoldas.py").write_text(kod, encoding="utf-8")
        Path(mappa, "test_megoldas.py").write_text(tesztek, encoding="utf-8")
        kornyezet = {k: v for k, v in os.environ.items() if not k.startswith("LLM_")}
        try:
            ki = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_megoldas.py"],
                                cwd=mappa, capture_output=True, text=True, timeout=idokorlat, env=kornyezet)
        except subprocess.TimeoutExpired:
            return {"siker": False, "kimenet": f"Időtúllépés: a tesztek {idokorlat} mp alatt sem futottak le.", "idotullepes": True}
        return {"siker": ki.returncode == 0, "kimenet": ki.stdout + ki.stderr, "idotullepes": False}


def hiba_kivonat(kimenet: str, max_sor: int = 30) -> str:
    """A pytest-kimenetből csak a javításhoz szükséges sorok, legfeljebb max_sor sor.

    Megtartandó sorok (eredeti sorrendben): amelyek "E " -vel kezdődnek (a hiba részletei), amelyek "FAILED" vagy
    "ERROR" szóval kezdődnek, és az időtúllépés sora ("Időtúllépés"). Minden sort jobbról levágunk (rstrip).
    Ismétlődő sorokból csak az első marad. Ha egyik sem illeszkedik, a kimenet utolsó max_sor nem üres sora.
    Ha több sor van max_sor-nál, az első max_sor marad, és a végére egy "… (további N sor)" sor kerül.
    """
    sorok = [s.rstrip() for s in kimenet.splitlines()]
    hasznos = [s for s in sorok if s.startswith("E ") or s.startswith(("FAILED", "ERROR")) or s.startswith("Időtúllépés")]
    if not hasznos:
        hasznos = [s for s in sorok if s.strip()][-max_sor:]
    hasznos = list(dict.fromkeys(hasznos))
    if len(hasznos) > max_sor:
        return "\n".join(hasznos[:max_sor] + [f"… (további {len(hasznos) - max_sor} sor)"])
    return "\n".join(hasznos)


def kod_kinyer(valasz: str) -> str:
    """A modell válaszából a Python-kód.

    Ha van benne ```python … ``` (vagy ``` … ```) kódblokk, az ELSŐ blokk tartalma, különben a teljes válasz.
    A végeredmény strip()-elt, és utána egy "\\n". ValueError, ha a kód nem értelmezhető Pythonként (ast.parse),
    vagy nincs benne egyetlen függvénydefiníció sem (ast.FunctionDef a legfelső szinten).
    """
    blokk = re.search(r"```(?:python|py)?[ \t]*\n(.*?)```", valasz, re.S)
    kod = (blokk.group(1) if blokk else valasz).strip() + "\n"
    try:
        fa = ast.parse(kod)
    except SyntaxError as e:
        raise ValueError(f"A válasz nem érvényes Python-kód: {e.msg} ({e.lineno}. sor)") from e
    if not any(isinstance(n, ast.FunctionDef) for n in fa.body):
        raise ValueError("A válaszban nincs függvénydefiníció.")
    return kod


# ---------------------------------------------------------------- a hurok
RENDSZER = ("Python-hibajavító vagy. A kapott kódot javítsd ki úgy, hogy a tesztek lefussanak. A teszteket NEM "
            "módosíthatod, és nem írhatsz tesztekre szabott kivételeket. Fájlt, hálózatot, operációs rendszert "
            "(os, sys, subprocess, open…) nem használhatsz. Csak a teljes javított kódot add vissza, egyetlen ```python "
            "kódblokkban.")


def javito_hurok(kod: str, tesztek: str, llm_hivas, max_kor: int = MAX_KOR, idokorlat: float = IDOKORLAT_MP,
                 kapu=None) -> dict:
    """Az önjavító hurok.

    Minden körben: ha van kapu (kapu(kod) -> problémák listája) és az nem üres, a kód NEM fut, a kör piros, a hiba
    a problémák listája; különben futtat_teszteket(kod, tesztek, idokorlat). Ha sikeres: vége, siker. Ha nem, és van még kör:
    üzenetlista a modellnek – [{"role": "system", "content": RENDSZER}, {"role": "user", "content": ...}], a user üzenetben
    a jelenlegi kód és a hiba_kivonat(kimenet) –, javaslat = kod_kinyer(llm_hivas(uzenetek)).
    Megállási feltételek:
      - siker;
      - elfogyott a max_kor (összesen legfeljebb max_kor tesztfuttatás, max_kor - 1 modellhívás);
      - a modell válaszából nem nyerhető ki kód (ValueError) → "ok": "ervenytelen_valasz";
      - a modell ugyanazt a kódot adja vissza, mint ami már volt (bármelyik korábbi körben) → "ok": "ismetles".
    Visszatérés: {"siker": bool, "kod": az utolsó futtatott kód, "ok": "siker" | "max_kor" | "ervenytelen_valasz" | "ismetles",
                  "korok": [{"kor": 1, "siker": bool, "hiba": hiba_kivonat(...) vagy ""}, ...]}  (minden tesztfuttatás egy kör)
    """
    korok, latott = [], {kod}
    for kor in range(1, max_kor + 1):
        problemak = kapu(kod) if kapu else []
        if problemak:
            e = {"siker": False}
            hiba = "A biztonsági kapu nem engedte futtatni:\n" + "\n".join(f"- {p}" for p in problemak)
        else:
            e = futtat_teszteket(kod, tesztek, idokorlat)
            hiba = "" if e["siker"] else hiba_kivonat(e["kimenet"])
        korok.append({"kor": kor, "siker": e["siker"], "hiba": hiba})
        if e["siker"]:
            return {"siker": True, "kod": kod, "ok": "siker", "korok": korok}
        if kor == max_kor:
            break
        uzenetek = [{"role": "system", "content": RENDSZER},
                    {"role": "user", "content": f"A kód:\n```python\n{kod}```\n\nA tesztek hibái:\n{hiba}"}]
        try:
            uj = kod_kinyer(llm_hivas(uzenetek))
        except ValueError:
            return {"siker": False, "kod": kod, "ok": "ervenytelen_valasz", "korok": korok}
        if uj in latott:
            return {"siker": False, "kod": kod, "ok": "ismetles", "korok": korok}
        latott.add(uj)
        kod = uj
    return {"siker": False, "kod": kod, "ok": "max_kor", "korok": korok}

