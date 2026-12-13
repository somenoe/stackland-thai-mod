#!/usr/bin/env python3
"""Validate Stacklands Thai localization TSV files for formatting, placeholders, and rich-text tags."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

BRACKET_PLACEHOLDER_RE = re.compile(r"\[[A-Za-z0-9_]+\]")
BRACE_PLACEHOLDER_RE = re.compile(r"\{[A-Za-z0-9_]+(?::[^}]+)?\}")
PLURAL_TAG_RE = re.compile(r"<(?:one|other)>")
RICH_TEXT_TAG_RE = re.compile(
    r"</?(?:b|i)>|<color=[^>]+>|</color>|<sprite=[^>]+>|<size=[^>]+>|</size>"
)
STRAY_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


@dataclass
class ValidationResult:
    total: int = 0
    translated: int = 0
    untranslated: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def coverage_pct(self) -> float:
        if self.total == 0:
            return 100.0
        return (self.translated / self.total) * 100.0

    def is_valid(self, strict: bool = False) -> bool:
        if self.errors:
            return False
        if strict and self.warnings:
            return False
        return True


def _compare_tokens(
    english: str,
    thai: str,
    pattern: re.Pattern[str],
    label: str,
    term: str,
    line_no: int,
    errors: list[str],
) -> None:
    en_counts = Counter(pattern.findall(english))
    th_counts = Counter(pattern.findall(thai))
    if en_counts != th_counts:
        errors.append(
            f"Line {line_no} ({term}): {label} mismatch: "
            f"English={dict(en_counts)} vs Thai={dict(th_counts)}"
        )


def validate_tsv(tsv_path: Path) -> ValidationResult:
    """Validate a localization TSV file and return a ValidationResult."""
    result = ValidationResult()

    try:
        raw_bytes = tsv_path.read_bytes()
    except OSError as exc:
        result.errors.append(f"Cannot read file {tsv_path}: {exc}")
        return result

    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        result.warnings.append("File contains a UTF-8 BOM; prefer UTF-8 without BOM.")
        raw_bytes = raw_bytes[3:]

    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        result.errors.append(f"Invalid UTF-8 encoding: {exc}")
        return result

    if "\r" in text:
        result.warnings.append("File contains carriage return (CR/CRLF) characters; prefer LF.")

    lines = text.split("\n")
    non_empty_lines: list[tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        clean_line = line.rstrip("\r")
        if clean_line == "":
            continue
        if STRAY_CONTROL_RE.search(clean_line):
            result.errors.append(f"Line {idx}: contains stray control characters.")
        non_empty_lines.append((idx, clean_line))

    if not non_empty_lines:
        result.errors.append("TSV file is empty.")
        return result

    header_line_no, header_line = non_empty_lines[0]
    header = header_line.split("\t")
    expected_cols = len(header)
    col_map = {name: i for i, name in enumerate(header)}

    missing_cols = [c for c in ("Term", "English", "Thai") if c not in col_map]
    if missing_cols:
        result.errors.append(
            f"Line {header_line_no}: missing required header column(s): {', '.join(missing_cols)}"
        )
        return result

    term_idx = col_map["Term"]
    english_idx = col_map["English"]
    thai_idx = col_map["Thai"]

    seen_terms: dict[str, int] = {}

    for line_no, line in non_empty_lines[1:]:
        cols = line.split("\t")
        if len(cols) != expected_cols:
            result.errors.append(
                f"Line {line_no}: expected {expected_cols} columns, got {len(cols)}"
            )
            continue

        result.total += 1
        term = cols[term_idx]
        english = cols[english_idx]
        thai = cols[thai_idx]

        if not term:
            result.errors.append(f"Line {line_no}: empty Term key.")
        elif term in seen_terms:
            result.errors.append(
                f"Line {line_no}: duplicate Term '{term}' (first seen on line {seen_terms[term]})."
            )
        else:
            seen_terms[term] = line_no

        if thai.strip() == "":
            result.untranslated += 1
            if english.strip() != "":
                result.warnings.append(f"Line {line_no} ({term}): untranslated row.")
            continue

        result.translated += 1

        _compare_tokens(
            english, thai, BRACKET_PLACEHOLDER_RE, "bracket placeholder", term, line_no, result.errors
        )
        _compare_tokens(
            english, thai, BRACE_PLACEHOLDER_RE, "brace placeholder", term, line_no, result.errors
        )
        _compare_tokens(
            english, thai, PLURAL_TAG_RE, "plural tag", term, line_no, result.errors
        )
        _compare_tokens(
            english, thai, RICH_TEXT_TAG_RE, "rich-text tag", term, line_no, result.errors
        )

    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a Stacklands localization TSV file."
    )
    parser.add_argument(
        "tsv_path",
        nargs="?",
        type=Path,
        default=Path("mod/localization.tsv"),
        help="Path to TSV file to validate (default: mod/localization.tsv)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero on warnings (such as untranslated rows), not just errors.",
    )
    args = parser.parse_args(argv)

    result = validate_tsv(args.tsv_path)

    for err in result.errors:
        print(f"ERROR: {err}", file=sys.stderr)
    for warn in result.warnings:
        print(f"WARNING: {warn}", file=sys.stderr)

    print(
        f"Validation summary ({args.tsv_path}): "
        f"total={result.total}, translated={result.translated}, "
        f"untranslated={result.untranslated} ({result.coverage_pct:.1f}%), "
        f"errors={len(result.errors)}, warnings={len(result.warnings)}"
    )

    return 0 if result.is_valid(strict=args.strict) else 1


if __name__ == "__main__":
    raise SystemExit(main())
