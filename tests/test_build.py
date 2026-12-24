from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

from build import build, DEMO_CONTENT, DIST

class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                uri = urlsplit(value)
                if not uri.scheme and not uri.netloc and uri.path:
                    self.links.append(unquote(uri.path))

class BuildTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.content = self.root / "opinions"
        self.content.mkdir()
        self.output = self.root / "dist"

    def verify_local_links(self):
        for path in self.output.rglob("*.html"):
            parser = LocalLinks()
            parser.feed(path.read_text())
            for value in parser.links:
                self.assertFalse(value.startswith("/"), f"Root-relative link: {value}")
                target = (path.parent / value).resolve()
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(target.is_file(), f"Broken link {value} in {path}")

    def test_empty_archive(self):
        build(self.output, self.content)
        self.assertIn("No opinions published yet.", (self.output/"opinions/index.html").read_text())
        self.assertTrue((self.output/"assets/null-metric-mark.png").is_file())
        self.assertEqual("nullmetric.com", (self.output/"CNAME").read_text().strip())
        self.verify_local_links()

    def test_publish_markdown_order_paths_and_escaping(self):
        (self.content/"2026-12-20-first.md").write_text("# First & old\n\nHello.")
        (self.content/"2026-12-24-next.md").write_text("# Second\n\nA **bold** thought.\n\n<script>not code</script>")
        build(self.output, self.content)
        index = (self.output/"opinions/index.html").read_text()
        self.assertLess(index.index("Second"), index.index("First &amp; old"))
        self.assertNotIn("No opinions published yet.", index)
        post = (self.output/"opinions/2026-12-24-next/index.html").read_text()
        self.assertIn("<strong>bold</strong>", post)
        self.assertNotIn("<script>", post)
        self.verify_local_links()

    def test_preview_is_separate_and_labeled(self):
        for i in range(1, 4):
            (self.content / f"2026-12-0{i}-example.md").write_text(f"# Example {i}\n\nPreview text.")
        build(self.output, self.content, preview=True)
        listing = (self.output/"opinions/index.html").read_text()
        self.assertIn("Preview examples · not published", listing)
        self.assertFalse((self.output/"CNAME").exists())
        self.assertEqual(3, len(list((self.output/"opinions").glob("*/index.html"))))
        self.assertIn("theme-toggle", listing)
        self.assertIn('data-editorial-theme="dark"', listing)
        self.assertIn('aria-pressed="true"', listing)
        self.assertTrue((self.output/"assets/theme.js").is_file())
        self.verify_local_links()
        with self.assertRaises(ValueError):
            build(DIST, DEMO_CONTENT, preview=True)
        with self.assertRaises(ValueError):
            build(self.output, DEMO_CONTENT)
        for path in self.content.glob("*.md"):
            path.unlink()
        build(self.output, self.content)
        production = (self.output/"opinions/index.html").read_text()
        self.assertNotIn("Lorem ipsum", production)
        self.assertNotIn("Preview examples", production)

    def test_refuses_invalid_names_and_non_generated_output(self):
        (self.content/"draft.md").write_text("# draft\n\nWon't publish.")
        with self.assertRaises(ValueError):
            build(self.output, self.content)
        (self.content/"draft.md").unlink()
        self.output.mkdir()
        (self.output/"important.txt").write_text("keep")
        with self.assertRaises(ValueError):
            build(self.output, self.content)
        self.assertTrue((self.output/"important.txt").exists())

if __name__ == "__main__":
    unittest.main()
