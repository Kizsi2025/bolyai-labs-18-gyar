"""Bolyai Labs – szoftvergyár, biztonsági kapu: a modell kódja csak akkor futhat, ha átment rajta."""
import ast

TILTOTT_MODULOK = {"os", "sys", "subprocess", "shutil", "socket", "pathlib", "requests", "urllib", "http",
                   "ctypes", "importlib", "builtins", "pickle"}
TILTOTT_HIVASOK = {"eval", "exec", "compile", "open", "__import__", "input"}


# ---------------------------------------------------------------- F3
def biztonsagi_kapu(kod: str, nev: str) -> list[str]:
    """F3 – A futtatás előtti ellenőrzés. Üres lista: mehet; különben a problémák listája (ismétlés nélkül,
    az előfordulás sorrendjében, ast.walk bejárással).

    - szintaktikai hiba → egyetlen elem: "Szintaktikai hiba: <msg> (<sor>. sor)", és több vizsgálat nincs;
    - import vagy from-import, amelynek első névrésze a TILTOTT_MODULOK között van → "Tiltott import: <teljes név>"
      (import os.path → "Tiltott import: os.path"; from subprocess import run → "Tiltott import: subprocess");
    - hívás, amelynek neve (ast.Name) a TILTOTT_HIVASOK között van → "Tiltott hívás: <név>()";
    - a legfelső szinten nincs <nev> nevű függvény → "Hiányzik a(z) <nev> függvény."
    """
    ...  # TODO: ast.parse (SyntaxError → egyelemű lista); ast.walk: Import, ImportFrom, Call(ast.Name);
    #        a legfelső szinten (fa.body) van-e <nev> nevű FunctionDef; ismétlések kiszűrése (dict.fromkeys)
