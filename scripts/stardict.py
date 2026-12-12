#!/usr/bin/env python3
"""Export data/ as a StarDict dictionary for iPhone and iPad dictionary apps.

iOS and iPadOS cannot install Apple .dictionary bundles, but several App Store
dictionary apps import StarDict. Needs only Python: no macOS, no DDK.
Format: https://stardict-4.sourceforge.net/StarDictFileFormat
"""

from __future__ import annotations

import argparse
import html
import re
import struct
import sys
import zipfile
from pathlib import Path

from common import DATA_DIR, ROOT, entry_id, entry_title, read_blocks, split_files

NAME = "Persian-English-Dictionary"
DEFAULT_OUT = ROOT / "dist" / f"{NAME}-StarDict.zip"
FRONT_MATTER_ID = "front_back_matter"  # credits; carried by the .ifo description instead
MAX_WORD_BYTES = 255

BODY_RE = re.compile(r"<h1>.*?</h1>(.*)</d:entry>", re.S)
LINK_RE = re.compile(r'<a href="x-dictionary:d:([^"]*)">(.*?)</a>', re.S)

# Apps do not load our CSS, so styling has to come from plain HTML tags.
REWRITES = [
    (re.compile(r"<img\b[^>]*>"), ""),  # the image files are not in the source data
    (re.compile(r'<span class="field">(.*?)</span>', re.S), r"<small><b>[\1]</b></small>"),
    (re.compile(r'<span class="pos" dir="ltr">(.*?)</span>', re.S), r'<i dir="ltr">\1</i>'),
    (re.compile(r"<h2>(.*?)</h2>", re.S), r"<p><small><b>\1</b></small></p>"),
    (re.compile(r' (?:class|d:priority)="[^"]*"'), ""),
    (re.compile(r"\n+"), ""),
]


def sort_key(title: str) -> tuple[bytes, bytes]:
    """Order of stardict_strcmp(): ASCII-only case folding, then raw bytes."""
    word = title.encode("utf-8")
    return word.lower(), word


def definition(block: str, titles: set[str]) -> str:
    """Return the entry body as self-contained HTML, without the headword."""

    def link(match: re.Match) -> str:
        target, label = match.groups()
        # A dead link is kept as text.
        return f'<a href="bword://{target}">{label}</a>' if html.unescape(target) in titles else label

    body = LINK_RE.sub(link, BODY_RE.search(block).group(1))
    for pattern, replacement in REWRITES:
        body = pattern.sub(replacement, body)
    return body


def build(blocks: list[str], version: str) -> dict[str, bytes]:
    """Return the StarDict files as {file name: content}."""
    entries = [(entry_title(b), b) for b in blocks if entry_id(b) != FRONT_MATTER_ID]
    entries.sort(key=lambda entry: sort_key(entry[0]))
    titles = {title for title, _ in entries}

    index, data = bytearray(), bytearray()
    for title, block in entries:
        word = title.encode("utf-8")
        if len(word) > MAX_WORD_BYTES:
            raise ValueError(f"title is longer than {MAX_WORD_BYTES} bytes: {title!r}")
        body = definition(block, titles).encode("utf-8")
        index += word + b"\0" + struct.pack(">II", len(data), len(body))
        data += body

    info = (
        "StarDict's dict ifo file\n"
        "version=2.4.2\n"
        "bookname=Persian English Dictionary - فرهنگ‌نامه فارسی انگلیسی\n"
        f"wordcount={len(entries)}\n"
        f"idxfilesize={len(index)}\n"
        "author=Ali Ehsanfar\n"
        "website=https://github.com/ehsania/Persian-Glossaries-for-Apple-Dictionary\n"
        f"description=Version {version}. Cleanup, structure and styling © 2026 Ali Ehsanfar. "
        "Content © original authors.\n"
        "sametypesequence=h\n"
    )
    return {f"{NAME}.ifo": info.encode("utf-8"), f"{NAME}.idx": bytes(index), f"{NAME}.dict": bytes(data)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--data-dir", default=str(DATA_DIR))
    parser.add_argument("--version", default="0.0.0-dev")
    args = parser.parse_args()

    blocks = [block for path in split_files(Path(args.data_dir)) for block in read_blocks(path)]
    if not blocks:
        print(f"error: no entries in {args.data_dir}", file=sys.stderr)
        return 1

    files = build(blocks, args.version)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(f"{NAME}/{name}", content)
    print(f"exported StarDict -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
