def pick(jobs, available, remaining):
    """Legjobb prioritású, elérhető feladat kiválasztása.

    Csak queued állapotú, nem negatív egész költségű, a remaining keretbe
    beleférő feladat választható, ha available igaz.
    Nagyobb priority nyer, egyenlőségnél a bemeneti sorrendben lévő első marad.
    Visszatérés: job['id'] vagy None. A bemeneti lista/szótárak nem módosulnak.
    """
    if not available:
        return None

    best = None
    for job in jobs:
        if job.get('state') != 'queued':
            continue
        cost = job.get('cost')
        if not isinstance(cost, int) or isinstance(cost, bool):
            continue
        if cost < 0:
            continue
        if cost > remaining:
            continue
        if best is None or job['priority'] > best['priority']:
            best = job
        # Egyenlő prioritásnél az első (bemeneti sorrendben lévő) marad.

    return best['id'] if best is not None else None
