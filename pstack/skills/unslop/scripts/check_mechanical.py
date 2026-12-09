#!/usr/bin/env python3
"""Deterministic checks for mechanical AI-writing signs and house-style slips. No model, no network.

  check_mechanical.py [FILE] [--target plain|markdown|commit] [--json]

Reads FILE or stdin. Exit 0 when clean, 1 when any check fires.
Targets: plain (Slack, Docs, email, classic editor) and commit flag Markdown syntax;
markdown allows it. Source: Wikipedia "Signs of AI writing" r1390338269 (markup,
placeholders, tracking URLs) plus unslop rules 13 and 19 (dashes, curly quotes).
"""
import argparse, json, re, sys
from bisect import bisect_left

MD = ("plain", "commit")
HOUSE = {"curly_quotes", "dash"}  # rules 19 and 13: house style, not AI detection


def isbn_ok(s):
    d = re.sub(r"[-\s]", "", s)
    if len(d) == 10 and re.fullmatch(r"\d{9}[\dXx]", d):
        v = [10 if c in "Xx" else int(c) for c in d]
        return sum((10 - i) * x for i, x in enumerate(v)) % 11 == 0
    if len(d) == 13 and d.isdigit():
        return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(d)) % 10 == 0
    return None


# (check, regex, targets or None for all, flags)
PATTERNS = [
    ("markdown_bold", r"(?<![\w*])\*\*[^*\s][^*\n]*\*\*(?![\w*])", MD, 0),
    ("markdown_heading", r"^#{1,6}[ \t]+\S", ("plain",), re.M),
    ("markdown_divider", r"^[ \t]*-{3,}[ \t]*$", MD, re.M),
    ("markdown_link", r"\[[^\]\n]+\]\(https?://[^)\s]+\)", MD, 0),
    ("code_fence", r"```", MD, 0),
    ("tracking_url", r"[?&](?:utm_source=(?:openai|chatgpt\.com|copilot\.com)|referrer=grok\.com)", None, 0),
    ("chatbot_artifact", r"contentReference\[[^\]]*\]|oaicite:\d+|\bciteturn\d+\w*|:contentReference", None, 0),
    ("placeholder_date", r"\b(?:20\d\d|YYYY)-(?:XX|xx)-(?:XX|xx)\b|\b(?:XX|xx)-(?:XX|xx)-20\d\d\b", None, 0),
    ("placeholder_token", r"\b(?:INSERT|ADD|YOUR)_[A-Z0-9_]{3,}\b|\[(?:Your|Insert|Describe|Add|Enter|Brief|Interesting)\b[^\]\n]{0,70}\]", None, 0),
    ("example_subpage", r"https?://(?:www\.)?example\.(?:com|org|net)/[^\s)\]]+", None, 0),
    ("citation_marker", r"\u3010[^\u3011\n]*\u2020[^\u3011\n]*\u3011|\[oai_citation:[^\]\n]*\][^\s]*|\(source: turn\d+\w*\)|\bturn\d+(?:view|search|news|image)\d+", None, 0),
    ("source_identifies", r"\b(?:listing|profile|registry entry|entry|filing|dashboard|bio|biography|website|site|page|roadmap|database|records?|directory)(?:\s{1,3}(?:on|in|of|for)\s{1,3}[\w' -]{1,40}?)?\s{1,3}(?:also\s{1,3})?(?:identif(?:y|ies)|describes|lists|records|confirms|names|characteri[sz]es)\s{1,3}[^.\n\s][^.\n]{0,69}?\s{1,3}as\s{1,3}(?:a|an|the)\b", None, re.I),
    ("curly_quotes", "[‘’“”]", None, 0),
    ("dash", "—|–|(?<=\\S) - (?=\\S)", None, 0),
]


INSTRUCTION = re.compile(r"(?i)\b(?:replace|swap (?:in|out)|substitute|fill in|set \S+ to|enter your|use your)\b")


def scan(text, target):
    hits = []
    newlines = [i for i, c in enumerate(text) if c == "\n"]

    def line_of(pos):
        return bisect_left(newlines, pos) + 1
    for check, pat, targets, fl in PATTERNS:
        if targets and target not in targets:
            continue
        for m in re.finditer(pat, text, fl):
            if check == "markdown_divider" and m.start() == 0:
                continue  # YAML front matter
            if check == "placeholder_token":
                line = text[text.rfind("\n", 0, m.start()) + 1:(text.find("\n", m.end()) if text.find("\n", m.end()) != -1 else len(text))]
                if INSTRUCTION.search(line):
                    continue  # tells the reader to supply the value
            hits.append({"check": check, "class": "house-style" if check in HOUSE else "ai-sign", "match": m.group(0), "line": line_of(m.start())})
    for m in re.finditer(r"(?i)\bISBN(?:-1[03])?:?\s*((?:\d[-\s]?){9,12}[\dXx])\b", text):
        if isbn_ok(m.group(1)) is False:
            hits.append({"check": "invalid_isbn", "class": "ai-sign", "match": m.group(1), "line": line_of(m.start())})
    return sorted(hits, key=lambda h: h["line"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--target", choices=["plain", "markdown", "commit"], default="markdown")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    text = open(a.file, encoding="utf8").read() if a.file else sys.stdin.read()
    hits = scan(text, a.target)
    if a.json:
        print(json.dumps(hits, ensure_ascii=False))
    else:
        for h in hits:
            print(f'{h["line"]}: {h["check"]}: {h["match"]!r}')
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
