"""French IPA additions drawn from the project's handwritten outlines."""
import pathops
from fontTools.misc.transform import Transform
from fontTools.otlLib.builder import buildAnchor, buildLookup, buildMarkBasePosSubtable

from german_ipa import bounds, glyph_path, outline_path, path_to_glyph, rectangle, stroke, transformed


def build_french_ipa(font):
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    # Latin alpha has a rounded bowl, a distinct right stem and a short exit.
    bowl = outline_path(font, "o", Transform(1, 0, 0, 1.13, 0, -39))
    stem = glyph_path((stroke([(261, 402), (254, 349), (245, 286), (239, 215),
                               (242, 162), (254, 134), (279, 134), (298, 144)], 43),))
    alpha = path_to_glyph(pathops.op(bowl, stem, pathops.PathOp.UNION))

    # Attach the native j descender to the left leg of n; ŋ descends on the right.
    tail = outline_path(font, "j", Transform(1, 0, .08, 1, -95, -102))
    tail = pathops.op(tail, rectangle(-100, -150, 200, 218), pathops.PathOp.INTERSECTION)
    palatal_n = path_to_glyph(pathops.op(outline_path(font, "n"), tail, pathops.PathOp.UNION))
    liaison = transformed(font, "\u0306", Transform(1.65, 0, 0, .86, 384, -431))
    additions = [("ɑ", alpha, 352), ("ɲ", palatal_n, 375), ("‿", liaison, 312)]
    classes = font["GDEF"].table.GlyphClassDef.classDefs
    for char, glyph, advance in additions:
        if ord(char) in cmap:
            raise ValueError(f"Review existing mapping for {char}")
        name = f"uni{ord(char):04X}.qfwFrench"
        glyf[name] = glyph
        glyph.recalcBounds(glyf)
        font["hmtx"][name] = (advance, glyph.xMin)
        font["vmtx"][name] = (1024, 819 - glyph.yMax)
        classes[name] = 1
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[ord(char)] = name

    # The native tilde is zero-width but has no source anchors on these vowels.
    mark = cmap[0x0303]
    xmin, ymin, xmax, _ = bounds(font, mark)
    marks = {mark: (0, buildAnchor(round((xmin + xmax) / 2), ymin))}
    bases = {}
    for char in "ɑɛɔœ":
        name = font.getBestCmap()[ord(char)]
        xmin, _, xmax, ymax = bounds(font, name)
        bases[name] = {0: buildAnchor(round((xmin + xmax) / 2), ymax + 44)}
    subtable = buildMarkBasePosSubtable(marks, bases, font.getReverseGlyphMap())
    gpos = font["GPOS"].table
    index = len(gpos.LookupList.Lookup)
    gpos.LookupList.Lookup.append(buildLookup([subtable]))
    gpos.LookupList.LookupCount = index + 1
    for record in gpos.FeatureList.FeatureRecord:
        if record.FeatureTag == "mark":
            record.Feature.LookupListIndex.append(index)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
