"""Build the verse index from eBible's OCCB (Simplified, 2022) USFX archive."""
import argparse
import io
import json
from pathlib import Path
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

SOURCE = "https://ebible.org/Scriptures/cmncbs_usfx.zip"


def build(archive):
    with zipfile.ZipFile(io.BytesIO(archive)) as source:
        root = ET.fromstring(source.read("cmncbs_usfx.xml"))
        names = ET.fromstring(source.read("BookNames.xml"))
    books = {}
    aliases = {}
    for name in names:
        for alias in (name.get("short"), name.get("long"), name.get("abbr")):
            if alias:
                aliases[alias] = name.attrib["code"]
    aliases["出埃及"] = "EXO"

    for book in root.findall("book"):
        code = book.attrib["id"]
        if "2022 (Simplified)" not in (book.findtext("id") or ""):
            raise ValueError(f"Unexpected edition for {code}")
        chapters = books[code] = {}
        verse = None
        parts = []

        def walk(node):
            nonlocal verse, parts
            if node.tag == "v":
                book_code, chapter, _ = node.attrib["bcv"].split(".")
                if book_code != code or verse is not None:
                    raise ValueError(f"Unexpected verse: {node.attrib}")
                verse = (chapter, node.attrib["id"])
                parts = []
                return
            if node.tag == "ve":
                chapter, label = verse
                chapters.setdefault(chapter, []).append([label, " ".join("".join(parts).split())])
                verse = None
                return
            if node.tag in {"f", "x"}:
                return
            if verse and node.text:
                parts.append(node.text)
            for child in node:
                walk(child)
                if verse and child.tail:
                    parts.append(child.tail)

        walk(book)
        if verse is not None:
            raise ValueError(f"Unclosed verse in {code}")
    if len(books) != 66 or sum(len(ch) for b in books.values() for ch in b.values()) != 30961:
        raise ValueError("Unexpected OCCB book or verse count")
    return {"aliases": aliases, "books": books}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.archive:
        archive = args.archive.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE, timeout=60) as response:
            archive = response.read()
    output = Path(__file__).with_name("occ-bible.json")
    output.write_text(json.dumps(build(archive), ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
