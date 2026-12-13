#!/usr/bin/env python3
"""Validate and build the Stacklands Thai Language Mod into a distributable directory."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

# Allow importing sibling module validate_tsv whether invoked as script or module
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from validate_tsv import validate_tsv  # noqa: E402


def _compile_source_to_mod(source_path: Path, dest_path: Path, strict: bool) -> int:
    """Compile source/thai.tsv to mod/localization.tsv, falling back to English if Thai is empty."""
    text = source_path.read_text(encoding="utf-8-sig")
    lines = [line.rstrip("\r") for line in text.split("\n") if line.rstrip("\r") != ""]
    header = lines[0].split("\t")
    col_map = {name: i for i, name in enumerate(header)}
    eng_idx = col_map["English"]
    thai_idx = col_map["Thai"]

    out_lines = ["\t".join(header)]
    fallbacks = 0
    for line in lines[1:]:
        cols = line.split("\t")
        if not strict and cols[thai_idx].strip() == "":
            cols[thai_idx] = cols[eng_idx]
            fallbacks += 1
        out_lines.append("\t".join(cols))

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8", newline="\n")
    return fallbacks


def _validate_json_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Required JSON file not found: {path}")
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def build_mod(
    source: Path = Path("source/thai.tsv"),
    mod_dir: Path = Path("mod"),
    out: Path = Path("dist/stacklands_thai"),
    strict: bool = False,
) -> dict[str, int | str]:
    """Validate and build the mod into `out`. Raises ValueError/FileNotFoundError on failure."""
    mod_tsv = mod_dir / "localization.tsv"
    fallbacks = 0

    if source.exists():
        result = validate_tsv(source)
        if not result.is_valid(strict=strict):
            details = "; ".join(result.errors + (result.warnings if strict else []))
            raise ValueError(f"Validation failed for {source}: {details}")
        fallbacks = _compile_source_to_mod(source, mod_tsv, strict=strict)
    else:
        result = validate_tsv(mod_tsv)
        if not result.is_valid(strict=strict):
            details = "; ".join(result.errors + (result.warnings if strict else []))
            raise ValueError(f"Validation failed for {mod_tsv}: {details}")

    _validate_json_file(mod_dir / "manifest.json")
    _validate_json_file(mod_dir / "add-language-info.json")

    if out.exists():
        shutil.rmtree(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(mod_dir, out)

    copied_files = sum(1 for p in out.rglob("*") if p.is_file())
    return {
        "out": str(out),
        "total": result.total,
        "translated": result.translated,
        "untranslated": result.untranslated,
        "fallbacks": fallbacks,
        "files_copied": copied_files,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the Stacklands Thai Language Mod."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("source/thai.tsv"),
        help="Path to source Thai TSV (default: source/thai.tsv)",
    )
    parser.add_argument(
        "--mod-dir",
        type=Path,
        default=Path("mod"),
        help="Path to mod directory (default: mod)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("dist/stacklands_thai"),
        help="Output build directory (default: dist/stacklands_thai)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat validation warnings (e.g. untranslated rows) as errors.",
    )
    args = parser.parse_args(argv)

    try:
        summary = build_mod(
            source=args.source,
            mod_dir=args.mod_dir,
            out=args.out,
            strict=args.strict,
        )
    except (OSError, ValueError) as exc:
        print(f"Build failed: {exc}", file=sys.stderr)
        return 1

    print(
        f"Build succeeded -> {summary['out']} "
        f"(files={summary['files_copied']}, terms={summary['total']}, "
        f"translated={summary['translated']}, fallbacks={summary['fallbacks']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
