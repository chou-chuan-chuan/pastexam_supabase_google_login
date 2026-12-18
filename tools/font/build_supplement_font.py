#!/usr/bin/env python3
"""Build the OFL-compliant QuanFangwei supplemental font deterministically."""

from __future__ import annotations

import hashlib
import json
import math
import sys
import traceback
import unicodedata
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image
from fontTools import version as fonttools_version
from fontTools.misc.transform import Transform
from fontTools.otlLib.builder import buildAnchor, buildMarkBasePosSubtable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables.ttProgram import Program

from japanese.build_kana import build_japanese_phase1
from japanese.user_japanese_overrides import build_user_japanese_overrides


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = Path(__file__).resolve().parent
SOURCE_FONT = REPO_ROOT / "assets/fonts/chenyuluoyan/ChenYuluoyan-2.0-Thin.ttf"
SOURCE_LICENSE = REPO_ROOT / "assets/fonts/chenyuluoyan/license.txt"
OUTPUT_DIR = REPO_ROOT / "assets/fonts/quanfangwei-supplement"
OUTPUT_TTF = OUTPUT_DIR / "QuanFangweiSupplementScript-Regular.ttf"
OUTPUT_WOFF2 = OUTPUT_DIR / "QuanFangweiSupplementScript-Regular.woff2"
OUTPUT_OFL = OUTPUT_DIR / "OFL.txt"
OUTPUT_MODIFICATIONS = OUTPUT_DIR / "MODIFICATIONS.md"
MANIFEST_PATH = TOOLS_DIR / "glyph_manifest.json"

SOURCE_SHA256 = "1289e42a6d1ec995d0cb23aee89efc69fc95749fbd54a610057a3e992dc453db"
O_REFERENCE = TOOLS_DIR / "references/U+304A-o-maintainer-handwritten.png"
O_REFERENCE_SHA256 = "ce49873d3a6f49382ad54f356ed370781db9df0e0c6c9640552bad9a015f4b2c"
U_REFERENCE = TOOLS_DIR / "references/U+3046-u-maintainer-handwritten.png"
U_REFERENCE_SHA256 = "9bc3e27070da6d14fb23473edf11f6fec4e2eef537ae7b0e77c9d299cc31ad0d"
HIRAGANA_BATCH_REFERENCE = TOOLS_DIR / "references/U+3042-U+3044-U+3055-U+304D-maintainer-handwritten.png"
HIRAGANA_BATCH_REFERENCE_SHA256 = "fddcbc948566f1b6f153932477aed5dc21a466d9608be94019692594c90e18c0"
HIRAGANA_TO_RI_REFERENCE = TOOLS_DIR / "references/U+3068-U+308A-maintainer-handwritten.png"
HIRAGANA_TO_RI_REFERENCE_SHA256 = "ebfbc29d18c44bef9523236e0f4997d239c0442579918f312440e8e225558063"
FAMILY_EN = "QuanFangwei Supplement Script"
FAMILY_ZH = "荃方位補寫體"
SUBFAMILY = "Regular"
FULL_EN = f"{FAMILY_EN} {SUBFAMILY}"
FULL_ZH = f"{FAMILY_ZH} {SUBFAMILY}"
POSTSCRIPT_NAME = "QuanFangweiSupplementScript-Regular"
VERSION = "1.051"
BUILD_DATE = "2026-12-18"
UNIQUE_ID = f"{VERSION};QFW;{POSTSCRIPT_NAME};20261218"
MAC_EPOCH = datetime(1904, 1, 1, tzinfo=timezone.utc)
BUILD_TIMESTAMP = int((datetime(2026, 12, 18, tzinfo=timezone.utc) - MAC_EPOCH).total_seconds())

# These anchors reproduce the existing Ccedilla component transform exactly.
# The cedilla top-center (95, 91) attaches to C at (221, 91), yielding the
# optically reviewed +126 x / 0 y placement and the existing 26-unit gap.
CEDILLA_MARK_ANCHOR = (95, 91)
C_CEDILLA_BASE_ANCHOR = (221, 91)
C_LOWER_CEDILLA_BASE_ANCHOR = (176, 101)

# The source font already supplies U+0308 and the six precomposed Umlauts.
# Version 1.040 adds a scoped U/u diaeresis clearance correction.
# U+00A8 reuses the same two handwritten dots as a spacing mark.
DIAERESIS_ADVANCE = 300
OE_OVERLAP_RATIO = 0.10


def fail(message: str) -> None:
    raise RuntimeError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def glyph_bounds(font: TTFont, glyph_name: str) -> tuple[int, int, int, int]:
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[glyph_name].draw(pen)
    if pen.bounds is None:
        fail(f"Glyph {glyph_name!r} has no drawable bounds")
    return tuple(round(value) for value in pen.bounds)


