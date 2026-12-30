"""Promote generator/out/ into the trees that ship, and cut the releases.

    python deploy.py                 # promote, and report anything stale
    python deploy.py --prune         # also delete the stale files
    python deploy.py --release       # also write release/tts and release/print

AGENTS.md: "images/ and the card/rule copies under playtest/dist/assets/ are
generated or deployment output. Do not treat copied assets as masters." Until
2026-10-31 nothing performed that copy, so it was done by hand, and the trees
drifted apart twice - once with images/ BEHIND playtest/dist/assets/, which is
the copy being ahead of the master, and once when a deck was renamed and its
old sheet stayed behind in every destination.

What goes where:

  images/                 every deck sheet and card back, plus ControlPanel.
                          This is what the TTS mod's BASE_URL serves.
  playtest/dist/assets/   the same sheets, plus the rule PDFs the lab links.
  print-and-play/         the four PnP PDFs, any KIT booklet, and the
                          contents file. NOT committed and NOT published -
                          see .gitignore. They live on Jon's machine and
                          are rebuilt here.

The set of sheets is not hardcoded: it is read out of the *_cards.json
manifests that render_deck writes, so a deck that is renamed, added or
dropped is picked up without editing this file. That is what makes --prune
safe, and --prune is what the rename of NRJ_NAP_ImpostorTasks needed.

The releases differ only in resolution, which is the whole reason to cut two:

  release/print/   300 DPI, exactly as rendered. The PnP PDFs, the rules, and
                   the full-size sheets for anyone cutting from the sheet.
  release/tts/     the same sheets scaled so neither side exceeds 4096 px.
                   Tabletop Simulator will not render more than that, so the
                   extra pixels are upload time and cache for nothing - a
                   10000 px NAP_Tasks sheet is 1000 px a card where TTS shows
                   about 400. The mod JSON and its image list go with them.
"""
import io
import json
import os
import re
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")

IMAGES = os.path.join(ROOT, "images")
ASSETS = os.path.join(ROOT, "playtest", "dist", "assets")
PNP = os.path.join(ROOT, "print-and-play")
RULES = os.path.join(ROOT, "rules")
RELEASE = os.path.join(ROOT, "release")

# TTS will not render a texture larger than this on the hardware most people
# have, so a sheet above it costs upload and cache for pixels nobody sees.
TTS_MAX = 4096
# Sheets are big; Pillow's decompression-bomb guard is aimed at untrusted
# input and these are ours.
Image.MAX_IMAGE_PIXELS = None

# Lives in images/ and is not built by a build_*.py, so it is kept rather
# than copied and never pruned. It DOES have a source now: make_panel.py
# draws it. It was a hand-drawn PNG printing THE NOBULOUS SET and three
# game names, every one of which refreshPanel then covered with buttons.
# Its ASPECT is load-bearing - the tile is "Stretch": true, so the image's
# proportions are the panel's local space.
# WHAT THE TTS MOD NEEDS, READ OFF THE MOD'S OWN LIST. This was
# "ControlPanel.png" plus anything starting with NAP_Table, which was
# true when NAP had the only overlay; BAT, AoS and the Imposter
# scenario each got one of their own, and the readout plate makes
# five images this would have pruned the moment anyone ran --prune.
# tts/REQUIRED_IMAGES.txt is written by build_mod.py as it builds the
# save, so it cannot fall behind what the save asks for.
def _tts_images():
    path = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "tts", "REQUIRED_IMAGES.txt")
    if not os.path.exists(path):
        raise SystemExit("%s is missing - run tts/build_mod.py first" % path)
    out = set()
    for line in io.open(path, encoding="utf-8"):
        m = re.match(r"\s+(\S+\.(?:png|jpg))\s", line)
        if m:
            out.add(m.group(1))
    if not out:
        raise SystemExit("%s names no images" % path)
    return tuple(sorted(out))


EXTRA_IMAGES = _tts_images()
# Anything living in playtest/dist/assets with no source in rules/ would be
# named here and kept rather than pruned. It held AoS_Full_Rules.pdf until
# 2026-11-05: a 17 September "Full rules" PDF that nothing linked, that
# --prune could not remove because this tuple protected it by name, and that
# the lab served at HTTP 200 regardless. It contradicted the shipping
# rulebook on seven points - including printing "An element may receive no
# dice and will then fail", the sentence the allocation floor replaced - so
# a reader who found it got the old game. Deleted; keep this empty unless
# something genuinely has no source and genuinely has to ship.
ASSET_KEEP = ()
GAMES = ("BAT", "NAP", "AoS", "NRJ")

