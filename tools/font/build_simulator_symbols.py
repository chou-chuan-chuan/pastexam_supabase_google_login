"""Native formula glyphs introduced in version 1.048."""
from fontTools.pens.ttGlyphPen import TTGlyphPen


def build_simulator_symbols(font):
    cmap = font.getBestCmap()
    glyf = font['glyf']
    # Keep the hooked entrance, tapered downstroke and gently curved rising stem.
    # Finish at the advance edge with a 36-unit terminal matching RadicalRuleThickness.
    pen = TTGlyphPen(None)
    pen.moveTo((36, 254))
    pen.qCurveTo((44, 270), (66, 274))
    pen.qCurveTo((83, 272), (95, 242))
    pen.lineTo((145, 131))
    pen.qCurveTo((207, 345), (316, 693))
    pen.qCurveTo((327, 735), (355, 735))
    pen.lineTo((490, 735))
    pen.lineTo((490, 699))
    pen.lineTo((365, 699))
    pen.qCurveTo((317, 542), (187, 116))
    pen.qCurveTo((164, 36), (155, 24))
    pen.qCurveTo((139, 6), (128, 34))
    pen.lineTo((62, 218))
    pen.qCurveTo((57, 232), (43, 226))
    pen.qCurveTo((31, 222), (36, 254))
    pen.closePath()
    radical = cmap[0x221A]
    old_top = glyf[radical].yMax + font['vmtx'][radical][1]
    glyf[radical] = pen.glyph()
    glyf[radical].recalcBounds(glyf)
    font['hmtx'][radical] = (490, glyf[radical].xMin)
    font['vmtx'][radical] = (font['vmtx'][radical][0], old_top - glyf[radical].yMax)
    for char, source in [('ⱼ', 'j'), ('ₖ', 'k'), ('ₚ', 'p'), ('☉', '⊙')]:
        cp = ord(char)
        assert cp not in cmap
        name = f'uni{cp:04X}.qfw'
        original = cmap[ord(source)]
        scale = .58 if char != '☉' else 1
        dy = -54 if char != '☉' else 0
        pen = TTGlyphPen(glyf)
        pen.addComponent(original, (scale, 0, 0, scale, 0, dy))
        glyf[name] = pen.glyph()
        glyf[name].recalcBounds(glyf)
        font['hmtx'][name] = (round(font['hmtx'][original][0]*scale), glyf[name].xMin)
        font['vmtx'][name] = (1024, 819 - glyf[name].yMax)
        for table in font['cmap'].tables:
            if table.isUnicode() and table.format in (4, 12): table.cmap[cp] = name
