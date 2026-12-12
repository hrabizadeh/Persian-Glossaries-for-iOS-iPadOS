"""Run with: python3 -m unittest discover tests"""

import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from build_web import convert, lookups
from common import FOOTER, HEADER


def entry(title: str, body: str) -> str:
    return f'<d:entry id="{title}" d:title="{title}"><div class="fa">{body}</div></d:entry>'


class WebDataTest(unittest.TestCase):
    def test_convert(self):
        link = '<p class="sense"><a href="x-dictionary:d:{0}">{0}</a></p>'
        xml = HEADER + entry("b", "<p>دو</p>" + link.format("b") + link.format("gone")) + entry(
            "A", '<p><span class="field">حقوق</span> یک</p><p>سه</p>' + link.format("b")
        ) + FOOTER
        self.assertEqual(
            convert(list(ET.fromstring(xml.encode()))),
            {"titles": ["A", "b"], "senses": ["حقوق\tیک\nسه", "دو"], "related": [[1], []]},
        )

    def test_lookups(self):
        data = {"titles": ["air brake", "Air-Brake", "none"], "senses": ["فنی\tترمز", "ترمز بادی", ""]}
        self.assertEqual(
            lookups(data), {"air brake": "air brake\n\nفنی: ترمز\n\nAir-Brake\n\nترمز بادی"}
        )


if __name__ == "__main__":
    unittest.main()
