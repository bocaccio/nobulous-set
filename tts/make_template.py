"""Draw the table layout as PNG templates, to paint a background over.

    python3 make_template.py          -> tts/templates/*.png

One image per game plus one of everything together, all at the same
scale and registration, so they can be stacked as layers.

WHERE THE POSITIONS COME FROM. Not from a list kept here - from running
the mod. test_setup.py already embeds the real lua.lua and a stub of the
TTS object API, so this presses each setup button and draws what the
script actually dealt: card footprints, the snap points beside the Time
Slots, and the dice out of the built save. A template that was typed out
separately would be wrong the first time a row moved, and it would be
wrong silently, which is the whole problem this repo keeps having with
numbers written down twice.

THE FELT IS WHAT BUILD_MOD SAYS IT IS - 56.5 by 36.1, x +/-28.25 and
z -18.21 to 17.89 - because that is what Jon sized the mat to at the
table. At 50 px per unit the image is 2825 x 1805, drawn with world x
-28.25 on the left edge and world z 17.89 at the top; TTS's +z runs
away from the player, which is up on the page.

Getting that rectangle right is not cosmetic. The mat is stretched over
it, so a picture drawn for a different one puts every printed box
somewhere the cards are not - which is exactly what happened when the
mat was widened to the table and the drawing was not redrawn to match.

TEXT IS DRAWN FROM GLYPH OUTLINES (tts/glyphs.py), not by Pillow:
Windows Smart App Control blocks Pillow's unsigned text DLL on this
machine, and without this module the overlay could not be redrawn at
all.
"""
import hashlib
import io
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import glyphs                                            # noqa: E402
import test_setup as T                                   # noqa: E402
from build_mod import (EXHAUSTED, FELT_X0, FELT_X1,      # noqa: E402
                       FELT_Z0, FELT_Z1)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "templates")

PX = 50.0                     # pixels per table unit
X0, X1 = FELT_X0, FELT_X1
Z0, Z1 = FELT_Z1, FELT_Z0     # top, bottom
W = int(round((X1 - X0) * PX))
H = int(round((Z0 - Z1) * PX))

FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "fonts", "DejaVuSans-Bold.ttf")

INK = (235, 232, 224, 235)    # card outlines
SNAP = (235, 232, 224, 150)   # the spaces you drop a card into
DICE = (235, 232, 224, 120)
BACK = (0, 0, 0, 0)           # transparent, for painting over
# TTS DOES NOT HONOUR A TILE'S ALPHA: a transparent PNG on a Custom_Tile
# comes out black, which is what the first overlay did to the table. So
# the copy that ships needs a background of its own - this one, which
# Jon supplied. It arrives portrait and is turned, scaled to cover and
# cropped from the middle.
# ONE FELT, OR ONE PER GAME. Each game's overlay is its own tile in
# its own bag, so they CAN be different pictures - they were, for a
# while: gold for BAT, green for AoS, magenta for the Imposter
# scenario. Jon preferred the turquoise everywhere, so that is what
# they all use.
#
# A game still gets its own by having its own file. Drop a
# felt_AoS.jpg in beside this and AoS uses it; nothing here has to
# change, and nothing has to be remembered for the three that do
# not have one.
#
# THE SHAPE IS NOT A MATTER OF TASTE. The cover-and-crop onto the
# table keeps whatever fits and throws the rest away, so a source
# of a different shape loses a different amount: the gold arrived a
# fifth taller than the rest and its dark border landed somewhere
# else until it was cut to match. 1318 x 2000 is what they are.
FELT = os.path.join(HERE, "felt.jpg")
TEXTURE = dict(
    (g, os.path.join(HERE, "felt_%s.jpg" % g)
        if os.path.exists(os.path.join(HERE, "felt_%s.jpg" % g))
        else FELT)
    for g in ("BAT", "NAP", "AoS", "IMP"))
# Light lines for the transparent templates, which get painted over on
# whatever background you like; dark ones for the parchment, which they
# would otherwise vanish into.
PALE = {"ink": (235, 232, 224, 235), "snap": (235, 232, 224, 150),
        "text": (235, 232, 224, 170)}
# White on the table texture, which is dark: the parchment wanted dark
# ink and this one wants the opposite.
DARK = {"ink": (255, 255, 255, 235), "snap": (255, 255, 255, 180),
        "text": (255, 255, 255, 225)}
# AND DARK AGAIN FOR A LIGHT FELT. BAT's gold is bright through the
# middle where the others are not, and white lines disappear into it.
# Which ink a game gets is a property of its felt, so it is chosen here
# beside them rather than at each call - and chosen by MEASURING the
# felt rather than by eye, so a recoloured texture gets the right ink
# without anyone remembering to change it.
SEPIA = {"ink": (48, 30, 6, 245), "snap": (48, 30, 6, 205),
         "text": (48, 30, 6, 235)}


