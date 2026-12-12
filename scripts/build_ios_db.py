#!/usr/bin/env python3
"""Convert data/ into the SQLite database bundled with the iPhone and iPad app in ios/."""

from __future__ import annotations

import re
import sqlite3
import unicodedata
import xml.etree.ElementTree as ET

from common import D_NS, ROOT, XMLNS, split_files

OUTPUT = ROOT / "ios" / "PersianDictionary" / "Resources" / "dictionary.sqlite"
H = f"{{{XMLNS}}}"
D = f"{{{D_NS}}}"
LINK = "x-dictionary:d:"
FRONT_MATTER_ID = "front_back_matter"  # credits; shown on the app's About screen
SEPARATORS = re.compile(r"[،,؛;:()]")
PERSIAN_LETTERS = str.maketrans("يىك", "ییک")

SCHEMA = """
CREATE TABLE entry (id INTEGER PRIMARY KEY, title TEXT NOT NULL, key TEXT NOT NULL);
CREATE TABLE sense (id INTEGER PRIMARY KEY, entry_id INTEGER NOT NULL, field TEXT,
                    text TEXT NOT NULL);
CREATE TABLE meaning (key TEXT NOT NULL, entry_id INTEGER NOT NULL,
                      PRIMARY KEY (key, entry_id)) WITHOUT ROWID;
CREATE TABLE related (entry_id INTEGER NOT NULL, position INTEGER NOT NULL,
                      target_id INTEGER NOT NULL, PRIMARY KEY (entry_id, position)) WITHOUT ROWID;
"""


def fold(text: str) -> str:
    """Search key. Must match `fold` in SearchKey.swift; a unit test compares them."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.lower().translate(PERSIAN_LETTERS)
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


def plain(element: ET.Element) -> str:
    return re.sub(r"\s+", " ", "".join(element.itertext())).strip()


def target(link: ET.Element) -> str:
    return link.get("href", "").removeprefix(LINK)


def main() -> None:
    entries = [
        element
        for path in split_files()
        for element in ET.parse(path).getroot()
        if element.get("id") != FRONT_MATTER_ID
    ]
    entries.sort(key=lambda e: (fold(e.get(D + "title")), e.get(D + "title"), e.get("id")))
    ids: dict[str, int] = {}
    for number, element in enumerate(entries, 1):
        ids.setdefault(element.get(D + "title"), number)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.unlink(missing_ok=True)
    db = sqlite3.connect(OUTPUT)
    db.executescript(SCHEMA)
    for number, element in enumerate(entries, 1):
        title = element.get(D + "title")
        db.execute("INSERT INTO entry VALUES (?, ?, ?)", (number, title, fold(title)))

        for sense in element.iterfind(f"{H}div[@class='fa']/{H}p"):
            if sense.find(f".//{H}a") is not None:
                continue  # only a link to another entry; listed under related words below
            label = sense.find(f"{H}span[@class='field']")
            field = plain(label) if label is not None else None
            if label is not None:
                label.text = ""
            text = plain(sense)
            if not text:
                continue
            db.execute(
                "INSERT INTO sense (entry_id, field, text) VALUES (?, ?, ?)", (number, field, text)
            )
            keys = {fold(part) for part in SEPARATORS.split(text)} - {""}
            db.executemany(
                "INSERT OR IGNORE INTO meaning VALUES (?, ?)", [(key, number) for key in keys]
            )

        # Links to entries missing from the source, or to the entry itself, are dropped.
        targets = dict.fromkeys(ids.get(target(a)) for a in element.iter(H + "a"))
        db.executemany(
            "INSERT INTO related VALUES (?, ?, ?)",
            [(number, i, t) for i, t in enumerate(targets) if t not in (None, number)],
        )

    db.execute("CREATE INDEX entry_key ON entry (key)")
    db.execute("CREATE INDEX sense_entry ON sense (entry_id)")
    db.commit()
    db.execute("VACUUM")
    db.close()
    print(f"{len(entries)} entries -> {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
