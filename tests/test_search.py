"""Behaviour check for scripts/search.py. Run: python -I -m unittest discover -s tests"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "search.py"


class SearchTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "_tools").mkdir()
        shutil.copy(SCRIPT, self.root / "_tools" / "search.py")
        self.write("records/acme/CONTEXT.md", "---\ntitle: Acme Corp\ndescription: invoicing client, pays late\n---\n# Acme\n")
        self.write("records/jane/CONTEXT.md", "# Jane Doe\n\nPrefers calls. " + "filler words. " * 600 + "Migrated billing to Stripe.\n")
        self.write("_archive/old.md", "# Old\n\ninvoicing invoicing invoicing\n")
        self.write("records/_index.md", "# Index\n\ninvoicing\n")

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def run_search(self, words):
        out = subprocess.run([sys.executable, "-I", str(self.root / "_tools" / "search.py"), words],
                             capture_output=True, text=True, check=True).stdout
        return out.splitlines()

    def test_card_words_find_the_note_and_skip_archive_and_index(self):
        lines = self.run_search("invoicing")
        self.assertTrue(lines[0].startswith("2 notes,"))
        self.assertIn("last error: none", lines[0])
        hits = [l for l in lines if l[:1].isdigit() and ". " in l[:4]]
        self.assertEqual(hits, ["1. records/acme/CONTEXT.md - Acme Corp"])

    def test_words_deep_in_a_long_note_are_found(self):
        lines = self.run_search("stripe")
        self.assertEqual(lines[1], "1. records/jane/CONTEXT.md - Jane Doe")
        self.assertIn("[Stripe]", lines[2])

    def test_edits_and_deletes_show_on_the_next_search(self):
        self.run_search("acme")
        self.write("records/acme/CONTEXT.md", "# Acme\n\nNow pays on time via direct debit.\n")
        self.assertIn("1. records/acme/CONTEXT.md - Acme", self.run_search("debit"))
        (self.root / "records/acme/CONTEXT.md").unlink()
        lines = self.run_search("debit")
        self.assertTrue(lines[0].startswith("1 notes,"))
        self.assertIn("(1 changed)", lines[0])
        self.assertEqual(lines[1], "no match: search once more with the words the note itself would use")

    def test_unchanged_notes_are_not_reindexed(self):
        self.run_search("acme")
        self.assertIn("(0 changed)", self.run_search("acme")[0])


if __name__ == "__main__":
    unittest.main()