def install_glyph(font: TTFont, glyph_name: str, glyph, advance: int, lsb: int, vertical_source: str) -> None:
    order = font.getGlyphOrder()
    if glyph_name not in order:
        order.append(glyph_name)
        font.setGlyphOrder(order)
    font["glyf"][glyph_name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["hmtx"].metrics[glyph_name] = (int(advance), int(lsb))
    if "vmtx" in font:
        font["vmtx"].metrics[glyph_name] = font["vmtx"].metrics[vertical_source]
    font["maxp"].numGlyphs = len(font.getGlyphOrder())


def transformed_simple_glyph(font: TTFont, source_name: str, transform: Transform):
    source = font.getGlyphSet()[source_name]
    pen = TTGlyphPen(None)
    source.draw(TransformPen(pen, transform))
    return pen.glyph()


def refine_fullwidth_square_brackets(font: TTFont) -> None:
    """Lighten the native square brackets and give them a parenthesis-width cell."""
    cmap = font.getBestCmap()
    advance = font["hmtx"].metrics[cmap[0xFF08]][0]
    scale = 0.82
    dy = round(0.055 * font["head"].unitsPerEm)
    for codepoint in (0xFF3B, 0xFF3D):
        name = cmap[codepoint]
        old_advance, _ = font["hmtx"].metrics[name]
        old_top = font["glyf"][name].yMax
        dx = (advance - old_advance * scale) / 2
        glyph = transformed_simple_glyph(font, name, Transform(scale, 0, 0, scale, dx, dy))
        glyph.recalcBounds(font["glyf"])
        install_glyph(font, name, glyph, advance, glyph.xMin, name)
        if "vmtx" in font:
            v_advance, top_bearing = font["vmtx"].metrics[name]
            font["vmtx"].metrics[name] = (v_advance, top_bearing + old_top - glyph.yMax)


def transformed_contours(font: TTFont, source_name: str, contour_indices: set[int], transform: Transform):
    """Copy selected source contours through an affine transform."""
    recording = RecordingPen()
    font.getGlyphSet()[source_name].draw(recording)
    contours: list[list[tuple[str, tuple]]] = []
    current: list[tuple[str, tuple]] = []
    for operation in recording.value:
        current.append(operation)
        if operation[0] in {"closePath", "endPath"}:
            contours.append(current)
            current = []
    if current:
        contours.append(current)
    if not contour_indices or max(contour_indices) >= len(contours):
        fail(f"Glyph {source_name!r} does not contain requested contours {sorted(contour_indices)}")
    pen = TTGlyphPen(None)
    transformed_pen = TransformPen(pen, transform)
    for index, contour in enumerate(contours):
        if index in contour_indices:
            replayRecording(contour, transformed_pen)
    return pen.glyph()


def add_unicode_mapping(font: TTFont, codepoint: int, glyph_name: str) -> None:
    mapped = 0
    for subtable in font["cmap"].tables:
        if subtable.isUnicode() and hasattr(subtable, "cmap") and subtable.format != 14:
            subtable.cmap[codepoint] = glyph_name
            mapped += 1
    if not mapped:
        fail(f"No Unicode cmap subtable accepted U+{codepoint:04X}")


def build_gao_floret(font: TTFont) -> None:
    cmap = font.getBestCmap()
    if 0x543F in cmap or 0x2756 in cmap:
        fail("Review existing mappings for 吿 or ❖ before adding them")

    # Preserve the input character while drawing the same unjoined strokes as 告.
    gao = cmap[0x544A]
    glyf = font["glyf"]
    install_glyph(font, "uni543F", deepcopy(glyf[gao]), *font["hmtx"][gao], gao)
    add_unicode_mapping(font, 0x543F, "uni543F")

    # Fit four copies of the handwritten ◆ into 211 x 224 boxes around (311, 358).
    diamond = cmap[0x25C6]
    source = glyf[diamond]
    sx = 211 / (source.xMax - source.xMin)
    sy = 224 / (source.yMax - source.yMin)
    cx = (source.xMin + source.xMax) / 2
    cy = (source.yMin + source.yMax) / 2
    pen = TTGlyphPen(None)
    for x, y in [(311, 514), (467, 358), (311, 202), (155, 358)]:
        transform = Transform(sx, 0, 0, sy, x - sx * cx, y - sy * cy)
        source.draw(TransformPen(pen, transform), glyf)
    floret = pen.glyph()
    floret.recalcBounds(glyf)
    install_glyph(font, "uni2756", floret, 622, floret.xMin, diamond)
    font["vmtx"]["uni2756"] = (1024, 819 - floret.yMax)
    add_unicode_mapping(font, 0x2756, "uni2756")


def build_questiondown(font: TTFont) -> None:
    cmap = font.getBestCmap()
    source_name = cmap.get(0x003F)
    if source_name is None:
        fail("Source font is missing U+003F QUESTION MARK")
    _, y_min, _, y_max = glyph_bounds(font, source_name)
    advance, _ = font["hmtx"].metrics[source_name]
    # Begin with the source question's exact 180-degree rotation. Then apply a
    # small optical translation: the inverted mark sits closer to the capital
    # line and its top dot is tightened toward the main stroke. These values are
    # deliberately expressed in font units so the build remains deterministic.
    transform = Transform(-1, 0, 0, -1, advance + 3, y_min + y_max - 12)
    glyph = transformed_simple_glyph(font, source_name, transform)
    if len(glyph.endPtsOfContours) < 2:
        fail("Source question must contain separate main-stroke and dot contours")
    dot_start = glyph.endPtsOfContours[0] + 1
    dot_end = glyph.endPtsOfContours[1]
    for point_index in range(dot_start, dot_end + 1):
        x, y = glyph.coordinates[point_index]
        glyph.coordinates[point_index] = (x, y - 8)
    glyph.recalcBounds(font["glyf"])
    install_glyph(font, "questiondown", glyph, advance, glyph.xMin, source_name)
    add_unicode_mapping(font, 0x00BF, "questiondown")


def build_exclamdown(font: TTFont) -> None:
    """Add U+00A1 by rotating the source exclamation mark 180 degrees."""
    cmap = font.getBestCmap()
    source_name = cmap.get(0x0021)
    if source_name is None:
        fail("Source font is missing U+0021 EXCLAMATION MARK")
    x_min, y_min, x_max, y_max = glyph_bounds(font, source_name)
    advance, _ = font["hmtx"].metrics[source_name]
    # Rotate around the advance center and the source ink's vertical center.
    # This preserves the source height and dot-to-stroke gap while swapping the
    # dot to the top. The resulting side bearings differ by only three units.
    transform = Transform(-1, 0, 0, -1, advance, y_min + y_max)
    glyph = transformed_simple_glyph(font, source_name, transform)
    if len(glyph.endPtsOfContours) != 2:
        fail("Source exclamation mark must contain separate stroke and dot contours")
    glyph.recalcBounds(font["glyf"])
    install_glyph(font, "exclamdown", glyph, advance, glyph.xMin, source_name)
    add_unicode_mapping(font, 0x00A1, "exclamdown")


def build_cedilla_and_ccedilla(font: TTFont) -> None:
    cmap = font.getBestCmap()
    c_name = cmap.get(0x0043)
    lower_c_name = cmap.get(0x0063)
    comma_name = cmap.get(0x002C)
    semicolon_name = cmap.get(0x003B)
    if c_name is None:
        fail("Source font is missing U+0043 LATIN CAPITAL LETTER C")
    if lower_c_name is None:
        fail("Source font is missing U+0063 LATIN SMALL LETTER C")
    if comma_name is None:
        fail("Source font is missing U+002C COMMA, required to derive the cedilla")
    if semicolon_name is None:
        fail("Source font is missing U+003B SEMICOLON, required to derive the cedilla")

    c_bounds = glyph_bounds(font, c_name)
    # Use the semicolon's lower handwritten tail (itself a source-native stroke)
    # rather than a mechanically translated comma. Widen it slightly, shorten
    # it vertically, and add a restrained counter-clockwise rotation. This
    # produces a distinct cedilla hook while preserving the original curve and
    # point language.
    angle = math.radians(-7)
    scale_x = 1.16
    scale_y = 0.82
    base_transform = Transform(
        math.cos(angle) * scale_x,
        math.sin(angle) * scale_x,
        -math.sin(angle) * scale_y,
        math.cos(angle) * scale_y,
        0,
        0,
    )
    cedilla_glyph = transformed_contours(font, semicolon_name, {0}, base_transform)
    cedilla_glyph.recalcBounds(font["glyf"])
    standalone_advance = 190
    target_center = standalone_advance / 2
    target_top = c_bounds[1] - 26
    current_center = (cedilla_glyph.xMin + cedilla_glyph.xMax) / 2
    correction = Transform(1, 0, 0, 1, round(target_center - current_center), target_top - cedilla_glyph.yMax)
    cedilla_glyph = transformed_contours(font, semicolon_name, {0}, correction.transform(base_transform))
    cedilla_glyph.recalcBounds(font["glyf"])
    install_glyph(font, "cedilla", cedilla_glyph, standalone_advance, cedilla_glyph.xMin, semicolon_name)
    add_unicode_mapping(font, 0x00B8, "cedilla")

    cedilla_bounds = glyph_bounds(font, "cedilla")
    c_advance, c_lsb = font["hmtx"].metrics[c_name]
    # The open C carries more ink on the left. Place the cedilla at a restrained
    # optical center between its ink-heavy left side and mathematical center.
    c_center = (c_bounds[0] + c_bounds[2]) / 2 - (c_bounds[2] - c_bounds[0]) * 0.035
    cedilla_center = (cedilla_bounds[0] + cedilla_bounds[2]) / 2
    cedilla_dx = round(c_center - cedilla_center)
    composite_pen = TTGlyphPen(font.getGlyphSet())
    composite_pen.addComponent(c_name, (1, 0, 0, 1, 0, 0))
    composite_pen.addComponent("cedilla", (1, 0, 0, 1, cedilla_dx, 0))
    install_glyph(font, "Ccedilla", composite_pen.glyph(), c_advance, c_lsb, c_name)
    add_unicode_mapping(font, 0x00C7, "Ccedilla")

    lower_c_advance, lower_c_lsb = font["hmtx"].metrics[lower_c_name]
    lower_composite_pen = TTGlyphPen(font.getGlyphSet())
    lower_composite_pen.addComponent(lower_c_name, (1, 0, 0, 1, 0, 0))
    lower_composite_pen.addComponent("cedilla", (1, 0, 0, 1, 81, 10))
    install_glyph(font, "ccedilla", lower_composite_pen.glyph(), lower_c_advance, lower_c_lsb, lower_c_name)
    add_unicode_mapping(font, 0x00E7, "ccedilla")

    # U+0327 shares the reviewed U+00B8 outline by component reference, but is
    # a true combining mark with zero advance. Its GPOS anchors are installed
    # separately below so C/c + U+0327 land on the same pixels as the matching
    # precomposed Ccedilla/ccedilla glyphs.
    combining_pen = TTGlyphPen(font.getGlyphSet())
    combining_pen.addComponent("cedilla", (1, 0, 0, 1, 0, 0))
    install_glyph(font, "uni0327", combining_pen.glyph(), 0, cedilla_glyph.xMin, semicolon_name)
    add_unicode_mapping(font, 0x0327, "uni0327")


def build_german_additions(font: TTFont) -> None:
    """Add only the German glyphs missing from the official source font."""
    cmap = font.getBestCmap()
    for codepoint, label in ((0x0308, "COMBINING DIAERESIS"), (0x03B2, "GREEK SMALL LETTER BETA")):
        if codepoint not in cmap:
            fail(f"Source font is missing required {label} (U+{codepoint:04X})")

    # U+00A8 is an identity composite of the source-native U+0308 pair. Its
    # 300-unit advance gives the 60..240 ink bounds balanced 60/60 bearings.
    spacing_pen = TTGlyphPen(font.getGlyphSet())
    spacing_pen.addComponent(cmap[0x0308], (1, 0, 0, 1, 0, 0))
    install_glyph(font, "dieresis", spacing_pen.glyph(), DIAERESIS_ADVANCE, 60, cmap[0x0308])
    add_unicode_mapping(font, 0x00A8, "dieresis")

    # The visual reference explicitly calls for a beta-like sharp s. Reuse the
    # source font's own single-contour beta handwriting under distinct Unicode
    # and glyph names; this is not a cmap alias and does not modify U+03B2.
    beta_name = cmap[0x03B2]
    germandbls = transformed_simple_glyph(font, beta_name, Transform(1, 0, 0, 1, 0, 0))
    germandbls.recalcBounds(font["glyf"])
    install_glyph(font, "germandbls", germandbls, 391, germandbls.xMin, beta_name)
    add_unicode_mapping(font, 0x00DF, "germandbls")

    # Capital sharp S keeps the same beta-like stroke language, but compresses
    # the descender into the capital zone and widens the bowls optically.
    capital = transformed_simple_glyph(font, beta_name, Transform(1.10, 0, 0, 0.74, 0, 204))
    capital.recalcBounds(font["glyf"])
    install_glyph(font, "uni1E9E", capital, 430, capital.xMin, beta_name)
    add_unicode_mapping(font, 0x1E9E, "uni1E9E")


def build_oe_ligature(font: TTFont, codepoint: int, glyph_name: str, o_codepoint: int, e_codepoint: int) -> None:
    """Derive one OE ligature solely from its source-native O/o and E/e.

    The E/e tucks into the O/o by ten percent of the measured O/o ink width. Both
    source outlines retain their native scale and baseline; the final advance
    is calculated from the resulting ink bounds plus the source E/e bearing.
    """
    cmap = font.getBestCmap()
    o_name = cmap.get(o_codepoint)
    e_name = cmap.get(e_codepoint)
    if o_name is None or e_name is None:
        fail(f"Source font lacks O/E inputs required to derive U+{codepoint:04X}")

    o_bounds = glyph_bounds(font, o_name)
    e_bounds = glyph_bounds(font, e_name)
    o_advance, o_lsb = font["hmtx"].metrics[o_name]
    e_advance, _ = font["hmtx"].metrics[e_name]
    o_rsb = o_advance - o_bounds[2]
    e_rsb = e_advance - e_bounds[2]
    if min(o_lsb, o_rsb, e_rsb) < 0:
        fail("Source o/e have unexpected negative bearings")

    o_ink_width = o_bounds[2] - o_bounds[0]
    overlap = max(1, round(o_ink_width * OE_OVERLAP_RATIO))
    e_dx = o_bounds[2] - e_bounds[0] - overlap

    pen = TTGlyphPen(font.getGlyphSet())
    pen.addComponent(o_name, (1, 0, 0, 1, 0, 0))
    pen.addComponent(e_name, (1, 0, 0, 1, e_dx, 0))
    glyph = pen.glyph()
    glyph.recalcBounds(font["glyf"])
    advance = glyph.xMax + e_rsb
    install_glyph(font, glyph_name, glyph, advance, glyph.xMin, o_name)
    add_unicode_mapping(font, codepoint, glyph_name)


def build_oe_ligatures(font: TTFont) -> None:
    """Add native French uppercase and lowercase OE ligatures."""
    build_oe_ligature(font, 0x0152, "OE", 0x004F, 0x0045)
    build_oe_ligature(font, 0x0153, "oe", 0x006F, 0x0065)


def build_french_guillemets(font: TTFont) -> None:
    """Nest two authorized source chevrons at the Latin visual midline.

    The SHA-pinned original has neither U+00AB/U+00BB nor U+2039/U+203A.
    Reuse its complete less/greater drawings as components, without redrawing
    any points. The source greater is rotated/compressed to open its flat upper arm;
    both pairs occupy approximately (32, 163, 295, 417) in a 327-unit cell.
    Separate component origins tighten the pair without contour intersection.
    All scales are exact binary fractions in TrueType's F2Dot14 format.
    """
    cmap = font.getBestCmap()
    if any(cp in cmap for cp in (0x00AB, 0x00BB, 0x2039, 0x203A)):
        fail("Source quotation coverage changed; re-inspect the source priority")
    recipes = (
        (0x00AB, "guillemotleft", 0x003C, (0.75, 0, 0, 0.75), -6, 43, 112),
        (0x00BB, "guillemotright", 0x003E, (0.453125, -0.4375, 0.2109375, 0.9375), -30, 7, 121),
    )
    for cp, name, source_cp, linear, dx, dy, step in recipes:
        source_name = cmap.get(source_cp)
        if source_name is None:
            fail(f"Missing authorized source U+{source_cp:04X}")
        pen = TTGlyphPen(font.getGlyphSet())
        pen.addComponent(source_name, (*linear, dx, dy))
        pen.addComponent(source_name, (*linear, dx + step, dy))
        glyph = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        install_glyph(font, name, glyph, 327, glyph.xMin, source_name)
        add_unicode_mapping(font, cp, name)


def add_cedilla_mark_positioning(font: TTFont) -> None:
    """Append a minimal mark-to-base lookup without replacing source GPOS."""
    if "GPOS" not in font or "GDEF" not in font:
        fail("Source font must retain its GPOS and GDEF tables")

    gpos = font["GPOS"].table
    if not gpos.LookupList or not gpos.FeatureList:
        fail("Source GPOS is missing lookup or feature lists")

    subtable = buildMarkBasePosSubtable(
        {"uni0327": (0, buildAnchor(*CEDILLA_MARK_ANCHOR))},
        {
            "C": {0: buildAnchor(*C_CEDILLA_BASE_ANCHOR)},
            "c": {0: buildAnchor(*C_LOWER_CEDILLA_BASE_ANCHOR)},
        },
        font.getReverseGlyphMap(),
    )
    lookup = otTables.Lookup()
    lookup.LookupType = 4
    lookup.LookupFlag = 0
    lookup.SubTable = [subtable]
    lookup.SubTableCount = 1

    lookup_index = len(gpos.LookupList.Lookup)
    gpos.LookupList.Lookup.append(lookup)
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)

    mark_features = [
        record.Feature
        for record in gpos.FeatureList.FeatureRecord
        if record.FeatureTag == "mark"
    ]
    if not mark_features:
        fail("Source GPOS has no mark feature to extend")
    for feature in mark_features:
        feature.LookupListIndex.append(lookup_index)
        feature.LookupCount = len(feature.LookupListIndex)

    glyph_classes = font["GDEF"].table.GlyphClassDef
    if glyph_classes is None:
        glyph_classes = otTables.ClassDef()
        glyph_classes.classDefs = {}
        font["GDEF"].table.GlyphClassDef = glyph_classes
    glyph_classes.classDefs["uni0327"] = 3


