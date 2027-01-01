from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMPTY_LINE = "No artifact was produced in this attempt. There is nothing to play."


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


class EmptyArtifactBoxTests(unittest.TestCase):
    def test_gravshift_result_has_no_artifacts(self) -> None:
        manifest = json.loads(
            read("library/results/qwen3-8-27b-nvfp4-gravshift-20260821/result.json")
        )
        self.assertEqual(manifest["artifacts"], [])

    def test_empty_artifact_panel_shows_the_line_instead_of_a_preview(self) -> None:
        page = read("site/src/pages/results/[id].astro")
        empty_at = page.index(EMPTY_LINE)
        empty_branch = page[empty_at - 400:empty_at + 120]
        self.assertIn("result.artifacts.length === 0", empty_branch)
        self.assertIn('class="result-artifact-empty"', page)
        # The empty branch must come before the preview <img> branch, so a
        # missing-artifact evidence screenshot is never rendered in the box.
        self.assertLess(
            empty_at,
            page.index('<img src={result.preview_data_url}'),
        )
        # Interactive artifacts keep their place ahead of the empty branch.
        self.assertLess(
            page.index("result.interactive_document_base64"),
            empty_at,
        )

    def test_preview_branch_survives_for_results_with_artifacts(self) -> None:
        page = read("site/src/pages/results/[id].astro")
        self.assertIn('<img src={result.preview_data_url} alt={result.preview_alt} />', page)
        self.assertIn("PlayableArtifact", page)

    def test_empty_box_has_a_box_height_at_desktop_and_phone(self) -> None:
        css = read("site/src/styles/global.css")
        self.assertRegex(css, r"\.result-artifact-empty\s*\{[^}]*min-height:\s*28rem")
        self.assertRegex(css, r"\.result-artifact-empty\s*\{[^}]*min-height:\s*18rem")

    def test_empty_box_fills_body_and_centres_vertically(self) -> None:
        # The panel is stretched to the taller sidebar in its grid row, so
        # a min-height-only empty box leaves empty space below the line.
        # The panel must be a column and the empty box must grow to fill
        # the space under the bar, with the line centred in that space.
        css = read("site/src/styles/global.css")
        self.assertRegex(
            css,
            r"\.result-artifact-panel\s*\{[^}]*display:\s*flex[^}]*flex-direction:\s*column",
        )
        self.assertRegex(
            css,
            r"\.result-artifact-empty\s*\{[^}]*flex:\s*1\s+1\s+auto[^}]*place-items:\s*center",
        )
        # The other panel bodies must not shrink to make room for that.
        self.assertRegex(
            css,
            r"\.result-artifact-panel\s*>\s*img\s*\{[^}]*flex:\s*0\s+0\s+auto",
        )
        self.assertRegex(
            css,
            r"\.result-artifact-panel\s*>\s*\.playable-artifact\s*\{[^}]*flex:\s*0\s+0\s+auto",
        )

    def test_artifact_list_paragraph_is_unchanged(self) -> None:
        page = read("site/src/pages/results/[id].astro")
        self.assertIn(
            "No challenge artifact was produced in this attempt. "
            "The retained evidence documents the terminal state.",
            page,
        )

    def test_built_output_verification_requires_the_line_for_empty_results(self) -> None:
        check = read("site/scripts/check-dist.mjs")
        self.assertIn(EMPTY_LINE, check)
        self.assertIn("result-artifact-panel", check)


if __name__ == "__main__":
    unittest.main()
