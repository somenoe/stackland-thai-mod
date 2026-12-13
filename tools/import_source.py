#!/usr/bin/env python3
"""Import and normalize dumped Stacklands English TSV into source/english.tsv and merge into source/thai.tsv."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _read_tsv_rows(path: Path) -> tuple[list[str], list[list[str]]]:
    """Read a UTF-8 (with optional BOM) TSV file, returning (header, rows)."""
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    non_empty = [line for line in lines if line.strip() != ""]
    if not non_empty:
        raise ValueError(f"TSV file is empty: {path}")
    header = non_empty[0].split("\t")
    rows = [line.split("\t") for line in non_empty[1:]]
    return header, rows


def _write_tsv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    """Write a normalized UTF-8 (no BOM, LF) TSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["\t".join(header)]
    for row in rows:
        lines.append("\t".join(row))
    content = "\n".join(lines) + "\n"
    path.write_text(content, encoding="utf-8", newline="\n")


def import_source(
    input_tsv: Path,
    english_out: Path = Path("source/english.tsv"),
    thai_out: Path = Path("source/thai.tsv"),
) -> dict[str, int]:
    """Normalize input_tsv to english_out and merge into thai_out.

    Returns a dict with counts: total, preserved, added, english_changed, removed.
    """
    header, raw_rows = _read_tsv_rows(input_tsv)

    col_index = {name.strip(): idx for idx, name in enumerate(header)}
    if "Term" not in col_index or "English" not in col_index:
        raise ValueError(
            f"Input TSV must contain 'Term' and 'English' columns; found: {header}"
        )

    term_idx = col_index["Term"]
    notes_idx = col_index.get("Notes")
    english_idx = col_index["English"]

    normalized_english_rows: list[list[str]] = []
    seen_terms: set[str] = set()
    for line_no, cols in enumerate(raw_rows, start=2):
        if len(cols) <= max(term_idx, english_idx):
            raise ValueError(
                f"{input_tsv}:{line_no}: expected at least {max(term_idx, english_idx) + 1} columns, got {len(cols)}"
            )
        term = cols[term_idx]
        notes = cols[notes_idx] if (notes_idx is not None and notes_idx < len(cols)) else ""
        english = cols[english_idx]
        normalized_english_rows.append([term, notes, english])
        seen_terms.add(term)

    _write_tsv(english_out, ["Term", "Notes", "English"], normalized_english_rows)

    existing_thai: dict[str, tuple[str, str]] = {}
    if thai_out.exists():
        t_header, t_rows = _read_tsv_rows(thai_out)
        t_idx = {name.strip(): idx for idx, name in enumerate(t_header)}
        if "Term" in t_idx and "Thai" in t_idx:
            t_term_i = t_idx["Term"]
            t_eng_i = t_idx.get("English")
            t_thai_i = t_idx["Thai"]
            for cols in t_rows:
                if len(cols) <= t_term_i:
                    continue
                t_term = cols[t_term_i]
                t_eng = cols[t_eng_i] if (t_eng_i is not None and t_eng_i < len(cols)) else ""
                t_val = cols[t_thai_i] if t_thai_i < len(cols) else ""
                existing_thai[t_term] = (t_eng, t_val)

    merged_rows: list[list[str]] = []
    preserved = 0
    added = 0
    english_changed = 0

    for term, notes, english in normalized_english_rows:
        if term in existing_thai:
            old_english, old_thai = existing_thai[term]
            if old_english != english:
                english_changed += 1
            if old_thai != "":
                preserved += 1
            merged_rows.append([term, notes, english, old_thai])
        else:
            added += 1
            merged_rows.append([term, notes, english, ""])

    removed = sum(1 for t in existing_thai if t not in seen_terms)

    _write_tsv(thai_out, ["Term", "Notes", "English", "Thai"], merged_rows)

    return {
        "total": len(normalized_english_rows),
        "preserved": preserved,
        "added": added,
        "english_changed": english_changed,
        "removed": removed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Import dumped English TSV into source/english.tsv and merge into source/thai.tsv."
    )
    parser.add_argument("input_tsv", type=Path, help="Path to dumped English TSV")
    parser.add_argument(
        "--english-out",
        type=Path,
        default=Path("source/english.tsv"),
        help="Output path for normalized English TSV (default: source/english.tsv)",
    )
    parser.add_argument(
        "--thai-out",
        type=Path,
        default=Path("source/thai.tsv"),
        help="Output path for merged Thai TSV (default: source/thai.tsv)",
    )
    args = parser.parse_args(argv)

    try:
        stats = import_source(args.input_tsv, args.english_out, args.thai_out)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(
        f"Imported {stats['total']} terms "
        f"(preserved={stats['preserved']}, added={stats['added']}, "
        f"english_changed={stats['english_changed']}, removed={stats['removed']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
