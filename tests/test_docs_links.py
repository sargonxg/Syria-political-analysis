import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_FILES = [ROOT / "README.md", ROOT / "docs" / "TOUR.md"]
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


class DocumentationLinksTests(unittest.TestCase):
    def test_relative_links_point_to_existing_files(self) -> None:
        missing = []
        for markdown in MARKDOWN_FILES:
            if not markdown.exists():
                missing.append(str(markdown.relative_to(ROOT)))
                continue
            text = markdown.read_text(encoding="utf-8")
            for target in LINK_RE.findall(text):
                target = target.strip()
                if not target or target.startswith(("http://", "https://", "mailto:")):
                    continue
                if target.startswith("#"):
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (markdown.parent / path_part).resolve()
                if not resolved.exists():
                    missing.append(f"{markdown.relative_to(ROOT)} -> {target}")
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
