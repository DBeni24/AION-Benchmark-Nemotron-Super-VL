def route(task, providers):
    """Szolgáltató kiválasztása egy feladathoz.

    task kulcsai: private, vision, max_cost, min_quality.
    provider elemek: name, local, vision, enabled, cost, quality, free_left.

    Kizárás:
      - disabled (enabled == False)
      - private feladat esetén nem local szolgáltató
      - vision feladat esetén látás nélküli szolgáltató
      - cost > max_cost
      - quality < min_quality
      - ingyes (cost == 0) nem local szolgáltató, ha free_left <= 0

    A legkisebb cost nyer, majd a nagyobb quality, majd a nevet
    szerinti novekvo sorrend. Visszateresi ertek: provider neve vagy None.
    Nincs halsovivohivas, nincs automatizalt fizetes fallback, a bemenet
    nem modosul.
    """
    best = None
    max_cost = task.get('max_cost')
    min_quality = task.get('min_quality')
    task_private = bool(task.get('private'))
    task_vision = bool(task.get('vision'))

    for p in providers:
        if not p.get('enabled'):
            continue
        if task_private and not p.get('local'):
            continue
        if task_vision and not p.get('vision'):
            continue
        cost = p.get('cost')
        if max_cost is not None and cost is not None and cost > max_cost:
            continue
        quality = p.get('quality')
        if min_quality is not None and quality is not None and quality < min_quality:
            continue
        if (cost == 0) and (not p.get('local')):
            free_left = p.get('free_left', 0)
            if free_left is not None and free_left <= 0:
                continue

        candidate = (cost, -quality if quality is not None else 0, p.get('name', ''))
        if best is None:
            best = (candidate, p)
            continue
        if candidate < best[0]:
            best = (candidate, p)

    return best[1].get('name') if best is not None else None
