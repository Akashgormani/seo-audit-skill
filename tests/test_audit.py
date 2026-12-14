import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/seo-audit/scripts"))
import audit


class AuditTests(unittest.TestCase):
    def test_example(self):
        page = audit.audit(Path("example"))["pages"]["index.html"]
        self.assertEqual(page["review"], ["missing_description", "robots_noindex", "missing_alt_lines"])
        self.assertEqual(page["missing_alt_lines"], [10])

    def test_clean(self):
        html = """<title>Tea</title><meta name="description" content="Green tea">
        <meta name="viewport" content="width=device-width"><h1>Tea</h1>
        <link rel="canonical" href="https://example.org/">
        <img alt="" width="4" height="4">"""
        self.assertEqual(audit.inspect(html)["review"], [])

    def test_markup(self):
        page = audit.inspect("""<h1>A <b>title</b></h1><h3>B</h3>
        <script type="application/ld+json">{}</script>
        <script type="application/ld+json">{</script>""")
        self.assertEqual(page["h1"], ["A title"])
        self.assertIn("heading_skip", page["review"])
        self.assertIn("invalid_jsonld_block_2", page["review"])

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                audit.audit(root)
            for name in ("a", "b"):
                (root / (name + ".html")).write_text("<title>Same</title>")
            (root / "robots.txt").write_text("User-agent: *")
            xml = root / "sitemap.xml"
            xml.write_text("<urlset xmlns='urn:test'><url><loc>https://example.org/</loc></url></urlset>")
            data = audit.audit(root)
            self.assertEqual(data["duplicates"][0]["pages"], ["a.html", "b.html"])
            self.assertEqual(data["robots.txt"], ["User-agent: *"])
            self.assertEqual(data["sitemap.xml"]["locations"], ["https://example.org/"])
            xml.write_text("<urlset>")
            self.assertIn("sitemap_error", audit.audit(root))
