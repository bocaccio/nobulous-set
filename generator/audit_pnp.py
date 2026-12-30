"""Audit the print-and-play files themselves, page by page and cell by cell.

    python audit_pnp.py              # exit code = findings
    AUDIT_DPI=80 python audit_pnp.py # rasterise finer (default 50)

WHY THIS EXISTS, AND WHY IT IS NOT IN check_app_sync.py. The other checks
compare one SOURCE against another - the generator's tables against
CARD_MANIFEST.txt, the mod, the catalog, the rules. Every one of them
passed on 2026-12-10 while the BAT print-and-play printed 57 cards for a
58-card game, because the PDF a player actually prints was not one of the
things being compared. This reads that PDF. It is slow - about six
minutes, most of it pdftoppm - so it is a tool you reach for after a deck
is added, renamed or dropped, and not part of the routine suite.

Four questions, asked of the SHIPPED files rather than of the code that
wrote them:

  1. INVENTORY  is every deck the generators render in a print-and-play,
                and does every deck a print-and-play asks for exist?
  2. COUNTS     do the generator, CARD_MANIFEST.txt and tts/decks.py
                agree on how many cards each deck has, and on its grid
                and orientation?
  3. BACKS      do they agree on WHICH back each deck carries, and is
                each back image the colour its make_back call declares?
                The colour is MEASURED off the PNG, so the literal in
                the source cannot satisfy its own check.
  4. PAGES      rasterise every page of every file and match each of the
                nine cells against the card the pack order puts there.
                This is what catches an extra card, a missing one, the
                wrong back behind a front, and a back page whose columns
                were not mirrored for the long-edge flip.

The pages are compared by IMAGE, not by name or by count. A deck whose
cards all share a back would pass a name check with its pages in any
order; a 24x24 grey signature per cell will not, and it is the same test
for a flat card back and for a two-sided deck's own B-side art.

It reads generator/out/, which is what deploy.py promotes, and that is
the same file: out/, print-and-play/ and release/print/ were byte
identical when this was written, and deploy.py copies by hash.
"""
import ast
import io
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageStat

import gen
import pack

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FAIL = []


