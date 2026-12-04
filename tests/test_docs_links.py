import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_FILES = [
    ROOT / "README.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "SUPPORT.md",
    ROOT / "SECURITY.md",
    ROOT / "DESIGN.md",
    ROOT / "TACITUS_GUIDE.md",
    ROOT / "CODE_OF_CONDUCT.md",
    *sorted((ROOT / "docs").glob("*.md")),
    *sorted((ROOT / "cloudflare").glob("*.md")),
]
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


class DocumentationLinksTests(unittest.TestCase):
    def test_relative_links_point_to_existing_files(self) -> None:
        missing = []
        checked = 0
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
                # Skip pure data-tree browsing targets outside docs/README scope.
                resolved = (markdown.parent / path_part).resolve()
                try:
                    resolved.relative_to(ROOT.resolve())
                except ValueError:
                    missing.append(f"{markdown.relative_to(ROOT)} -> {target}")
                    continue
                checked += 1
                if not resolved.exists():
                    missing.append(f"{markdown.relative_to(ROOT)} -> {target}")
        self.assertGreater(checked, 20)
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
