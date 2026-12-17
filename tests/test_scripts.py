"""Behaviour checks for scripts/links.py, quotes.py and index.py. Run: python -I -m unittest discover -s tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


class Workspace(unittest.TestCase):
    """A temporary workspace with the scripts copied into _tools/, as a real one has."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "_tools").mkdir()
        for name in ("links.py", "quotes.py", "index.py"):
            shutil.copy(SCRIPTS / name, self.root / "_tools" / name)

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def run_tool(self, name, *args):
        r = subprocess.run([sys.executable, "-I", str(self.root / "_tools" / name), *args],
                           capture_output=True, text=True, cwd=self.root)
        return r.returncode, r.stdout


class LinksTest(Workspace):
    def test_a_resolving_workspace_passes(self):
        self.write("AGENTS.md", "# Entry\n\n- [pipeline](CONTEXT.md)\n- [site](https://example.com)\n")
        self.write("CLAUDE.md", "@AGENTS.md\n")
        self.write("CONTEXT.md", "# Pipeline\n\n[stage](stages/01_draft/CONTEXT.md#check)\n")
        self.write("_shared/voice.md", "# Voice\n")
        self.write("stages/01_draft/output/.keep", "")
        self.write("stages/01_draft/CONTEXT.md",
                   "# 01_draft\n\n## Inputs\n- Reference (every run): `_shared/voice.md`\n"
                   "- Working (this run): `stages/01_draft/output/draft.md`\n")
        code, out = self.run_tool("links.py")
        self.assertEqual(code, 0, out)
        self.assertIn("0 broken", out)

    def test_broken_links_pointers_and_reference_inputs_fail(self):
        self.write("AGENTS.md", "# Entry\n\n[gone](missing.md)\n")
        self.write("GEMINI.md", "@nowhere.md\n")
        self.write("stages/01_draft/CONTEXT.md",
                   "# 01_draft\n\n## Inputs\n- Reference (every run): `_shared/voice.md`\n")
        code, out = self.run_tool("links.py")
        self.assertEqual(code, 1)
        self.assertIn("AGENTS.md: missing.md", out)
        self.assertIn("GEMINI.md: nowhere.md", out)
        self.assertIn("stages/01_draft/CONTEXT.md: input `_shared/voice.md`", out)

    def test_code_fences_templates_and_archive_are_not_checked(self):
        self.write("AGENTS.md", "# Entry\n\n```\n[x](not-there.md)\n```\n")
        self.write("_templates/note.md", "[x]({slug}.md) [y](nope.md)\n")
        self.write("_archive/old.md", "[x](gone.md)\n")
        code, out = self.run_tool("links.py")
        self.assertEqual(code, 0, out)

    def test_wikilinks_are_checked_only_in_an_obsidian_vault(self):
        self.write("Index.md", "# Index\n\n[[Clients/acme|Acme]] [[corvid]] ![[logo.png]] [[#Top]] [[Clients/delta]]\n")
        self.write("Clients/acme.md", "# Acme\n")
        self.write("Clients/corvid.md", "# Corvid\n")
        self.write("assets/logo.png", "")
        self.assertEqual(self.run_tool("links.py")[0], 0)  # not a declared vault: wikilinks are not checked
        (self.root / ".obsidian").mkdir()
        code, out = self.run_tool("links.py")
        self.assertEqual(code, 1)
        self.assertEqual([l for l in out.splitlines() if "[[" in l], ["Index.md: [[Clients/delta]]"])

    def test_graph_lists_nodes_and_edges(self):
        self.write("a.md", "---\ntype: concept\n---\n# A\n\n[b](b.md)\n")
        self.write("b.md", "# B\n")
        code, _ = self.run_tool("links.py", "--graph", "graph.jsonl")
        self.assertEqual(code, 0)
        rows = [json.loads(l) for l in (self.root / "graph.jsonl").read_text().splitlines()]
        self.assertIn({"edge": ["a.md", "b.md"]}, rows)
        self.assertIn("concept", [r.get("type") for r in rows])


class QuotesTest(Workspace):
    def setUp(self):
        super().setUp()
        self.write("sources/raw/talk.md",
                   "**[00:00]** A small project dies of attention, not neglect.\n\n"
                   "**[01:30]** I answer issues on Tuesdays. Only Tuesdays.\n\n"
                   "**[02:15]** I don't say no because the idea is bad.\n")
        self.write("sources/raw/paper.md", "Page 1\nIntro text here.\nPage 2\nThe method never needs a server.\n")

    def concept(self, line):
        self.write("concepts/idea.md", f"# Idea\n\n## In their words\n- {line}\n")
        return self.run_tool("quotes.py")

    def test_verbatim_quote_at_its_timestamp_passes(self):
        code, out = self.concept('"A small project dies of attention, not neglect." (talk 00:00)')
        self.assertEqual(code, 0, out)

    def test_paraphrase_fails(self):
        code, out = self.concept('"Small projects die from too much attention." (talk 00:00)')
        self.assertEqual(code, 1)
        self.assertIn("not found near that position", out)

    def test_wrong_page_fails_and_right_page_passes(self):
        self.assertEqual(self.concept('"The method never needs a server." (paper p2)')[0], 0)
        code, out = self.concept('"The method never needs a server." (paper p1)')
        self.assertEqual(code, 1)
        self.assertIn("not found on the cited page", out)

    def test_a_cut_that_drops_a_negation_fails(self):
        code, out = self.concept('"I don\'t say ... because the idea is bad." (talk 02:15)')
        self.assertEqual(code, 1)
        self.assertIn("drops a negation", out)

    def test_uncited_bullet_under_their_words_fails(self):
        code, out = self.concept("She thinks small projects get too much attention.")
        self.assertEqual(code, 1)
        self.assertIn("has no cited quote", out)

    def test_keep_out_phrase_outside_raw_fails(self):
        self.write("_meta/keep-out.txt", "Tuesdays\n")
        code, out = self.concept('"A small project dies of attention, not neglect." (talk 00:00)')
        self.assertEqual(code, 0, out)  # the phrase is only in sources/raw/
        self.write("plans/post.md", "# Post\n\nOpen issues on Tuesdays.\n")
        code, out = self.run_tool("quotes.py")
        self.assertEqual(code, 1)
        self.assertIn("plans/post.md: contains a phrase from _meta/keep-out.txt", out)


class IndexTest(Workspace):
    def test_index_lists_notes_and_records_from_their_own_fields(self):
        self.write("concepts/b-idea.md", "---\ntitle: Second idea\ndescription: why it matters\nstatus: draft\n---\n# x\n")
        self.write("concepts/a idea.md", "# First idea\n")
        self.write("concepts/client/CONTEXT.md", "# Client record\n")
        self.write("concepts/log.md", "# Log\n")
        code, out = self.run_tool("index.py", "concepts", "nothere")
        self.assertEqual(code, 0)
        self.assertIn("skipped nothere", out)
        lines = (self.root / "concepts/_index.md").read_text().splitlines()
        self.assertTrue(lines[0].startswith("<!-- generated"))
        self.assertEqual(lines[3:], ["- [First idea](a%20idea.md)",
                                     "- [Second idea](b-idea.md) - why it matters (draft)",
                                     "- [Client record](client/CONTEXT.md)"])

    def test_generated_index_passes_the_link_check(self):
        self.write("concepts/a idea.md", "# First idea\n")
        self.run_tool("index.py", "concepts")
        self.assertEqual(self.run_tool("links.py")[0], 0)


if __name__ == "__main__":
    unittest.main()
