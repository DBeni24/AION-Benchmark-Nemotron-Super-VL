from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

REQUIRED_KEYS = ("id", "timestamp", "provider", "net_huf", "status")


def summarize(rows, month, vat=0.27):
    """Havi bruttó költségösszesítést szolgáltatónként.

    rows: lista szótárakkal (id, timestamp YYYY-MM-DD, provider, net_huf, status).
    Csak az adott YYYY-MM hónap és a success/failed státuszú sorok számítanak.
    Azonos id első előfordulása érvényes; cancelled nem számít.
    Visszatér: dict provider -> bruttó Ft (2 tizedes, ROUND_HALF_UP).
    """
    vat_dec = Decimal(str(vat))
    if vat_dec < 0:
        raise ValueError("vat nem lehet negatív")

    month_prefix = month + "-"
    seen_ids = set()
    net_by_provider = {}

    for row in rows:
        # Hiányzó kulcs ellenőrzése (csak érvényesre szánt soroknál is kell a struktúra).
        for key in REQUIRED_KEYS:
            if key not in row:
                raise ValueError(f"Hiányzó kulcs: {key}")

        row_id = row["id"]
        if row_id in seen_ids:
            # Azonos id első előfordulása számít, továbbiakra nem.
            continue
        seen_ids.add(row_id)

        status = row["status"]
        if status not in ("success", "failed"):
            # Csak success/failed számít (cancelled és más státusz kihagyandó).
            continue

        timestamp = row["timestamp"]
        try:
            dt = datetime.strptime(timestamp, "%Y-%m-%d")
        except (ValueError, TypeError):
            raise ValueError(f"Érvénytelen dátum: {timestamp!r}")
        if not timestamp.startswith(month_prefix):
            # Másik hónap -> nem számít.
            continue

        net_huf = row["net_huf"]
        try:
            net_dec = Decimal(str(net_huf))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError(f"Érvénytelen net_huf: {net_huf!r}")
        if net_dec < 0:
            raise ValueError("Negatív összeg nem engedélyezett")

        provider = row["provider"]
        net_by_provider[provider] = net_by_provider.get(provider, Decimal("0")) + net_dec

    factor = Decimal("1") + vat_dec
    result = {}
    for provider, net_sum in net_by_provider.items():
        gross = (net_sum * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        result[provider] = float(gross)

    return result
