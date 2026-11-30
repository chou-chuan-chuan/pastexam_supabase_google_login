"""Check the 1.048 delta against the last fullwidth-bracket release."""
import subprocess
from io import BytesIO

from fontTools.ttLib import TTFont
from verify_han_you import REL, ROOT

RELEASE_1047 = "8e77637a431ad5b7b47c16d93cebb2f514cb2393"


def release_1047(extension):
    return subprocess.check_output(["git", "show", f"{RELEASE_1047}:{REL}{extension}"], cwd=ROOT)


def release_1048(extension):
    commit = "865c36a5e4735bf911bf51ee95230cf2d5ee31df"
    return subprocess.check_output(["git", "show", f"{commit}:{REL}{extension}"], cwd=ROOT)


def verify(extension):
    old = TTFont(BytesIO(release_1047(extension)))
    new = TTFont(BytesIO(release_1048(extension)))
    original = old.getBestCmap()
    current = new.getBestCmap()
    assert current.items() >= original.items()
    assert set(current) - set(original) == set(map(ord, "ⱼₖₚ☉"))
    assert new.getGlyphOrder()[:len(old.getGlyphOrder())] == old.getGlyphOrder()
    old_glyf, new_glyf = old["glyf"], new["glyf"]
    radical = original[ord("√")]
    for name in old.getGlyphOrder():
        if name != radical:
            assert old_glyf[name].compile(old_glyf) == new_glyf[name].compile(new_glyf), name
            assert old["hmtx"][name] == new["hmtx"][name], name
            assert old["vmtx"][name] == new["vmtx"][name], name
    advance = new["hmtx"][radical][0]
    outline = new_glyf[radical]
    assert advance == outline.xMax == 490 and outline.yMax == 735
    assert (advance, 699) in outline.coordinates
    for char, base in zip("ⱼₖₚ☉", "jkp⊙"):
        assert new_glyf[current[ord(char)]].getComponentNames(new_glyf) == [original[ord(base)]]


if __name__ == "__main__":
    for suffix in (".ttf", ".woff2"):
        verify(suffix)
    print("PASS: 1.048 glyph coverage, radical join and preservation of 1.047 outlines and metrics")