def text(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def bad(section, msg):
    FAIL.append("%-9s %s" % (section, msg))
    print("  FAIL  %s" % msg)


def ok(msg):
    print("  ok    %s" % msg)


# ------------------------------------------------------- the draft-kit decks
#
# THE EXEMPTION IS EMPTY AS OF 2026-12-27, and it is kept with its history
# because the history is the argument for ever naming one.
#
# A DRAFT KIT IS DELIBERATELY OUTSIDE THE SHIPPED REGISTRIES, and this audit
# did not know it. The AoS finale kit was in no pack.GAMES, no
# CARD_MANIFEST.txt and no catalog, on purpose: adding it to pack.GAMES makes
# check_app_sync.py demand it in catalog.json, which is written into the
# FROZEN lab, so the kit merged its own booklet with pypdf instead.
#
# SO THIS AUDIT HAD BEEN FAILING ON IT SINCE THE KIT EXISTED - ten complaints
# for the AoSD decks, twelve for the AoSF ones that replaced them - and a
# check that is permanently red is a check nobody reads. That was the whole
# reason to name the exemption rather than widen it: those decks were exempt
# from the two REGISTRY questions and from nothing else, still audited cell
# by cell, still counted, and their backs still colour checked.
#
# AND THEN THE DECKS STOPPED BEING A KIT. rules/aos.html describes the
# attrition finale, so the five AoSF_* decks are the shipped AoS ending: they
# are in pack.GAMES, in CARD_MANIFEST.txt and in catalog.json, the frozen
# lab's own catalog was rebuilt under them, and this audit asks them the two
# registry questions like any other deck. An exemption that outlives the
# reason for it is how a deck ends up printed and unprintable - which is
# exactly what it was papering over.
# AND IT IS NAMED AGAIN SINCE 2026-12-28, for NAP's Master Adept draft
# finale. Same two registry questions, same reason, and the reason is live
# this time rather than historical: these decks are deliberately NOT in
# pack.GAMES, because being there makes check_app_sync.py require a
# catalog.json entry and catalog.json is written into playtest/dist/, the
# FROZEN lab. The AoS kit paid that price on 2026-12-27 when its ending
# became the shipped one and the lab's catalog moved under it; a DRAFT
# ending beside a calibrated one is not worth moving the lab for.
#   SO THE EXEMPTION HAS A CONDITION ATTACHED: it lifts the day the Master
# Adept becomes NAP's ending and rules/nap.html describes it, which is the
# same change that would put these decks in pack.GAMES.
#   AND IT COSTS MORE THAN THE TWO QUESTIONS IT NAMES, which the comment
# above said for a year and which is not true. What it exempts is sections
# 1 and 2. Section 3 still colour checks the backs - it walks make_back
# calls, so build_napmaster.py is in that scan. But SECTION 4 READS THE
# FOUR print-and-play BOOKLETS, so a deck that is in none of them is not
# cell-audited AT ALL: it is not exempted from the page pass, it is simply
# outside it, which is worse because nothing says so in the output. The
# AoSD kit was in the same position for the four days it existed and the
# old wording here claimed otherwise.
#   WHAT STANDS IN ITS PLACE is build_napmaster.py's own verify(): each
# card rendered one per page, read back with pdftotext, every card's words
# asserted to be on its own page. That catches the thing section 4 is for -
# a card whose text overflowed onto its neighbour - and catches nothing
# about where a cell sits on a sheet.
KIT_PREFIXES = ()

# RENDERED, IN THE MOD, AND DELIBERATELY NOT PRINTED - a named list with the
# reason attached, which is what AGENTS.md asks for in place of widening a
# derived one.
#   NAP_FinalExams carries the SAME TWELVE exam names as NAPM_Examinations
# with the shipped Final Exam's targets and restrictions. rules/nap.html
# describes the Master Adept's day since 2026-12-30, so printing both would
# put two versions of one card in the NAP booklet - the AoS Assembly decks
# of 2026-12-27 exactly. It still RENDERS because tts/decks.py still carries
# it: startExam is kept and reached by nothing, as AoS's startAdvanced is,
# and simulation/nap.py models that ending, so it is the only NAP figure in
# this repository that means anything.
#   SO THE DECK IS NOT A LEFTOVER AND THIS IS NOT AN EXEMPTION FROM THE
# QUESTION - it is the answer to it, written down. Delete the entry the day
# the deck stops being rendered, and the inventory arm will say so.
NOT_PRINTED = {
    "NAP_FinalExams": "the shipped Final Exam, modelled and in the mod, "
                      "reprinted as NAPM_Examinations",
}


def is_kit(stem):
    return stem.startswith(KIT_PREFIXES)


def note(msg):
    print("  note  %s" % msg)


# ---------------------------------------------------------------- sources

def manifests():
    out = {}
    for f in sorted(os.listdir(gen.OUT)):
        if f.endswith("_cards.json"):
            out[f[:-11]] = json.load(
                io.open(os.path.join(gen.OUT, f), encoding="utf-8"))
    return out


def card_manifest():
    """stem -> (grid, orientation, back spec) out of CARD_MANIFEST.txt."""
    out = {}
    for line in text("CARD_MANIFEST.txt").splitlines():
        m = re.match(r"\s{2}(\w+)\s+(\d+x\d+)\s+(portrait|landscape)\s+(.*?)\s*$",
                     line)
        if m:
            out[m.group(1)] = (m.group(2), m.group(3), m.group(4))
    return out


def mod_decks():
    """key -> (count, back) read out of tts/decks.py without importing it.

    'unique' is that file's sentinel for a two-sided deck - every card
    has its own B-side and the sheet is <key>_TTS_back.png - so it is
    resolved here rather than compared as if it were a back stem.
    """
    out = {}
    for node in ast.walk(ast.parse(text("tts/decks.py"))):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "dict"):
            continue
        kw = {k.arg: k.value for k in node.keywords}
        if "key" not in kw or "count" not in kw:
            continue
        try:
            key, cnt = ast.literal_eval(kw["key"]), ast.literal_eval(kw["count"])
        except Exception:
            continue
        back = None
        if "back" in kw:
            try:
                back = ast.literal_eval(kw["back"])
            except Exception:
                back = "<expr>"
        if back == "unique":
            back = key + "_TTS_back"
        out[key] = (cnt, back)
    return out


