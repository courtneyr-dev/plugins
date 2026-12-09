import io, os, sys, unittest, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
import check_citations as cc


def fake(url, method="GET", timeout=8):
    if "crossref" in url and "10.9999" in url:
        raise urllib.error.HTTPError(url, 404, "nf", {}, io.BytesIO())
    if "dead.test" in url:
        raise urllib.error.HTTPError(url, 404, "nf", {}, io.BytesIO())
    return object()


class T(unittest.TestCase):
    def test_bad_doi(self):
        self.assertEqual(cc.check("see doi 10.9999/nope.1", fake), [("doi_unresolved", "10.9999/nope.1")])

    def test_good_doi_and_url(self):
        self.assertEqual(cc.check("10.1000/ok and https://ok.test/a", fake), [])

    def test_dead_url(self):
        self.assertEqual(cc.check("https://dead.test/x.", fake), [("url_dead", "https://dead.test/x")])

    def test_book_page(self):
        self.assertEqual(cc.check("Smith, Book. ISBN 9780306406157.", fake)[0][0], "book_without_page")
        self.assertEqual(cc.check("Smith, Book, p. 42. ISBN 9780306406157.", fake), [])

    def test_offline_exit_zero(self):
        cc.online = lambda: False
        p = os.path.join(os.path.dirname(__file__), "test_check_citations.py")
        self.assertEqual(cc.main(["x", p]), 0)


if __name__ == "__main__":
    unittest.main()
