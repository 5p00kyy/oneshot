from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def strip_tags(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


class MethodologyTableTests(unittest.TestCase):
    def setUp(self) -> None:
        self.page = (ROOT / "site/src/pages/methodology.astro").read_text(encoding="utf-8")
        self.css = (ROOT / "site/src/styles/global.css").read_text(encoding="utf-8")
        self.tables = re.findall(r"<table\b([^>]*)>(.*?)</table>", self.page, re.S)

    def test_both_methodology_tables_stack_on_small_screens(self) -> None:
        self.assertEqual(len(self.tables), 2)
        for attrs, _body in self.tables:
            self.assertIn("data-table--stacked", attrs)

    def test_every_cell_carries_its_column_label(self) -> None:
        expected = [
            ["Tier", "Purpose", "Typical budget"],
            ["Tier", "Meaning", "Requirement"],
        ]
        self.assertEqual(len(self.tables), 2)
        for (attrs, body), headers in zip(self.tables, expected):
            self.assertEqual(
                [strip_tags(h) for h in re.findall(r"<th\b[^>]*>(.*?)</th>", body, re.S)],
                headers,
            )
            cells = re.findall(r"<td\b([^>]*)>(.*?)</td>", body, re.S)
            self.assertTrue(cells)
            for cell_attrs, _cell in cells:
                label = re.search(r'data-label="([^"]+)"', cell_attrs)
                self.assertIsNotNone(label, f"cell without data-label in {attrs}: {cell_attrs}")
            # Each row labels line up with the column order, whatever the order.
            tbody = re.search(r"<tbody>(.*?)</tbody>", body, re.S).group(1)
            for row in re.findall(r"<tr>(.*?)</tr>", tbody, re.S):
                row_cells = re.findall(r"<td\b([^>]*)>", row, re.S)
                labels = [
                    re.search(r'data-label="([^"]+)"', a).group(1)  # type: ignore[union-attr]
                    for a in row_cells
                ]
                self.assertEqual(labels, headers)

    def test_table_content_is_unchanged(self) -> None:
        for text in (
            "T0 atom", "T3 showcase", "90-180 minutes, separate board",
            "unverified", "withdrawn", "Evidence attached for every passing claim",
        ):
            self.assertIn(text, strip_tags(self.page))

    def test_css_stacks_rows_with_labels_under_640px(self) -> None:
        match = re.search(r"@media\s*\(max-width:\s*639px\)\s*\{(.*?)\n\}\s*(?:\n|$)", self.css, re.S)
        self.assertIsNotNone(match, "no max-width: 639px block")
        block = match.group(1)
        self.assertIn(".data-table--stacked", block)
        self.assertIn("attr(data-label)", block)
        self.assertRegex(block, r"\.data-table--stacked\s+thead\s*\{[^}]*display:\s*none")
        self.assertIn(".data-table--stacked tbody,", block)
        self.assertIn(".data-table--stacked tr,", block)
        self.assertRegex(block, r"\.data-table--stacked td \{ display: block; \}")
        self.assertRegex(block, r"\.data-table--stacked\s*\{[^}]*min-width:\s*0")

    def test_small_screen_min_width_does_not_force_stacked_tables_wide(self) -> None:
        # The 540px rule that set min-width: 38rem must not apply to stacked tables.
        self.assertNotIn(".data-table { min-width: 38rem;", self.css)
        self.assertIn(".data-table:not(.data-table--stacked)", self.css)

    def test_stacking_is_small_screen_only(self) -> None:
        base = self.css.split("@media")[0]
        self.assertNotIn("data-table--stacked", base)
        self.assertIn(".data-table { width: 100%;", base)


if __name__ == "__main__":
    unittest.main()
