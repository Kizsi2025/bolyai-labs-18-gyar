# Tokenbecslő

**Függvény:** `tokenbecsles(szoveg: str) -> int`

Hány token lesz nagyjából egy szövegből? Durva becslés: minden megkezdett 4 karakter egy token (a szóköz és az
írásjel is karakter). Az üres szöveg 0 token. Ha nem szöveget kap, TypeError.

## Példák

- `tokenbecsles("")` → `0`
- `tokenbecsles("abcd")` → `1`
- `tokenbecsles("abcde")` → `2`
- `tokenbecsles("Szia, Bolyai!")` → `4`

## Hibák

- `tokenbecsles(42)` → `TypeError`