# A KIT BOOKLET IS NOT A GAME, AND FOR FOUR DAYS IT WAS ALSO NOT PRINTABLE.
# The PnP file list above is built from GAMES, so a deck outside pack.GAMES
# reaches images/ and playtest/dist/assets/ (both derived from the card
# manifests) and reaches print-and-play/ NEVER. build_napmaster.py merged
# NAPM_Kit_PnP.pdf into out/ on 2026-12-28 and it sat there: the Master
# Adept's 14 cards were in the mod, in the manifests and on the sheets, and
# in no booklet a player could print. THE WAKE-UP CARD EXACTLY, one level
# up - that deck was right in every source and in no pack.GAMES; this
# booklet is right in out/ and in no copy list.
#   A NAMED LIST WITH ITS REASON, not a glob of out/. AGENTS.md: --prune
# "CANNOT DROP A DECK YOU ONLY STOPPED RENDERING", so a glob would go on
# shipping a retired kit's leftover booklet for ever. The cost of naming
# them is that the next kit needs an edit here, which is the thing that
# went wrong in the first place - so _check_kits() below makes that edit
# a RED CHECK rather than a missing booklet.
# EMPTY SINCE 2026-12-30: NAPM_Kit_PnP.pdf was the only entry and
# the Master Adept joined pack.GAMES, so its cards are in the NAP
# booklet now. The machinery stays - a kit is a thing this set has
# had twice - and _check_kits() still refuses a booklet in out/ that
# nothing names, which is what would happen to the next one.
KIT_PNP = ()


def _check_kits():
    """Refuse to promote if a kit booklet is unlisted, unbuilt or unlisted
    in the contents file a player reads.

    ALL THREE ARMS ARE THE SAME BUG SEEN FROM DIFFERENT SIDES: a booklet
    that exists and nothing ships, a booklet listed here and never built,
    and a booklet shipped that PNP_CONTENTS.txt does not name. The third
    one matters because pack.py writes that file, so running pack.py
    before the kit builders leaves a booklet in the box with nothing
    telling the player it is there.
    """
    bad = []
    found = {f for f in os.listdir(OUT) if f.endswith("_Kit_PnP.pdf")}
    for f in sorted(found - set(KIT_PNP)):
        bad.append("out/%s is a kit booklet no copy list names: add it to "
                   "KIT_PNP in deploy.py" % f)
    for f in KIT_PNP:
        if f not in found:
            bad.append("KIT_PNP names %s and out/ does not hold it: build "
                       "its kit, or drop it from the list" % f)
    contents = os.path.join(OUT, "PNP_CONTENTS.txt")
    if os.path.exists(contents):
        text = open(contents, encoding="utf-8").read()
        for f in KIT_PNP:
            if f in found and f not in text:
                bad.append("out/PNP_CONTENTS.txt does not name %s: re-run "
                           "pack.py after building the kit" % f)
    for line in bad:
        print("  KIT  %s" % line)
    return len(bad)


def sheets():
    """Every PNG the decks need, read from the manifests render_deck wrote."""
    want = set()
    for f in sorted(os.listdir(OUT)):
        if not f.endswith("_cards.json"):
            continue
        d = json.load(io.open(os.path.join(OUT, f), encoding="utf-8"))
        want.add(d["sheet"])
        if d.get("backIsSheet"):
            want.add(d["sheet"].replace("_TTS.png", "_TTS_back.png"))
        elif isinstance(d.get("back"), list):
            # A sheet whose cards do not all share one back records them per
            # card. NOTHING USES THIS SINCE 2026-12-10: NAP_SlotsFINF was
            # the only such sheet and FINF left the game, taking its second
            # back with it. The branch stays because it is general and a
            # deck could want it again; what is gone is the claim that one
            # does, which is the part that would have aged into a lie.
            want.update(d["back"])
        elif d.get("back"):
            want.add(d["back"])
    return want


def copy(src, dst, report):
    """Copy only when the bytes differ, so a no-op deploy says so."""
    if not os.path.exists(src):
        report.append("MISSING SOURCE  %s" % os.path.relpath(src, ROOT))
        return 0
    if os.path.exists(dst) and (io.open(src, "rb").read()
                                == io.open(dst, "rb").read()):
        return 0
    shutil.copyfile(src, dst)
    report.append("  wrote  %s" % os.path.relpath(dst, ROOT))
    return 1


def prune(folder, keep, report, doit):
    """Anything in a destination that nothing produces any more."""
    gone = [f for f in sorted(os.listdir(folder))
            if os.path.isfile(os.path.join(folder, f)) and f not in keep]
    for f in gone:
        if doit:
            os.remove(os.path.join(folder, f))
        report.append("  %s  %s" % ("removed" if doit else "STALE  ",
                                    os.path.join(os.path.relpath(folder, ROOT),
                                                 f)))
    return gone


