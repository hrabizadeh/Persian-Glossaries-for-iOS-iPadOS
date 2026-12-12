"""Run with: python3 -m unittest discover tests"""

import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from stardict import NAME, build


def entry(title: str, body: str, identifier: str | None = None) -> str:
    return (
        f'<d:entry id="{identifier or title}" d:title="{title}">\n'
        f'<d:index d:value="{title}" d:title="{title}"/>\n<h1>{title}</h1>\n{body}\n</d:entry>'
    )


def read(files: dict[str, bytes]) -> list[tuple[str, str]]:
    index, data = files[f"{NAME}.idx"], files[f"{NAME}.dict"]
    words, position = [], 0
    while position < len(index):
        end = index.index(b"\0", position)
        offset, size = struct.unpack(">II", index[end + 1 : end + 9])
        words.append((index[position:end].decode(), data[offset : offset + size].decode()))
        position = end + 9
    return words


class StarDictTest(unittest.TestCase):
    def test_index_order_and_lookup(self):
        files = build([entry(t, f"<p>{t}</p>") for t in ("été", "b", "a-b", "B", "a b")], "1.0")
        self.assertEqual(read(files), [(t, f"<p>{t}</p>") for t in ("a b", "a-b", "B", "b", "été")])
        info = files[f"{NAME}.ifo"].decode()
        self.assertIn("\nwordcount=5\n", info)
        self.assertIn(f"\nidxfilesize={len(files[f'{NAME}.idx'])}\n", info)

    def test_links(self):
        body = '<a href="x-dictionary:d:b &amp; s">b</a> <a href="x-dictionary:d:gone">gone</a>'
        words = dict(read(build([entry("a", body), entry("b &amp; s", "x")], "1.0")))
        self.assertEqual(words["a"], '<a href="bword://b &amp; s">b</a> gone')
        self.assertIn("b & s", words)

    def test_styling_survives_without_css(self):
        body = (
            '<p class="sense"><span class="field">حقوق</span> '
            '<span class="pos" dir="ltr">n</span><img src="x.bmp"/></p>'
        )
        words = dict(read(build([entry("a", body)], "1.0")))
        self.assertEqual(words["a"], '<p><small><b>[حقوق]</b></small> <i dir="ltr">n</i></p>')

    def test_front_matter_is_not_a_word(self):
        self.assertEqual(read(build([entry("Credits", "x", "front_back_matter")], "1.0")), [])


if __name__ == "__main__":
    unittest.main()