def set_name_records(font: TTFont) -> None:
    table = font["name"]
    replaced_ids = {1, 2, 3, 4, 5, 6, 10, 16, 17}
    table.names = [record for record in table.names if record.nameID not in replaced_ids]

    localized = {
        1: (FAMILY_EN, FAMILY_ZH),
        2: (SUBFAMILY, SUBFAMILY),
        3: (UNIQUE_ID, UNIQUE_ID),
        4: (FULL_EN, FULL_ZH),
        5: (f"Version {VERSION}", f"Version {VERSION}"),
        6: (POSTSCRIPT_NAME, POSTSCRIPT_NAME),
        10: (
            "QuanFangwei Supplement Script is an independently modified OFL 1.1 derivative of ChenYuluoyan Thin. It preserves the source Chinese and Latin glyphs except for explicitly documented maintainer-approved Japanese shared-codepoint overrides, and adds Spanish, French, German, modern Japanese kana, combining sound marks, and common Japanese punctuation. It is not an official release by the original authors.",
            "荃方位補寫體是基於辰宇落雁體、依 SIL Open Font License 1.1 獨立製作的衍生版本；除文件明列的維護者核准日文 shared-codepoint 覆寫外，保留原始中文與 Latin，並補入西班牙文、法文、德文、現代日文假名、濁音組合符號與常用日文標點。本修改版不是原作者官方發布版本。",
        ),
        16: (FAMILY_EN, FAMILY_ZH),
        17: (SUBFAMILY, SUBFAMILY),
    }
    for name_id, (english, traditional_chinese) in localized.items():
        table.setName(english, name_id, 3, 1, 0x0409)
        table.setName(traditional_chinese, name_id, 3, 1, 0x0404)
        table.setName(english, name_id, 0, 4, 0)
        if all(ord(character) < 128 for character in english):
            table.setName(english, name_id, 1, 0, 0)