def declared_back_colours():
    """back stem -> (hex, which build script, the source expression).

    Module constants and gen.ACCENT[...] are resolved. A colour this
    cannot read is REPORTED rather than guessed, so an unreadable one is
    a finding and not a silent pass.
    """
    out = {}
    for f in ("build_bat.py", "build_nap.py", "build_aos.py", "build_nrj.py",
              "build_aosfinale.py", "build_napmaster.py"):
        src = text("generator/" + f)
        tree = ast.parse(src)
        consts = {}
        for node in tree.body:
            if (isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name)):
                try:
                    consts[node.targets[0].id] = ast.literal_eval(node.value)
                except Exception:
                    pass
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "make_back" and len(node.args) >= 4):
                continue
            try:
                stem = ast.literal_eval(node.args[0])
            except Exception:
                continue
            c, val = node.args[3], None
            if isinstance(c, ast.Constant):
                val = c.value
            elif isinstance(c, ast.Name):
                val = consts.get(c.id)
            elif isinstance(c, ast.Subscript):
                try:
                    base, key = c.value.id, ast.literal_eval(c.slice)
                except Exception:
                    base = key = None
                if base == "ACCENT":
                    val = gen.ACCENT.get(key)
                elif base in consts:
                    val = consts[base].get(key)
            out[stem] = (val, f, ast.get_source_segment(src, c))
    return out


# ---------------------------------------------------------------- measuring

def modal_colour(im, border=0.06):
    """The flat field colour of a card back: the modal pixel of its rim.

    The rim, not the whole image: every back also carries white text and
    a rule, and a two-sided card's B-side carries art.
    """
    im = im.convert("RGB")
    w, h = im.size
    bw, bh = max(1, int(w * border)), max(1, int(h * border))
    best = (0, (0, 0, 0))
    counts = {}
    for box in ((0, 0, w, bh), (0, h - bh, w, h), (0, 0, bw, h), (w - bw, 0, w, h)):
        for n, px in im.crop(box).resize((20, 20), Image.NEAREST).getcolors(400):
            counts[px] = counts.get(px, 0) + n
    for px, n in counts.items():
        if n > best[0]:
            best = (n, px)
    return best[1]


def hexrgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def near(a, b, tol=6):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def sig(im, n=24):
    return im.convert("L").resize((n, n), Image.LANCZOS)


def diff(a, b):
    """Mean absolute grey difference of two card images, 0 = identical."""
    return ImageStat.Stat(ImageChops.difference(sig(a), sig(b))).mean[0]


# ---------------------------------------------------------------- 1 inventory

print("\n1. INVENTORY - every deck in a print-and-play, every packed deck real")
MF = manifests()
packed = {}
for g, decks in pack.GAMES.items():
    for stem, label in decks:
        if stem in packed:
            bad("inventory", "%s is packed twice: %s and %s" % (stem, packed[stem], g))
        packed[stem] = g

for stem in sorted(MF):
    if stem not in packed:
        if is_kit(stem):
            note("%s is a draft-kit deck: its own booklet, not pack.GAMES"
                 % stem)
            continue
        if stem in NOT_PRINTED:
            note("%s is rendered and not printed: %s"
                 % (stem, NOT_PRINTED[stem]))
            continue
        bad("inventory", "%s is rendered (%d card(s)) but is in NO print-and-play"
            % (stem, MF[stem]["count"]))
for stem in sorted(packed):
    if stem not in MF:
        bad("inventory", "%s is packed into %s but has no manifest in out/"
            % (stem, packed[stem]))
if not FAIL:
    ok("%d rendered decks, %d packed, and the two sets are the same"
       % (len(MF), len(packed)))

# ---------------------------------------------------------------- 2 counts

