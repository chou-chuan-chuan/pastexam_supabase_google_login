"""Check the two new characters against the published 1.049 fonts."""
from io import BytesIO

from fontTools.ttLib import TTFont

from verify_french_ipa import release_1049
from verify_german_ipa import shape
from verify_han_you import REL, ROOT

ADDITIONS = {0x543F: "uni543F", 0x2756: "uni2756"}


def verify(suffix):
    old = TTFont(BytesIO(release_1049(suffix)), recalcBBoxes=False)
    font = TTFont(ROOT / (REL + suffix), recalcBBoxes=False)
    order = old.getGlyphOrder()
    assert font.getGlyphOrder() == order + list(ADDITIONS.values())
    assert not ADDITIONS.keys() & old.getBestCmap().keys()
    assert font.getBestCmap() == {**old.getBestCmap(), **ADDITIONS}
    for before, now in zip(old["cmap"].tables, font["cmap"].tables, strict=True):
        assert (before.platformID, before.platEncID, before.format) == (now.platformID, now.platEncID, now.format)
        if before.format == 14:
            assert now.uvsDict == before.uvsDict
        else:
            assert now.cmap == {**before.cmap, **ADDITIONS}
    for tag in ("GDEF", "GPOS", "GSUB", "MATH", "OS/2"):
        assert old.getTableData(tag) == font.getTableData(tag), tag

    glyf, previous = font["glyf"], old["glyf"]
    for name in order:
        assert glyf[name].compile(glyf) == previous[name].compile(previous), name
        for tag in ("hmtx", "vmtx"):
            assert font[tag][name] == old[tag][name], (name, tag)

    gao = old.getBestCmap()[ord("告")]
    assert glyf["uni543F"].compile(glyf) == glyf[gao].compile(glyf)
    for tag in ("hmtx", "vmtx"):
        assert font[tag]["uni543F"] == font[tag][gao]
    floret = glyf["uni2756"]
    assert floret.numberOfContours == 4
    assert (floret.xMin, floret.yMin, floret.xMax, floret.yMax) == (49, 90, 573, 626)
    assert font["hmtx"]["uni2756"] == (622, 49)
    assert font["vmtx"]["uni2756"] == (1024, 193)

    sample = "報告❖報吿"
    rows = shape(font, sample)
    assert [r[0] for r in rows] == [font.getGlyphID(font.getBestCmap()[ord(c)]) for c in sample]
    assert rows[1][2:] == rows[-1][2:]
    return rows, [glyf[name].compile(glyf) for name in ADDITIONS.values()]


if __name__ == "__main__":
    assert verify(".ttf") == verify(".woff2")
    print("PASS: 吿 matches 告, ❖ has four diamonds, and all 1.049 glyphs and metrics are preserved")
