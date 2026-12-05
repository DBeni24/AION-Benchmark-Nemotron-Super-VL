import csv
import io
from decimal import Decimal, ROUND_HALF_UP


def to_csv(summary):
    """Összesítés CSV-vé alakítása.

    Fejléc: provider,gross_huf; szolgáltatónevek szerint rendezve, 2 tizedes,
    standard CSV idézőjelezéssel, LF sorvégkel.
    """
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["provider", "gross_huf"])
    for provider in sorted(summary.keys()):
        value = Decimal(str(summary[provider])).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        writer.writerow([provider, f"{value:.2f}"])
    return output.getvalue()
