"""Audit the published fonts and shape the French learning-note examples."""
from io import BytesIO
import subprocess

from fontTools.ttLib import TTFont

from german_ipa import bounds
from verify_german_ipa import shape
from verify_han_you import ROOT, REL
from verify_simulator_symbols import release_1048

INVENTORY = "iyueøoəɛœɔaɑpbtdkɡfvszʃʒmnɲŋlʁjɥw̃‿./[]ː"
WORDS = ("/amɑ̃/", "/ʁesamɑ̃/", "/evidamɑ̃/", "/syfizamɑ̃/", "/kuʁamɑ̃/",
         "/mɔ̃taɲ/", "/lez‿ami/", "/pɛ̃/", "/bʁœ̃/")


def release_1049(suffix):
    commit = "b8423a04b15ddf6288dd73f41c343295d0bd1beb"
    return subprocess.check_output(["git", "show", f"{commit}:{REL}{suffix}"], cwd=ROOT)


def verify(suffix):
    old = TTFont(BytesIO(release_1048(suffix)), recalcBBoxes=False)
    font = TTFont(BytesIO(release_1049(suffix)), recalcBBoxes=False)
    cmap = font.getBestCmap()
    order = old.getGlyphOrder()
    assert font.getGlyphOrder() == order + [cmap[ord(c)] for c in "ɑɲ‿"]
    tables = [t for t in font["cmap"].tables if t.isUnicode() and t.format in (4, 12)]
    assert {t.format for t in tables} == {4, 12}
    for table in tables:
        previous = old["cmap"].getcmap(table.platformID, table.platEncID)
        assert table.cmap == {**previous.cmap, **{ord(c): cmap[ord(c)] for c in "ɑɲ‿"}}
        for char in INVENTORY:
            assert font.getGlyphID(table.cmap[ord(char)]) > 0, (suffix, char)
    for name in order:
        assert old["glyf"][name].compile(old["glyf"]) == font["glyf"][name].compile(font["glyf"]), name
        assert old["hmtx"][name] == font["hmtx"][name] and old["vmtx"][name] == font["vmtx"][name], name
    for text in WORDS:
        assert all(row[0] for row in shape(font, text)), (suffix, text)
    for char in "ɑɛɔœ":
        text = char + "\u0303"
        base, mark = shape(font, text)
        assert base[0] == font.getGlyphID(cmap[ord(char)])
        assert mark[0] == font.getGlyphID(cmap[0x0303]) and mark[2:4] == (0, 0)
        assert base[2] == shape(font, char)[0][2]
        left, _, right, top = bounds(font, cmap[ord(char)])
        ml, bottom, mr, _ = bounds(font, cmap[0x0303])
        assert abs(base[2] + mark[4] + (ml + mr - left - right) / 2) <= 1, text
        assert mark[5] + bottom - top == 44, text
        assert shape(font, text, {"mark": False}) != [base, mark], text
    for text in ("ã", "ã", "õ", "õ", "ü", "n̩", "aɪ̯", "ɥ̩", "ˈʃpʁaːxə"):
        assert shape(old, text) == shape(font, text), text
    return [shape(font, text) for text in WORDS]


if __name__ == "__main__":
    assert verify(".ttf") == verify(".woff2")
    print("PASS: French inventory, 3 new mappings, 4 nasal attachments, example words and 1.048 glyph preservation in both formats")