def promote(doit_prune):
    want = sheets()
    report, n = [], 0
    for f in sorted(want):
        n += copy(os.path.join(OUT, f), os.path.join(IMAGES, f), report)
    for f in sorted(want):
        n += copy(os.path.join(IMAGES, f), os.path.join(ASSETS, f), report)
    for f in sorted(os.listdir(RULES)):
        if f.endswith(".pdf"):
            n += copy(os.path.join(RULES, f), os.path.join(ASSETS, f), report)
    for g in GAMES:
        f = "NobulousSet_%s_PnP.pdf" % g
        n += copy(os.path.join(OUT, f), os.path.join(PNP, f), report)
    for f in KIT_PNP:
        n += copy(os.path.join(OUT, f), os.path.join(PNP, f), report)
    n += copy(os.path.join(OUT, "PNP_CONTENTS.txt"),
              os.path.join(PNP, "PNP_CONTENTS.txt"), report)

    rule_pdfs = {f for f in os.listdir(RULES) if f.endswith(".pdf")}
    stale = prune(IMAGES, want | set(EXTRA_IMAGES), report, doit_prune)
    stale += prune(ASSETS, want | rule_pdfs | set(ASSET_KEEP), report,
                   doit_prune)
    stale += prune(PNP, {"NobulousSet_%s_PnP.pdf" % g for g in GAMES}
                   | set(KIT_PNP) | {"PNP_CONTENTS.txt"}, report, doit_prune)

    print("promote: %d sheet(s) and file(s) written, %d stale"
          % (n, len(stale)))
    for line in report:
        print(line)
    if stale and not doit_prune:
        print("\n  re-run with --prune to delete the files marked STALE")
    return want


def release(want):
    print("\nrelease:")
    for sub in ("print", "tts"):
        d = os.path.join(RELEASE, sub)
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)

    pr = os.path.join(RELEASE, "print")
    big = 0
    for f in sorted(want):
        shutil.copyfile(os.path.join(IMAGES, f), os.path.join(pr, f))
        big += os.path.getsize(os.path.join(pr, f))
    for g in GAMES:
        f = "NobulousSet_%s_PnP.pdf" % g
        shutil.copyfile(os.path.join(PNP, f), os.path.join(pr, f))
    for f in KIT_PNP:
        shutil.copyfile(os.path.join(PNP, f), os.path.join(pr, f))
    shutil.copyfile(os.path.join(PNP, "PNP_CONTENTS.txt"),
                    os.path.join(pr, "PNP_CONTENTS.txt"))
    for f in sorted(os.listdir(RULES)):
        if f.endswith(".pdf"):
            shutil.copyfile(os.path.join(RULES, f), os.path.join(pr, f))

    tt = os.path.join(RELEASE, "tts")
    small, scaled = 0, 0
    for f in sorted(want):
        im = Image.open(os.path.join(IMAGES, f))
        w, h = im.size
        k = min(1.0, float(TTS_MAX) / max(w, h))
        if k < 1.0:
            im = im.resize((max(1, int(round(w * k))),
                            max(1, int(round(h * k)))), Image.LANCZOS)
            scaled += 1
            # The art is flat colour over large areas, which is why a 300 DPI
            # sheet of 21 million pixels is under 3 MB: PNG's filters predict
            # a flat run almost perfectly. LANCZOS puts an interpolated ramp
            # on every edge and destroys that - resizing ALONE made this
            # folder bigger than the 300 DPI one. Quantising back to a
            # palette restores the flat runs and costs nothing visible at
            # about 400 px a card, which is all TTS draws.
            im = im.quantize(colors=256, method=Image.MEDIANCUT,
                             dither=Image.NONE)
        im.save(os.path.join(tt, f), optimize=True)
        small += os.path.getsize(os.path.join(tt, f))
    for f in ("NobulousSet.json", "REQUIRED_IMAGES.txt"):
        src = os.path.join(ROOT, "tts", f)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(tt, f))

    print("  release/print  %d sheets at 300 DPI, %d PnP PDFs, "
          "%d rulebooks  (%.1f MB of sheets)"
          % (len(want), len(GAMES),
             len([f for f in os.listdir(RULES) if f.endswith(".pdf")]),
             big / 1e6))
    print("  release/tts    %d sheets, %d scaled to <= %d px  (%.1f MB, "
          "%.0f%% of print)"
          % (len(want), scaled, TTS_MAX, small / 1e6, 100.0 * small / big))


def main():
    args = sys.argv[1:]
    for d in (IMAGES, ASSETS, PNP):
        if not os.path.isdir(d):
            os.makedirs(d)
    # BEFORE ANYTHING IS COPIED. A kit booklet that reaches no box is the
    # defect this guards, and the fix is worthless if a promote that found
    # one went on to ship everything else and printed success underneath.
    if _check_kits():
        print("promote: refused, the kit booklets above are not shippable")
        return 1
    want = promote("--prune" in args)
    if "--release" in args:
        release(want)
    return 0


if __name__ == "__main__":
    sys.exit(main())