def remove_truetype_hinting(font: TTFont) -> None:
    """Remove source hint bytecode that exceeds FreeType's function-definition limit."""
    glyf = font["glyf"]
    for glyph_name in font.getGlyphOrder():
        glyph = glyf[glyph_name]
        if hasattr(glyph, "program"):
            glyph.program = Program()
    for table_tag in ("fpgm", "prep", "cvt "):
        if table_tag in font:
            del font[table_tag]


def validate_inputs(manifest: dict) -> None:
    if not SOURCE_FONT.is_file() or not SOURCE_LICENSE.is_file():
        fail("The official source TTF or OFL license file is missing")
    from kana_sources.hiragana_master_v2 import REFERENCES
    for reference, expected_hash in REFERENCES.items():
        master = TOOLS_DIR / "references" / reference
        if not master.is_file() or sha256(master) != expected_hash:
            fail(f"Maintainer Hiragana Master v2 reference is missing or changed: {reference}")
        with Image.open(master) as image:
            image.verify()
    if sha256(SOURCE_FONT) != SOURCE_SHA256:
        fail("The official source TTF hash changed; refusing to overwrite or build from an unreviewed source")
    if not O_REFERENCE.is_file() or sha256(O_REFERENCE) != O_REFERENCE_SHA256:
        fail("The Version 1.023 maintainer-handwritten U+304A reference is missing or changed")
    with Image.open(O_REFERENCE) as image:
        image.verify()
    if not U_REFERENCE.is_file() or sha256(U_REFERENCE) != U_REFERENCE_SHA256:
        fail("The Version 1.024 maintainer-handwritten U+3046 reference is missing or changed")
    with Image.open(U_REFERENCE) as image:
        image.verify()
    for path, expected_hash in (
        (HIRAGANA_BATCH_REFERENCE, HIRAGANA_BATCH_REFERENCE_SHA256),
        (HIRAGANA_TO_RI_REFERENCE, HIRAGANA_TO_RI_REFERENCE_SHA256),
    ):
        if not path.is_file() or sha256(path) != expected_hash:
            fail(f"The Version 1.024 maintainer Hiragana reference is missing or changed: {path.name}")
        with Image.open(path) as image:
            image.verify()

    for item in manifest.get("glyphs", []):
        character = item["character"]
        expected_codepoint = int(item["codepoint"].removeprefix("U+"), 16)
        if len(character) != 1 or ord(character) != expected_codepoint:
            fail(f"Manifest character/codepoint mismatch for {item['codepoint']}")
        actual_name = unicodedata.name(character)
        if actual_name != item["unicode_name"]:
            fail(f"Unicode name mismatch for {item['codepoint']}: {actual_name}")
        reference_name = item.get("reference_image")
        if reference_name:
            reference = TOOLS_DIR / reference_name
            if not reference.is_file():
                fail(f"Missing reference image: {reference}")
            with Image.open(reference) as image:
                image.verify()
        print(f"{character} {item['codepoint']} {actual_name} expected_glyph={item['glyph_name']}")


