"""Bolyai Labs – szoftvergyár, a gyártás állapotgépe (a 17. blokk Jegy-osztályának rokona).

A gyártás egy mappában él (gyartas/<függvénynév>/): allapot.json, test_megoldas.py, megoldas.py, JELENTES.md.
Ha a program félúton leáll, a következő indításkor onnan folytatja, ahol abbahagyta.
"""
import json
import os
from datetime import datetime
from pathlib import Path

ATMENETEK = {
    "uj": {"tesztek"},
    "tesztek": {"kod", "elakadt"},
    "kod": {"kesz", "elakadt"},
    "elakadt": {"kod"},            # újrapróbálás: új kód a modelltől, ugyanazokkal a tesztekkel
    "kesz": set(),
}


class Gyartas:
    def __init__(self, mappa: Path):
        self.mappa = Path(mappa)
        self.mappa.mkdir(parents=True, exist_ok=True)
        self.fajl = self.mappa / "allapot.json"
        self.allapot, self.naplo = "uj", []
        if self.fajl.exists():
            adat = json.loads(self.fajl.read_text(encoding="utf-8"))
            if adat.get("allapot") not in ATMENETEK:
                raise ValueError(f"Ismeretlen mentett állapot: {adat.get('allapot')}")
            self.allapot, self.naplo = adat["allapot"], adat["naplo"]

    def atmenet(self, uj: str, megjegyzes: str = "") -> None:
        """Állapotváltás naplózással és azonnali, atomikus mentéssel. ValueError, ha nem engedélyezett."""
        if uj not in ATMENETEK.get(self.allapot, set()):
            raise ValueError(f"Nem engedélyezett átmenet: {self.allapot} → {uj}")
        self.naplo.append({"honnan": self.allapot, "hova": uj, "megjegyzes": megjegyzes,
                           "ido": datetime.now().isoformat(timespec="seconds")})
        self.allapot = uj
        ideiglenes = self.fajl.with_suffix(".tmp")
        ideiglenes.write_text(json.dumps({"allapot": self.allapot, "naplo": self.naplo}, ensure_ascii=False, indent=1),
                              encoding="utf-8")
        os.replace(ideiglenes, self.fajl)