print("\n2. COUNTS - the generator, CARD_MANIFEST.txt and the mod agree")
CM, MOD = card_manifest(), mod_decks()
total = 0
for stem in sorted(MF):
    m = MF[stem]
    total += m["count"]
    grid = "%dx%d" % (m["cols"], m["rows"])
    if stem not in CM:
        if is_kit(stem):
            note("%s is a draft-kit deck: not in CARD_MANIFEST.txt" % stem)
            continue
        bad("counts", "%s is not in CARD_MANIFEST.txt" % stem)
    else:
        g, orient, _ = CM[stem]
        if g != grid:
            bad("counts", "%s grid: generator %s, CARD_MANIFEST %s" % (stem, grid, g))
        want = "landscape" if m["landscape"] else "portrait"
        if orient != want:
            bad("counts", "%s orientation: generator %s, CARD_MANIFEST %s"
                % (stem, want, orient))
    if stem in MOD and MOD[stem][0] != m["count"]:
        bad("counts", "%s count: generator %d, mod %d"
            % (stem, m["count"], MOD[stem][0]))
ok("%d cards across %d decks" % (total, len(MF)))

# ---------------------------------------------------------------- 3 backs

print("\n3. BACKS - the same back everywhere, in the colour it declares")
DEC = declared_back_colours()
for stem in sorted(MF):
    b = MF[stem]["back"]
    names = sorted(set(b if isinstance(b, list) else [b])) if b else []
    if stem in CM:
        spec = CM[stem][2]
        # CARD_MANIFEST writes a two-sided deck's back as "unique (side
        # B)" rather than naming the sheet, which is the same fact in
        # prose.
        two_sided = bool(names) and names[0].endswith("_TTS_back.png")
        for n in ([] if two_sided and "unique" in spec else names):
            if n[:-4] not in spec:
                bad("backs", "%s back %s is not in its CARD_MANIFEST line (%r)"
                    % (stem, n, spec))
    if stem in MOD and MOD[stem][1]:
        want = MOD[stem][1] + ".png"
        if names and want not in names:
            bad("backs", "%s back: generator %s, mod %s" % (stem, names, want))

seen = set()
for stem in sorted(MF):
    b = MF[stem]["back"]
    for n in (b if isinstance(b, list) else [b]) if b else []:
        seen.add(n)

for n in sorted(seen):
    p = os.path.join(gen.OUT, n)
    if not os.path.exists(p):
        bad("backs", "%s is named by a deck but is not in out/" % n)
        continue
    st = n[:-4]
    if st not in DEC:
        if st.endswith("_TTS_back"):
            note("%s is a two-sided deck's own B-side sheet" % n)
            continue
        bad("backs", "%s has no make_back call" % n)
        continue
    want, where, expr = DEC[st]
    got = modal_colour(Image.open(p))
    if want is None:
        bad("backs", "%s colour could not be read from %s (%s)" % (n, where, expr))
    elif not near(got, hexrgb(want)):
        bad("backs", "%s is rgb%s on the page but declares %s (%s in %s)"
            % (n, got, want, expr, where))
    else:
        fam = next((f for f in ("BAT", "NAP", "AoS", "NRJ") if "_%s_" % f in st), None)
        tag = (" = ACCENT[%s]" % fam
               if fam and want.lower() == gen.ACCENT[fam].lower() else "")
        ok("%-32s %s%s" % (n, want, tag))

for f in sorted(os.listdir(gen.OUT)):
    if f.startswith("CardBack_") and f.endswith(".png") and f not in seen:
        bad("backs", "%s is rendered but no deck prints it" % f)

# ---------------------------------------------------------------- 4 pages

print("\n4. PAGES - every cell of every file is the card that belongs there")
R = int(os.environ.get("AUDIT_DPI", "50"))
# The threshold is generous because the comparison is a rasterised page
# against the source PNG - JPEG-free, but resampled twice. Measured
# 2026-12-10 the worst honest cell across all four files was 8.4 and a
# WRONG card reads 30 and up, so 14 sits in open ground between them.
TOL = 14


