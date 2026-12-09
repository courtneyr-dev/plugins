#!/usr/bin/env python3
"""Rule 42 network checks: DOI resolves (Crossref), URL loads, book citation has a page.
Prints one line per finding; exits 1 on findings, 0 when clean or offline."""
import json, re, socket, sys, urllib.error, urllib.parse, urllib.request

UA = "unslop-check-citations/1.0"
DOI = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>)\]]+)", re.I)
URL = re.compile(r"https?://[^\s\"<>)\]]+", re.I)
BOOK = re.compile(r"\b(?:ISBN[-: ]*(?:13|10)?[-: ]*[\dXx][\dXx -]{8,}|pp?\.\s*\d+)", re.I)


def _get(url, method="GET", timeout=8):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=timeout)


def online():
    try:
        socket.create_connection(("api.crossref.org", 443), timeout=4).close()
        return True
    except OSError:
        return False


def check(text, fetch=_get):
    out = []
    for m in DOI.finditer(text):
        doi = m.group(1).rstrip(".,;")
        try:
            fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                out.append(("doi_unresolved", doi))
        except OSError:
            pass
    for m in URL.finditer(text):
        u = m.group(0).rstrip(".,;")
        if "doi.org" in u or "example.com" in u:
            continue
        try:
            fetch(u, method="HEAD")
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                out.append(("url_dead", u))
        except OSError:
            pass
    for line in text.splitlines():
        if re.search(r"\bISBN\b", line, re.I) and not re.search(r"\bpp?\.\s*\d+", line):
            out.append(("book_without_page", line.strip()[:80]))
    return out


def main(argv):
    text = open(argv[1]).read() if len(argv) > 1 else sys.stdin.read()
    if not online():
        print("offline: citation checks skipped", file=sys.stderr)
        return 0
    hits = check(text)
    for kind, val in hits:
        print(f"{kind}: {val}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
