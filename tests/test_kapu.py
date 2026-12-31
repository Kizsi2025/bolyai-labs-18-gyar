"""Feladatkártya #18 – a biztonsági kapu: a modell kódja csak ellenőrzés után futhat."""
import pytest

from kapu import biztonsagi_kapu

JO = "import math\n\n\ndef f(x):\n    return math.ceil(x)\n"


def test_jo_kod_atmegy():
    assert biztonsagi_kapu(JO, "f") == []


@pytest.mark.parametrize("kod,vart", [
    ("import os.path\n", "Tiltott import: os.path"),
    ("from subprocess import run\n", "Tiltott import: subprocess"),
    ("import requests as r\n", "Tiltott import: requests"),
    ("x = eval('1+1')\n", "Tiltott hívás: eval()"),
    ("def g():\n    open('a.txt', 'w')\n", "Tiltott hívás: open()"),
    ("def g():\n    import shutil\n", "Tiltott import: shutil"),
])
def test_tiltott(kod, vart):
    assert biztonsagi_kapu(kod + JO, "f") == [vart]


def test_hianyzo_fuggveny_es_ismetles():
    kod = "import os\nimport os\n\n\ndef g():\n    pass\n"
    assert biztonsagi_kapu(kod, "f") == ["Tiltott import: os", "Hiányzik a(z) f függvény."]


def test_szintaktikai_hiba():
    h = biztonsagi_kapu("def f(:\n    pass\n", "f")
    assert len(h) == 1 and h[0].startswith("Szintaktikai hiba:") and "(1. sor)" in h[0]


def test_metodus_nem_tiltott():
    assert biztonsagi_kapu("def f(fajl):\n    return fajl.open()\n", "f") == []