def write_modifications() -> None:
    content = f"""# MODIFICATIONS

- 衍生字型名稱：荃方位補寫體
- 英文名稱：QuanFangwei Supplement Script
- 原始字型名稱：辰宇落雁體 2.0 Thin / ChenYuluoyan 2.0 Thin
- 原始字型官方來源：https://github.com/Chenyu-otf/chenyuluoyan_thin
- 原始授權：SIL Open Font License 1.1
- Reserved Font Name：原字型保留名稱「辰宇落雁」與「Chenyuluoyan」未用作衍生 Family Name
- 修改者：`pastexam_supabase_google_login` 專案維護者（衍生版維護者，不是原字型作者）
- 修改日期：{BUILD_DATE}
- 版本：Version {VERSION}
- 1.051 新增「吿」（U+543F）與「❖」（U+2756）。「吿」沿用「告」的輪廓與字距，保留獨立編碼。「❖」由四個縮小的「◆」組成。
- French IPA (1.049): 新增 ɑ、ɲ 與連音符 ‿，為 ɑ̃、ɛ̃、ɔ̃、œ̃ 加入鼻化符號定位。
- Formula symbols (1.048): redraw U+221A with a horizontal join for typeset radicals, add native subscript j/k/p and the solar sign using the existing handwritten outlines.
- Fullwidth square brackets（Version 1.047）：將 U+FF3B／U+FF3D 原輪廓縮至 82%，微抬並置入與全形小括號同寬的字格；兩側保留空間。ASCII 中括號和全形小括號不變。
- 憂 stray control（Version 1.046）：移除 U+6182 輪廓中伸出字格的單一貝茲控制點，消除多餘斜線；保留其餘輪廓座標、字距與垂直原點。
- Katakana Wo junction（Version 1.045）：修正 ヲ U+30F2 的右側主筆起點，使第一條橫筆在右上角自然接合；保留下方橫筆、原主筆後半曲線、960-unit advance 與其他字形。
- Inverted exclamation（Version 1.044）：新增 ¡ U+00A1，將原生 ! 旋轉 180 度製成；保留原始輪廓、402-unit ink height、215-unit advance 與點到主筆的 120-unit 間距，其他字形不變。
- Turned h（Version 1.043）：新增 ɥ U+0265，直接旋轉原生 h 180 度，保留筆觸與 306-unit advance；接入既有零 advance 組合符號定位，其他字形不變。
- Turned vowels（Version 1.042）：ə 由原生 e 旋轉 180 度後再順時針轉 12 度，並配合原尺寸製成，保留原筆觸；重畫 ɐ 的上方圓字腔與左上短尾，降低與 e 的混淆；保留 220×300-unit ink bounds、290-unit advance、原筆壓參數與組合定位。
- German quote（Version 1.041）：以未修改的低引號 „ 原輪廓建構兩個上引號 “／”，分別旋轉 180 度與平移，使德文與英文配對的大小、筆觸一致；保留低／高位置、196／209-unit advance 與文字碼位。
- Umlaut clearance（Version 1.040）：Ü／ü 雙點上移 30 units，間距由 12／15 增至 42／45；保留點形與字距，限定 GPOS 子表讓分解寫法同步，其他重音標記不變。
- IPA length（Version 1.039）：依維護者要求，長音符號 ː 以原中心縮至寬 48%、高 65%；保留 210-unit advance、雙三角形結構及其他字形。
- IPA weight（Version 1.038）：採用維護者審閱的 A 方案，13 個偏細 IPA glyph 略加粗，7 個微調傾斜；保留 1.037 的全部 ink bounds、字距、組合定位及既有非 IPA 字形。詳見 tools/font/reports/german-ipa.md。
- German IPA（Version 1.037）：新增 19 個基礎碼位；原字輪廓及自製手寫筆畫，無外部 fallback。U+0329／U+032F 為零 advance，新增 GPOS mark-to-base。既有字形、字距、cmap 與 layout lookup 保留。範圍及 QA 見 tools/font/reports/german-ipa.md。
- Kana junction / handakuten refinement（Version 1.036）：`マ` 交會處左下尾端及 `ス` 分岔處凸點局部收整；`ズ` 繼承修正後字身。`ぱぴぷぺぽ／パピプペポ` 圈圈只平移 (+16,+24)，輪廓、大小、筆壓與字寬不變，預組合與分解 GPOS 定位一致；濁點及五個小母音定位保持不變。見 tools/font/reports/kana-refinements.md。
- Small Katakana vowel lower-left positioning（Version 1.035）：`ァィゥェォ` 只平移，final ink anchor 與 `ャュョッ` 同為 (180,-32)。既有尺寸、拓撲、筆壓與 960-unit advances 不變；其他 glyph、global kana alignment 與 layout tables 完全保留。No external font outline was used. 見 tools/font/reports/small-katakana-vowel-position.md。
- Math refinement（Version 1.034）：∑／∇／∏ 只作輪廓減重（內縮 10／10／5 units），不縮小字面或字寬；U+0302 原帽號輪廓保持，新增限定 base 的 GPOS 定位；MATH AxisHeight=330 對齊等號中心，分數 rule=36。詳見 tools/font/reports/math-refinement.md。
- Quantum symbols（Version 1.033）：P0–P3 共 45 個獨立 Unicode glyph。只新增字形，既有輪廓、字寬與排版表不變。來源為本字型原生輪廓及專案原創筆壓路徑，無外部字型。詳見 tools/font/reports/quantum-symbols.md 與 analysis/font-coverage.json。
- Sokuon lower-left optical positioning（Version 1.032）：`っ` 只平移 (-107,-138)、`ッ` 只平移 (-155,-88)，沿用已審核 yōon 的 final ink anchor (180,-32)。既有尺寸、拓撲、960 advance、`つ／ツ` 與所有其他小假名不變；全域 -56 bottom alignment 不變。No external font outline was used. 見 tools/font/reports/sokuon-position.md 與 tools/font/proofs/quanfangwei-sokuon-cell-position.png。
- French guillemet coverage（Version 1.031）：新增 U+00AB `«` / `guillemotleft`、U+00BB `»` / `guillemotright`。來源沒有 «/» 或 ‹/›，因此只使用原始 U+003C `less` 與 U+003E `greater` 各兩個 component；left matrix (0.75,0,0,0.75)、right matrix (0.453125,-0.4375,0.2109375,0.9375)、origins (-6,43)/(106,43) 與 (-30,7)/(91,7)。327-unit advance、約 32/33 sidebearings，ink 約 y=163..417、center=290，適合 Latin 小寫。No external font outline was used. 所有既有 glyphs 與 layout 不變；無 CSS／JS workaround 或文字替換。見 tools/font/reports/french-guillemets.md 與 tools/font/proofs/quanfangwei-french-guillemets.png。
- Scoped `と／ど` size follow-up（Version 1.030）：standalone U+3068 `と` 繞原 ink 水平中心與 bottom -14 作 0.98 等比縮小；`uni3068.qfwDoBase` 再從新 `と` 作 0.92 等比縮小（有效尺寸 0.9016），使 `ど` 與不變的 dakuten 間距由 54.800 增至 78.800 units。兩者 bottom、960 advance、dakuten outline／anchor，其他假名、Han、`て／で` 與 `踊` 均不變，無 embolden。見 tools/font/reports/do-base-clearance.md 與 tools/font/proofs/quanfangwei-do-base-clearance.png。
- Scoped ど base-size / dakuten-clearance correction（Version 1.029）：保留 standalone U+3068 `と` 的 1.028 outline／advance 原封不動，只新增無 Unicode mapping 的 `uni3068.qfwDoBase`，繞 ink 水平中心、固定 final bottom -14 作 0.94 等比縮小。U+3069 `ど` 改用該 helper + 原 `uni3099`；狹義 ccmp 只在 U+3068 緊接 U+3099 時選取同一 helper，並由 GPOS 共用與 1.028 相同的 dakuten 位置。body 最短輪廓間距 20.106 → 54.800 units，bottom、960 advance、共用 dakuten、其他假名、漢字與 `て／で` +82 correction 均不變，無 embolden。見 tools/font/reports/do-base-clearance.md 與 tools/font/proofs/quanfangwei-do-base-clearance.png。
- Scoped 踊 optical-size correction（Version 1.028）：僅 U+8E0A 改映射到原始 uni8E0A 的 derived copy；均勻放大 1.208475（Han median 713 / source height 590），繞 ink center 後 dx -43/6、dy -17.499875，final bottom -14。advance 826 不變，LSB/RSB 27/26，無 embolden；全部其他 Han、Kana、GPOS 與 1.027 て／で 間距原封不動。20／32／64／192 px before/candidates/final 見 tools/font/proofs/quanfangwei-kanji-odoru-optical-size.png；完整量測與驗證見 tools/font/reports/kanji-odoru-optical-size.md。下列為已驗收的歷史階段紀錄。
- Scoped て／で dakuten clearance（same Version 1.027）：初版 +17 的最短實際間距僅 7.810 units，20 px 看似碰觸。只把 HIRAGANA_MARK_ANCHOR_Y_OFFSETS[て] 調至 +82（source +65，經既有 anchor scale 後 final +58 Y），得到 51.225 units 的 compact clear gap；20／32／64／192 px HarfBuzz／FreeType 校樣與 +72／+82／+92 候選比較見 tools/font/reports/de-dakuten-clearance.md。預組合 で 的 mark component 與 て 的 GPOS base anchor 同步調整，分解 で 一致。て topology／outline、共用濁點、其他所有 glyphs／attachments、全域 −56 shift、scale、advances／line metrics 不變；該修正維持 1.027。這是下列整體平移規則唯一新增的局部 mark-spacing exception。
- Kana–Han bottom alignment（Version 1.027）：保留 1.026 平假名／片假名 scale 0.894078195335／0.946843040146、所有 source topology、筆壓、x 座標、寬高與 advances，只對最終已取整的假名座標共用 (0,-56) translation。相同 59-Han sample 的 median yMin 為 -14，92 個假名為 41.5；實測 -55.5，比較 -64／-56／-48 後選定 -56。有效 KANA_VERTICAL_SHIFT -145 → -201、kana-related JAPANESE_MARK_VERTICAL_SHIFT -120 → -176；小假名、iteration、長音與 marks 同步移動，GPOS base／mark anchors 同移、composite offsets 不變，yōon (180,24) → (180,-32)。全部 9,344 mapped Han（含 壁／堅）、其他 glyphs、UPM／hhea／OS/2 globals 不變，無新裁切。20／32／64 px before/after、候選與 guide proofs 及完整驗證見 tools/font/reports/kana-bottom-alignment.md。無 CSS／JS、SQL／migration 或 production DB 修改。下列 1.026 及更早條目為歷史紀錄。
- Kana–Han mixed-script optical balance（Version 1.026）：保留完整 Master v2 的 46 字 source topology、points 和原逐字 normalization，以 59 個 QuanFangwei Han 的實際 median ink height 乘上 Noto／Source Han 的 kana-to-Han ratios。平假名共用 uniform scale 0.894078195335，片假名 0.946843040146；geometry／pressure 同比縮放並保留 accepted optical centers、960-unit advances。12 小平假名從新大字沿既有 relationship 衍生；六個 yōon 只重新計算 translation 以維持 (180,24)。濁點／半濁點依 script 同比縮放，以兩個 unmapped Katakana mark variants、ccmp selection、GPOS 和 composite anchors 維持預組合／分解一致；不新增 ligatures。Iteration marks 和長音隨 script 縮放，其餘標點、所有 Han（含 壁／堅）、Latin／French／German 完全不變。20／32／64 px 混排 proof 與 ratio report 見 tools/font/reports/kana-kanji-scale-balance.md。外部字型只提供 metrics；無 external outlines、raster 重建、CSS／JS workaround、SQL／migration 或 DB 修改。下列 1.025 及更早條目為歷史紀錄。
- Complete Maintainer Hiragana Master v2（Version 1.025）：all 46 modern basic Hiragana refreshed from the maintainer's complete Master v2 source set: main 41-glyph `hiragana-maintainer-master-v2.png` plus supplementary `hiragana-maintainer-master-v2-na-row.png`. Both maintainer-owned references supersede all older basic Hiragana references. The new na-row explicitly supersedes the previous preserve-na-row rule, including the older legibility-reviewed `の`; no basic Hiragana intentionally retains an older source. No small na-row forms are introduced; `にゃ／にゅ／にょ` are reviewed with the new `に`. All small Hiragana regenerate from their new large bases; only `ゃゅょ／ャュョ` use reviewed lower-left yōon positioning. The three Hiragana deltas are recalibrated after derivation to retain ink anchor `(180,24)`; Katakana deltas remain unchanged. Voiced/semi-voiced forms inherit the new bases and existing marks. Katakana topology, all Han (including `壁／堅` and the frozen `気／付` alignment), and Latin/French/German are preserved. Absolute large-kana size uses UPM-normalized Noto Sans CJK JP / Source Han Sans JP scalar metrics plus production 1.024 continuity, with uniform scale and dx/dy only; all advances remain 960. External fonts supply metrics only, never outlines or shape data. Large normalization precedes small derivation; `て` alone gets +17 y mark-anchor clearance for `で`. Manual center-lines use the unchanged variable-width engine; no external Japanese outline or raster contour is installed. The metric comparison and same-em box proof are recorded in `tools/font/reports/hiragana-standard-metrics.md`.
- Focused Japanese repair（Version 1.024）：以維護者照片的原始 pixel coordinates 人工標記 U+304A `お`、U+3042 `あ`、U+3044 `い`、U+3046 `う`、U+3055 `さ`、U+304D `き`、U+3068 `と`、U+308A `り` 筆畫，分別使用單一等比例縮放與置中，保留原圖寬高比、筆畫間距、交叉、彎折及開口；八字皆使用 identity optical transform，包括取消舊 `う` 的 axis-specific stretch。最終輪廓仍由既有 variable-width renderer 產生，raster 不進入 production outline。`き` supersede Version 1.021。`ぁ／ぃ／ぅ／ぉ` 維持一般 0.72 scale／(0,-12) 衍生，`ざ／ぎ／ど／ゔ` 繼承 base 與共用 dakuten。`す` 保留兩筆 topology／主幹寬度，只調整局部末端 taper，`ず` 繼承；本次 photo-fidelity follow-up 不再改動 `す／ず`。`壁／堅` 維持 source-identical placement-only dy +97／+55，bottom 同為 -15。只有 `ゃゅょ／ャュョ` 使用 yōon offset；沒有全域 weight、CJK baseline、line metrics、CSS／JS 或外部日文字型輪廓修改。Fidelity proof 使用實際 TTF 與原圖同尺寸疊合，verifier 比較整份 TTF／WOFF2 及 immutable prior-PR glyphs
- Maintainer-handwritten お（Version 1.023）：以維護者新提供的 U+304A `お` PNG 為 authoritative structural reference，明確替換舊 8-branch source topology，改為 upper cross、連續的 tall vertical/open asymmetric lower body、detached upper-right mark 三筆 clean center-lines。U+3049 `ぉ` 由新 `お` 以一般小平假名 0.72 scale／(0,-12) path 重建，不使用 yōon offset。Raster 只作來源證明，沒有直接安裝、autotrace 或使用外部日文字型輪廓
- Yōon small-kana optical positioning（Version 1.023）：將 U+3083 `ゃ`、U+3085 `ゅ`、U+3087 `ょ`、U+30E3 `ャ`、U+30E5 `ュ`、U+30E7 `ョ` 以逐字 post-scale translation 移向各自 960-unit full-width glyph cell 的左下光學位置。保留 0.72 scale、advance、來源大字 topology 與其他小假名；沒有 ligature、pair kerning、CSS／JS 位移或外部日文字型輪廓
- 壁／堅 vertical optical alignment（Version 1.023）：U+58C1 `壁` 與 U+5805 `堅` 各自以 source-identical derived copy 向上平移 45／35 units（dy 0 → +45／+35），使 optical center 分別為 365／354.5，對齊混合 CJK 行文字。輪廓 topology、scale、x 位置、advance、全域 ascent／descent 與 line metrics 不變；無 CSS／JS workaround
- Maintainer-handwritten や（Version 1.022）：依維護者新提供的 U+3084 `や` PNG 結構參考，明確授權只替換 `や` source topology；舊 7 branches 改為 compact hooked cross-stroke、分離的 upper mark 與長斜下行筆的 3-stroke center-line source。U+3083 `ゃ` 從新版 normalized `や` 以 0.72 scale 衝生，yōon 組合已驗證。Raster 不直接安裝，也未使用外部日文字型輪廓
- French OE ligatures（Version 1.021）：新增 U+0152 `OE`（`Œ`）與 U+0153 `oe`（`œ`），分別只由原始 `O`／`E` 與 `o`／`e` 手寫輪廓組成；來源 components 維持原生比例與 baseline，E/e 依 O/o 實際 ink width 的 10% 向左 tuck，advance 由 final ink bounds 加上來源 side bearing 確定性計算。兩者皆為衍生補寫字元，不是原版辰宇落雁體字形，也未使用任何外部字型輪廓
- Maintainer-handwritten き（Version 1.021）：依維護者新提供的 U+304D `き` PNG 結構參考，明確授權只替換 `き` source topology；12 個舊 fragmented branches 改為兩個斜升橫筆、一個長下行斜筆與一個分離下方 hook-to-horizontal 的 4-stroke center-line source。混排 QA 保留 0.96 scale 並將 optical transform 右移 24 units。Raster 不直接進入字型，final outline 仍由既有 variable-width renderer 產生；U+304E `ぎ` 自動以新版 `uni304D` + 原有 `uni3099` 組成，未重畫 dakuten 或修改全域 anchor
- Japanese Phase 1：完整現代平假名、片假名、小假名、預組合濁音／半濁音、U+3099／U+309A combining marks、U+309B／U+309C spacing marks、iteration marks、middle dot、長音與常用標點
- Kana legibility revision：重畫容易誤認的現代假名骨架，尤其讓 U+306E `の` 保持清楚開口，並強化 `お`／`ぬ`／`め`／`る` 及 `シ`／`ツ`／`ソ`／`ン` 的識別差異；仍未載入或複製外部字型輪廓
- Kana template/alignment revision：Version 1.011 不再把掃描表格中的 cell 位置當成字型 metrics；46 個基本平假名 center-line 各自重新置中到 (480,500)，結構 x/y 分別作 1.10／1.28 optical scale，再沿用 -145 units 的共同 build-time baseline shift。最終 verifier 直接比較平假名與來源中文字的 median optical center
- User-handwriting refined revision：維護者本人手寫 SVG 現在涵蓋完整 46 個現代基本平假名（Version 1.011 新增 わ／を／ん）。SVG 只作結構／比例來源，不再直接安裝 filled outline；預先整理的 center-line branches 位於 `kana_sources/user_handwriting_refined.py`
- Stable handwriting baseline（Version 1.013）：完整保留維護者的 46 個 `USER_HANDWRITING_REFINED` 平假名結構；`気／付` 保留原 glyph drawing，僅依 refined `け` 的實際 bounds 做 build-time 垂直 optical normalization
- Optical normalization（Version 1.014）：在 1.013 手寫結構外層逐字套用 scale／translation，不替換筆畫拓撲；全部小平假名由 normalization 後的大字以 0.72 比例衍生。Version 1.015 只將 U+3059 `す` 的水平 scale 由 1.04 增為 1.60，垂直 scale 保持 1.04，並將 optical center 向右、向下移。Version 1.016 將 U+3051 `け` 調至 scale_x 1.06／scale_y 1.00 並平移 +28 x／-26 y，U+3046 `う` 調至 scale_x 1.12／scale_y 1.08、向下平移 20 units，U+3053 `こ` 只向右平移 28 units；U+308F `わ` 是本版唯一明確授權的 source-topology 重寫，依使用者參考建立兩筆 center-line，並由現有 variable-width engine 產生輪廓；小字 `ゎ` 在 0.72 衍生後額外平移 +14 x／-14 y；其餘 45 字源拓撲不變
- 假名輪廓：46 個現代基本平假名以維護者本人手寫結構為骨架，再交由 repository 原有 variable-width handwriting renderer 產生最終 TrueType 輪廓；target center-line width 為 42–50 units，renderer 再加入 deterministic pressure/taper/handwritten terminals。小平假名從 refined base 確定性縮放，濁音／半濁音仍共用 base + mark components
- Stroke-weight harmonization（Version 1.017）：只在已驗收 center-line 與 optical transform 之後比例調整 `width` / `start_width` / `end_width`；大平假名 ×1.10，小平假名繼承 ×1.10，片假名 ×1.14，dakuten ×1.10，handakuten ×1.20，長音 `ー` ×1.10。`USER_HANDWRITING_REFINED` points／stroke topology 與逐字 optical scale/dx/dy 完全不變；iteration marks、`々`、`・`、`〆` 與 source-derived Han 不加粗
- 容 optical alignment（Version 1.018）：U+5BB9 `容` 保留官方來源 drawing，以 shared-Han derived copy 機制套用 scale_x/scale_y 1.00、dx +19.45、dy +35；advance 不變，不修改其他 Han 或 46 個 `USER_HANDWRITING_REFINED` 平假名 topology
- 奥 optical alignment（Version 1.020）：U+5965 `奥` 保留官方來源 drawing，以 U+5967 `奧` 為主要 browser reference，derived copy 套用 non-uniform scale_x 0.921976、scale_y 0.855348、dx +9、dy +34.5，再加 4-unit boundary embolden；advance 790，final ink 約 545.25 × 813.75、center 約 (395.375,353.875)，LSB／RSB 122／122，不修改其他 Han 或假名
- 濁點：兩個不等寬、略有壓力與角度差的短筆，視覺參考原字型 apostrophe、quotation-like strokes、semicolon 與中文點筆；未複製其他日本字型
- 半濁點：以不完全幾何、寬度與曲率略變的封閉手寫小圈重畫，視覺參考原字型 U+3002、口、日等圓／框形筆勢；未複製其他日本字型
- Japanese combining：U+3099 `uni3099` 與 U+309A `uni309A` advance 均為 0，加入 GDEF mark class 與 GPOS MarkBasePos；預組合與分解形式共用同一 mark contour 與 anchor delta
- Japanese special glyphs：Version 1.014 的 U+61D0 `懐` 結合原生 `懷` 上／左結構與等比例縮放定位的原生 `衣` 下部；U+3005 `々` 使用 project-local center-lines 並將右側缺口連成連續筆勢；U+5915 `夕` 完全不改。U+6C17 `気` 與 U+4ED8 `付` 仍只建立保留原來源輪廓的垂直 optical transform copy。Version 1.015 另為 U+604B `恋`、U+54C0 `哀`、U+5967 `奧`、U+512A `優`、U+5BC4 `寄` 建立保留 source drawing 的縮放／置中 derived copy；Version 1.016 以同機制將 U+5909 `変` 等比縮至 0.80、dx +19.25、dy +35，再對 derived outline 套用 8-unit boundary embolden 補償縮小後筆重。Version 1.018 為 U+5BB9 `容` 建立不縮放的 source-preserving copy，只平移 +19.45 x / +35 y；Version 1.020 為 U+5965 `奥` 建立 non-uniform source-preserving optical copy，以 0.921976 x / 0.855348 y 配合 +9 x / +34.5 y 與 4-unit boundary embolden 匹配 `奧`，advance 設為 790
- Known limitations：Phase 1 不保證所有 Jōyō Kanji 日本字形變體、vertical typesetting、ruby typography、完整 Ainu extensions、historical kana、half-width katakana 或所有標點變體；一般現代日文歌曲的假名部分應完整顯示
- Future Phase 2：依本機 TXT／LRC／JSON 歌詞的缺字頻率補足實際漢字，並個別審查 Japanese regional glyph variants；不抓取網路歌詞
- 補寫字元：U+00A1 `exclamdown`（`¡`）、U+00AB `guillemotleft`（`«`）、U+00BB `guillemotright`（`»`）、U+00BF `questiondown`、U+00C7 `Ccedilla`、U+00E7 `ccedilla`、U+0327 `uni0327`、U+00A8 `dieresis`、U+00DF `germandbls`、U+1E9E `uni1E9E`、U+0152 `OE`（`Œ`）、U+0153 `oe`（`œ`）
- U+0152 `OE`（`Œ`）：Version 1.021 新增的法文大寫連字，只以原字型大寫 `O` 與 `E` identity components 建構；`E` 依來源 bounds 向左重疊約 10% `O` ink width，維持來源 cap-height、baseline、stroke weight 與手寫節奏。用途包含 `Œuvre`／`ŒUVRE`，不再依賴瀏覽器 fallback
- U+0153 `oe`（`œ`）：Version 1.021 新增的法文小寫連字，只以原字型小寫 `o` 與 `e` identity components 建構；`e` 依來源 bounds 向左重疊約 10% `o` ink width，縮短一般 `o`→`e` 間距並保留兩個手寫 form 的可讀性。用途包含 `cœur`、`sœur`、`œuvre`、`bœuf`、`vœu`；未使用外部 outline、CSS fallback 或 JavaScript 文字替換
- German coverage：Ä Ö Ü／ä ö ü／ß ẞ，並同時支援 U+0308 `uni0308` 的分解表示；原始字型已存在六個 Umlaut 與 U+0308，保留其 cmap、原輪廓與 GDEF；1.040 僅調整 Ü／ü 雙點位置與對應分解定位
- U+00A8 `dieresis`：以 identity component 共享原字型 U+0308 `uni0308` 的兩個手寫點，advance 300、左右各約 60 units；不是外部字型或幾何圓
- U+0308 `uni0308`：沿用原始 zero advance、GDEF mark class 與既有 MarkBasePos。mark anchor <145 477>；base anchors A <272 622>、O <235 564>、U <174 595>、a <172 464>、o <153 420>、u <180 445>（1.040 的 U/u 僅針對雙點）
- Ä Ö Ü／ä ö ü：保留原字型既有 composite 結構，1.040 僅平移 Ü／ü 的雙點；各自由原始 A/O/U/a/o/u 加上 `uni0308` 組成，component transforms 分別為 +127/+145、+90/+87、+29/+118、+27/-13、+8/-57、+35/-32
- U+00DF `germandbls`：依使用者提供的字母表參考，直接沿用原字型 U+03B2 `beta` 的單一連續手寫輪廓與原生比例；維持獨立 glyph name／Unicode mapping，advance 391
- U+1E9E `uni1E9E`：使用同一原字型 `beta` 輪廓語言，水平 110%、垂直 74%、上移 204 units，使 descender 收入 capital zone，形成較寬的 beta-like 大寫版本，advance 430
- ß／ẞ 的 beta-like 方向是依最新視覺參考採用；沒有將 U+00DF／U+1E9E cmap 指向 Greek beta，也沒有修改 U+03B2。未使用 Arial、Times、Noto、Google Fonts 或任何其他外部字型輪廓
- U+00BF 第一版建構：將原始 U+003F `question` 機械式旋轉 180°
- U+00BF 光學修正：旋轉後整體平移 +3 x／-12 y font units，圓點再下移 8 units，使句首高度、左右留白及點與主筆間距更自然；不修改來源 glyph
- U+00A1 建構：將原始 U+0021 `exclam` 繞 advance 與 ink 中心旋轉 180°；transform `(-1,0,0,-1,215,658)`，不縮放、不改點、不修改來源 glyph
- U+00C7 建構：保留原始 U+0043 `C`，與新增的 U+00B8 `cedilla` 組成 composite glyph
- U+00E7 建構：保留原始 U+0063 `c`，與同一 U+00B8 `cedilla` 組成 composite glyph；cedilla transform 為 +81 x／+10 y，advance 與 side bearings 保持原始 c
- U+0327 建構：以 identity component 共享 U+00B8 `cedilla` 的同一精修輪廓來源；advance width 為 0，不作 spacing character
- U+0327 定位：保留原始 GPOS/GDEF，在既有 `mark` feature 附加 MarkBasePos lookup；C base anchor 為 <221 91>、c base anchor 為 <176 101>、mark anchor 為 <95 91>，分別重現 U+00C7 的 +126 x／0 y 與 U+00E7 的 +81 x／+10 y cedilla 位移
- HarfBuzz 驗證：在記憶體副本分別移除 U+00C7／U+00E7 cmap 以強制分解 shaping；C/c advances 471/345、`uni0327` advance 0、offsets -345/0 與 -264/+10，最終 mark origins 為 +126/0 與 +81/+10
- Unicode 表示：U+00C7／U+00E7 使用預組合 `Ccedilla`／`ccedilla`；U+0043／U+0063 + U+0327 保留分解 code points，經 GPOS 定位後得到相同 cedilla 造型、大小、光學中心與 26-unit gap
- Cedilla 第一版建構：原字型沒有 U+00B8 與 U+00E7，因此直接將 U+002C `comma` 向下定位
- Cedilla 光學修正：改用原始 U+003B `semicolon` 的下方手寫尾筆，水平 116%、垂直 82%、旋轉 -7°，再置於 C 的光學中心下方並保留 26 units 間距；comma、J、j、g、y 僅作同字型風格比較
- 美學限制：自動檢查只能驗證 bounds、留白、中心、碰撞與裁切；筆勢是否自然仍以多尺寸 proof 與瀏覽器人工目視為準
- Hinting：移除原始 TrueType hint bytecode；原始檔的 function definitions 超過 FreeType/Pillow 限制，輪廓、cmap、glyph 順序與 metrics 均保留
- FontForge：目前建置環境未安裝，未使用 FontForge GUI 或 scripting API
- fontTools：{fonttools_version}
- 建置指令：`python tools/font/build_supplement_font.py`
- 驗證指令：`python tools/font/verify_supplement_font.py`
- Proof 指令：`python tools/font/render_proof.py`

荃方位補寫體是基於辰宇落雁體，依 SIL Open Font License 1.1 製作的缺字補寫版本。本修改版由專案維護者獨立製作，不是原作者官方版本，也不代表原作者背書。
"""
    with OUTPUT_MODIFICATIONS.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(content)


