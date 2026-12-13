#!/usr/bin/env python3
"""Unit tests for Stacklands Thai Mod tooling (import_source, validate_tsv, build_mod)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT_DIR / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_mod  # noqa: E402
import import_source  # noqa: E402
import validate_tsv  # noqa: E402


class TestValidateTsv(unittest.TestCase):
    def _write_temp(self, content: str, encoding: str = "utf-8") -> Path:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".tsv")
        tmp.close()
        path = Path(tmp.name)
        path.write_text(content, encoding=encoding, newline="")
        self.addCleanup(path.unlink, missing_ok=True)
        return path

    def test_valid_tsv(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "label_play\tMenu\tPlay\tเล่น\n"
            "msg_count\tCount\tYou need [count] {0} <b>now</b> <color=#ff0000>red</color>\t"
            "คุณต้องการ [count] {0} <b>ตอนนี้</b> <color=#ff0000>แดง</color>\n"
            "plural_coin\tPlural\t<one>1 Coin<other>[count] Coins\t<one>1 เหรียญ<other>[count] เหรียญ\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertTrue(res.is_valid(strict=True))
        self.assertEqual(res.total, 3)
        self.assertEqual(res.translated, 3)
        self.assertEqual(res.untranslated, 0)
        self.assertEqual(res.errors, [])
        self.assertEqual(res.warnings, [])

    def test_missing_bracket_and_brace_placeholders(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "msg_need\t\tNeed [count] wood\tต้องการไม้\n"
            "msg_fmt\t\tGain {0} gold\tได้รับทอง\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertFalse(res.is_valid())
        self.assertEqual(len(res.errors), 2)
        self.assertTrue(any("bracket placeholder" in e for e in res.errors))
        self.assertTrue(any("brace placeholder" in e for e in res.errors))

    def test_mismatched_plural_tags(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "plural_card\t\t<one>1 Card<other>[count] Cards\t<one>1 การ์ด [count] การ์ด\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertFalse(res.is_valid())
        self.assertTrue(any("plural tag" in e for e in res.errors))

    def test_mismatched_rich_text_tags(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "rt_bold\t\t<b>Important</b>\t<b>สำคัญ\n"
            "rt_color\t\t<color=#00ff00>Heal</color>\t<color=#ff0000>ฟื้นฟู</color>\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertFalse(res.is_valid())
        self.assertEqual(len(res.errors), 2)
        self.assertTrue(all("rich-text tag" in e for e in res.errors))

    def test_duplicate_terms(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "dup_key\t\tWood\tไม้\n"
            "dup_key\t\tStone\tหิน\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertFalse(res.is_valid())
        self.assertTrue(any("duplicate Term 'dup_key'" in e for e in res.errors))

    def test_wrong_column_count(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "bad_row\tOnly three\tColumns\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertFalse(res.is_valid())
        self.assertTrue(any("expected 4 columns, got 3" in e for e in res.errors))

    def test_strict_mode_with_untranslated_rows(self) -> None:
        tsv = self._write_temp(
            "Term\tNotes\tEnglish\tThai\n"
            "label_play\t\tPlay\tเล่น\n"
            "label_quit\t\tQuit\t\n"
        )
        res = validate_tsv.validate_tsv(tsv)
        self.assertTrue(res.is_valid(strict=False))
        self.assertFalse(res.is_valid(strict=True))
        self.assertEqual(res.translated, 1)
        self.assertEqual(res.untranslated, 1)
        self.assertEqual(validate_tsv.main([str(tsv)]), 0)
        self.assertEqual(validate_tsv.main([str(tsv), "--strict"]), 1)


class TestImportSource(unittest.TestCase):
    def test_initial_import_and_merge(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            dumped_v1 = tmp / "dump_v1.tsv"
            dumped_v1.write_text(
                "Term\tNotes\tEnglish\tExtraCol\n"
                "card_wood\tBasic\tWood\tignored1\n"
                "card_stone\tBasic\tStone\tignored2\n"
                "card_old\tLegacy\tOld Item\tignored3\n",
                encoding="utf-8-sig",
                newline="\r\n",
            )

            en_out = tmp / "source" / "english.tsv"
            th_out = tmp / "source" / "thai.tsv"

            stats1 = import_source.import_source(dumped_v1, en_out, th_out)
            self.assertEqual(stats1["total"], 3)
            self.assertEqual(stats1["preserved"], 0)
            self.assertEqual(stats1["added"], 3)
            self.assertEqual(stats1["english_changed"], 0)
            self.assertEqual(stats1["removed"], 0)

            # Verify UTF-8 without BOM and LF line endings
            en_bytes = en_out.read_bytes()
            self.assertFalse(en_bytes.startswith(b"\xef\xbb\xbf"))
            self.assertNotIn(b"\r", en_bytes)

            # Simulate translator filling in Thai translations
            th_out.write_text(
                "Term\tNotes\tEnglish\tThai\n"
                "card_wood\tBasic\tWood\tไม้\n"
                "card_stone\tBasic\tStone\tหิน\n"
                "card_old\tLegacy\tOld Item\tของเก่า\n",
                encoding="utf-8",
                newline="\n",
            )

            # Second dump: card_stone English changed, card_old removed, card_berry added
            dumped_v2 = tmp / "dump_v2.tsv"
            dumped_v2.write_text(
                "Term\tNotes\tEnglish\n"
                "card_wood\tBasic\tWood\n"
                "card_stone\tUpdated\tHard Stone\n"
                "card_berry\tFood\tBerry\n",
                encoding="utf-8",
                newline="\n",
            )

            stats2 = import_source.import_source(dumped_v2, en_out, th_out)
            self.assertEqual(stats2["total"], 3)
            self.assertEqual(stats2["preserved"], 2)
            self.assertEqual(stats2["added"], 1)
            self.assertEqual(stats2["english_changed"], 1)
            self.assertEqual(stats2["removed"], 1)

            merged_lines = th_out.read_text(encoding="utf-8").splitlines()
            self.assertEqual(merged_lines[1], "card_wood\tBasic\tWood\tไม้")
            self.assertEqual(merged_lines[2], "card_stone\tUpdated\tHard Stone\tหิน")
            self.assertEqual(merged_lines[3], "card_berry\tFood\tBerry\t")


class TestBuildMod(unittest.TestCase):
    def test_end_to_end_build(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            source_tsv = tmp / "source" / "thai.tsv"
            source_tsv.parent.mkdir(parents=True)
            source_tsv.write_text(
                "Term\tNotes\tEnglish\tThai\n"
                "label_play\tMenu\tPlay\tเล่น\n"
                "label_new\tMenu\tNew Game\t\n",
                encoding="utf-8",
                newline="\n",
            )

            mod_dir = tmp / "mod"
            mod_dir.mkdir(parents=True)
            (mod_dir / "manifest.json").write_text(
                json.dumps({"id": "stacklands_thai", "version": "0.1.0"}),
                encoding="utf-8",
            )
            (mod_dir / "add-language-info.json").write_text(
                json.dumps({"ColumnLanguageName": "Thai", "NativeDisplayName": "ภาษาไทย"}),
                encoding="utf-8",
            )

            out_dir = tmp / "dist" / "stacklands_thai"
            summary = build_mod.build_mod(
                source=source_tsv,
                mod_dir=mod_dir,
                out=out_dir,
                strict=False,
            )

            self.assertEqual(summary["total"], 2)
            self.assertEqual(summary["translated"], 1)
            self.assertEqual(summary["fallbacks"], 1)

            self.assertTrue((out_dir / "manifest.json").exists())
            self.assertTrue((out_dir / "add-language-info.json").exists())
            built_tsv = (out_dir / "localization.tsv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(built_tsv[1], "label_play\tMenu\tPlay\tเล่น")
            # Untranslated row falls back to English in non-strict mode
            self.assertEqual(built_tsv[2], "label_new\tMenu\tNew Game\tNew Game")

            # Strict mode should fail because of untranslated row
            with self.assertRaises(ValueError):
                build_mod.build_mod(
                    source=source_tsv,
                    mod_dir=mod_dir,
                    out=out_dir,
                    strict=True,
                )


if __name__ == "__main__":
    unittest.main()
