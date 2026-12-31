"""Bolyai Labs – kis LLM-kliens OpenAI-kompatibilis Chat Completions API-hoz.

Bármelyik szolgáltatóval működik, amelyik ezt a REST-felületet tudja (OpenAI, Gemini OpenAI-kompatibilis
végpontja, helyi Ollama, intézményi proxy). A beállítások környezeti változókból (vagy a .env fájlból) jönnek:
    LLM_BASE_URL  például http://localhost:11434/v1
    LLM_API_KEY   a kulcs (Ollamánál üres is lehet) – SOHA ne írd a kódba!
    LLM_MODEL     a modell neve
"""
import json
import os
import time

import requests
from dotenv import load_dotenv

UJRAPROBALHATO = {429, 500, 502, 503, 504}
MAX_PROBALKOZAS = 3
IDOKORLAT_MP = 30


class LLMHiba(Exception):
    """Az LLM-hívás végleg nem sikerült, vagy a válasz nem használható."""


def beallitasok() -> dict:
    """A kapcsolat beállításai a környezetből; hiányzó cím vagy modell esetén RuntimeError."""
    load_dotenv()
    base = os.environ.get("LLM_BASE_URL", "").rstrip("/")
    modell = os.environ.get("LLM_MODEL", "")
    if not base or not modell:
        raise RuntimeError("Állítsd be az LLM_BASE_URL és az LLM_MODEL környezeti változót (.env).")
    return {"base_url": base, "api_key": os.environ.get("LLM_API_KEY", ""), "model": modell}


def chat(uzenetek: list[dict], homerseklet: float = 0.0, json_mod: bool = False) -> str:
    """Egy Chat Completions hívás; átmeneti hibánál (429, 5xx) várakozással újrapróbál."""
    b = beallitasok()
    torzs = {"model": b["model"], "messages": uzenetek, "temperature": homerseklet}
    if json_mod:
        torzs["response_format"] = {"type": "json_object"}
    fejlec = {"Authorization": f"Bearer {b['api_key']}", "Content-Type": "application/json"}
    for probalkozas in range(MAX_PROBALKOZAS):
        valasz = requests.post(f"{b['base_url']}/chat/completions", json=torzs, headers=fejlec, timeout=IDOKORLAT_MP)
        if valasz.status_code == 200:
            return valasz.json()["choices"][0]["message"]["content"]
        if valasz.status_code not in UJRAPROBALHATO:
            raise LLMHiba(f"HTTP {valasz.status_code}: {valasz.text[:200]}")
        time.sleep(2 ** probalkozas)
    raise LLMHiba(f"{MAX_PROBALKOZAS} próbálkozás után sem sikerült (utolsó: HTTP {valasz.status_code}).")


def json_kinyer(szoveg: str) -> dict:
    """Szótár a válaszból; a ```json … ``` keretet levágja. Hibás JSON-ra ValueError."""
    tiszta = szoveg.strip()
    if tiszta.startswith("```"):
        tiszta = tiszta.strip("`").removeprefix("json").strip()
    adat = json.loads(tiszta)
    if not isinstance(adat, dict):
        raise ValueError("A válasz nem JSON-objektum.")
    return adat


def json_valasz(uzenetek: list[dict], kotelezo_kulcsok: list[str], probalkozas: int = 3) -> dict:
    """JSON-objektumot kér; ha a válasz hibás, visszaküldi a hibát a modellnek, és újra kéri."""
    beszelgetes = list(uzenetek)
    for _ in range(probalkozas):
        szoveg = chat(beszelgetes, json_mod=True)
        try:
            adat = json_kinyer(szoveg)
            hianyzik = [k for k in kotelezo_kulcsok if k not in adat]
            if not hianyzik:
                return adat
            hiba = f"Hiányzó kulcsok: {hianyzik}."
        except ValueError as e:
            hiba = f"Ez nem érvényes JSON-objektum ({e})."
        beszelgetes += [{"role": "assistant", "content": szoveg},
                        {"role": "user", "content": f"{hiba} Csak egyetlen érvényes JSON-objektummal válaszolj, "
                                                    f"ezekkel a kulcsokkal: {kotelezo_kulcsok}."}]
    raise LLMHiba(f"{probalkozas} próbálkozás után sem jött használható JSON.")


def chat_eszkozokkel(uzenetek: list[dict], eszkozok: list[dict], homerseklet: float = 0.0) -> dict:
    """Chat Completions hívás eszközleírásokkal (tool calling). A modell teljes üzenetét adja vissza:
    {"role": "assistant", "content": ... vagy None, "tool_calls": [...] (ha eszközt kér)}.
    Az üzenetet változtatás nélkül kell visszaküldeni a beszélgetésben (egyes modellek rejtett mezőket tesznek bele)."""
    b = beallitasok()
    torzs = {"model": b["model"], "messages": uzenetek, "temperature": homerseklet, "tools": eszkozok}
    fejlec = {"Authorization": f"Bearer {b['api_key']}", "Content-Type": "application/json"}
    for probalkozas in range(MAX_PROBALKOZAS):
        valasz = requests.post(f"{b['base_url']}/chat/completions", json=torzs, headers=fejlec, timeout=IDOKORLAT_MP)
        if valasz.status_code == 200:
            return valasz.json()["choices"][0]["message"]
        if valasz.status_code not in UJRAPROBALHATO:
            raise LLMHiba(f"HTTP {valasz.status_code}: {valasz.text[:200]}")
        time.sleep(2 ** probalkozas)
    raise LLMHiba(f"{MAX_PROBALKOZAS} próbálkozás után sem sikerült (utolsó: HTTP {valasz.status_code}).")
