# Bolyai Labs – 18. blokk: Specifikációból szoftver (esettanulmány)

## Feladatkártya #18 – Szoftvergyár (integrációs műhelymunka)

> Termékvezetőként szeretném, ha egy rövid, példákkal megírt specifikációból a gyártósor magától állítaná elő a kész, tesztelt függvényt – úgy, hogy a teszteket ne a modell írja, a modell kódja csak biztonsági ellenőrzés után fusson, és ha a gyártás félbeszakad, onnan folytatódjon, ahol abbamaradt.

Az eddigi blokkok építőelemei egy gyártósorban: JSON-kliens (10.), kódellenőrző kapu (15.), önjavító hurok (16.), állapotgép mentéssel (17.).

```text
specek/*.md ──► spec.py ──► test_megoldas.py ──► modell: első kód ──► kapu.py ──► hurok.py ──► kész / elakadt
               (F1, F2)    (modell nélkül!)                          (F3)       (kész)
                         └──────────────── gyar.py: a gyártósor és az állapot (F4) ────────────────┘
```

| Fájl | Feladat |
| --- | --- |
| `spec.py` | **F1** `spec_olvas`, **F2** `teszt_general` |
| `kapu.py` | **F3** `biztonsagi_kapu` |
| `gyar.py` | **F4** `gyart` (a többi kész: üzenetek, jelentés, demómodell, parancssor) |
| `specek/kerekit.md` | **F5** egészítsd ki a hiányzó határesettel (lásd `GYARTAS.md`) |
| `GYARTAS.md` | **F5** az esettanulmány táblázata és kérdései |
| `hurok.py`, `allapot.py`, `llm_kliens.py` | kész modulok (16., 17., 10. blokk) |

- [ ] saját repó ebből a sablonból (pl. `gyar-13b-07`, Public), klón, venv, `pip install -r requirements.txt`
- [ ] F1–F4: a TODO-k kitöltve; `python -m pytest tests/test_spec.py tests/test_kapu.py tests/test_gyar.py` zöld
- [ ] F5: `python gyar.py specek/kedvezmeny.md --demo` (és a másik kettő), `GYARTAS.md` kitöltve, `specek/kerekit.md` javítva, `python gyar.py specek/kerekit.md --demo --ujra`
- [ ] ha van kulcsod: `python gyar.py specek/kedvezmeny.md --ujra` élőben
- [ ] minden teszt zöld helyben és az Actions fülön (**Feladatkártya 18**)
- [ ] commitüzenet: `feat: szoftvergyár specifikációból (feladatkártya #18)`, repólink a Teams-feladatba

**Érték:** 5 sprintpont. **Határidő:** a 2. óra vége. Párban dolgoztok: 20 percenként cseréljetek billentyűzetet.

## Indulás

```bash
git clone https://github.com/<felhasznalonev>/gyar-13b-07.git
cd gyar-13b-07
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```

A `gyartas/` mappa a `.gitignore`-ban van: a gyártás eredménye bármikor újra előállítható.
