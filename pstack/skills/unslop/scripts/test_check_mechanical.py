import json, subprocess, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "check_mechanical.py"
EVALS = HERE.parent / "evals"


def run(text, target="markdown"):
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--json", "--target", target], input=text, capture_output=True, text=True)
    assert r.returncode in (0, 1), r.stderr
    return json.loads(r.stdout)


def checks(text, target="markdown"):
    return {h["check"] for h in run(text, target)}


class SeededFailures(unittest.TestCase):
    """Each mechanical sign fails on a bad passage."""
    CASES = [
        ("**Summary:** The fix ships.", "plain", "markdown_bold"),
        ("## Next steps\nUpdate.", "plain", "markdown_heading"),
        ("See [the guide](https://wordpress.org/documentation/) now.", "plain", "markdown_link"),
        ("Run this.\n\n---\n\nthen that", "plain", "markdown_divider"),
        ("Run:\n```bash\nwp core update\n```", "plain", "code_fence"),
        ("Spec at https://w3.org/TR/x/?utm_source=chatgpt.com ok", "markdown", "tracking_url"),
        ("end contentReference[oaicite:1]{index=1}", "markdown", "chatbot_artifact"),
        ("Accessed 2026-XX-XX.", "markdown", "placeholder_date"),
        ("Steps at INSERT_SOURCE_URL.", "markdown", "placeholder_token"),
        ("Thanks. [Describe the specific change] landed.", "markdown", "placeholder_token"),
        ("Data at https://example.com/source1 only.", "markdown", "example_subpage"),
        ("ISBN 9780470521572.", "markdown", "invalid_isbn"),
        ("Click “Reset” now.", "markdown", "curly_quotes"),
        ("It shipped — late — on Friday.", "markdown", "dash"),
        ("It shipped - late - on Friday.", "markdown", "dash"),
    ]

    def test_each_case_fires(self):
        for text, target, check in self.CASES:
            with self.subTest(check=check, text=text[:30]):
                self.assertIn(check, checks(text, target))


class CleanPasses(unittest.TestCase):
    def test_clean_prose_has_no_hits(self):
        self.assertEqual(run("The fix ships in 2.4. Run wp core update, then clear the cache."), [])

    def test_markdown_is_fine_in_a_markdown_target(self):
        self.assertEqual(run("**Note:** see [the guide](https://wordpress.org/documentation/).\n\n```bash\nwp core update\n```", "markdown"), [])

    def test_valid_isbn_passes(self):
        self.assertEqual(run("ISBN 9780470521571 and ISBN 0-306-40615-2."), [])

    def test_hyphenated_words_and_ranges_pass(self):
        self.assertEqual(run("A well-known check runs 10-20 times."), [])

    def test_real_example_com_root_is_not_a_subpage(self):
        self.assertNotIn("example_subpage", checks("Use example.com in docs."))


class ReplaceInstructionAndMarkers(unittest.TestCase):
    def test_replace_instruction_passes(self):
        self.assertNotIn("placeholder_token", checks("Open config.php and replace [YOUR_API_KEY] with the key from your dashboard.", "markdown"))
        self.assertNotIn("placeholder_token", checks("Set YOUR_SITE_URL to your domain; swap in your value.", "markdown"))

    def test_unfilled_placeholder_still_fails(self):
        self.assertIn("placeholder_token", checks("Dear [Your Name], thanks for writing.", "markdown"))
        self.assertIn("placeholder_token", checks("Steps at INSERT_SOURCE_URL.", "markdown"))

    def test_citation_markers_fail(self):
        for s in ("Node 20 is supported.\u30103:1\u2020source\u3011 Ok.", "Study found a drop.\u301012\u2020L4-L9\u3011", "Spec. [oai_citation:0\u2021Docs](https://docs.example.org/spec)", "Launched 2018 (source: turn1view0) today."):
            self.assertIn("citation_marker", checks(s, "markdown"), s)

    def test_normal_brackets_and_parens_pass(self):
        self.assertNotIn("citation_marker", checks("See the source: the 2018 report [1] and (source: our survey).", "markdown"))


class EvalSets(unittest.TestCase):
    def test_every_mechanical_seed_is_caught_and_no_control_flags(self):
        seeded = json.loads((EVALS / "seeded.json").read_text())
        control = json.loads((EVALS / "control.json").read_text())
        mech = [s for s in seeded if s["section"].startswith(("Markup", "Communication 5.3")) or s["sign"].startswith(("citation: invalid ISBN", "curly", "em dash"))]
        self.assertGreaterEqual(len(mech), 9)
        for s in mech:
            tgt = "plain" if s["target"].startswith("plain") else "markdown"
            hit = [h for h in run(s["text"], tgt) if h["match"].lower() in s["span"].lower() or s["span"].lower() in h["match"].lower()]
            self.assertTrue(hit, s["id"] + " " + s["sign"])
        for c in control:
            self.assertEqual([h for h in run(c["text"]) if h["class"] == "ai-sign"], [], c["id"])


if __name__ == "__main__":
    unittest.main()
