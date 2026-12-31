# Kedvezmény a webshopban

**Függvény:** `kedvezmeny(osszeg: float, torzsvasarlo: bool) -> float`

A fizetendő összeg forintban. 10 000 Ft-tól (a 10 000-et is beleértve) 5% kedvezmény jár. A törzsvásárló ezen felül
még 10% kedvezményt kap, a már csökkentett összegből. Negatív összegre ValueError.

## Példák

- `kedvezmeny(1000, False)` → `1000`
- `kedvezmeny(1000, True)` → `900.0`
- `kedvezmeny(10000, False)` → `9500.0`
- `kedvezmeny(20000, True)` → `17100.0`
- `kedvezmeny(0, True)` → `0`

## Hibák

- `kedvezmeny(-1, False)` → `ValueError`
