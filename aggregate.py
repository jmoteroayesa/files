from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

INPUT_FILE = Path("data.txt")
OUTPUT_FILE = Path("results.txt")
OUTPUT_HEADER = ("PERNR", "ABWTG")


def parse_rows(path: Path):
    header_found = False

    with path.open("r", encoding="utf-8-sig") as file:
        for raw_line in file:
            line = raw_line.rstrip("\r\n")
            if not header_found:
                if all(token in line for token in ("PERNR", "BEGDA", "ENDDA", "ABWTG")):
                    header_found = True
                continue

            if not line.strip():
                continue

            parts = [part.strip() for part in line.lstrip().split("\t")]
            if len(parts) < 4:
                continue

            pernr, _, _, abwtg = parts[:4]
            if not pernr or not abwtg:
                continue
            try:
                yield pernr, Decimal(abwtg.replace(",", "."))
            except InvalidOperation:
                continue


def format_decimal(value: Decimal) -> str:
    quantized = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{quantized:.2f}".replace(".", ",")


def main() -> None:
    totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))

    for pernr, abwtg in parse_rows(INPUT_FILE):
        totals[pernr] += abwtg

    with OUTPUT_FILE.open("w", encoding="utf-8", newline="") as file:
        file.write("\t".join(OUTPUT_HEADER) + "\n")
        for pernr in sorted(totals):
            file.write(f"{pernr}\t{format_decimal(totals[pernr])}\n")


if __name__ == "__main__":
    main()