def ship_pen(game):
    """White on a dark felt, sepia on a light one."""
    im = Image.open(TEXTURE[game]).convert("L")
    w, h = im.size
    mid = [im.getpixel((x, y))
           for x in range(w // 4, 3 * w // 4, 40)
           for y in range(h // 4, 3 * h // 4, 40)]
    return dict(SEPIA if sum(mid) / float(len(mid)) > 140 else DARK)
PEN = dict(PALE)
LINE = 5
RADIUS = 14

GAMES = ("BAT", "NAP", "AoS", "IMP")

# Where the exhausted-dice corner has to stop on BAT, set by
# draw_bat from the script's own Chip position.
BAT_STOP = None
BAT_START = None


def px(x, z):
    return ((x - X0) * PX, (Z0 - z) * PX)


def trim_dark(im, floor=28):
    """Cut the near-black border off a scanned texture.

    The supplied parchment has black edges. Turned and cropped to the
    table they landed down the right-hand side as a band, which looks
    like a bug in the overlay rather than the edge of a photograph.
    """
    g = im.convert("L")
    w, h = g.size
    rows = [sum(g.getpixel((x, y)) for x in range(0, w, 7)) / float(len(range(0, w, 7)))
            for y in range(h)]
    cols = [sum(g.getpixel((x, y)) for y in range(0, h, 7)) / float(len(range(0, h, 7)))
            for x in range(w)]
    top = next((i for i, v in enumerate(rows) if v > floor), 0)
    bot = next((i for i, v in enumerate(reversed(rows)) if v > floor), 0)
    left = next((i for i, v in enumerate(cols) if v > floor), 0)
    right = next((i for i, v in enumerate(reversed(cols)) if v > floor), 0)
    return im.crop((left, top, w - right, h - bot))


def table_texture(game="NAP"):
    """The supplied texture, trimmed, turned and cropped to the table."""
    im = trim_dark(Image.open(TEXTURE[game]).convert("RGB")).rotate(90, expand=True)
    scale = max(W / float(im.width), H / float(im.height))
    im = im.resize((int(im.width * scale + 0.5), int(im.height * scale + 0.5)),
                   Image.LANCZOS)
    left = (im.width - W) // 2
    top = (im.height - H) // 2
    return im.crop((left, top, left + W, top + H)).convert("RGBA")


def card(d, x, z, hw, hd, ink=None, width=LINE):
    ink = ink if ink is not None else PEN["ink"]
    a = px(x - hw, z + hd)
    b = px(x + hw, z - hd)
    d.rounded_rectangle([a[0], a[1], b[0], b[1]], RADIUS, outline=ink,
                        width=width)


# ONE SIZE FOR ALL THREE BOX LABELS. They name the same kind of thing -
# a box - so they are set from one constant rather than from a number
# chosen per box, and main() checks they really do come out equal:
# `fit` can shrink one of them below it.
LABEL_PT = 34

# What size each label was actually drawn at, so main() can check.
DREW = []

# AND THE GEOMETRY THAT WAS DRAWN, game by game, written out beside the
# picture as templates/table_layout.json.
#
# build_mod.py FINDS the overlay by filename rather than drawing it, so
# a layout constant can move, every check in the repository pass, and
# the table still show the old picture. That happened on 2026-12-16:
# the fifth element mat was dropped, the card sheet was re-rendered in
# the same commit and the overlay was not, so AoS dealt four mats onto
# a felt painted with five boxes at the five-mat pitch and not one of
# them sat on its own space. test_setup.py compares this file with what
# the script says now, which fails until make_template.py is re-run.
#
# BAT, AoS AND THE IMPOSTER ONLY. NAP's overlay is drawn from where a
# setup put the cards rather than from a box list, so there is nothing
# pure to sign.
LAYOUT = {}


def _sign(game, boxes):
    """Record one game's boxes, rounded, in the order they are drawn."""
    LAYOUT[game] = [[round(float(b.x), 3), round(float(b.z), 3),
                     round(float(b.hw), 3), round(float(b.hd), 3)]
                    for b in boxes.values()]

# HOW BIG THE CHIP AND THE DIAL ARE DRAWN. Both are Custom_Tokens at
# CHIP_SCALE, and both get the same ring. It is a constant rather than
# two literals because BAT's Health label is now placed off the BOTTOM
# of the dial's ring: a ring drawn at one size and measured at another
# puts the words back under the disc.
CHIP_R = 1.1


def label(d, text, x, z, size=LABEL_PT, ink=None, fit=None):
    """Centred text, for the boxes whose contents are not obvious.

    MEASURED AND SHRUNK TO FIT. Chosen by eye, 34pt ran COMPLETED
    CREDITS out of its box and off the right-hand edge of the image -
    the labels that need one are the two furthest right, so guessing a
    size that works is guessing twice. `fit` is the width to stay
    inside, in table units.
    """
    ink = ink if ink is not None else PEN["text"]
    lines = text.split("\n")
    for pt in range(size, 9, -2):
        widest = max(glyphs.text_size(ln, pt, FONT)[0] for ln in lines)
        if fit is None or widest <= fit * PX:
            break
    cx, cy = px(x, z)
    step = pt * 1.25
    cap = max(glyphs.text_size(ln, pt, FONT)[1] for ln in lines)
    top = cy - step * (len(lines) - 1) / 2.0
    for i, ln in enumerate(lines):
        w = glyphs.text_size(ln, pt, FONT)[0]
        # draw_text takes a LEFT BASELINE, so half the cap height puts
        # the line's middle on the row rather than its feet.
        # d._image is the Image the caller handed ImageDraw; glyphs
        # composites onto it directly, which an ImageDraw cannot do.
        glyphs.draw_text(d._image, (cx - w / 2.0, top + i * step + cap / 2.0),
                         ln, pt, ink, FONT)
    DREW.append((lines[0], pt))


def circle(d, x, z, r, ink=None, width=LINE):
    ink = ink if ink is not None else PEN["ink"]
    a = px(x - r, z + r)
    b = px(x + r, z - r)
    d.ellipse([a[0], a[1], b[0], b[1]], outline=ink, width=width)


def dice_places():
    """Every die and token in the built save, as (x, z)."""
    save = json.load(io.open(os.path.join(HERE, "NobulousSet.json"),
                             encoding="utf-8"))
    return [(o["Transform"]["posX"], o["Transform"]["posZ"])
            for o in save["ObjectStates"]
            if o["Name"] in ("Custom_Dice", "Custom_Token")]


def runtime_for(w):
    for alive in reversed(T.ALIVE):
        if alive[1] is w:
            return alive[0]
    return None


def places_for(which, difficulty="Standard", tier=3):
    """Run the setup and report what it put on the table.

    Tier III on purpose: it deals everything the lower tiers do and more,
    so a template drawn from it has a space for every card that can
    appear.
    """
    w, g = T.start(difficulty, tier, T.Panel())
    {"BAT": g.setupBAT, "NAP": g.setupNAP,
     "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
    T.drain(w)
    lua = runtime_for(w)
    return T.footprints(w, lua), list(w.snaps), w, lua


def draw_bat(d, lua):
    """BAT'S SPACES COME FROM THE SCRIPT, not from where it put cards.

    batBoxes() is the list the setup draws its own snap points from, so
    a box on the felt and a space you can drop onto cannot disagree -
    there is one of them. The Lab Rats and the two piles are
    deliberately absent: Jon asked for no outline under a Rat, and a
    pile is a stack you can already see.

    THE TABLE IS TWO HALVES AND A MIDDLE as of 2026-11-21 - the
    Prototyrant down the left, the old Tyrant down the right, the Rats
    in a row along the top - so the labels are grouped the same way, and
    every one of them reads its place out of lua.lua rather than out of
    a literal here. These were literals once, so swapping two constants
    in the script moved the cards and left the felt labelling the places
    they had come from. A mat that lies is worse than a mat with no
    labels on it.
    """
    _sign("BAT", lua.globals().batBoxes())
    for b in lua.globals().batBoxes().values():
        card(d, float(b.x), float(b.z), float(b.hw), float(b.hd),
             PEN["snap"], 4)
    g = lua.globals()
    rx = lambda k: float(g.batRightX(k))
    rz = lambda r: float(g.batRowZ(r))
    half = float(g.BAT_BOX_HW)
    wide = float(g.BAT_SHOW_HW) * 1.8
    deck_row = int(g.BAT_DECK_ROW)
    trash_row = int(g.BAT_TRASH_ROW)

    # ---- LEFT: the Prototyrant's half.
    #
    # "Reveal two grafts from the Prototyrant's pile... Choose one graft
    # to use and expose; the other is set aside until the pile is next
    # shuffled." Both cards live in this one space, which is why there
    # is no SET ASIDE space any more - two cards, one box, and which is
    # which is which one you are using.
    #
    # AND THE FELT DOES NOT SAY SO. It carried that sentence as a second
    # line under the label until 2026-11-22; a mat that explains a rule
    # is a mat you read once and then read past, and the two snap points
    # in the space say "two cards here" without any words at all.
    label(d, "GRAFT\nPILE", float(g.batGraftDeckX()), rz(deck_row),
          fit=half * 1.8)
    label(d, "REVEALED\nGRAFTS",
          float(g.batGraftShowX()), rz(deck_row), fit=wide)
    label(d, "BATTLE POOL", -float(g.BAT_TRAY_X), float(g.batTrayZ()),
          fit=float(g.BAT_TRAY_HW) * 1.6)
    label(d, "DESTROYED\nGRAFTS", float(g.batGraftDeckX()), rz(trash_row),
          fit=half * 1.8)

    # ---- THE MIDDLE: the lab's clock on top, the battle below it, and
    # what a tier deals at the foot.
    #
    # "Reveal the next Experiment card" - and the deck it comes off has
    # no box, so the only labelled spaces are the card it turns over and
    # the pile it goes on afterwards.
    label(d, "EXPERIMENT", rx(int(g.BAT_EXP_UP)), rz(1), fit=half * 1.8)
    label(d, "EXPERIMENT\nDISCARD", rx(int(g.BAT_EXP_DISCARD)), rz(1),
          fit=half * 1.8)
    label(d, "ATTACK\nDECK", rx(int(g.BAT_ATTACK_DECK)), rz(2),
          fit=half * 1.8)
    # "That dot is the commit colour. The one that counts is on the top
    # card of the Attack discard" - so the discard is a space you read,
    # not a pile you forget about. It said "colour" on a third line
    # until 2026-11-22; the card lying there is face up with the dot on
    # it, which is the reminder.
    label(d, "ATTACK\nDISCARD", rx(int(g.BAT_ATTACK_UP)),
          rz(2), fit=half * 1.8)
    # What the NRJ tiers put out and you keep in front of you: the
    # Tier I Protocol, and the six Tier III Research Notes as one
    # face-up stack rather than a row this table has no room for.
    label(d, "PROTOCOL", rx(int(g.BAT_PROTOCOL)), rz(3), fit=half * 1.8)
    label(d, "RESEARCH\nNOTES", rx(int(g.BAT_NOTES)), rz(3),
          fit=half * 1.8)

    # ---- RIGHT: the old Tyrant's half, the mirror of the left.
    #
    # ONE SPACE, TWO JOBS, because the two phases ask the same thing of
    # it: "Reveal 2 Splices from the old Tyrant's deck" in the lab,
    # and the top Splice of its wall in the battle. The felt named the
    # second job in a line of small type until 2026-11-22 and names
    # neither now: the battle says which it is, once, in the chat.
    #
    # IT SAID PARTS UNTIL 2026-11-23. Jon's call: a card out of the
    # carcass is a SPLICE, and it is a GRAFT once the Prototyrant takes
    # it - so the two halves of this felt name the two things a card
    # can be, and the generic word is gone from the book as well.
    label(d, "REVEALED\nSPLICES",
          float(g.batTyrantShowX()), rz(deck_row), fit=wide)
    # ONE PILE, TWO NAMES. It is the carcass the lab draws from, and at
    # Wake-Up what is left of it is shuffled with everything the old
    # Tyrant retained and stood up as the wall.
    label(d, "CARCASS\nthen the\nWALL", float(g.batTyrantDeckX()),
          rz(deck_row), fit=half * 1.8)
    label(d, "TYRANT DICE", float(g.BAT_TRAY_X), float(g.batTrayZ()),
          fit=float(g.BAT_TRAY_HW) * 1.6)
    # RETAINED, NOT RECLAIMED, since 2026-11-26. This used to quote the
    # book - "the reclaimed Splice goes to the old Tyrant's discard,
    # where it waits to be shuffled back in and revealed again" - and
    # that sentence is gone: a SUCCESS now returns the card the Rats did
    # not graft to the BOTTOM OF THE CARCASS above this pile, so the only
    # cards that reach here are the ones a FAILURE hands over for good.
    # Nothing in this pile ever goes back, which is the whole point of
    # the word. At Wake-Up it is still combined with the undrawn carcass
    # to make the wall. Named for what lies here rather than for whose
    # half it is on - Jon's call, 2026-11-23 - because the half is
    # obvious and the word SPLICE is the one the battle uses.
    label(d, "RETAINED\nSPLICES", float(g.batTyrantDeckX()),
          rz(trash_row),
          fit=half * 1.8)
    # AND THE OTHER WAY A SPLICE LEAVES THE WALL, 2026-11-30: the
    # ones the Rats destroy, beside the ones a failure hands over.
    label(d, "DESTROYED\nSPLICES", float(g.batSpliceTrashX()),
          rz(trash_row), fit=half * 1.8)

    # ---- AND THE CORNER, which is dice and not a card: the
    # banished pile moved out of the battle row on 2026-11-30 and
    # into the right-hand end of the band the exhausted dice lie
    # in. Drawn here rather than coming out of batBoxes(), because
    # batBoxes() is a list of CARD spaces and this is not one.
    bz0, bz1 = EXHAUSTED[2], EXHAUSTED[3]
    bx0, bx1 = float(g.BAT_BANISH_X0), float(g.BAT_BANISH_X1)
    ba, bb = px(bx0, bz0), px(bx1, bz1)
    d.rounded_rectangle([ba[0], ba[1], bb[0], bb[1]], RADIUS * 2,
                        outline=PEN["snap"], width=4)
    label(d, "BANISHED\nDICE", (bx0 + bx1) / 2.0,
          (bz0 + bz1) / 2.0, fit=(bx1 - bx0) * 0.8)

    # ---- AND ONE NUMBER ON TWO FACES, under the battle pool: the disc
    # and the plate beside it are both the Prototyrant's Health, so they
    # share a label rather than carrying one each. They were two numbers
    # for a day - the plate counted the rounds - and Jon took the round
    # count off the table on 2026-11-22.
    circle(d, float(g.BAT_CHIP_X), float(g.BAT_CHIP_Z), CHIP_R)
    card(d, float(g.BAT_READOUT_X), float(g.BAT_READOUT_Z),
         float(g.BAT_READOUT_HW), 0.95, PEN["snap"], 4)
    # THE FIT IS THE GAP ITSELF, measured off the two boxes either side
    # of the pair rather than guessed at here: a label that has to shrink
    # fails this build, and PROTOTYRANT is a long word.
    hp_x = (float(g.BAT_CHIP_X) + float(g.BAT_READOUT_X)) / 2.0
    hp_fit = 2.0 * min(hp_x - (float(g.batGraftDeckX()) + half),
                       (rx(1) - half) - hp_x) - 0.8
    # ONE LINE, CENTRED IN THE GAP UNDER BOTH OBJECTS, and both of
    # those are measured rather than chosen. It was two lines 2.1
    # below the dial's centre: at 34pt a two-line block reaches 0.67
    # up from its middle, which put PROTOTYRANT within a third of a
    # unit of the ring - and the DISC ITSELF is a physical token that
    # overhangs the ring, so Jon read the label from under the dial
    # (2026-11-23).
    #
    # THE GAP IS WHAT THERE IS: the ring's bottom above, and the top
    # edge of the exhausted corner below, which is drawn straight
    # across this x range. One line reaches 0.26 from its middle, so
    # centring it leaves about 1.2 units clear each way - enough that
    # a disc half again the size of its ring still does not reach it.
    hp_z = ((float(g.BAT_CHIP_Z) - CHIP_R) + EXHAUSTED[2]) / 2.0
    hp_txt = "PROTOTYRANT HEALTH"
    # AND THE BUILD MEASURES IT, because this is a clearance and not a
    # matter of taste. The text's own height is measured rather than
    # worked out from LABEL_PT alone: the point size is right here,
    # but a cap height guessed at is how the two-line version came to
    # sit a third of a unit from the ring and read as under the disc.
    hp_half = glyphs.text_size(hp_txt, LABEL_PT, FONT)[1] / PX / 2.0
    assert hp_z + hp_half < float(g.BAT_CHIP_Z) - CHIP_R, (
        "the Health label runs under the dial: %.2f vs %.2f"
        % (hp_z + hp_half, float(g.BAT_CHIP_Z) - CHIP_R))
    assert hp_z - hp_half > EXHAUSTED[2], (
        "the Health label runs into the exhausted corner: %.2f vs %.2f"
        % (hp_z - hp_half, EXHAUSTED[2]))
    label(d, hp_txt, hp_x, hp_z, fit=hp_fit)

    # WHERE THE EXHAUSTED CORNER STOPS AT EITHER END, read off the
    # script rather than guessed at here: the whole bottom band is free
    # now, so it runs from under the Prototyrant's reveal space to the
    # right-hand edge and the two spare stat dice stand off its left.
    global BAT_STOP, BAT_START
    BAT_START = float(g.BAT_EXHAUST_X0)
    BAT_STOP = float(g.BAT_EXHAUST_X1)


def draw_aos(d, lua):
    """AoS'S SPACES COME FROM THE SCRIPT, the way BAT's do.

    aosBoxes() is the list the setup makes its snap points from, so a
    box on the felt and a space you can drop onto cannot disagree.
    Everything is labelled except the four element mats, which say what
    they are on the card itself.
    """
    g = lua.globals()
    _sign("AoS", g.aosBoxes())
    for b in g.aosBoxes().values():
        card(d, float(b.x), float(b.z), float(b.hw), float(b.hd),
             PEN["snap"], 4)
    col = lambda k: float(g.aosCol(k))
    r1, r3 = float(g.AOS_ROW1), float(g.AOS_ROW3)
    fit = float(g.AOS_BOX_HW) * 1.8
    # The two decks first, then the two cards they reveal - the order
    # the constants give, so a reordered row relabels itself.
    label(d, "PROGRAM\nDECK", col(int(g.AOS_PROGRAMS)), r1, fit=fit)
    label(d, "LIMITATION\nDECK", col(int(g.AOS_LIMITS)), r1, fit=fit)
    label(d, "PROGRAM", col(int(g.AOS_PROGRAM)), r1, fit=fit)
    label(d, "LIMITATION", col(int(g.AOS_LIMIT)), r1, fit=fit)
    label(d, "BACKDOOR\nROUTINES", float(g.AOS_BACKDOOR_X), r1, fit=fit)
    # The space a tier lays its one face-up card on, which is empty
    # and unexplained at tier 0.
    label(d, "TIER CARD", float(g.AOS_RIGHT), r1, fit=fit)
    label(d, "PROGRAM\nDISCARD", float(g.AOS_DISCARD_X),
          float(g.AOS_DISCARD_Z), fit=fit)
    label(d, "SET ASIDE", float(g.AOS_TECH_X), r3, fit=fit)
    label(d, "BANISHED\nDICE", float(g.AOS_RIGHT), r3, fit=fit)
    # THE ASSEMBLY SPACES ARE LABELLED, unlike the four element mats
    # below them, which say what they are on the card. An Assembly space
    # holds an Assembly card AND the Programs installed into it, so the label
    # is there for the empty table and for the moment a built Assembly is
    # turned over and the design stops being what is on show.
    r2 = float(g.AOS_ROW2)
    for _k in range(1, int(g.AOS_OFFER) + 1):
        label(d, "ASSEMBLY", float(g.aosMid(_k, int(g.AOS_OFFER))), r2, fit=fit)
    # THE PAYLOAD STACK, left of them and turned on its side. Labelled
    # because it is the one space on this felt that construction never
    # fills: three cards come down on it at the finale and nothing before
    # then, so an unlabelled rectangle there would read as a space the
    # setup had forgotten. The five threat spaces on ROW3 are NOT
    # labelled, for the opposite reason - four of them are element mats
    # for the whole of construction, and a mat says what it is on the
    # card, the way a threat does.
    label(d, "PAYLOAD", float(g.AOSF_PAYLOAD_X), float(g.AOSF_PAYLOAD_Z),
          fit=float(g.AOS_WIDE_HW) * 1.8)


def draw_imp(d, lua):
    """THE IMPOSTER'S SPACES COME FROM THE SCRIPT, like BAT's and AoS's.

    impBoxes() is the list the setup makes its snap points from, so a
    box on the felt and a space you can drop onto cannot disagree.
    Until 2026-11-13 this table was drawn from where the setup HAPPENED
    to put cards, because it was the one table with no places on it:
    three decks, a row of cards, and bare felt everywhere a player
    actually put something down.

    EVERY LABEL EXCEPT THE DEPLOYED SPACES, which Jon asked for blank -
    an Exhibit standing in front of you is a card you can read.
    """
    g = lua.globals()
    _sign("IMP", g.impBoxes())
    for b in g.impBoxes().values():
        card(d, float(b.x), float(b.z), float(b.hw), float(b.hd),
             PEN["snap"], 4)
    fit = float(g.IMP_BOX_HW) * 1.8
    wide = float(g.IMP_WIDE_HW) * 1.8
    # The three piles in the back corner, which are the only places on
    # this table whose contents you cannot guess from what is in them:
    # two are face-down and the third is cards you are finished with.
    #
    # TWO CANDIDATE STACKS UNDER ONE LABEL, because they are one pool.
    # A Deck in TTS holds one card SHAPE and the Opportunities are
    # printed the other way round from the Notes and the Routines, so
    # the eighteen that shuffle together on a table cannot here - see
    # IMP_CANDW_X in lua.lua. Neither stack is sorted by anything the
    # finale reads, and you may draw from either.
    label(d, "CANDIDATES", float(g.IMP_CANDW_X), float(g.ROW_CHAR), fit=wide)
    label(d, "CANDIDATE\nDISCARD", float(g.IMP_CDIS_X), float(g.ROW_CHAR),
          fit=wide)
    # The portrait stack stands a row lower and past the end of
    # ROW_MAIN, which is the one place on this table a portrait card
    # clears both the back edge of the felt and the row below it.
    label(d, "CANDIDATES", float(g.IMP_CAND_X), float(g.IMP_CORNER_Z),
          fit=fit)
    # The row a session is played along, labelled at both ends.
    label(d, "DOSSIER", float(g.IMP_DOSSIER_X), float(g.ROW_MAIN), fit=fit)
    label(d, "COMPLETED", float(g.IMP_DONE_X), float(g.ROW_MAIN), fit=fit)
    # THE RETAINED ROW, BY THE DOMAIN EACH GROUP ANSWERS. A retained
    # card answers only its own domain, which is the one thing that
    # decides whether it can be spent on the Exhibit in front of you -
    # and nothing about the card itself says which domain that is.
    #
    # READ OUT OF IMP_POOL, which build_mod.py fills from the model's
    # own ANSWERS table, so the three words here cannot drift from the
    # three the simulation scores.
    slots = g.poolSlots()
    for i, p in enumerate(g.IMP_POOL.values(), 1):
        where = [float(v) for v in slots[i].values()]
        mid = (where[0] + where[-1]) / 2.0
        label(d, "RETAINED\n%s" % str(p[5]).upper(), mid, float(g.ROW_SIDE),
              fit=(wide if p[3] else fit))


def draw_game(d, which, slots_out=None):
    fp, snaps, w, lua = places_for(which)
    if which == "BAT":
        draw_bat(d, lua)
        return fp
    if which == "AoS":
        draw_aos(d, lua)
        return fp
    if which == "IMP":
        draw_imp(d, lua)
        return fp
    # NAP OUTLINES WHERE YOU PUT THINGS, NOT WHERE THE GAME PUTS THEM.
    # A box under the Time Slot, the Assignment deck or the Apprentice
    # only draws a line round a card that is already there. The other
    # three games have no snap points, so for them the card places are
    # all there is to show. The FINF card was a fourth such box until
    # 2026-12-10; FINF left the game and its snap point went with it.
    # NO OUTLINE UNDER THE CHARACTER. Jon asked for none under BAT's
    # Lab Rats and none under the Imposter; the card is the only thing
    # that ever stands there, so a box round it draws a line nobody
    # needs and the stat dice under it have nothing to do with it.
    # The Imposter's own exemption lives in impBoxes() now, which is
    # the list its table is painted from - see draw_imp above.
    bare = ()
    if which != "NAP":
        for name, x, z, hw, hd in fp:
            if name.rstrip("0123456789").strip() in bare:
                continue
            card(d, x, z, hw, hd)
    cw = cl = None
    for name, x, z, hw, hd in fp:
        cw, cl = min(hw, hd), max(hw, hd)
        break
    # A SPACE IS AS WIDE AS THE PITCH, NOT AS WIDE AS A CARD. The
    # columns are 8.5 apart and a landscape card is 8.71 across, so
    # boxes drawn card-wide overlapped their neighbours all down the
    # table. The card overhangs its space by a tenth instead.
    half = cl
    if lua is not None:
        try:
            half = (float(lua.globals().ASSIGN_PITCH) - 0.3) / 2.0
        except Exception:
            pass
    # THE CHIP'S THREE SNAPS ARE NOT CARD SPACES. Every other NAP
    # snap is somewhere a card goes and is drawn as a card-shaped box;
    # these are drawn as circles below, and a box over a circle reads
    # as a space for something that never stands there.
    chips = [(x - hw - 1.9, z) for name, x, z, hw, hd in fp
             if which == "NAP" and name.startswith("Time Slot")]
    for sx, sz in snaps:
        if any(abs(sx - cx) < 0.3 and abs(sz - cz) < 0.3
               for cx, cz in chips):
            continue
        card(d, sx, sz, half, cw, PEN["snap"], 4)
    if which == "NAP":
        # The two piles down the right are the only places on this table
        # whose contents a player cannot guess from what is in them.
        slots = sorted([f[2] for f in fp if f[0].startswith("Time Slot")],
                       reverse=True)
        gl = lua.globals()
        if len(slots) >= 3:
            label(d, "COMPLETED\nCREDITS", float(gl.PILE_X), slots[1],
                  fit=half * 1.8)
            label(d, "COMPLETED\nOPPORTUNITIES", float(gl.PILE_X), slots[2],
                  fit=half * 1.8)
        # The Assignment you did not take, past the two you revealed.
        label(d, "DISCARD", float(gl.NAP_DISCARD_X), float(gl.ROW_CHAR),
              fit=half * 1.8)
    # The Chip goes beside a Time Slot, so give it a circle there.
    for cx, cz in chips:
        circle(d, cx, cz, CHIP_R)
        if slots_out is not None:
            slots_out.append((cx, cz))
    return fp


def frame(d, game=None):
    """The exhausted-dice corner. The dice themselves are not outlined:
    they are loose things that move, and drawing a box round each one
    only clutters a background that has to sit under them.

    IT STOPS SHORT ON BAT, because BAT's Chip stands below the
    rightmost Splice and the corner would otherwise be drawn straight
    through it. There is nowhere else for either to go: the bottom band
    is the only clear strip left once four rows of cards are down."""
    x0, x1, zt, zb = EXHAUSTED
    if game == "BAT" and BAT_STOP is not None:
        x0, x1 = BAT_START, BAT_STOP
    a, b = px(x0, zt), px(x1, zb)
    d.rounded_rectangle([a[0], a[1], b[0], b[1]], RADIUS * 2,
                        outline=PEN["snap"], width=4)
    label(d, "EXHAUSTED DICE", (x0 + x1) / 2.0, (zt + zb) / 2.0,
          fit=(x1 - x0) * 0.8)


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    wrote = []
    combined = Image.new("RGBA", (W, H), BACK)
    cd = ImageDraw.Draw(combined)
    frame(cd)
    for game in GAMES:
        im = Image.new("RGBA", (W, H), BACK)
        d = ImageDraw.Draw(im)
        slots = []
        # DRAWN FIRST, because BAT's spaces are what tell the corner
        # where to stop.
        draw_game(d, game, slots)
        frame(d, game)
        draw_game(cd, game, [])
        p = os.path.join(OUT, "table_%s.png" % game)
        im.save(p)
        wrote.append(p)
    p = os.path.join(OUT, "table_all.png")
    combined.save(p)
    wrote.append(p)
    # NAP's is not just a drawing aid: the mod lays it on the table, so
    # it goes to images/ with the card sheets and is served from there.
    # The shipped overlay is drawn AGAIN, in dark ink on the parchment:
    # the pale lines of the painting template disappear into it.
    global PEN
    PEN = dict(DARK)
    # JPEG, NOT PNG: the texture is a photograph, so PNG made this 7.2
    # MB where a JPEG is a fifteenth of that.
    #
    # AND NAMED AFTER ITS OWN CONTENTS. jsDelivr twice went on serving
    # a superseded overlay with the purge endpoint reporting success,
    # and TTS cached what jsDelivr gave it, so the table showed an
    # image that had not existed for hours. A name containing the hash
    # of the bytes cannot have a stale copy anywhere: changed contents
    # mean a URL nobody has ever asked for.
    img = os.path.join(os.path.dirname(HERE), "images")
    for game in GAMES:
        globals()["PEN"] = ship_pen(game)
        ship_im = table_texture(game)
        sd = ImageDraw.Draw(ship_im)
        # DRAWN FIRST, because BAT's spaces are what tell the corner
        # where to stop.
        draw_game(sd, game, [])
        frame(sd, game)
        buf = io.BytesIO()
        ship_im.convert("RGB").save(buf, "JPEG", quality=88, optimize=True)
        raw = buf.getvalue()
        name = "%s_Table_%s.jpg" % (game, hashlib.md5(raw).hexdigest()[:8])
        for old in os.listdir(img):
            if old.startswith("%s_Table" % game) and old != name:
                os.remove(os.path.join(img, old))
        ship = os.path.join(img, name)
        io.open(ship, "wb").write(raw)
        wrote.append(ship)
    PEN = dict(PALE)
    # AND THEY REALLY ARE ONE SIZE. `fit` shrinks a label that would
    # run out of its box, so asking for LABEL_PT is not the same as
    # getting it. This fails the build rather than shipping a picture
    # whose three box labels disagree by two points.
    sig = os.path.join(OUT, "table_layout.json")
    io.open(sig, "w", encoding="utf-8").write(
        json.dumps(LAYOUT, indent=1, sort_keys=True) + "\n")
    wrote.append(sig)
    sizes = sorted(set(pt for _, pt in DREW))
    assert len(sizes) == 1, "box labels came out at %r: %r" % (sizes, DREW)
    print("  %d box labels, all at %dpt" % (len(DREW), sizes[0]))
    print("%d x %d at %g px per unit, world x %g..%g, z %g..%g"
          % (W, H, PX, X0, X1, Z1, Z0))
    for p in wrote:
        print("  wrote", os.path.relpath(p, os.path.dirname(HERE)))


if __name__ == "__main__":
    main()
