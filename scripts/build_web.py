#!/usr/bin/env python3
"""Build the installable web app for iPhone and iPad: web/ + data/ -> build/web/."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import unicodedata
import xml.etree.ElementTree as ET

from common import BUILD_DIR, D_NS, ROOT, XMLNS, split_files

SOURCE = ROOT / "web"
OUTPUT = BUILD_DIR / "web"
H = f"{{{XMLNS}}}"
TITLE = f"{{{D_NS}}}title"
LINK = "x-dictionary:d:"
FRONT_MATTER_ID = "front_back_matter"  # credits; shown in the app's footer


def plain(element: ET.Element) -> str:
    return re.sub(r"\s+", " ", "".join(element.itertext())).strip()


def senses(entry: ET.Element) -> str:
    """One sense per line, as "text" or "subject<TAB>text"."""
    lines = []
    for sense in entry.iterfind(f"{H}div[@class='fa']/{H}p"):
        if sense.find(f".//{H}a") is not None:
            continue  # only a link to another entry; included in the related words
        label = sense.find(f"{H}span[@class='field']")
        field = ""
        if label is not None:
            field = plain(label) + "\t"
            label.text = ""
        if text := plain(sense):
            lines.append(field + text)
    return "\n".join(lines)


def convert(entries: list[ET.Element]) -> dict[str, list]:
    entries = sorted(entries, key=lambda e: (e.get(TITLE).casefold(), e.get(TITLE), e.get("id")))
    ids: dict[str, int] = {}
    for number, entry in enumerate(entries):
        ids.setdefault(entry.get(TITLE), number)

    related = []
    for number, entry in enumerate(entries):
        targets = (ids.get(a.get("href", "").removeprefix(LINK)) for a in entry.iter(H + "a"))
        # Links to entries missing from the source, or to the entry itself, are dropped.
        related.append([t for t in dict.fromkeys(targets) if t not in (None, number)])
    return {
        "titles": [entry.get(TITLE) for entry in entries],
        "senses": [senses(entry) for entry in entries],
        "related": related,
    }


def lookup_key(title: str) -> str:
    """File name of a word. The Share shortcut cleans selected text the same way."""
    text = unicodedata.normalize("NFC", title).lower()
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


def lookups(data: dict[str, list]) -> dict[str, str]:
    """Plain-text meanings by key, which the Share shortcut fetches and shows."""
    pages: dict[str, str] = {}
    for title, lines in zip(data["titles"], data["senses"]):
        if lines:
            senses = [line.replace("\t", ": ") for line in lines.split("\n")]
            page = "\n\n".join([title, *senses])
            key = lookup_key(title)
            pages[key] = f"{pages[key]}\n\n{page}" if key in pages else page
    return pages


def main() -> None:
    entries = [
        entry
        for path in split_files()
        for entry in ET.parse(path).getroot()
        if entry.get("id") != FRONT_MATTER_ID
    ]
    converted = convert(entries)
    data = json.dumps(converted, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    data_name = f"dictionary-{hashlib.sha256(data).hexdigest()[:12]}.json"

    shutil.rmtree(OUTPUT, ignore_errors=True)
    shutil.copytree(SOURCE, OUTPUT)
    (OUTPUT / data_name).write_bytes(data)

    (OUTPUT / "lookup").mkdir()
    for key, page in lookups(converted).items():
        (OUTPUT / "lookup" / f"{key}.txt").write_text(page, encoding="utf-8")

    app = OUTPUT / "app.js"
    app.write_text(app.read_text(encoding="utf-8").replace("__DATA__", data_name), encoding="utf-8")
    shell = hashlib.sha256(b"".join(p.read_bytes() for p in sorted(OUTPUT.iterdir()) if p.is_file() and p.name != data_name))
    worker = OUTPUT / "sw.js"
    worker.write_text(
        worker.read_text(encoding="utf-8").replace("__VERSION__", shell.hexdigest()[:12]), encoding="utf-8"
    )
    print(f"{len(entries)} entries -> {OUTPUT.relative_to(ROOT)} ({len(data) / 1e6:.0f} MB of data)")


if __name__ == "__main__":
    main()
