import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gambling_forums import source_id, discover, parse_topic_pages
from gambling_collect import validate

SITE = "joueursinfoservice"
BOARD = "https://www.joueurs-info-service.fr/Forums/Forums-pour-les-joueurs"
URL = BOARD + "/Fixture"
NEXT = URL + "/(offset)/1"

def page(body, replies, links=""):
    opening = '<div><p>'+body+'</p></div>' if body else ''
    comments = ''.join('<article class="view comment"><p class="meta">02/12/2026 à 12h30</p><p>'+r+'</p></article>' for r in replies)
    return '<article class="block"><header class="surtitre"><h1>Fixture title</h1><p class="meta"><time>02/12/2026 à 11h30</time></p></header>'+opening+'<h2>2 réponses</h2>'+comments+links+'</article>'

class FrenchParserTests(unittest.TestCase):
    def test_dispatch_and_full_pagination(self):
        first = page("Opening text", ["First reply"], '<a href="'+NEXT+'">2</a>')
        draft, meta = parse_topic_pages(SITE, "Fixture", URL, first, lambda u: page(None, ["Second reply"]))
        self.assertEqual(draft["body"], "Opening text")
        self.assertEqual(draft["source_lang"], "fr")
        self.assertEqual([c["body"] for c in draft["comments"]], ["First reply", "Second reply"])
        self.assertEqual(meta, {"pages":2,"source_total":2,"captured":2,"capped":False})
        self.assertEqual(validate(draft), 2)
    def test_missing_or_repeated_page_rejected(self):
        with self.assertRaises(ValueError):
            parse_topic_pages(SITE, "Fixture", URL, page("Opening", ["First reply"]), lambda u: "")
        first = page("Opening", ["First reply"], '<a href="'+NEXT+'">2</a>')
        with self.assertRaises(ValueError):
            parse_topic_pages(SITE, "Fixture", URL, first, lambda u: page(None, ["First reply"]))
    def test_discovery_dedup_and_offset(self):
        html = '<a href="'+URL+'">a</a><a href="'+URL+'">b</a><a href="'+NEXT+'">c</a>'
        self.assertEqual(source_id(SITE, URL), "Fixture")
        self.assertEqual(discover(SITE, BOARD, html), {"Fixture":URL})
        self.assertEqual(discover(SITE, BOARD, html, {"Fixture"}), {})
        with self.assertRaises(ValueError):
            source_id(SITE, NEXT)
