# Blokk 02 – Autonóm szolgáltatóválasztó (router.py)

## Feladat
`route(task, providers)` fuggveny, amely egy feladathoz a legalkalmasabb
szolgáltatónévvel tér vissza (vagy `None`-nel, ha nincs egyező).

## Bemenet
- `task`: szotar kulcsokkal `private`, `vision`, `max_cost`, `min_quality`.
- `providers`: lista szotarbol, egy elemenek a kulcsai: `name`, `local`,
  `vision`, `enabled`, `cost`, `quality`, `free_left`.

## Kizarasi szempontok (egy adott szemponthal-ra is kiszurjuk a szolgáltatot)
1. `enabled == False` (fekleszlelteto)
2. `private == True` feladatnal nem `local` szolgáltato
3. `vision == True` feladatnal `vision == False` rendelkezo szolgáltato
4. `cost > max_cost`
5. `quality < min_quality`
6. ingyes (`cost == 0`) nem `local` szolgáltato, amikor `free_left <= 0`

## Kivalasztasi sorrend
Legkisebb `cost` nyer; pontossagon a nagyobb `quality`; utoljara a `name`
novekvo sorrendje. Eredmeny: szolgáltato neve vagy `None`.

## Korlatok
Nincs halozati hivasp, nincs automatizalt fizeteses fallback, a bemenet
nem modosul.

## Futatas (sajat teszt)
`python test_router.py` (unittest, determinisztikus, halozamentes).