def expected(game):
    """[(front, back, label, n, stem)] in pack order, rotated as packed."""
    cards = []
    for stem, label in pack.GAMES[game]:
        deck, m = pack.deck_cards(stem)
        if deck is None:
            continue
        for n, (front, back) in enumerate(deck, 1):
            if m["landscape"]:
                front = front.rotate(90, expand=True)
                back = back.rotate(90, expand=True) if back is not None else None
            cards.append((front, back, label, n, stem))
    return cards


for game in ("BAT", "NAP", "AoS", "NRJ"):
    pdf = os.path.join(gen.OUT, "NobulousSet_%s_PnP.pdf" % game)
    if not os.path.exists(pdf):
        bad("pages", "%s has no print-and-play file" % game)
        continue
    cards = expected(game)
    pw, ph, cols, rows, ox, oy = lay = gen.pnp_layout(cards[0][0].size)
    per = cols * rows
    cw, ch = cards[0][0].size

    tmp = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-r", str(R), "-png", pdf, os.path.join(tmp, "p")],
                   check=True, capture_output=True)
    pages = sorted(os.listdir(tmp))

    # pack.py emits a page of fronts, then its page of backs when every
    # card on it has one. Rebuilding that sequence here is what makes a
    # page count meaningful: a missing back page shifts everything after
    # it, and the cell comparison says so rather than the count.
    want_pages = []
    for i in range(0, len(cards), per):
        chunk = cards[i:i + per]
        want_pages.append(("front", chunk))
        if all(c[1] is not None for c in chunk):
            want_pages.append(("back", chunk))
    if len(pages) != len(want_pages):
        bad("pages", "%s: %d pages in the PDF, %d expected"
            % (game, len(pages), len(want_pages)))

    s = float(R) / gen.DPI
    worst, worst_at, checked, blanks = 0.0, None, 0, 0
    for pi, (kind, chunk) in enumerate(want_pages):
        if pi >= len(pages):
            break
        pg = Image.open(os.path.join(tmp, pages[pi]))
        for j in range(per):
            col, row = j % cols, j // cols
            # A back page is mirrored about the grid's centre, which is
            # what a long-edge duplex flip does. Reading the expected
            # card through that mapping is the only test of it there is.
            src = row * cols + (cols - 1 - col) if kind == "back" else j
            x0, y0 = int((ox + col * cw) * s), int((oy + row * ch) * s)
            cell = pg.crop((x0, y0, x0 + int(cw * s), y0 + int(ch * s)))
            if src >= len(chunk):
                m = modal_colour(cell, .4)
                if not near(m, (255, 255, 255), 12):
                    bad("pages", "%s page %d cell %d should be empty, is rgb%s"
                        % (game, pi + 1, j + 1, m))
                blanks += 1
                continue
            want = chunk[src][0] if kind == "front" else chunk[src][1]
            d = diff(cell, want)
            checked += 1
            if d > worst:
                worst, worst_at = d, "%s page %d cell %d (%s %d %s)" % (
                    game, pi + 1, j + 1, chunk[src][2], chunk[src][3], kind)
            if d > TOL:
                # Not the card the pack order puts here. Say what it IS,
                # because "wrong card" and "wrong PLACE" look the same
                # until you know which card turned up instead.
                alt = min(((diff(cell, c[0] if kind == "front" else c[1]), c)
                           for c in chunk
                           if kind == "front" or c[1] is not None),
                          key=lambda t: t[0])
                bad("pages", "%s page %d cell %d: expected %s %d (%s), diff %.1f; "
                             "closest is %s %d (diff %.1f)"
                    % (game, pi + 1, j + 1, chunk[src][2], chunk[src][3],
                       chunk[src][4], d, alt[1][2], alt[1][3], alt[0]))
    ok("%-4s %2d pages, %3d cells matched, %d blank; worst diff %.1f at %s"
       % (game, len(pages), checked, blanks, worst, worst_at))

print("\n%d finding(s)" % len(FAIL))
for f in FAIL:
    print("  " + f)
sys.exit(len(FAIL))
