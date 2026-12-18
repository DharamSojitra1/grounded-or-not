"""Command line interface for the grounding checker."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .checker import check


def _read_file(path: str, parser: argparse.ArgumentParser) -> str:
    """Read a UTF-8 input file or report a command-line error."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as error:
        parser.error(f"cannot read {path}: {error}")
    raise AssertionError("argparse.error always exits")


def _table(rows: list[dict[str, object]]) -> str:
    """Format results as a compact pipe-delimited table."""
    headers = ["CLAIM", "VERDICT", "SCORE", "EVIDENCE", "REASON"]
    values = []
    for row in rows:
        values.append([
            f"{row['score']:.2f}" if key == "score" else str(row[key]) if row[key] is not None else "—"
            for key in ("claim", "verdict", "score", "evidence", "reason")
        ])
    values = [[value.replace("|", "\\|").replace("\n", " ") for value in row] for row in values]
    widths = [max(len(header), *(len(row[index]) for row in values)) for index, header in enumerate(headers)]
    lines = [" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers))]
    lines.append("-+-".join("-" * width for width in widths))
    lines.extend(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)) for row in values)
    return "\n".join(lines)


def main() -> None:
    """Parse arguments and print checker results."""
    parser = argparse.ArgumentParser(description="Check answer claims against a reference document.")
    parser.add_argument("--reference", required=True, help="path to the reference text file")
    parser.add_argument("--answer", required=True, help="path to the answer text file")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    results = check(_read_file(args.reference, parser), _read_file(args.answer, parser))
    rows = [asdict(result) for result in results]
    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        print(_table(rows))


if __name__ == "__main__":
    main()