def write_ofl() -> None:
    lines = SOURCE_LICENSE.read_text(encoding="utf-8").splitlines()
    with OUTPUT_OFL.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(line.rstrip() for line in lines) + "\n")


def main() -> int:
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        validate_inputs(manifest)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        font = TTFont(SOURCE_FONT, recalcBBoxes=True, recalcTimestamp=False)
        if "glyf" not in font or "hmtx" not in font:
            fail("This builder requires a TrueType glyf/hmtx source font")
        source_cmap = font.getBestCmap()
        for codepoint in (0x00A1, 0x00BF, 0x00C7, 0x00E7, 0x0327, 0x00A8, 0x00DF, 0x0152, 0x0153, 0x1E9E):
            if codepoint in source_cmap:
                fail(f"Source unexpectedly already contains U+{codepoint:04X}; review the migration before rebuilding")

        build_questiondown(font)
        build_cedilla_and_ccedilla(font)
        add_cedilla_mark_positioning(font)
        build_german_additions(font)
        build_oe_ligatures(font)
        japanese_metadata = build_japanese_phase1(font)
        japanese_override_metadata = build_user_japanese_overrides(font)
        build_french_guillemets(font)
        from quantum_symbols import build_quantum_symbols
        build_quantum_symbols(font)
        from math_refinement import refine_math
        refine_math(font)
        from katakana_junction_refinement import refine_katakana_junctions
        from handakuten_spacing import refine_handakuten_spacing
        refine_katakana_junctions(font)
        refine_handakuten_spacing(font)
        from german_ipa import build_german_ipa
        build_german_ipa(font)
        from umlaut_clearance import refine_umlaut_clearance
        refine_umlaut_clearance(font)
        from german_quotes import refine_german_quotes
        refine_german_quotes(font)
        # Append the new 1.044 glyph after every existing derived glyph so all
        # 1.043 glyph IDs remain stable.
        build_exclamdown(font)
        from han_you_refinement import refine_han_you
        refine_han_you(font)
        refine_fullwidth_square_brackets(font)
        from build_simulator_symbols import build_simulator_symbols
        build_simulator_symbols(font)
        from french_ipa import build_french_ipa
        build_french_ipa(font)
        build_gao_floret(font)
        set_name_records(font)
        remove_truetype_hinting(font)
        font["head"].fontRevision = float(VERSION)
        font["head"].modified = BUILD_TIMESTAMP
        if "DSIG" in font:
            del font["DSIG"]

        temp_ttf = OUTPUT_TTF.with_suffix(".tmp.ttf")
        temp_woff2 = OUTPUT_WOFF2.with_suffix(".tmp.woff2")
        font.save(temp_ttf, reorderTables=True)
        font.close()
        temp_ttf.replace(OUTPUT_TTF)

        webfont = TTFont(OUTPUT_TTF, recalcTimestamp=False)
        webfont.flavor = "woff2"
        webfont.save(temp_woff2, reorderTables=True)
        webfont.close()
        temp_woff2.replace(OUTPUT_WOFF2)

        write_ofl()
        write_modifications()
        print(f"Japanese Phase 1 added {len(japanese_metadata['added_characters'])} code points")
        print(f"Built {OUTPUT_TTF.relative_to(REPO_ROOT)}")
        print(f"Built {OUTPUT_WOFF2.relative_to(REPO_ROOT)}")
        return 0
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
