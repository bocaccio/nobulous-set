"""Build the Tabletop Simulator save file for The Nobulous Set.

Image hosting: TTS loads card sheets over HTTP, so the PNGs in cards/out must be
uploaded somewhere public first (Steam Cloud, GitHub raw, imgur, any static host).
Set BASE_URL below to the folder that will contain them, keeping the filenames.

    python3 build_mod.py                 -> NobulousSet.json using BASE_URL
    python3 build_mod.py --local /path   -> file:/// URLs, for solo testing only
    python3 build_mod.py --install [tag] -> and copy it over the save TTS loads
"""
import ast, hashlib, io, json, os, re, subprocess, sys, random
import time

sys.path.insert(0, os.path.dirname(__file__))
from decks import DECKS, GAME_COLOR

# Where the images live. Set with --user / --repo / --ref, or edit GH_USER.
# GH_USER was "YOUR-GITHUB-USERNAME" until 2026-11-05, which meant the default
# build produced a mod whose every sheet URL 404s - it loads with no card
# faces. The repo's own remote names the owner, so this was never a guess.
# GH_REF stays "main" even when you build from a branch: these URLs are for
# the published mod and resolve once the branch merges. Pass --ref to aim at
# a branch, or --local to build file:/// URLs against SHEETS.
GH_USER, GH_REPO, GH_REF = "bocaccio", "nobulous-set", "main"
CDN = "https://cdn.jsdelivr.net/gh/%s/%s@%s"      # cached, fast, recommended
RAW = "https://raw.githubusercontent.com/%s/%s/%s"  # works, uncached
# The card sheets live under images/ and the rulebooks under rules/, so
# the templates above stop at the repo and these two name the folder.
BASE_URL = ""
RULES_URL = ""
# Repo-relative so this runs wherever the repo is checked out. The defaults
# used to be /home/claude paths from the sandbox that wrote the script, so
# OUT died with FileNotFoundError and SHEETS made REQUIRED_IMAGES.txt report
# every image MISSING. images/ is where deploy.py puts the TTS sheets and
# what the CDN template above already points at. The env vars still win.
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("TTS_OUT", os.path.join(_REPO, "tts", "NobulousSet.json"))
SHEETS = os.environ.get("TTS_SHEETS", os.path.join(_REPO, "images"))

# WHERE TTS ACTUALLY LOADS FROM, WHICH IS NOT OUT. This script writes
# tts/NobulousSet.json; Tabletop Simulator reads its own Saves folder,
# and until 2026-12-08 nothing carried the one to the other. That day
# the mod was rebuilt, pushed and checked - 76 URLs, 0 missing, 0
# serving older bytes - and the table went on running the previous
# day's script, so the Lab Rats stayed on the felt and the Prototyrant
# Systems pair stayed in the bag. The code was right, every check
# passed, and the file TTS read was a day old.
#
# THAT IS THE WORST SHAPE A BUG CAN TAKE HERE, because it reads exactly
# like code that was never written - the same trap the frozen lab's
# cache headers set, from the other side. check_published.py cannot see
# it either: it checks what the CDN serves, not which save was loaded.
SAVES = os.environ.get(
    "TTS_SAVES",
    os.path.join(os.path.expanduser("~"), "Documents", "My Games",
                 "Tabletop Simulator", "Saves"))


def install(tag=None):
    """Copy OUT over the save TTS loads, keeping the old one as a .bak.

    OPT IN, AND BACK UP FIRST. TTS WRITES THIS SAME FILE when a game is
    saved into that slot, so a copy that always ran would be the one
    command in this repo that can destroy a table mid-game. The file it
    replaces is kept as a dated .bak beside it, which is the convention
    that folder already follows.
    """
    dst = os.path.join(SAVES, os.path.basename(OUT))
    if not os.path.isdir(SAVES):
        print("no TTS Saves folder at", SAVES, "- not installed")
        print("  (set TTS_SAVES if it lives somewhere else)")
        return False
    if os.path.exists(dst):
        stem = os.path.splitext(os.path.basename(OUT))[0]
        day = time.strftime("%Y-%m-%d", time.localtime())
        bak = os.path.join(SAVES, "%s.%s%s.json.bak"
                           % (stem, day, ('-' + tag) if tag else ''))
        n = 2
        while os.path.exists(bak):
            bak = os.path.join(SAVES, "%s.%s%s-%d.json.bak"
                               % (stem, day, ('-' + tag) if tag else '', n))
            n += 1
        with open(dst, 'rb') as f_in, open(bak, 'wb') as f_out:
            f_out.write(f_in.read())
        print("kept the old save as", bak)
    with open(OUT, 'rb') as f_in, open(dst, 'wb') as f_out:
        f_out.write(f_in.read())
    print("installed ->", dst)
    print("  LOAD IT IN TTS: a session already running still has the"
          " old script.")
    return True

rng = random.Random(20260823)
USED = set()

# The four boxes, left to right. IMP's two decks live in the NRJ box: the
# Imposter Scenario is NRJ's finale, not a fifth game.
# HOW BIG A CARD IS, and everything downstream of that.
#
# A die has to fit in a Health box. That card prints a 3x5 grid of boxes
# each about 15% of the card's width; a TTS card is roughly 2.4 units wide
# and a TTS die about 0.9 across, so a box at scale 1 is 0.37 units and
# will not take one. 0.9 / (0.15 * 2.4) is 2.5, and 2.6 leaves a margin.
#
# TUNE IT HERE AND NOWHERE ELSE. The Lua lays the table out in multiples
# of CARD_W and CARD_L, which are derived below and generated into it, so
# the rows respace themselves rather than needing 30 literals edited.
# A LANDSCAPE DECK NEEDS A SMALLER NUMBER FOR THE SAME CARD. TTS sizes a
# SidewaysCard by its own aspect, so one scale applied to both
# orientations does not rotate a card - it enlarges it, by LONG/SHORT.
# At 2.6 the Lab Rats came out about 1.36x the portrait cards and
# overlapped at a gap of exactly one card. Scaled by SHORT/LONG they are
# the same card, turned.
# THE FELT, MEASURED AT THE TABLE AND NOT OFF A SCREENSHOT.
#
# Jon sized the overlay until it covered the table and stopped: scaleX
# 18.9679, scaleZ 18.0500, centre z -0.1645. At the mat's own aspect
# that is 56.5 across and 36.1 deep, z running -18.21 to 17.89. The
# guess it replaces was "about 56 by 37, z -18 to +19" - a table a
# unit and a half deeper than the real one, which is why the bottom
# row of dice hung over the edge and why the printed boxes and the
# cards were working from two different ideas of how big the table is.
#
# EVERY OTHER NUMBER IN THIS FILE THAT TOUCHES THE TABLE COMES FROM
# HERE, and so does the template and the harness.
FELT_X0, FELT_X1 = -28.25, 28.25
FELT_Z0, FELT_Z1 = -18.21, 17.89

CARD_SHORT, CARD_LONG = 2.4, 3.35
# 2.6 UNTIL THE FELT WAS MEASURED. Four rows of portrait cards plus a
# dice block have to fit in 36.1 units of depth, and at 2.6 they came
# to 38.4: the rows were sized against a table that was never there.
# This is the largest that leaves the dice their 3.7 - see dice_objects
# - and it is about 6% off a card, which is the price of the dice being
# the size Jon wanted them.
CARD_SCALE = 2.45
LAND_SCALE = CARD_SCALE * CARD_SHORT / CARD_LONG
CARD_W = CARD_SHORT * CARD_SCALE   # a portrait card, across
CARD_L = CARD_LONG * CARD_SCALE    # a landscape card, across - which is
                                   # the portrait card's long edge, because
                                   # that is all a rotation can make it

# THE LOWER RIGHT CORNER IS LEFT EMPTY ON PURPOSE: exhausted dice go
# there. Two Assignment columns wide - 2 x 8.5 - and it fills the gap
# between the lowest card edge at -16.26 and the front of the felt.
# Module level so tts/make_template.py can draw the space.
# (x from, x to, z top, z bottom)

# Filled in by dice_objects(), read by lua_header().
#
# TWO TABLES, BECAUSE THERE ARE TWO QUESTIONS. HOME_MARKERS answers
# "where does the Chip live", by name, for the four one-of-a-kind
# markers a setup moves about. MARKER_HOME answers "where did THIS
# object come from", by GUID, for every loose thing on the table -
# which is the question Pack up has to ask, because there are four
# Purple dice and one name between them. Keyed by name, Pack up sent
# one Purple home and left three where the game left them.
HOME_MARKERS = {}
MARKER_HOME = {}

# FOUR ROWS, ANCHORED TO THE BACK EDGE. The top row is landscape in
# every game, so it sits half a card's SHORT side below the felt's back
# edge and the rest follow at a card and a hair. Computed rather than
# written down: four literals that happened to fit a table nobody had
# measured is what this replaces.
ROW_PITCH = CARD_LONG * CARD_SCALE + 0.1
ROW_CHAR = FELT_Z1 - CARD_SHORT * CARD_SCALE / 2.0
ROW_MAIN = ROW_CHAR - ROW_PITCH
ROW_SIDE = ROW_CHAR - 2 * ROW_PITCH
ROW_TIER = ROW_CHAR - 3 * ROW_PITCH

# THE EXHAUSTED CORNER, in the same band the dice live in: from the
# bottom of the lowest card row to the back edge of the felt, and
# right of everything the dice row uses. It ran to -18.5 when the felt
# was thought to end at -18.6; the felt ends at -18.21.
#
# IT STARTED AT 10.0 UNTIL 2026-11-30, which made it 17.5 across - and
# on AoS that is the one place every die ends up, because a Program
# exhausts the dice it was allocated. Jon asked for more of it. 0.0 is
# the widest it can be without reaching under the left-hand end of a
# row, and the band is below the lowest card row on every felt, so
# nothing above it moves.
#
# BAT DOES NOT USE THIS PAIR. Its corner stops short of the Chip at one
# end and of the banished dice at the other, and lua.lua owns both ends
# (BAT_EXHAUST_X0, BAT_EXHAUST_X1) because they are read off its own
# spaces; make_template swaps them in for that game alone.
EXHAUSTED = (0.0, 27.5, ROW_TIER - CARD_LONG * CARD_SCALE / 2.0,
             FELT_Z0 + 0.1)

# How big a die is. TTS scales an object by 0.1 a press, so this is the
# two presses that still leave room for two rows of them under the
# cards; see dice_objects(). The Chip is not a die and keeps its size.
DIE_SCALE = 1.8

# THE DIAL'S FIVE COLOURS, and where each one has to be turned to.
#
# THESE ARE NOT THE ART'S OWN ANGLES, whatever the comment here used to
# say. Read off the dial image itself - a 1 degree sweep of the colour
# ring, 2026-11-09 - the wedge centres sit at Red 233, Yellow 305,
# Green 17, Blue 89, Purple 161 clockwise from the top of the picture.
# Every number below is that, less 197. The constant difference is
# absorbed by CHIP_TRIM, so the pair still turns the dial correctly and
# the five numbers here are only meaningful together with it.
CHIP_SEGMENT = {'Red': 36, 'Yellow': 108, 'Green': 180,
                'Blue': 252, 'Purple': 324}

# How far past the top the turn lands. Turning each colour to minus its
# own segment put yellow on 1 but left the whole dial a half segment
# clockwise of the mark, so it came back 36 degrees - and that was 19
# too many, settled at the table with the panel +/-. THIS IS THE ONE
# NUMBER TO NUDGE if it is ever off again: 72 is a whole segment, and
# the sign is clockwise-positive.
CHIP_TRIM = -17

# WHICH WAY UP THE COLOURS ARE. Zero - the side the token spawns on.
#
# It was 180, and that is what put the dial on no colour in particular
# after the turn was finally firing: a Custom_Token with one image is
# an extruded disc with the art on top and the SAME ART MIRRORED
# underneath, so rotZ 180 shows a dial whose colours run the other way
# round. It still looks like a dial, which is why it read as a trim
# that had drifted rather than as the wrong face.
#
# The art measurement above settles it. Every colour's CHIP_ANGLE plus
# its own angle in the picture comes to 180, which means the colour is
# turned to the edge NEAREST THE PLAYER - the calibration Jon made with
# the panel's +/-, and the thing that is true only on the printed side.
CHIP_FACE_Z = 0

# THE OTHER FACE, which turned out to exist after all. Jon has both
# scans of the physical chip: the colour wheel, and a 0-20 dial with a
# sun in the middle. The official 20 Strong mod never modelled it - its
# Chip is a Custom_Token carrying one image, and a token with one image
# shows that image MIRRORED underneath - which is why the script spent
# weeks believing in a number side it could not turn to.
#
# A CUSTOM_TILE, NOT A TOKEN. Of the 2,611 Custom_Tokens in the mods on
# this machine not one carries a second image, and 2,991 of the 4,079
# Custom_Tiles do: the back face is a tile's feature, and the token's
# import dialog has only one image field. Type 2 is the circular tile,
# which is 1,839 of those.
CHIP_TILE_TYPE = 2
# TWO OBJECTS, ONE PER GAME, rather than one with a face each way up.
# Jon's call, and the right one: no game uses both faces, so nothing is
# lost, and what goes with the two-faced version is most of its cost -
# the Chip stays the Custom_Token every other marker is, nothing is
# ever flipped so it does not matter which way TTS draws an underside,
# the typing handler stops having to work out which way up a thing is,
# and each object carries its own RotationValues so TTS does the
# turning itself.
#
# A token at scale 1 is the size the Chip has always been, about 3.3
# units across; the tile needed 1.65 to match it.
CHIP_SCALE = 1.0

# WHERE THE NUMBERS ARE, measured off the dial scan. The olive moon
# marker sits at 327.8 degrees clockwise from the top of the picture
# and takes a slot of its own, so the rim holds 22 slots of 16.364
# degrees: the moon, then 0 through 20 running clockwise after it.
CHIP_DIAL_MARK = 327.8
CHIP_DIAL_SLOTS = 22
CHIP_DIAL_ZERO = CHIP_DIAL_MARK + 360.0 / CHIP_DIAL_SLOTS

# The nudge that lands the dial's numbers where the colour wheel's
# colours land - at the edge nearest the player. ONE NUMBER TO TURN if
# the dial reads off by a step: 16 degrees is one number, and the sign
# is clockwise-positive, exactly like CHIP_TRIM.
CHIP_DIAL_TRIM = 0


def chip_dial_angles():
    """y rotation that brings each number to the player's edge.

    THE DIAL IS ITS OWN OBJECT AND LIES FACE UP, so there is no
    mirroring to undo: a point at art angle A shows at A plus however
    far the object is turned, and the player's edge is 180. Exactly the
    arithmetic CHIP_ANGLE does for the colours.

    When the dial was the back of a two-faced tile this had to guess at
    how TTS hands a bottom face over, which was the last assumption in
    here that only the table could settle.
    """
    out = {}
    for n in range(21):
        art = (CHIP_DIAL_ZERO + n * 360.0 / CHIP_DIAL_SLOTS) % 360.0
        out[n] = int(round((180.0 - art + CHIP_DIAL_TRIM) % 360.0))
    return out


def die_image(nick):
    """A die's face filename, which carries its content hash.

    THE DICE ARE OURS NOW. dice_objects.json still holds the
    positions, scales and rotation values lifted from the official
    mod's dice, but every one of its CustomImage URLs pointed at a
    Steam upload of Chip Theory Games' art. tts/make_dice.py draws
    replacements; this finds them, and dice_objects() swaps the URL.
    """
    for f in sorted(os.listdir(SHEETS)):
        if f.startswith('Die_%s_' % nick) and f.endswith('.png'):
            return f
    raise SystemExit('no Die_%s image in images/ - run tts/make_dice.py'
                     % nick)


def chip_image(which):
    """The chip face's filename, which carries its content hash."""
    for f in sorted(os.listdir(SHEETS)):
        if f.startswith('Chip_%s' % which) and f.endswith('.png'):
            return f
    raise SystemExit('no Chip_%s image in images/' % which)

ATTENTION = ('Yellow', 'Green', 'Blue', 'Purple', 'Red')
CHIP_ANGLE = dict((c, (360 - a + CHIP_TRIM) % 360)
                  for c, a in CHIP_SEGMENT.items())

BOX_ORDER = ['BAT', 'NAP', 'AoS', 'NRJ']
BOX_TITLE = {'BAT': 'BAT  Build-a-Tyrant',
             'NAP': 'NAP  Apprenticeship Program',
             'AoS': 'AoS  Automaton of Shale',
             'NRJ': 'NRJ  Journal and Imposter finale'}
GENERATOR = os.path.join(_REPO, 'generator')


def _table(script, name):
    """The elements of a top-level list literal in a generator script."""
    src = io.open(os.path.join(GENERATOR, script), encoding='utf-8').read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == name:
            return node.value.elts
    raise SystemExit('%s has no %s table' % (script, name))


def nap_credit_tasks():
    """1-based Task indices per subject, READ OUT OF build_nap.py.

    NAP Tier II is the one tier swap that has to name individual cards:
    each of the 4 Imposter Tasks replaces a Credit Task of the same
    subject. A Task carrying a subject is a Credit Task; the six that
    carry None are not. Deriving it here means a reordered TASKS table
    cannot leave a stale index in the Lua.
    """
    out = {}
    for i, e in enumerate(_table('build_nap.py', 'TASKS'), 1):
        subj = getattr(e.elts[1], 'id', None)
        if subj:
            out.setdefault(subj, []).append(i)
    if len(out) != 4:
        raise SystemExit('expected 4 Task subjects, found %r' % (sorted(out),))
    return out


def nap_exam_subjects():
    """1-based Final Exam indices per subject, READ OUT OF build_nap.py.

    The exam pool is 1 card chosen at random from EACH subject as of
    2026-11-12 - it used to be 1 card at 0-1 Credits in that subject,
    2 at 2-3 and 3 at 4+ - so the script still has to know which of the
    twelve belong to which. The cards are nicknamed "Final Exam N" in
    EXAMS order, so the index is the whole of the answer and a reordered
    EXAMS table cannot leave a stale one behind.
    """
    out = {}
    for i, e in enumerate(_table('build_nap.py', 'EXAMS'), 1):
        subj = getattr(e.elts[1], 'id', None)
        if not subj:
            raise SystemExit('Final Exam %d carries no subject' % i)
        out.setdefault(subj, []).append(i)
    if len(out) != 4:
        raise SystemExit('expected 4 exam subjects, found %r' % (sorted(out),))
    return out


def napm_formats():
    """({'Written': [1, 4, 7, 10], ...}, {1: 'Anatomy', ...}).

    The formats by card index, and each card's subject. TWO RETURNS AND NOT
    ONE DICT WITH A '_subject' KEY: that was the first shape, and the very
    next line - "is this 12 cards?", summing the values - counted the
    subject map's twelve keys as well and refused its own table. A
    collection that has to be filtered at every use is the wrong shape.

    READ OUT OF build_napmaster.py, NEVER TYPED HERE. build_mod.py nicknames
    a deck's cards '<card> N' by POSITION, so a card's index in that file's
    EXAMS table IS the name startMasterAdept() deals it by - the same
    invariant AoSF_Assemblies took on the day setupAoS started dealing it,
    and the reason _assert_shipped_fronts() holds an order and not just a set.

    AND THE PATTERN IS NOT A REPEAT, which is the whole argument for reading
    it. Three subjects run Written / Demonstration / Practical and
    ENGINEERING RUNS Written / Practical / Demonstration, because its
    Practical is the card with the dice floor and its Demonstration is the
    one with the `need` clause. A Lua table typed as 1,4,7,10 / 2,5,8,11 /
    3,6,9,12 would be wrong on exactly two cards and would deal a Practical
    onto the Demonstration stack with every count correct.

    Parsed rather than imported because build_napmaster.py imports gen,
    which needs WeasyPrint's GTK libraries on PATH - build_mod.py must run
    without them.
    """
    src = io.open(os.path.join(GENERATOR, 'build_napmaster.py'),
                  encoding='utf-8').read()
    out, subj = {}, {}
    names = {'ANA': 'Anatomy', 'ENG': 'Engineering',
             'PRO': 'Procedure', 'THE': 'Theory'}
    for n in ast.parse(src).body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1
                and getattr(n.targets[0], 'id', None) == 'EXAMS'):
            for i, el in enumerate(n.value.elts, 1):
                fmt = el.elts[3].value
                out.setdefault(fmt, []).append(i)
                subj[i] = names[el.elts[1].id]
    if sorted(set(subj.values())) != sorted(names.values()):
        raise SystemExit('build_napmaster.py no longer names four subjects')

    if sorted(out) != ['Demonstration', 'Practical', 'Written']:
        raise SystemExit('build_napmaster.py no longer names three formats: %s'
                         % sorted(out))
    if sorted(i for v in out.values() for i in v) != list(range(1, 13)):
        raise SystemExit('build_napmaster.py EXAMS is not 12 cards')
    for f, v in out.items():
        if len(v) != 4:
            raise SystemExit('%s holds %d cards, not 4' % (f, len(v)))
    return out, subj


def nap_subject_names():
    """ANA -> 'Anatomy', read out of build_nap.py's own line.

    NAP_CREDIT is keyed by the CONSTANT name because that is what the
    TASKS table holds, and ANA is not what a player calls a subject.
    The printed name is on the card, so it comes from the same file
    rather than from a second list here that could drift from it.
    """
    src = io.open(os.path.join(GENERATOR, 'build_nap.py'), encoding='utf-8').read()
    for n in ast.parse(src).body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Tuple)):
            names = [e.id for e in n.targets[0].elts
                     if isinstance(e, ast.Name)]
            try:
                vals = ast.literal_eval(n.value)
            except ValueError:
                continue
            if sorted(names) == ['ANA', 'ENG', 'PRO', 'THE']:
                return dict(zip(names, vals))
    raise SystemExit('build_nap.py no longer names the four subjects')


def duplex_characters(script, name, suffix=None):
    """A duplex character deck in (card, side, name) order.

    HALF AS MANY CARDS AS CHARACTERS. All three of these decks are
    rendered the same way - render_duplex(T[0::2], T[1::2]) - so card 1
    is the first name over the second, and so on. The panel picks one
    by name and has to know which card to deal and which way up;
    deriving both here means a reordered table cannot leave the panel
    showing a name on the wrong side of the wrong card.
    """
    names = []
    for e in _table(script, name):
        n = e.elts[0].value
        # AN IMPOSTER'S TWO SIDES ARE THE SAME PERSON. Apprentices and
        # Technicians are six people on three cards; the five Imposters
        # print two abilities each under one name, so without the side
        # letter the panel would offer "The Archivist" twice and the
        # player could not tell which ability they were picking.
        if suffix is not None:
            n = '%s %s' % (n, e.elts[suffix].value)
        names.append(n)
    if len(names) % 2:
        raise SystemExit('%s has %d %s, which does not pair into '
                         'two-sided cards' % (script, len(names), name))
    if len(set(names)) != len(names):
        raise SystemExit('%s %s does not name its characters uniquely: %s'
                         % (script, name, sorted(names)))
    out = []
    for i, (a, b) in enumerate(zip(names[0::2], names[1::2]), 1):
        out.append((i, 'front', a))
        out.append((i, 'back', b))
    return out


# The three games whose character is chosen from a two-sided stack, and
# the table each one's names are written in. BAT is not here: all four
# Lab Rats stay in play, so there is nothing to choose between them.
CHARACTERS = [('APPRENTICE', 'build_nap.py', 'APPS', None),
              ('TECHNICIAN', 'build_aos.py', 'TECHS', None),
              ('IMPOSTER', 'build_nrj.py', 'IMPOSTERS', 2)]


def exhibit_blocks():
    """1-based index range of each Exhibit domain in build_nrj.py's SCEN.

    The finale deals 5 Knowledge, 5 Physical and 5 Cover-Up, so the Lua
    needs to know which indices are which. Each domain must be one
    contiguous run: if the table is ever interleaved, a range is the wrong
    shape for the job and this says so instead of dealing the wrong cards.
    """
    seen = {}
    for i, e in enumerate(_table('build_nrj.py', 'SCEN'), 1):
        seen.setdefault(e.elts[1].value, []).append(i)
    out = {}
    for dom, idx in seen.items():
        if idx != list(range(idx[0], idx[-1] + 1)):
            raise SystemExit('Exhibit domain %r is not contiguous: %r' % (dom, idx))
        out[dom] = (idx[0], idx[-1])
    return out


# THE RESEARCH POOL: which Tier III deck each game lays out, how many of
# it the finale may retain, and which way round the card is.
#
# EVERY PART OF IT IS READ OUT OF A FILE THAT ALREADY OWNED IT. The cap
# comes from simulation/finale.py's RETAIN, which check_app_sync.py
# measures against the rulebook and the lab - one card of drift is about
# eight points of win rate, so a fourth hand-kept copy in lua.lua is the
# last thing this wants. The label and the orientation come from
# decks.py, and the GAME each deck belongs to is spelled out by its own
# key: NRJ_BAT_ResearchNotes is BAT's.
POOL_GAME = {'Research Notes': 'BAT',
             'Devious Opportunities': 'NAP',
             'Backdoor Routines': 'AoS'}


def retain_caps():
    """How many cards each game may retain, out of simulation/finale.py.

    RETAIN is a 3-tuple in (NAP, BAT, AoS) order - the order the model
    zips it against in finale.py itself - and nothing else in that file
    says which is which, so the order is asserted there rather than
    assumed here.
    """
    src = io.open(os.path.join(_REPO, 'simulation', 'finale.py'),
                  encoding='utf-8').read()
    if 'zip(("NAP", "BAT", "AoS"), RETAIN)' not in src:
        raise SystemExit('finale.py no longer zips RETAIN as NAP, BAT, AoS')
    caps = None
    for node in ast.parse(src).body:
        if (isinstance(node, ast.Assign)
                and getattr(node.targets[0], 'id', '') == 'RETAIN'):
            caps = [e.value for e in node.value.elts]
    if not caps or len(caps) != 3:
        raise SystemExit('simulation/finale.py has no 3-tuple RETAIN')
    return dict(zip(('NAP', 'BAT', 'AoS'), caps))


def answers():
    """Which domain each game's retained cards answer, out of the model.

    ANSWERS is {domain: game} in simulation/finale.py - "which game's
    retained cards answer which domain" - and it is the only place in
    the repo that says so in a form anything can read. The felt labels
    the retained row with these three words and the setup says them out
    loud, so a copy typed into either would be a fourth one.
    """
    src = io.open(os.path.join(_REPO, 'simulation', 'finale.py'),
                  encoding='utf-8').read()
    got = None
    for node in ast.parse(src).body:
        if (isinstance(node, ast.Assign)
                and getattr(node.targets[0], 'id', '') == 'ANSWERS'):
            got = {v.value: k.value
                   for k, v in zip(node.value.keys, node.value.values)}
    if not got or sorted(got) != ['AoS', 'BAT', 'NAP']:
        raise SystemExit('simulation/finale.py has no ANSWERS over the '
                         'three games: %r' % (got,))
    return got


def research_pool():
    """(label, cap, landscape, laid out, domain) per deck, in decks.py's
    order.

    Which is BAT, NAP, AoS - and that puts the one landscape deck in the
    middle of the row, which is the only reason the three fit the felt
    side by side at all.
    """
    caps = retain_caps()
    dom = answers()
    laid = [d for d in DECKS if d['label'] in POOL_GAME]
    if len(laid) != len(POOL_GAME):
        raise SystemExit('decks.py has %d of the %d pool decks'
                         % (len(laid), len(POOL_GAME)))
    out = []
    for d in laid:
        game = POOL_GAME[d['label']]
        if d['key'].split('_')[1] != game:
            raise SystemExit('%s is %s\'s by its key, %s by POOL_GAME'
                             % (d['label'], d['key'].split('_')[1], game))
        # SIX LAID OUT, which the model calls LAID_OUT and the deck
        # calls count. A cap bigger than the deck would deal a hand
        # that cannot be dealt.
        if caps[game] >= d['count']:
            raise SystemExit('%s retains %d of %d'
                             % (d['label'], caps[game], d['count']))
        out.append((d['label'], caps[game], bool(d['land']), d['count'],
                    dom[game]))
    return out


def lua_header(box_guids):
    """The generated block prepended to lua.lua: GUIDs and card indices."""
    # Both names map home: a deck is found by its label, a card by its
    # own name with the number stripped off.
    _NAPM_FMT, _NAPM_SUBJ = napm_formats()
    home = {}
    for d in DECKS:
        g = 'NRJ' if d['game'] == 'IMP' else d['game']
        home[d['label']] = g
        home[d.get('card', d['label'])] = g
        # A DECK THAT NAMES ITS OWN CARDS MAY HOLD MORE THAN ONE KIND.
        # No deck does today - AoSD_Missions carried six Overheat cards
        # until 2026-12-26 and was the only one - but homeBox() strips a
        # trailing number and looks the base up in HERE, so without this
        # loop such a card has no box and putHome does nothing at all,
        # silently, which is how a dropped card stays on the felt forever.
        # The loop costs nothing over an empty `names` and is the second of
        # the three things a two-kind deck needs; see the deck table.
        for _n in d.get('names') or ():
            home[re.sub(r' \d+$', '', _n)] = g
    # Not decks, but they live in a bag and go home like one. The
    # Imposter scenario's cards are in the NRJ bag, so its overlay is
    # too.
    home['NAP Table'] = 'NAP'
    home['BAT Table'] = 'BAT'
    home['AoS Table'] = 'AoS'
    home['IMP Table'] = 'NRJ'
    home['Health Readout'] = 'BAT'
    # THE TWO FACES. Neither is dealt - both lie in the row at the
    # bottom of the table - but each has a box, because a setup stows
    # the one its game does not read. BAT reads the Dial, NAP reads
    # the Chip's colours, and AoS and the Imposter scenario read
    # neither.
    home['Chip'] = 'NAP'
    home['Dial'] = 'BAT'
    # Each game's rulebook goes home to that game's box. The Imposter
    # scenario is NRJ's finale, so its book is the campaign supplement
    # and it lives in the NRJ box with the rest of NRJ.
    for _g, _nick in RULES_NICK.items():
        home[_nick] = RULES_BOX[_g]
    for _nick, _ in NAP_COUNTERS:
        home[_nick] = 'NAP'
    j = lambda xs: ', '.join(xs)
    return '\n'.join([
        '-- ================= GENERATED BY build_mod.py =================',
        '-- Box GUIDs come from the save being built; the two card-index',
        '-- tables are read out of generator/build_nap.py and build_nrj.py.',
        '-- Edit build_mod.py, never this block.',
        'CARD_SCALE = %.2f' % CARD_SCALE,
        'FELT = { x0 = %.2f, x1 = %.2f, z0 = %.2f, z1 = %.2f }' % (
            FELT_X0, FELT_X1, FELT_Z0, FELT_Z1),
        'ROW_PITCH = %.3f' % ROW_PITCH,
        'ROW_CHAR = %.3f' % ROW_CHAR,
        'ROW_MAIN = %.3f' % ROW_MAIN,
        'ROW_SIDE = %.3f' % ROW_SIDE,
        'ROW_TIER = %.3f' % ROW_TIER,
        'CARD_W = %.3f' % CARD_W,
        'CARD_L = %.3f' % CARD_L,
        'BOX = { %s }' % j("%s = '%s'" % (g, box_guids[g]) for g in BOX_ORDER),
        # NOT a fifth BOX entry - see carry_box() for why it must not be.
        "CARRY = '%s'" % box_guids['CARRY'],
        'HOME = { %s }' % j("['%s'] = '%s'" % (k, v) for k, v in sorted(home.items())),
        'CARD_NAME = { %s }' % j("['%s'] = '%s'" % (d['label'], d['card'])
                                 for d in DECKS if d.get('card')),
        # WHICH DECK A CARD BELONGS TO, both ways round: by the name a
        # card carries and by the deck's own label.
        #
        # A SETUP MERGES DECKS - the Opportunities and the Setbacks go
        # into the Assignment deck and the Opportunities deck ceases to
        # exist - so packing up and setting up again looked for a deck
        # that was not there any more and said MISSING DECK. This is
        # what lets the pack-up take the strangers back out of a deck
        # before it stows it.
        'DECK_OF = { %s }' % j(
            "['%s'] = '%s'" % (n, d['label'])
            for d in DECKS
            for n in dict.fromkeys(
                [d.get('card') or d['label'], d['label']]
                + [re.sub(r' \d+$', '', _n) for _n in d.get('names') or ()])),
        # NO DRAFT_OVERHEAT ANY MORE. It published the six Overheat cards
        # by name, read off AoSD_Missions' own `names` so a count typed
        # here could not fall out of step with the sheet. The attrition
        # finale retired those cards on 2026-12-26 - a Program's two uses
        # replaced them - and AoSF_Missions is eight missions and nothing
        # else, so it carries no `names` list and needs no published one.
        # IF A SECOND KIND OF CARD EVER JOINS THAT SHEET, all three come
        # back together: the `names` list, a HOME entry per base name, and
        # a published list for the Lua to iterate rather than a typed count.
        'CHIP_FACE = { %s }' % j('%s = %d' % (c, CHIP_ANGLE[c])
                                 for c in ATTENTION),
        # THE MEASUREMENT, NOT ONLY WHAT IT COMES TO. The panel carries
        # a +/- that turns the dial and prints the offset, so the script
        # needs the same two numbers CHIP_ANGLE is derived from - and
        # chipFaces() has to be the same arithmetic as the line above,
        # or the control would move the dial away from what the save
        # says. test_setup.py checks the two agree.
        'CHIP_SEGMENT = { %s }' % j('%s = %d' % (c, CHIP_SEGMENT[c])
                                    for c in ATTENTION),
        'CHIP_TRIM = %d' % CHIP_TRIM,
        # WHICH FACE, not only which angle. The save's RotationValues and
        # the setup's own turn both have to name the same side of the
        # token or typing a number and pressing Set up NAP disagree.
        'CHIP_FACE_Z = %d' % CHIP_FACE_Z,
        # HALF THE HEALTH READOUT'S WIDTH. The plate is built here, so
        # its size is settled here and the script is told; lua.lua
        # works out where it goes from this and the space it has.
        'BAT_READOUT_HW = %.2f' % READOUT_HW,
        # THE EXHAUSTED CORNER'S BAND, so the Lua can place things
        # against it without re-deriving it from ROW_TIER and the
        # felt. BAT stands its Health and REC dice in a column off
        # its left edge, and a band that moved while the column did
        # not would put two dice inside the corner they are meant to
        # sit beside.
        'EXHAUST_Z = {%.3f, %.3f}' % (EXHAUSTED[2], EXHAUSTED[3]),
        # BAT's dial: the angle that brings each number to the player's
        # edge. The object carries these as RotationValues too, so TTS
        # turns it when you type a number; the script needs them to set
        # the Tyrant's Health at setup.
        'CHIP_DIAL = { %s }' % j('[%d] = %d' % (n, a)
                                 for n, a in sorted(
                                     chip_dial_angles().items())),
    ] + [
        # Each choosable character: which card carries it, which way up.
        '%s = { %s }' % (var, j("{card = %d, back = %s, name = '%s'}"
                                % (c, 'true' if s == 'back' else 'false', n)
                                for c, s, n in duplex_characters(mod, tab, sfx)))
        for var, mod, tab, sfx in CHARACTERS
    ] + [
        # THE MAT'S OWN SHAPE, so the script can resize it at the
        # table. A stretched tile's local space is 1 deep by its
        # image's aspect wide, so world depth is 2 * scaleZ and world
        # width is 2 * aspect * scaleX - and the felt those were set to
        # cover was measured off a screenshot, which is why they are
        # adjustable rather than final.
        'MAT_ASPECT = %.5f' % (lambda wh: wh[0] / float(wh[1]))(
            jpeg_size(os.path.join(SHEETS, nap_table_image()))),
        'MAT_Z = %.2f' % NAP_TABLE_Z,
        # TRACK_CELL WAS HERE: the Health track card's fifteen cells,
        # so BAT could put a snap point in the middle of each. The dial
        # beside the battle pool carries the Prototyrant's Health as of
        # 2026-11-21 and nothing deals that card, so there is nothing
        # for the grid to point at. track_cells() goes with it.
        'DIE_SCALE = %.2f' % DIE_SCALE,
        # THE ALT VIEW'S ANGLE FOR EACH FACE of a landscape card. The
        # save bakes the face-up one into every such card; the script
        # swaps them as cards are turned over, because one angle is
        # right for one face and upside down on the other.
        'ALT_LOOK_UP = {%d, %d, %d}' % ALT_LOOK_UP,
        'ALT_LOOK_DOWN = {%d, %d, %d}' % ALT_LOOK_DOWN,
        # WHICH BOOK ANSWERS TO WHICH KEY, where a setup stands it, and
        # which way up. Separate objects rather than one whose URL was
        # swapped - see RULES_NICK for why.
        #
        # OFF THE TABLE ITSELF, NOT OFF A LIST TYPED HERE. It was the
        # tuple ('BAT', 'NAP', 'AoS', 'IMP') until 2026-12-24, and the
        # fifth book was added to RULES_NICK above without this line
        # noticing: the AoSD object was built, boxed and published, and
        # the script it was built for had no name for it. showRules
        # returned on its first line, so the draft finale dealt five
        # decks and left the shipped AoS rules standing in the corner -
        # a book right in every owner and unreachable, which is this
        # kit's own bug for the third time.
        'RULES_NICK = { %s }' % j("%s = '%s'" % (g, RULES_NICK[g])
                                  for g in sorted(RULES_NICK)),
        # WHICH CARD INDICES HOLD EACH FORMAT, read out of
        # build_napmaster.py by napm_formats(). startMasterAdept deals
        # three stacks by these names, and the pattern is NOT a repeat -
        # Engineering runs Written / Practical / Demonstration where the
        # other three subjects run Written / Demonstration / Practical, so
        # a table typed in Lua would be wrong on two cards with every
        # count still correct. See napm_formats' own docstring.
        'NAPM_FORMATS = { %s }'
        % j("%s = {%s}" % (f, ', '.join(str(i) for i in _NAPM_FMT[f]))
            for f in sorted(_NAPM_FMT)),
        # AND WHICH SUBJECT EACH CARD IS, for the setup rule that all four
        # must appear among the nine. Same reason as the formats: it is a
        # property of the card table, so it is read and not typed.
        'NAPM_SUBJECT = { %s }'
        % j("'%s'" % _NAPM_SUBJ[i] for i in range(1, 13)),
        'RULES_POS = {%.2f, %.3f, %.3f}' % RULES_POS,
        'RULES_ROT = {%d, %d, %d}' % RULES_ROT,
        # Where the four one-of-a-kind markers live when nothing has
        # borrowed them, so a setup can move them and Pack up can put
        # them back.
        'DICE_HOME = { %s }' % j("['%s'] = {%.2f, %.2f}" % (k, v[0], v[1])
                                 for k, v in sorted(HOME_MARKERS.items())),
        # ...and where every loose object on the table belongs, by
        # GUID, which is the only thing that tells four Purple dice
        # apart. Pack up reads this one.
        'MARKER_HOME = { %s }' % j("['%s'] = {%.2f, %.2f}" % (k, v[0], v[1])
                                   for k, v in sorted(MARKER_HOME.items())),
        'NAP_CREDIT = { %s }' % j('%s = {%s}' % (k, j(str(i) for i in v))
                                  for k, v in sorted(nap_credit_tasks().items())),
        'NAP_SUBJECT = { %s }' % j("%s = '%s'" % (k, v)
                                   for k, v in sorted(
                                       nap_subject_names().items())),
        'NAP_EXAM = { %s }' % j('%s = {%s}' % (k, j(str(i) for i in v))
                                for k, v in sorted(
                                    nap_exam_subjects().items())),
        'EXHIBIT_BLOCK = { %s }' % j("['%s'] = {%d, %d}" % (k, v[0], v[1])
                                     for k, v in sorted(exhibit_blocks().items())),
        # The Research Pool, in table order: label, retain cap, whether
        # the card is landscape, and how many the game lays out - see
        # research_pool(). The last is what tells the Imposter setup
        # that the carry bag holds a whole deck and the box has none.
        'IMP_POOL = { %s }' % j("{'%s', %d, %s, %d, '%s'}"
                                % (n, c, 'true' if l else 'false', k, d)
                                for n, c, l, k, d in research_pool()),
        '-- ======================= end generated =======================',
        '', ''])


# A BAG ONE SETUP LOOKS IN.
#
# Jon's ask, 2026-11-12: somewhere to put the cards you are carrying
# forward to the next game of the campaign. Yellow, on the rail at the
# same 6.5 pitch as the other four, and it ships EMPTY - it is a place
# the player puts things, not a box a setup deals from.
#
# AND THE IMPOSTER SCENARIO IS WHAT THEY ARE CARRIED INTO (Jon,
# 2026-11-13), so that setup, and only that setup, reads it: the cards
# in here are the ones you CLAIMED, which is the whole definition of a
# retained card. A family the bag has nothing of is dealt its cap at
# random instead, which is the rulebook's own standalone mode. Nothing
# else in the script reads the bag and nothing at all writes to it.
#
# AT THE LEFT END, OUTSIDE BAT, AND NOT THE RIGHT. The right end is
# where BAT's rulebook starts - RULES_POS, x 30.10, on this same rail -
# so the first placement put the bag 2.6 from it and it sat on the
# book. The left end is empty out to the edge of the table. Anything
# else that wants the rail from now on has the same 6.5 of room to
# find: check_app_sync.py measures it against every other rail object
# rather than against the number below.
#
# DELIBERATELY NOT IN BOX, and that is the whole design. BOX is the
# table of bags deckOut searches, putHome files into and packUp sweeps
# towards, all by the name of the card; a fifth entry there would have
# the next setup deal the carried cards straight back out, which is the
# opposite of carrying them forward. boxFor() finds no home for this
# bag either, so packable() answers nil for it and Pack up neither
# stows it nor reports it as something left on the table.
#
# ITS GUID GOES TO THE SCRIPT ALL THE SAME, for one reason: settle().
# The mat and the four boxes are unlocked on load and dropped onto the
# rail to find their own resting height, and a bag left out of that
# list hangs at the y the save gives it. One line in settle(), and no
# other line in the script, may know this GUID.
CARRY_TITLE = 'CARRY  Kept for the next game'
CARRY_COLOR = (0.78, 0.63, 0.16)
CARRY_X = -27.5


def carry_box():
    r, g, b = CARRY_COLOR
    return {"GUID": guid(), "Name": "Bag",
            "Transform": xf(CARRY_X, 5.20, 20.5, (0, 0, 0), 1.6),
            "Nickname": CARRY_TITLE,
            "Description": "Cards you are carrying forward to the next game"
                           " of the campaign. Put the Tier III cards you"
                           " CLAIMED in here: Set up Imposter takes them out"
                           " as your retained Research Pool, and deals a deck"
                           " this bag has none of at random instead. No other"
                           " setup looks in here.",
            "ColorDiffuse": {"r": r, "g": g, "b": b},
            # Locked for the same reason the others are: a bag resting
            # on the rail rolls off it otherwise, and a locked bag still
            # opens and still takes putObject.
            "Locked": True, "Grid": True, "Snap": True, "Autoraise": True,
            "Sticky": True, "MaterialIndex": -1, "MeshIndex": -1,
            "ContainedObjects": []}


def box(game, contained, x):
    r, g, b = GAME_COLOR[game]
    return {"GUID": guid(), "Name": "Bag",
            # Also dropped onto the rail on load; see panel() above.
            "Transform": xf(x, 5.20, 20.5, (0, 0, 0), 1.6),
            "Nickname": BOX_TITLE[game],
            "Description": "%d decks. A setup button takes out what it needs."
                           % len(contained),
            "ColorDiffuse": {"r": r, "g": g, "b": b},
            # Locked: a bag resting on the rail rolls off it otherwise,
            # and a locked bag still opens and still takes putObject.
            "Locked": True, "Grid": True, "Snap": True, "Autoraise": True,
            "Sticky": True, "MaterialIndex": -1, "MeshIndex": -1,
            "ContainedObjects": contained}


def guid():
    while True:
        g = ''.join(rng.choice('0123456789abcdef') for _ in range(6))
        if g not in USED:
            USED.add(g)
            return g


# How a deck sits in its bag: face down. The cards inside it have to
# agree - see card() - so this is named rather than written twice.
DECK_ROT = (0, 180, 180)

# WHICH WAY UP THE ALT VIEW HOLDS A LANDSCAPE CARD.
#
# Hold Alt over a Lab Rat and it came up on its side: the preview turns
# every card's long edge vertical, so the eleven landscape decks - the
# Rats, the Technicians, the Imposters, every NAP Task, Opportunity,
# Setback, Final Exam and Time Slot, and NRJ's Imposter
# Tasks, Following Setbacks and Devious Opportunities - were read with
# your head tilted.
#
# SidewaysCard was already right: the sheets are 1050x750 cells and
# both the deck and every card inside it carry the flag, which is all
# TTS gives you for the TABLE. The Alt view is a separate thing with
# its own field, AltLookAngle, which is {0, 0, 0} on every object in
# every save on this machine - nobody had ever set one, so the preview
# was using its default.
#
# The TTS API says of alt_view_angle only that "when non-zero, the Alt
# view will use the specified Euler angle to look at the object". The
# z is the roll that matters here and the y is the card's own facing.
#
# ONE ANGLE CANNOT BE RIGHT FOR BOTH FACES. Flipping a card reverses
# the sense of the roll, so a single number is right for the side it
# was measured on and 180 degrees out on the other: the first value
# tried here was (0, 180, 90), which Jon reported as side B correct
# and side A - the side you actually read - upside down. The two
# differ by exactly that 180, and which one an object wants depends on
# which way up it is lying, so lua.lua sets it as cards are turned.
#
# THE SAVE BAKES THE FACE-UP ONE, because every landscape card this
# mod deals is dealt face-up, and because it is the fallback: if
# assigning alt_view_angle from a script turns out not to take on this
# build - as setCustomObject on a PDF did not - the front still reads
# correctly and only the backs are upside down, which is the better
# half of the trade rather than a new bug.
#
# AND DO NOT PRESS Q OR E IN THE ALT VIEW. Those rotate the preview and
# TTS saves the result onto the object, so one press on one card is a
# setting you then have to find; that is the mechanism behind every
# report of a deck that comes up sideways on one player's machine and
# not another's.
ALT_LOOK_UP = (0, 180, 270)
ALT_LOOK_DOWN = (0, 180, 90)


def alt_look(sideways):
    """The Alt view's angle for a card lying face up, if it needs one.

    Portrait cards get no field at all rather than an explicit zero:
    zero IS the default, and writing it would say this had been
    thought about for a card where there is nothing to think about.
    """
    if not sideways:
        return {}
    x, y, z = ALT_LOOK_UP
    return {"AltLookAngle": {"x": float(x), "y": float(y), "z": float(z)}}


def xf(x, y, z, rot=(0, 180, 0), s=1.0):
    return {"posX": x, "posY": y, "posZ": z, "rotX": rot[0], "rotY": rot[1], "rotZ": rot[2],
            "scaleX": s, "scaleY": s, "scaleZ": s}


_URL_HASH = {}


def url(name):
    """An image's URL, carrying its content hash as ?v=.

    MOST SHEETS DO NOT CARRY A HASH IN THEIR NAME. The table
    overlays and the eight dice do - make_template and make_dice
    rename them whenever the picture changes - but every card sheet
    and every card back is a fixed filename, so a re-rendered deck
    arrives at a URL TTS already holds in its cache and the old art
    goes on showing. The Tyrant Attack cards were lightened on
    2026-11-12 and would not have changed on the table.

    The rulebooks were given this token first, for the same reason
    and after the same symptom. jsdelivr resolves the file and
    ignores the token; TTS keys its cache on the whole string.

    Memoised, because url() is called once per card and some of
    these sheets are several megabytes.
    """
    u = "%s/%s" % (BASE_URL.rstrip('/'), name)
    if not BASE_URL.startswith('http'):
        return u          # file:// - a '?' there is part of the name
    if name not in _URL_HASH:
        p = os.path.join(SHEETS, name)
        _URL_HASH[name] = (hashlib.md5(io.open(p, 'rb').read()).hexdigest()[:8]
                           if os.path.exists(p) else None)
    # A missing file keeps its bare URL; REQUIRED_IMAGES.txt is what
    # reports it, and a token on a name that resolves to nothing
    # would only make the 404 harder to read.
    if not _URL_HASH[name]:
        return u
    return "%s?v=%s" % (u, _URL_HASH[name])


# THE RULEBOOKS, by the key the script looks one up under. TWO OF THESE
# KEYS ARE NOT GAMES, and that is the whole trick of this table: it is
# keyed by BOOK, not by game, so a game can have more than one and
# something other than a game can have one at all.
#
#   IMP   the Imposter Scenario is NRJ's finale, not a fifth game, so it
#         reads the campaign supplement, where that scenario is written.
#
#   AoSF WAS THE SECOND ONE AND IS GONE, 2026-12-27. The attrition finale
# had a book of its own while it was a DRAFT ending beside the shipped
# stages one - and for that whole time the book under 'AoS' described an
# ending no button had started since 2026-12-26. Folding the finale into
# rules/aos.html retires the second book, so AoS is one game with one
# rulebook again, as BAT and NAP are.
RULEBOOK = {'BAT': 'BAT_Rulebook.pdf', 'NAP': 'NAP_Rulebook.pdf',
            'AoS': 'AoS_Rulebook.pdf', 'IMP': 'NRJ_Campaign_Supplement.pdf',
            # THE MASTER ADEPT DRAFT FINALE'S BOOK, 2026-12-28. A fifth
            # Custom_PDF, in the NAP bag, under a key that is NOT a game -
            # the same shape AoSF had for its one day, and right for the
            # same reason: this is a draft ending BESIDE a shipped one, so
            # the shipped NAP book must stay in the corner until the draft
            # finale is actually started.
            'NAPM': 'NAP_Finale_Master_Adept.pdf'}
RULEBOOK_DIR = os.path.join(_REPO, 'rules')

# FOUR BOOKS, NOT ONE BOOK THAT CHANGES.
#
# It was one Custom_PDF and showRules swapped its URL with
# setCustomObject() and reload(), which is the documented way to do
# it. At Jon's table it did not take: his autosave after a NAP setup
# still held BAT_Rulebook.pdf as the object's own URL, so the call had
# not changed the object's DATA, let alone failed to fetch a file.
# There was no Lua error in the chat or in Player.log, the GUID the
# script looks the object up by is the one the object has, and the
# URL table it reads from is right - the mechanism simply does not
# work on this build.
#
# So the book is a component now, like the table overlay: each game's
# lives in that game's box and its setup deals it to the rail. Taking
# a thing out of a bag and putting it back is the one piece of
# machinery in this mod that has never let us down.
RULES_NICK = {'BAT': 'BAT Rules', 'NAP': 'NAP Rules',
              'AoS': 'AoS Rules', 'IMP': 'NRJ Rules',
              'NAPM': 'Master Adept Rules'}
# WHICH BOX EACH BOOK GOES HOME TO, which is NOT the key. One book lives
# in a box named something else - NRJ's supplement, under the key IMP -
# and before this map existed the HOME loop below said
# `'NRJ' if _g == 'IMP' else _g`. That special case held while IMP was the
# only such key and broke the moment there were two: the attrition kit's
# book, under AoSF, would have been filed into a box called AoSF that does
# not exist, and a deckOut for it finds nothing and says MISSING RULEBOOK.
# AoSF is gone again, so the map is once more doing a job one `if` could
# do - and it is kept, because the `if` is the version that was wrong.
RULES_BOX = {'BAT': 'BAT', 'NAP': 'NAP', 'AoS': 'AoS', 'IMP': 'NRJ',
             'NAPM': 'NAP'}
# WHAT THE BOOK SAYS IT IS, when the key is not a word a player knows.
RULES_DESC = {'IMP': 'the Imposter Scenario, in the NRJ supplement',
              'NAPM': 'the Master Adept draft finale, in the NAP box'}
# WHERE JON PUT IT, read off his table rather than guessed at.
RULES_POS = (30.10, 3.622, 19.092)
RULES_ROT = (0, 180, 0)
RULES_SCALE = 1.25


def rules_hash(game):
    """The md5 of the book as it is on disk, eight hex, as the sheets use."""
    p = os.path.join(RULEBOOK_DIR, RULEBOOK[game])
    if not os.path.exists(p):
        raise SystemExit('%s is missing - run rules/build.py' % p)
    return hashlib.md5(io.open(p, 'rb').read()).hexdigest()[:8]


def rules_url(game):
    """One game's book, with its content hash carried as ?v=.

    THE PICTURE PROBLEM AGAIN, AND THIS WAS THE HALF LEFT UNDONE.
    Every image in this mod is named for its own content hash
    because a stable URL means both jsdelivr and TTS's own asset
    cache will go on serving a superseded copy - see table_image,
    where both of them did exactly that.

    The four books cannot take the same medicine: they are published
    deliverables, linked from the README and shipped inside
    print-and-play, so their FILENAMES have to stay put. A query
    token does the same work from the other end. jsdelivr resolves
    the file and ignores the token; TTS keys its cache on the whole
    URL string, so a revised book arrives as a URL nothing has ever
    fetched and cannot be answered from a cache.

    Jon read a NAP book on 2026-11-11 that was three revisions old
    while the CDN was serving the current one byte for byte. Nothing
    was wrong with the push, the file or the URL - the fetch simply
    never happened.
    """
    u = "%s/%s" % (RULES_URL.rstrip('/'), RULEBOOK[game])
    if not RULES_URL.startswith('http'):
        return u      # file:// - a '?' there is part of the filename
    return "%s?v=%s" % (u, rules_hash(game))


def rulebook(game, on_rail=False):
    """One game's rulebook. BAT's starts on the rail; the rest wait.

    It is NOT in settle() - settling would drop it onto whatever is
    under it and undo the placement.
    """
    pos = RULES_POS if on_rail else (0, 2.0, 0)
    return {"GUID": guid(), "Name": "Custom_PDF",
            "Transform": xf(pos[0], pos[1], pos[2], RULES_ROT, RULES_SCALE),
            "Nickname": RULES_NICK[game],
            "Description": "The rules for %s. Click the button, then zoom"
                           " in to read." % RULES_DESC.get(game, game),
            "Tooltip": True,
            "ColorDiffuse": {"r": 1.0, "g": 1.0, "b": 1.0},
            "Locked": True, "Grid": False, "Snap": False,
            "CustomPDF": {"PDFUrl": rules_url(game), "PDFPassword": "",
                          "PDFPage": 0, "PDFPageOffset": 0}}


def card(deck_id, idx, nickname, rot, s, sideways, desc):
    # A CONTAINED CARD CARRIES ITS OWN ROTATION, AND TTS HONOURS IT. The
    # deck was stored face down and every card inside it face up, which
    # is how TTS records a card someone has flipped over inside a deck.
    # So dragging one off the Assignment deck handed you a card turned
    # 180 degrees from the deck it came out of - it arrived upside down,
    # and only on that first drag, because from then on the card was
    # already turned. All 30 decks had it.
    #
    # Scale and SidewaysCard went the same way: a card out of a
    # landscape deck is a landscape card, at the deck's size.
    #
    # NO DEFAULTS. The bug was a default - xf(0, 0, 0) quietly meant
    # face up - and a default here hid the fix just as well: dropping
    # the caller's rot=DECK_ROT changed nothing and no check noticed,
    # because the signature put it back. The caller says.
    #
    # desc WAS THE LAST DEFAULT LEFT and it hid the same way: with
    # desc='' every card in the set shipped with an empty hover,
    # and the save was still valid, still loaded and still looked
    # right. Required now, so a deck cannot be added without
    # someone deciding what a card off it says.
    out = {"GUID": guid(), "Name": "Card", "Transform": xf(0, 0, 0, rot, s),
           "Nickname": nickname, "Description": desc, "CardID": deck_id * 100 + idx,
           "Locked": False, "Grid": True, "Snap": True, "Autoraise": True, "Sticky": True,
           "SidewaysCard": sideways}
    # THE CARD CARRIES IT, NOT JUST THE DECK. A card dragged off a deck
    # is a new object built from the entry inside it, so an angle set
    # on the deck alone is an angle the card you are actually holding
    # has never heard of - the same way SidewaysCard and the scale had
    # to go on both.
    out.update(alt_look(sideways))
    return out


def build_deck(d, deck_id, pos):
    # `sheet` and `first` let two decks share ONE face sheet and take
    # different slices of it, which is how a sheet whose cards need two
    # different backs is shipped: a TTS deck carries exactly one BackURL.
    # TTS addresses a card as deck_id * 100 + its index in the grid, so the
    # offset is all that is needed. See NAP_Slots in decks.py, which takes
    # three cells of a six cell sheet.
    sheet = d.get('sheet', d['key'])
    first = d.get('first', 0)
    face = url(sheet + '_TTS.png')
    back = (url(sheet + '_TTS_back.png') if d['back'] == 'unique'
            else url(d['back'] + '.png'))
    custom = {str(deck_id): {"FaceURL": face, "BackURL": back,
                             "NumWidth": d['w'], "NumHeight": d['h'],
                             "BackIsHidden": True, "UniqueBack": d['back'] == 'unique',
                             "Type": 0}}
    # A CARD IS NOT ITS DECK. The hover text on one card of Time Slots
    # read "Time Slots 2"; it is a Time Slot. `card` in decks.py names
    # the singular where it differs, and the Lua is told the mapping so
    # that it can still find a card by name.
    one = d.get('card', d['label'])
    scale = LAND_SCALE if d['land'] else CARD_SCALE

    # A CARD'S HOVER SAYS HOW BIG ITS DECK IS, from 2026-11-23,
    # Jon's call. The DECK object has carried 'BAT  |  16 cards'
    # all along, but a card dragged off it carried an empty
    # Description - so the count vanished at the exact moment you
    # want it, which is with a card in your hand and the pile face
    # down. Both strings are built here, once, so they cannot drift.
    #
    # THE CARD NAMES ITS DECK TOO. Its own nickname is 'Splice 7';
    # 'Splices' is written nowhere else on the object, and a count
    # with nothing to count is worse than no count at all.
    #
    # PLURAL, because BAT's Wake-Up is a one-card deck and the deck
    # hover has been reading '1 cards' since the mod was first built.
    many = '%d card%s' % (d['count'], '' if d['count'] == 1 else 's')
    deck_hover = '%s  |  %s' % (d['game'], many)
    card_hover = '%s %s  |  %s' % (d['game'], d['label'], many)

    # A DECK MAY NAME ITS OWN CARDS. The positional '<card> N' is right for
    # every deck whose cards are one kind of thing, and wrong the moment one
    # is not: AoSD_Missions carried six Overheat cards that were emphatically
    # not 'Mission 9'..'Mission 14', and lua.lua reached for them by
    # nickname. No deck needs this today, and the check stays because the
    # next two-kind deck will. A `names` list must be exactly `count` long,
    # which is the only thing that keeps it in step with the sheet.
    names = d.get('names')
    if names is not None and len(names) != d['count']:
        raise SystemExit('%s: %d names for %d cards'
                         % (d['key'], len(names), d['count']))
    contained, ids = [], []
    for i in range(first, first + d['count']):
        nick = (names[i - first] if names
                else '%s %d' % (one, i - first + 1))
        contained.append(card(deck_id, i, nick,
                              rot=DECK_ROT, s=scale,
                              sideways=bool(d['land']),
                              desc=card_hover))
        ids.append(deck_id * 100 + i)
    r, g, b = GAME_COLOR[d['game']]
    obj = {"GUID": guid(), "Name": "Deck" if d['count'] > 1 else "CardCustom",
           "Transform": xf(pos[0], pos[1], pos[2], DECK_ROT, scale),
           "Nickname": d['label'],
           "Description": deck_hover,
           "ColorDiffuse": {"r": 1.0, "g": 1.0, "b": 1.0},
           "Locked": False, "Grid": True, "Snap": True, "Autoraise": True, "Sticky": True,
           "SidewaysCard": bool(d['land']),
           "DeckIDs": ids, "CustomDeck": custom, "ContainedObjects": contained}
    obj.update(alt_look(bool(d['land'])))
    if d['count'] == 1:
        obj.pop("DeckIDs")
        obj.pop("ContainedObjects")
        obj["CardID"] = deck_id * 100 + first
    return obj


def panel():
    return {"GUID": guid(), "Name": "Custom_Tile",
            # ON the rail, not behind it. At scale 2.6 the mat was 5.2
            # deep - deeper than the rail - so at z 21 most of it hung off
            # the back of the table and only the buttons, which float 0.5
            # above it, cleared the woodwork. At 2.0 it is 4 deep, and
            # z 20 puts its front edge at 18, just clear of the top dealt
            # row at 17.96. The height is above the rail rather than on
            # JUST ABOVE THE RAIL, AND LET IT FALL. 1.70, 2.20 and 3.00
            # buried the mat in the rail; 5.75, read off two cards that
            # turned out not to have been resting on it, floated it well
            # above. The height of that rail is not in the save and three
            # guesses and one bad measurement did not find it, so lua.lua
            # unlocks this on load, lets gravity put it on the surface,
            # and locks it where it lands. Start low enough that the drop
            # is short and it cannot bounce off onto the felt.
            "Transform": xf(0, 5.40, 20.0, (0, 180, 0), 2.0),
            "Nickname": "Control Panel",
            "Description": "Setup and counters for The Nobulous Set",
            "ColorDiffuse": {"r": 0.93, "g": 0.91, "b": 0.85},
            "Locked": True, "Grid": False, "Snap": False,
            "CustomImage": {"ImageURL": url("ControlPanel.png"), "ImageSecondaryURL": "",
                            "ImageScalar": 1.0, "WidthScale": 0.0,
                            "CustomTile": {"Type": 3, "Thickness": 0.1,
                                           "Stackable": False, "Stretch": True}}}


# THE NAP TABLE OVERLAY. A transparent PNG of the NAP layout, laid flat
# on the felt so the red shows through its outlines. It lives in the NAP
# bag like everything else, so the setup deals it and Pack up bags it.
#
# A stretched tile's local space is 1 deep by its image's aspect wide,
# so scale IS the half-depth: 18.8 covers z -18.6 to 19.0, and
# 18.8 * 2800/1880 is 28.0, which is the felt's half-width. The template
# is drawn to exactly that frame, so the two cannot disagree.
# THE MAT COVERS THE FELT EXACTLY, and both come from FELT above: half
# the depth is the scale, because a stretched tile's local space is 1
# deep by its image's aspect wide. The template is drawn at that same
# aspect, so the scale stays uniform and nothing in the picture is
# stretched - which it was, by 5%, when the mat was widened to the
# table without the drawing being redrawn to match.
NAP_TABLE_SCALE = (FELT_Z1 - FELT_Z0) / 2.0
NAP_TABLE_Z = (FELT_Z1 + FELT_Z0) / 2.0


# THE TWO READOUTS ABOVE NAP'S PILES.
#
# 3DText, not a tile: a tile needs an image, and these need TEXT that
# the script rewrites as cards land on the pile. rotX 90 lies the text
# flat on the table facing up - read off Jon's own save, which is also
# where the shape of this object came from.
#
# They live in the NAP box and are dealt by the NAP setup, like the
# table overlay, because the other three games have no piles to count.
NAP_COUNTERS = (
    ('Credit Record', 'CREDITS  0'),
    ('Banked Opportunities', 'BANKED  0'),
)


def counter(nick, text):
    return {"GUID": guid(), "Name": "3DText",
            "Transform": xf(0, 2.0, 0, (90, 0, 0), 1.0),
            "Nickname": nick,
            "Description": "Dealt by Set up NAP, above the pile it counts.",
            "Locked": True, "Grid": False, "Snap": False, "Tooltip": True,
            "Text": {"Text": text,
                     "colorstate": {"r": 1.0, "g": 1.0, "b": 1.0},
                     "fontSize": 52}}


def png_size(path):
    """(width, height) of a PNG, from its IHDR, for the same reason."""
    with open(path, 'rb') as fh:
        d = fh.read(24)
    if d[1:4] != b'PNG':
        raise SystemExit('%s is not a PNG' % path)
    return (int.from_bytes(d[16:20], 'big'), int.from_bytes(d[20:24], 'big'))


def jpeg_size(path):
    """(width, height) of a JPEG, without Pillow.

    Pillow's text engine is blocked on this machine by Windows Smart
    App Control and its image half may follow, so the one number the
    build needs out of this file is read from the file.
    """
    with open(path, 'rb') as fh:
        d = fh.read()
    i = 2
    while i < len(d) - 9:
        if d[i] != 0xFF:
            i += 1
            continue
        m = d[i + 1]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h = (d[i + 5] << 8) | d[i + 6]
            w = (d[i + 7] << 8) | d[i + 8]
            return w, h
        i += 2 + ((d[i + 2] << 8) | d[i + 3])
    raise SystemExit('no JPEG size in %s' % path)


def table_image(game):
    """A game's overlay filename, which carries its content hash.

    Found rather than named: tts/make_template.py renames it whenever
    the picture changes, so that no CDN and no TTS cache can serve a
    superseded one. Both of them did.
    """
    for f in sorted(os.listdir(SHEETS)):
        if f.startswith('%s_Table' % game) and f.endswith('.jpg'):
            return f
    return '%s_Table.jpg' % game


def nap_table_image():
    """The overlay's current filename, which carries its content hash.

    Found rather than named: tts/make_template.py renames it whenever
    the picture changes, so that no CDN and no TTS cache can serve a
    superseded one. Both of them did.
    """
    for f in sorted(os.listdir(SHEETS)):
        if f.startswith('NAP_Table') and f.endswith('.jpg'):
            return f
    return 'NAP_Table.jpg'


def dial_object(pos=(0, 1.4, 0)):
    """BAT's 0-20 dial: the Chip's other face, as an object of its own.

    IT LIES ON THE TABLE BESIDE THE CHIP, and is moved rather than
    dealt. It was in the BAT bag, which meant Pack up swallowed it;
    Jon wants it back in its place at the bottom of the table with the
    dice, which is exactly what the Chip already does. Only BAT reads
    it - the Tyrant's Health - and only NAP reads the Chip, so both
    simply wait their turn in the same row.

    ITS OWN ROTATION VALUES, so typing a number at it is TTS's job
    rather than the script's: twenty-one of them, one per number, from
    the same measurement of the scan that CHIP_DIAL comes from.
    """
    return {"GUID": guid(), "Name": "Custom_Token",
            "Transform": xf(pos[0], pos[1], pos[2], (0, 0, 0), CHIP_SCALE),
            "Nickname": "Dial",
            "Description": "The Tyrant's Health. Set up BAT turns it.",
            "ColorDiffuse": {"r": 1.0, "g": 1.0, "b": 1.0},
            "Locked": False, "Grid": True, "Snap": True,
            "Autoraise": True, "Sticky": True,
            "CustomImage": {"ImageURL": url(chip_image('Dial')),
                            "ImageSecondaryURL": "", "ImageScalar": 1.0,
                            "WidthScale": 0.0,
                            "CustomToken": {"Thickness": 0.2,
                                            "MergeDistancePixels": 15.0,
                                            "StandUp": False,
                                            "Stackable": False}},
            "RotationValues": [
                {"Value": n, "Rotation": {"x": 0, "y": a, "z": 0}}
                for n, a in sorted(chip_dial_angles().items())]}


# THE HEALTH READOUT'S PLATE, AND IT IS NOT A PLATE ANY MORE. It was
# the control panel's dark mat, small; Jon wanted it narrower and
# without the dark ground, so the image is a transparent one of its
# own and what you see is the three buttons and the outline the felt
# already draws under them.
#
# A stretched tile's local space is 1 deep by its image's aspect wide,
# so a uniform scale s makes it 2s deep and 2 * aspect * s across. The
# half width is the one number lua.lua and this file both read, and
# the aspect is what sets where the buttons go inside it.
READOUT_HW = 2.0
READOUT_IMAGE = 'DialPlate.png'


def readout_object():
    """BAT's Health readout: a plate beside the Dial, with +/- buttons.

    IT CARRIES NO BUTTONS HERE. lua.lua draws them, as it does for the
    rulebook, because the label in the middle is the Tyrant's Health
    and changes; a button written into the save would be a number
    frozen at whatever it was when this file ran.
    """
    aspect = (lambda wh: wh[0] / float(wh[1]))(
        png_size(os.path.join(SHEETS, READOUT_IMAGE)))
    return {"GUID": guid(), "Name": "Custom_Tile",
            "Transform": xf(0, 1.2, 0, (0, 180, 0), READOUT_HW / aspect),
            "Nickname": "Health Readout",
            "Description": "The Prototyrant's Health, with a button each"
                           " side. The dial beside it is the same number.",
            "ColorDiffuse": {"r": 1.0, "g": 1.0, "b": 1.0},
            "Locked": True, "Grid": False, "Snap": False,
            "CustomImage": {"ImageURL": url(READOUT_IMAGE),
                            "ImageSecondaryURL": "", "ImageScalar": 1.0,
                            "WidthScale": 0.0,
                            "CustomTile": {"Type": 3, "Thickness": 0.1,
                                           "Stackable": False,
                                           "Stretch": True}}}


def game_table(game):
    """The printed layout a setup lays down. One shape, two pictures.

    NAP's and BAT's overlays are the same tile stretched over the same
    felt; only the drawing differs, so there is one builder rather than
    two that could drift apart in scale or in which way up they go.
    """
    return {"GUID": guid(), "Name": "Custom_Tile",
            "Transform": xf(0, 0.98, NAP_TABLE_Z, (0, 180, 0),
                            NAP_TABLE_SCALE),
            "Nickname": "%s Table" % game,
            "Description": "The %s layout. Set up %s lays it down."
                           % (game, game),
            "ColorDiffuse": {"r": 1.0, "g": 1.0, "b": 1.0},
            "Locked": True, "Grid": False, "Snap": False,
            "Tooltip": False,
            "CustomImage": {"ImageURL": url(table_image(game)),
                            "ImageSecondaryURL": "", "ImageScalar": 1.0,
                            "CustomTile": {"Type": 0, "Thickness": 0.05,
                                           "Stackable": False,
                                           "Stretch": True}}}



# A DIE WITH NO ROTATION VALUES CANNOT BE SET TO A NUMBER. These carried
# none, so nothing - not a script, not typing a number over one - could
# put a 2 face up.
#
# MEASURED, NOT ASSUMED. TTS's own d6 arrangement was the obvious guess
# and it was wrong for these faces: typing 1 to 6 on it produced 2, 4,
# 1, 6, 3, 5. So each rotation now carries the value it actually shows.
# The 5 also takes a 180 turn about Y, because flipping about X alone
# brings that face up upside down.
D6 = [{"Value": 1, "Rotation": {"x": -90, "y": 0, "z": 0}},
      {"Value": 2, "Rotation": {"x": 0, "y": 0, "z": 0}},
      {"Value": 3, "Rotation": {"x": 0, "y": 0, "z": -90}},
      {"Value": 4, "Rotation": {"x": 0, "y": 0, "z": 90}},
      {"Value": 5, "Rotation": {"x": 180, "y": 180, "z": 0}},
      {"Value": 6, "Rotation": {"x": 90, "y": 0, "z": 0}}]


def dice_objects():
    # Checked in beside this script, so read it from there rather than
    # from the machine it was first written on - that hardcoded path
    # meant build_mod.py could not run anywhere else at all.
    src = json.load(open(os.path.join(os.path.dirname(
        os.path.abspath(__file__)), 'dice_objects.json')))
    out = []
    # ONE ROW ALONG THE BOTTOM, UNDER EVERY CARD. Still a 2x2 block per
    # colour - four in a line reads as a queue, not a pool - but the
    # blocks run left to right instead of down the left edge, which is
    # what leaves the lower right corner free for exhausted dice.
    #
    # The lowest card row reaches z -16.26, so the blocks sit at -16.9
    # and -17.9. Every number in here is spoken for.
    # THE BAND UNDER THE CARDS, AND THE WHOLE OF IT. A die is about a
    # unit across at scale 1, so 1.8 here, and a 2x2 block of them is
    # DROP + 1.8 deep. The band runs from the bottom of the lowest card
    # row to the back edge of the felt, and the pair of rows is centred
    # in it - so moving a card row moves the dice, rather than leaving
    # them where a previous felt put them.
    strip_top = ROW_TIER - CARD_L / 2.0
    DROP = 1.9
    DICE_Z = (strip_top + FELT_Z0) / 2.0 + DROP / 2.0
    ORDER = ('Pink', 'Purple', 'Blue', 'Green', 'Yellow')
    BLOCK0, BLOCK_PITCH = -27.0, 4.3
    BLOCK = dict((n, BLOCK0 + i * BLOCK_PITCH) for i, n in enumerate(ORDER))
    OFFS = ((0.0, 0.0), (1.9, 0.0), (0.0, -DROP), (1.9, -DROP))
    # The Chip and the three utility dice follow the colours along the
    # same row, and all of it stops well left of the exhausted corner.
    # The Chip and the three stat dice follow the blocks along the same
    # band, in one row now that a die is 1.8 across.
    lay = {'Chip': (-4.8, DICE_Z - DROP / 2),
           'Health': (-2.0, DICE_Z), 'Strategy': (0.0, DICE_Z),
           'Recovery': (2.0, DICE_Z),
           # Right of the three stat dice and left of where BAT's
           # exhausted corner begins.
           'Dial': (4.6, DICE_Z - DROP / 2)}
    HOME_MARKERS.update(lay)
    seen = {}
    for o in src:
        nick = o.get('Nickname') or 'Die'
        seen[nick] = seen.get(nick, 0) + 1
        if nick in BLOCK:
            ox, oz = OFFS[(seen[nick] - 1) % len(OFFS)]
            bx, bz = BLOCK[nick] + ox, DICE_Z + oz
        else:
            bx, bz = lay.get(nick, (0.0, DICE_Z))
        # BY GUID, NOT BY NAME. There are four Purple dice and one
        # name between them, so a table keyed by nickname sends one of
        # them home and leaves three where the game left them - which
        # is what Pack up had been doing to fourteen of the seventeen.
        d = {"GUID": guid(), "Name": o['Name'],
             "Transform": xf(bx, 1.4, bz, (0, 0, 0),
                             DIE_SCALE if o['Name'] == 'Custom_Dice' else 1.0),
             "Nickname": 'Red' if nick == 'Pink' else nick,
             "Description": o.get('Description') or '',
             "ColorDiffuse": o.get('ColorDiffuse') or {"r": 1, "g": 1, "b": 1},
             "Locked": False, "Grid": True, "Snap": True, "Autoraise": True, "Sticky": True,
             "CustomImage": o['CustomImage']}
        if o['Name'] == 'Custom_Dice':
            d["RotationValues"] = [dict(v) for v in D6]
            # OUR FACE, NOT THE ONE THE FILE CAME WITH. Keyed on the
            # nickname the object ends up with, so the one Pink die
            # in dice_objects.json looks up Die_Red like the rest.
            d['CustomImage'] = dict(
                o['CustomImage'], ImageURL=url(die_image(d['Nickname'])))
        if nick == 'Chip':
            # OUR OWN COPY OF THE FACE, so the pair of scans that the
            # dial's angles were measured from is the pair that ships.
            d['Transform'] = xf(bx, 1.4, bz, (0, 0, 0), CHIP_SCALE)
            d['CustomImage'] = dict(
                o['CustomImage'], ImageURL=url(chip_image('Colour')))
            # THE DIAL NEEDS ROTATION VALUES TOO - typing a number over
            # it did nothing until it had them - and they have to be the
            # SAME angles the script turns it to, so CHIP_ANGLE owns
            # both and lua_header() generates the Lua copy.
            d["RotationValues"] = [
                {"Value": i + 1,
                 "Rotation": {"x": 0, "y": CHIP_ANGLE[c],
                              "z": CHIP_FACE_Z}}
                for i, c in enumerate(ATTENTION)]
        MARKER_HOME[d['GUID']] = (bx, bz)
        out.append(d)
    # The Dial is loose on the table too, beside the Chip, so it goes
    # home with everything else rather than into a bag.
    dx, dz = lay['Dial']
    dial = dial_object((dx, 1.4, dz))
    MARKER_HOME[dial['GUID']] = (dx, dz)
    out.append(dial)
    return out


def notebook():
    tabs = []
    for title, body in [
        ("How to use this mod",
         "FOUR BAGS hold every card, one per game, along the back rail.\n"
         "You never open them by hand: a setup button takes out what that\n"
         "game needs, performs the printed setup, and leaves the rest in\n"
         "the bag.\n\n"
         "ON THE CONTROL PANEL, in this order:\n\n"
         "  1. Difficulty -- Easy / Standard / Hard / Nobulous.\n"
         "  2. NRJ Tier -- off / I Agenda / II Contamination / III\n"
         "     Exploitation. BOTH are read when you press a setup button,\n"
         "     so set them FIRST. Changing either afterwards does nothing\n"
         "     until you press setup again.\n"
         "  3. Set up BAT / NAP / AoS / Imposter.\n"
         "  4. Start the Master Adept / the Tyrant Battle / the Finale --\n"
         "     the bottom row, once a game is dealt.\n\n"
         "WHAT A SETUP BUTTON ACTUALLY DOES, so you can check it:\n\n"
         "  BAT  -- deals the four Lab Rats, shuffles the Experiments and\n"
         "          the Tyrant Attacks, and shuffles your difficulty's\n"
         "          Specimens into the 16 Splices.\n"
         "  NAP  -- builds the Assignment deck: 26 Tasks + 6 Opportunities\n"
         "          + your difficulty's Setbacks, shuffled together, with\n"
         "          Morning the active Time Slot.\n"
         "  AoS  -- builds the 10-card Program deck from your\n"
         "          difficulty's mix of Routine / Specialized /\n"
         "          Unstable / Volatile, shuffles the\n"
         "          Limitations, lays out the four element mats, and\n"

         "          reveals 5 of the 8 Assemblies design side up. The other\n"
         "          3 go back in the box unturned. At Tier III the Covert\n"
         "          Sensor Array replaces the standard one and is always\n"
         "          one of the five.\n"
         "  Imposter -- deals the 15-card Dossier, 5 Knowledge + 5 Physical\n"
         "          + 5 Cover-Up at random from the 24 Exhibits, and puts\n"
         "          the Research Pool out face-up.\n\n"
         "The TIER SWAPS happen too: the Modifications replacing 6 ordinary\n"
         "Splices, the Following Setbacks going in one-for-one, the Imposter\n"
         "Tasks replacing a Credit Task of each subject, the Devious\n"
         "Opportunities replacing the base six, the Corrupted Limitations\n"
         "shuffled in. Read the setup message in chat: it names every number\n"
         "it just used.\n\n"
         "Apprentice / Technician / Imposter -- the row under the\n"
         "  difficulty, once a game is dealt. Every character card is two\n"
         "  characters, one per side; press it to cycle through all of\n"
         "  them, card and side, and it deals the one it names. BAT has\n"
         "  no such button - you play all four Lab Rats.\n"
         "Start the Master Adept / the Tyrant Battle / the Finale\n"
         "  -- the last part of each game, which you reach\n"
         "  by playing rather than by setting it up. It puts away the\n"
         "  cards that part of the game is finished with, deals the\n"
         "  ones the finale needs, and says in chat the steps you do\n"
         "  by hand -- which are mostly dice. Once per game: the\n"
         "  button leaves the panel after it is used.\n"
         "Pack up -- everything, including loose cards, goes back in its\n"
         "  bag.\n\n"
         "The script deals and counts. It never enforces a rule in play."),
        ("BAT quick reference",
         "THE LAB, an Experiment: reveal the next Experiment card; reveal 2\n"
         "SPLICES from the old Tyrant's deck; work out the Target - the two\n"
         "Splices' combined Value MINUS the Experiment's printed number, never\n"
         "below 1; choose the active Rat and put the Recovery die on it; place\n"
         "the set-aside Red on a NON-active Rat; commit, roll, resolve; exhaust\n"
         "the dice you committed and recover that Rat's REC.\n"
         "\n"
         "ONE SPLICE EACH, EVERY TIME. Success means YOU choose which Splice\n"
         "your Prototyrant grafts; failure, or a zero-dice pass, means the old\n"
         "Tyrant takes the higher-Value one and you graft the other.\n"
         "WHERE THE OTHER ONE GOES IS NOT THE SAME EITHER WAY. On a\n"
         "SUCCESS the old Tyrant retains it at the BOTTOM OF THE CARCASS\n"
         "deck, where it can be revealed again. On a FAILURE it goes to\n"
         "the Retained Splices pile and never comes back.\n"
         "\n"
         "A zero-dice Experiment is a legal choice: it fails, the old Tyrant\n"
         "takes the better Splice, recovery still happens, and it earns no\n"
         "bonus.\n"
         "\n"
         "THE CLOCK IS THE EXPERIMENT DECK. Deal 8 Experiments, shuffle the\n"
         "WAKE-UP card in with the last TWO, and put that packet of three\n"
         "underneath the first six. Six, seven or eight Experiments resolve and\n"
         "you will not know which. The Wake-Up card ends the lab the instant it\n"
         "turns.\n"
         "\n"
         "DIFFICULTY sets the Specimens mixed into the old Tyrant's carcass and\n"
         "the ROUNDS you get in the battle:\n"
         "  Easy 7 and 12   Standard 7 and 10   Hard 7 and 9   Nobulous 8 and 8\n"
         "The carcass is 13 Splices on every rung.\n"
         "Nothing on the table counts the rounds, so keep the count\n"
         "yourselves: with a Splice still standing when they run out,\n"
         "the Rats lose.\n"
         "\n"
         "THE DIAL AND THE PLATE BESIDE IT are both the PROTOTYRANT's Health,\n"
         "which starts at 12. Click the plate's buttons: the disc follows.\n"
         "\n"
         "BORROWING, in the LAB: the active Rat takes one available non-Red die\n"
         "from another Rat, before either Strategy roll. Which colors it may take\n"
         "depends on how many grafts the Prototyrant holds:\n"
         "  0-3 grafts held: Purple, Blue, Green or Yellow\n"
         "  4 or more: Blue, Green or Yellow\n"
         "Roll it by itself afterwards: on a miss it is banished from the game for\n"
         "good, on a hit or Crit it goes home exhausted.\n"
         "\n"
         "RED is communal and is never banished. In the LAB the Rat holding it\n"
         "may commit it normally; it is set aside after use rather than\n"
         "exhausted, then placed on a NON-active Rat. In the BATTLE it has NO\n"
         "HOLDER: it is not part of the pool and keeps a seat beside it for the\n"
         "whole battle, and any attack may commit it while it is available. It\n"
         "counts toward the exposed graft's dice cap, it is the either/or with\n"
         "that graft's effect, and it EXHAUSTS like any other die, so it comes\n"
         "back only on a recovery.\n"
         "\n"
         "WAKE-UP. Combine the old Tyrant's undrawn deck and its discard, shuffle\n"
         "them, and stand them up as its SPLICES - its wall, five to eight deep\n"
         "depending on how the lab went. Shuffle your grafts into their own pile.\n"
         "Set the Prototyrant's Health to 12: it is the Prototyrant's alone -\n"
         "there is no Health per Rat, and no Rat is ever knocked out.\n"
         "\n"
         "THEN THE DICE, which the battle button does for you: combine all dice\n"
         "from the four Rats into two piles (available dice and exhausted dice),\n"
         "excluding banished dice; give 2 Purple, 2 Blue, 1 Green and 1 Yellow\n"
         "to the old Tyrant out of the AVAILABLE pile, falling back to the\n"
         "exhausted one and then to the banished set if a colour is unavailable;\n"

         "what is left is the SHARED BATTLE POOL, where dice that were available\n"
         "stay available and those that were exhausted stay exhausted; then\n"
         "recover 4 exhausted dice.\n"
         "\n"
         "SEAT THE PROTOTYRANT. The sides the Lab Rats were set to choose the\n"
         "card and the face: Rummage & Fidget choose the card and Whiz & Mottle\n"
         "the side, matching sides Same and mixed Split. That one face is in\n"
         "play for the whole battle, and it is the only printed ability that\n"
         "still applies:\n"
         "  Matched Assembly   ignore the commit color, every attack\n"
         "  Flush Reserve      once, a recovery pass recovers 4 instead of 3\n"
         "  Welded Mounts      once, a graft that would be destroyed is retained\n"
         "  Improvised Frame   once, commit 1 extra die, returned available\n"
         "\n"
         "THEN REMOVE THE LAB RAT CARDS FROM THE GAME - their dice are already\n"
         "in the pool. There is no active Rat, the Recovery die is not used,\n"
         "and Lab Rat abilities do not apply during the battle.\n"

         "\n"
         "THE BATTLE, a round:\n"
         "1 Reveal TWO grafts and the TOP Splice. Use and expose one graft; the\n"
         "  other is set aside until the pile is next shuffled, where nothing can\n"
         "  destroy it.\n"
         "2 Commit dice from the shared pool UP TO THE EXPOSED GRAFT'S VALUE,\n"
         "  honoring the commit color, and roll. A hit is 1 damage, a Crit 2;\n"
         "  STR 2 gives a second Strategy roll. With a graft exposed the dice\n"
         "  cap is never below 4, whatever its Value; with no graft at all the\n"
         "  dice cap is 3.\n"
         "3 Either use the exposed graft's effect or commit Red, not both.\n"
         "4 A SPLICE DOES NOT CHIP: meet its printed Value in THIS ONE attack or\n"
         "  the attack is wasted, and nothing carries over to the next Splice.\n"
         "  Break the last Splice and the Rats win immediately.\n"
         "5 The old Tyrant retaliates even if you just broke the Splice facing\n"
         "  you.\n"
         "6 Count the round yourselves - nothing on the table counts them, and\n"
         "  the dial is Health. With a Splice still standing when your\n"
         "  difficulty's rounds run out, the Rats lose.\n"
         "\n"
         "THE RECOVERY PASS. Before committing dice the Prototyrant may pass:\n"
         "no attack, and the exposed graft's effect forgone; you may pass with a\n"
         "graft revealed. The old Tyrant retaliates as normal and the graft\n"
         "defends as normal - it may well survive. Then recover 3 dice from the\n"
         "exhausted pool.\n"
         "\n"
         "COMMIT COLOR. Every Tyrant Attack card prints a colored dot in its\n"
         "title band (3 Green, 3 Yellow, 1 Blue), and the one that counts is on\n"
         "top of the Attack discard - which is empty until the Tyrant has\n"
         "attacked, so the Rats' first attack is unrestricted. An attacking Rat\n"
         "must commit at least one die of that color, or two dice of a single\n"
         "other color if the pool holds none of it. Red never counts toward it.\n"
         "\n"
         "RETALIATION. The old Tyrant draws dice equal to THE EXPOSED SPLICE'S\n"
         "VALUE - never more than its six - rolls them, and returns them to the\n"
         "bag. A Splice you destroyed this round still sets that number, but its\n"
         "printed effect does not fire; one that survived applies its effect too.\n"
         "\n"
         "THE EXPOSED GRAFT DEFENDS, whether or not you attacked with it. If the\n"
         "attack MEETS OR EXCEEDS its Value the graft is destroyed - discard it,\n"
         "and it is gone for the rest of the game. If it holds, it cycles back\n"
         "into the Prototyrant's pile. Only damage with no graft to absorb it\n"
         "reaches the Prototyrant's Health.\n"),
        ("NAP quick reference",
         "Three Time Slots a day, Morning / Afternoon / Evening, then End of\n"
         "Day. A SLOT:\n"
         "1 Reveal 2 Assignments, place one in the row as the Primary and\n"
         "  discard the other, then set the dial to the Primary's dot. A\n"
         "  Setback must be taken; if both are Setbacks, take the one with\n"
         "  the higher Target. A card with Skulls adds that many cards from\n"
         "  the deck to the slot.\n"
         "2 Attempt Assignments with Strategy rolls.\n"
         "3 Rotate or discard what is unresolved.\n"
         "4 SPECIAL RECOVERY LAST: recover ALL exhausted dice of the color\n"
         "  on the dial, and ONLY THEN exhaust the non-stored dice you\n"
         "  committed this slot. Advance the chip.\n"
         "\n"
         "WHAT YOU SPEND IN A SLOT, YOU SPEND. The recovery comes before\n"
         "the exhaust step, so the dice you just used are still in front of\n"
         "you and are not in the pool it recovers from. They come back a\n"
         "Special Recovery later.\n\n"
         "REC HAPPENS ONLY AT END OF DAY. Inside the day, dice come back\n"
         "through Special Recovery or a card effect and nowhere else.\n\n"
         "STR is the number of Strategy rolls in a slot, and it resets every\n"
         "slot. IT DOES NOT CAP HOW MANY ASSIGNMENTS YOU MAY COMPLETE: one\n"
         "roll's successes can be spread across several Assignments, and\n"
         "cards already holding stored progress can finish alongside them.\n\n"
         "THE COLOR RULE. To commit, choose at least one Assignment - a\n"
         "Setback if one is present - and commit either one die matching that\n"
         "card's color dot, Red, or at least two dice of another color. To\n"
         "complete a card FROM NOTHING, or to store progress on it, the\n"
         "successes you apply must include that same legal die; after that\n"
         "you may add successes from any other committed die.\n"
         "ONCE A CARD HOLDS STORED PROGRESS THE GATE IS PAID. Add successes\n"
         "from any committed die: you never hunt the color twice for the\n"
         "same card, and a card you have already paid for is never\n"
         "unworkable because the pool cannot produce its color again.\n\n"
         "A slot holds at most 4 Assignments. If the row is already full when\n"
         "you reveal, discard both revealed cards and take nothing - and the\n"
         "dial does not change, so this slot's recovery repeats the same\n"
         "color. Assignments stay in their own slot and never follow you into\n"
         "the next one.\n\n"
         "UNRESOLVED at the end of a slot: a Task flips to its Demand side -\n"
         "a harsher printed effect, and sometimes a Target 1 higher. Flipping\n"
         "costs nothing by itself.\n"
         "An Opportunity instead rotates 180 for one last chance in that slot\n"
         "the following day, surviving the End of Day in between, and can\n"
         "never hold stored progress. A card ALREADY on Demand inflicts its\n"
         "printed penalty and is discarded.\n"
         "Successful dice may be stored on an unresolved card rather than\n"
         "exhausted, and once the next slot begins they are locked to it.\n\n"
         "BOTH FACES PAY. A Task resolves the completion reward printed on\n"
         "the face it was completed on, and pays at most ONCE - a card\n"
         "finished as a Request never pays its Demand reward, or the reverse.\n"
         "Exhaust the card's dice FIRST, then take the reward, before your\n"
         "next Strategy roll. A reward naming a color takes any exhausted die\n"
         "of it, including one that card just exhausted; if none of that color\n"
         "is exhausted, skip it - nothing is substituted.\n\n"
         "Completed cards rotate 90 and stay in their slot until End of Day.\n"
         "Tasks are the only source of Credits, and a Credit Task completed\n"
         "on its Demand side still counts. An Opportunity pays nothing on the\n"
         "spot: keep the card in front of you as a coupon and spend it\n"
         "whenever you like, on any Day, the Final Exam included. Each prints\n"
         "WHEN it is spent, before or after a roll, and that window is part of\n"
         "the card. Each is ONE use: spend it, apply the effect, discard it.\n"
         "You may hold any number; unspent ones score nothing.\n"
         "A reroll a coupon grants does NOT use a Strategy roll. A coupon that\n"
         "needs a Crit needs one that is still a Crit - apply any printed\n"
         "restriction that reprices it first, and a Crit reduced to a single\n"
         "hit is not eligible. A coupon that flips an unresolved Demand back to\n"
         "its REQUEST side keeps that card's stored dice and progress, and if\n"
         "the progress already meets the lower Request Target the Task\n"
         "finishes at once and pays its REQUEST reward.\n\n"
         "ADDING A DIE WITHOUT ROLLING IT, where a card says to. Use an\n"
         "available die, or one committed on this roll whose result you have\n"
         "not applied or exhausted; set it to the stated result and place it on\n"
         "the receiving card: it supplies its printed color and counts once. A\n"
         "die already applied, stored or exhausted is not eligible. A die added\n"
         "as a HIT needs a receiving Task that already holds progress\n"
         "satisfying the color rule.\n\n"
         "END OF DAY: clear the completed cards to the discard, reveal and\n"
         "discard the top Assignment card ignoring all of its text, effects\n"
         "and Skulls, then recover exhausted dice equal to your REC.\n\n"
         "SKULLS resolve only on Assignments YOU chose. Ignore them on cards\n"
         "added by another Skull or by a forced replacement. If a\n"
         "Skull would add a card while the slot already holds 4, add nothing\n"
         "and instead rotate the Skull-generating Assignment to its Demand\n"
         "side once; further blocked Skulls do nothing.\n\n"
         "DIFFICULTY is the Credit goal and the Setbacks in the deck:\n"
         "  Easy 3 and 2   Standard 4 and 3   Hard 5 and 3   Nobulous 7 and 5\n"
         "EVERY LEVEL PLAYS WITH AT LEAST TWO SETBACKS, and the campaign adds\n"
         "more: Tier I deals 3 Following Setbacks whatever the difficulty\n"
         "says, swapping out one base Setback for each, floored at none. At your\n"
         "difficulty that is Easy 3 Following and 0 base, Standard 3 and 0,\n"
         "Hard 3 and 1, Nobulous 3 and 2.\n"
         "The exam begins at the END of a Day, never part-way through one, so\n"
         "a goal reached in a Morning still plays out the Afternoon and the\n"
         "Evening - and every Credit ABOVE the goal recovers another die in\n"
         "Preparation. An empty Assignment deck sends you to the exam as\n"
         "well, and that one ends the apprenticeship immediately, with the\n"
         "slots that are left unplayed. Health reaching 0 loses on the spot,\n"
         "during the apprenticeship or during the exams.\n\n"
         "LEAVING THE APPRENTICESHIP: discard unresolved Assignments and\n"
         "exhaust their stored dice. Short of your Credit goal, exhaust 1\n"
         "available die per missing Credit in the order Red, Purple, Blue,\n"
         "Green, Yellow, looping as needed.\n"
         "PREPARATION: recover 1 exhausted die, then 1 more per Credit above\n"
         "the goal, never the same color twice, then perform one more\n"
         "Special Recovery for the color on the dial.\n\n"
         "FINAL EXAM. Select 1 card AT RANDOM FROM EACH SUBJECT - Anatomy,\n"
         "Engineering, Procedure, Theory - including subjects you earned no\n"
         "Credits in. Shuffle those 4 and draw 3; set the rest aside. Every\n"
         "subject can appear at most once. Credits no longer decide WHICH\n"
         "exams you sit, only their Targets:\n"
         "each exam's base Target drops by 1 per Credit in its\n"
         "subject, and you lose 1 Health per success short. Honor the printed\n"
         "restriction, then Special Recover on that exam card's own color dot\n"
         "before the next one. All three are mandatory; survive all three\n"
         "with at least 1 Health to win.\n"
         "A RESTRICTION YOU CANNOT MEET is waived for free: honor as much of\n"
         "the clause as your dice allow and sit the exam anyway. A clause\n"
         "demanding a COUNT of dice or colors needs no waiver of its own -\n"
         "dice you cannot commit are successes you do not get, and the Health\n"
         "rule above already charges those."),
        ("AoS quick reference",
         "RUNNING A PROGRAM, in this order:\n"
         "1 Reveal the Program: a row of elements, each with a Target, one\n"
         "  of them ringed as the overheat marker.\n"
         "2 Reveal exactly 1 Limitation. Withheld dice sit out this Program\n"
         "  altogether - not even for a required color.\n"
         "3 Commit required-color dice. Every colored dot beside an element\n"
         "  takes one available die of that color NOW, and it locks there.\n"
         "4 Finish the allocation. EVERY ELEMENT MUST RECEIVE AT LEAST ONE\n"
         "  DIE, and at most its Target + 1 unless a card raises that cap.\n"
         "  Hold fewer dice than the Program has elements and the ones left\n"
         "  bare fail.\n"
         "5 Execute: roll each element and resolve it. A hit is 1 success,\n"
         "  a Crit 2.\n"
         "6 Recover dice equal to your REC, at the end of every Program and\n"
         "  before the next is revealed.\n\n"
         "Cannot supply a required color: do not execute, lose 1 Health,\n"
         "return withheld dice, and treat the Program as failed for\n"
         "Regulated / Overheated progression.  Red never satisfies a required\n"
         "color.  Routine, Unstable and Volatile carry one required-color\n"
         "dot and Specialized two, and some cards ask for more - read the\n"
         "card. Those same dots decide which Build slots a Program can\n"
         "fill.\n\n"
         "EXTRA ROLLS. Each element gets one Strategy roll; the rolls beyond\n"
         "that, up to your STR, are a pool spent anywhere in the Program - at\n"
         "STR 2 that is one extra roll for the whole Program. An extra roll is\n"
         "a FULL reroll of that element: pick its dice up, throw them all\n"
         "again, and the new result stands, better or worse.\n\n"
         "ALLOCATING IS NOT SPENDING. When an element resolves its dice go\n"
         "back to your available pool, except where this burns them:\n"
         "  Exactly meet Target: Optimal Implementation, recover 2.\n"
         "  +1 over: free.   +2 or more: burn 1 die on that element.\n"
         "  Fail the element: burn every die on it.\n"
         "  Used an extra STR roll: that element's dice burn either way.\n"
         "An element that used an extra roll and landed exactly on Target\n"
         "does both - exhaust its dice first, then recover 2, which may take\n"
         "back the very dice it just exhausted.\n\n"
         "CATASTROPHIC FAILURE. One failed element in a Program costs no\n"
         "Health. Two or more in the same Program is one Catastrophic Failure\n"
         "and costs 1 Health in total - and you may exhaust 2 misses still\n"
         "showing on failed elements to negate that loss.\n\n"
         "THE PROGRAM REWARD IS THE ONLY HEALING IN THE GAME, and it needs a\n"
         "Program finished with NO failed element.\n"
         "Two of the Rewards are permanent, +1 REC and +1 STR, and claiming\n"
         "either removes that Program from the deck - unless you install it,\n"
         "when it goes to the slot instead and the stat is still taken once.\n"
         "An Assembly is not a Program and pays no Reward at all; what it hands\n"
         "you is the finale effect printed under its Build slots.\n\n"
         "A Regulated Program that fails flips to Overheated, which raises the\n"
         "ringed element's Target; an Overheated Program that fails again is\n"
         "set aside and can never be installed. Programs that leave the deck\n"
         "never come back.\n\n"
         "INSTALLING. Completing a Program with at most ONE failed element\n"
         "also lets you install it in one open Build slot on one of the five\n"
         "revealed Assemblies. A Program fills exactly ONE slot and counts as\n"
         "ONE of its printed required colors, chosen as it\n"
         "goes in - two Assemblies that both want Purple need two separate\n"
         "Programs, and no Assembly ever wants one color twice. An installed\n"
         "card is out of the deck while it sits there. An Assembly with every\n"
         "slot filled is BUILT and locked.\n\n"
         "ABANDONING. Give up an unfinished Assembly at any time: lose 1\n"
         "Health if it holds a Program, clear the slots, and those Programs\n"
         "flip to Overheated and return to the deck AT THE NEXT ROUND\n"
         "BOUNDARY. A returned Program must survive a new run before it can be\n"
         "installed again, and may take either eligible color the second\n"
         "time.\n\n"
         "DIFFICULTY is the 10-card Program mix, Routine / Specialized /\n"
         "Unstable / Volatile: Easy 5-2-3-0, Standard 1-4-5-0, Hard\n"
         "0-4-4-2, Nobulous 0-2-3-5. CHECK THE COLORS after dealing\n"
         "it: each of the four must be a required-color dot on at least\n"
         "two of the 10 Programs, or reshuffle and deal again.\n\n"
         "THE OBJECT is to build THREE Assemblies within THREE rounds, and\n"
         "every Assembly asks TWO Programs. The cards are single-sided: each one\n"
         "prints the finale effect it grants under its Build slots, so which\n"
         "effect you are working towards is a choice you make while you are\n"
         "building. Build\n"
         "the third and you go to the finale at once; reach the end of round\n"
         "three without three and you lose.\n\n"
         "THE FINALE is carrying the payload out. Keep the machine: your three\n"
         "built Assemblies stay on the table with their installed Programs,\n"
         "each on the side construction left it. Lay all FIVE threat cards\n"
         "face up - Easy 4 Approaching, Standard 3, Hard 2, Nobulous 1, the\n"
         "rest Imminent. Build the payload as a stack of 3. Deal face down as\n"
         "many Missions as the difficulty demands - Easy 3, Standard 4, Hard\n"
         "5, Nobulous 6 - and reveal the top one. All 17 dice are available;\n"
         "if Health is below 3, raise it to 3.\n\n"
         "EACH TURN commit to ONE of the threat row or the revealed mission,\n"
         "never both. Roll, re-roll up to your STR, resolve, then EXHAUST\n"
         "every die you committed whether it hit or not, recover REC, and\n"
         "ADVANCE: the rightmost Approaching card turns to Imminent. A row\n"
         "showing all Imminent advances the payload and resets with ONE FEWER\n"
         "APPROACHING than the last reset, floor 1. Every 3 successes turns\n"
         "one Imminent card back to Approaching - but one flip runs in place\n"
         "and TWO only leaves you a card ahead for the whole turn you spent,\n"
         "so THREE (9 successes) is the first threat turn that gains time.\n"
         "The payload's 3 cards are 3 advances you are ALLOWED to spend: let\n"
         "them go and do the work. Once the stack is empty, one flip is a\n"
         "turn you survive.\n\n"
         "A MISSION may spend one Program from an Assembly: Regulated 3\n"
         "successes then it turns Overheated, Overheated 2 then it leaves the\n"
         "game. Dice pay the rest of the Target. On success the mission is\n"
         "done and that Assembly's effect may fire, once per finale. On\n"
         "failure lose 1 HP, and the dice and the Program are gone; the\n"
         "mission stays face up and must be attempted again.\n\n"
         "WIN by completing every mission the difficulty demanded. You lose\n"
         "if the payload advances with no card left to discard, or if Health\n"
         "reaches 0 - and running out of dice is not one of them. AN EMPTY\n"
         "POOL IS NOT A LOSS: committing no dice simply passes the turn.\n"
         "Health never goes above 6. Technicians start 2 HP / 2 STR / 3 REC."),
        ("NRJ campaign",
         "THE CAMPAIGN IS TIER III ONLY. Win BAT, NAP and AoS in any order; if\n"
         "you lose one, replay that game only - the campaign never restarts -\n"
         "then play the Imposter Scenario. There is nothing to write down: the\n"
         "cards and their printed states carry the whole history.\n\n"
         "Each game lays 6 Tier III cards out and every one is a favor:\n"
         "claiming it makes that game easier and costs it something. A\n"
         "Research Note costs the next Upgrade a completed Experiment earns,\n"
         "a Backdoor Routine the next Program Reward, and a Devious\n"
         "Opportunity has to be worked like an Assignment in place of a\n"
         "Credit Task. A card you CLAIMED is retained; one you never claimed\n"
         "is a candidate. Whether you went on to spend it makes no\n"
         "difference.\n\n"
         "  NAP  6 Devious Opportunities  answer Knowledge  retain up to 3\n"
         "  BAT  6 Research Notes         answer Physical   retain up to 2\n"
         "  AoS  6 Backdoor Routines      answer Cover-Up   retain up to 2\n\n"
         "Keep all 18 face-up beside the table. EVERY RETAINED CARD REDUCES\n"
         "ONE EXHIBIT'S TARGET BY 2, no Exhibit ever dropping below Target 1,\n"
         "and a card spent in the finale is gone for the rest of it. Claim\n"
         "more than you may retain and you choose which to carry. At most seven\n"
         "retained cards go against fifteen Exhibits. Candidates answer nothing\n"
         "at all.\n\n"
         "THE TIERS ARE NOT DIFFICULTY LEVELS, and each includes the ones\n"
         "before it. I Agenda introduces Nobulous' interference. II\n"
         "Contamination injects corrupted material into the game's own decks.\n"
         "III Exploitation hands you tools to exploit the mess.\n\n"
         "STANDALONE: the finale plays without the campaign. Take the 6\n"
         "Research Notes, 6 Devious Opportunities and 6 Backdoor Routines,\n"
         "draw 3 Opportunities, 2 Notes and 2 Routines at random as retained\n"
         "- the campaign's own caps - leave the other eleven as candidates,\n"
         "and play the nine sessions."),
        ("Imposter Scenario",
         "Deal 5 Knowledge, 5 Physical and 5 Cover-Up at random from the 24\n"
         "Exhibits and shuffle those 15 into a face-down Dossier. Choose one\n"
         "Imposter and one of its two sides. Begin at 5 HP / 2 STR / 3 REC\n"
         "with all 17 dice, less the ones the difficulty starts exhausted:\n"
         "  Easy none   Standard 3Y 2G 2B 2P   Hard 3Y 3G 3B 2P\n"
         "  Nobulous 3Y 3G 4B 4P      Red is never exhausted at setup.\n\n"
         "WIN the moment the Dossier is empty and no Exhibit is standing.\n"
         "LOSE if the 9th session ends with any Exhibit left, or Health hits 0.\n\n"
         "A SESSION:\n"
         "1 Deploy. Take any number of Exhibits off the top of the Dossier,\n"
         "  including none. For EACH one, recover 1 exhausted die - or mend 1\n"
         "  Health if nothing is exhausted.\n"
         "2 Answer the evidence. Spend Research Pool cards on the Exhibits you\n"
         "  just deployed. Ones deployed earlier can no longer be answered.\n"
         "3 Strategy, twice. Commit, roll, apply hits to standing Exhibits -\n"
         "  a hit is 1 success, a Crit 2, and only the allowed colors may be\n"
         "  applied. Then take up the dice that missed and throw again.\n"
         "  Nothing is compulsory.\n"
         "4 Resolve, in this order: every Exhibit still standing deals its\n"
         "  Damage; exhaust every committed die that applied nothing and every\n"
         "  die on a card that just fell; take the Reward of each fallen\n"
         "  Exhibit (only the five in bold pay); recover up to REC; advance\n"
         "  the attention and tick the clock.\n\n"
         "THE COUNCIL'S ATTENTION starts on Yellow and advances one step at\n"
         "the end of every session: Yellow > Green > Blue > Purple > Red >\n"
         "Yellow. You may only APPLY dice of the attention's color or the NEXT\n"
         "one on that list. Other dice still commit, roll and exhaust - they\n"
         "just cannot be applied.\n\n"
         "An Exhibit falls when successes on it reach its Target. Dice applied\n"
         "to one still standing STAY on it and keep their successes - progress\n"
         "is never lost, and those dice are neither available nor exhausted\n"
         "until the card falls.\n\n"
         "THE FIVE REWARDS THAT PAY are printed in bold and begin 'When this\n"
         "Exhibit falls'; the other nineteen, in italics, do nothing. A\n"
         "retained card answers only its own domain, and only an Exhibit you\n"
         "deployed THIS session."),
    ]:
        tabs.append({"title": title, "body": body, "color": "Grey", "visibleColor":
                     {"r": 0.5, "g": 0.5, "b": 0.5}})
    return tabs



def save_epoch():
    """When the pinned commit was made, as TTS's EpochTime.

    THE COMMIT AND NOT THE CLOCK. A save built twice from one tree has
    to come out the same both times - check_published compares bytes,
    and a build that differs every run makes that comparison useless.
    Falls back to the tree's newest source file, then to zero, so a
    checkout with no git still builds.
    """
    try:
        out = subprocess.check_output(
            ["git", "-c", "safe.directory=*", "log", "-1", "--format=%ct"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            stderr=subprocess.DEVNULL)
        return int(out.strip())
    except Exception:
        try:
            return int(os.path.getmtime(os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "lua.lua")))
        except Exception:
            return 0


def save_date():
    """The same instant, in the format TTS writes."""
    t = save_epoch()
    if not t:
        return ""
    return time.strftime("%m/%d/%Y %I:%M:%S %p", time.localtime(t))


def main():
    global BASE_URL, RULES_URL, GH_USER, GH_REPO, GH_REF
    a = sys.argv
    for flag, var in (('--user', 'GH_USER'), ('--repo', 'GH_REPO'), ('--ref', 'GH_REF')):
        if flag in a:
            globals()[var] = a[a.index(flag) + 1]
    want_install = '--install' in a
    install_tag = None
    if want_install:
        nxt = a[a.index('--install') + 1:]
        if nxt and not nxt[0].startswith('-'):
            install_tag = nxt[0]
    tpl = RAW if '--raw' in a else CDN
    root = tpl % (GH_USER, GH_REPO, GH_REF)
    BASE_URL = root + '/images'
    RULES_URL = root + '/rules'
    if '--local' in a:
        BASE_URL = 'file://' + SHEETS
        RULES_URL = 'file://' + RULEBOOK_DIR
    print("BASE_URL =", BASE_URL)
    print("RULES_URL =", RULES_URL)

    objects = []
    # Every deck starts INSIDE its game's box. The parking row this
    # replaced was 68 units wide and wrapped to a second row at z -28,
    # which is past the front edge of the table: eleven decks shipped
    # sitting on the floor.
    grouped = dict((g, []) for g in BOX_ORDER)
    for i, d in enumerate(DECKS):
        grouped['NRJ' if d['game'] == 'IMP' else d['game']].append(
            build_deck(d, i + 1, (0, 2.0, 0)))
    grouped['NAP'].append(game_table('NAP'))
    grouped['BAT'].append(game_table('BAT'))
    grouped['AoS'].append(game_table('AoS'))
    grouped['NRJ'].append(game_table('IMP'))
    grouped['BAT'].append(readout_object())
    # BAT's book starts on the rail so that a table nobody has set up
    # yet still has something to read; the other four wait in their
    # boxes until something deals them - a setup for three of them, and
    # the draft finale button for the AoS kit's.
    rail = rulebook('BAT', on_rail=True)
    for _g in sorted(k for k in RULEBOOK if k != 'BAT'):
        grouped[RULES_BOX[_g]].append(rulebook(_g))
    for _nick, _text in NAP_COUNTERS:
        grouped['NAP'].append(counter(_nick, _text))
    box_guids = {}
    for n, game in enumerate(BOX_ORDER):
        # Also on the back rail, two either side of the mat, which is
        # 14.7 wide and sits in the middle of it.
        bx = box(game, grouped[game], (-21.0, -14.5, 14.5, 21.0)[n])
        box_guids[game] = bx['GUID']
        objects.append(bx)
    carry = carry_box()
    box_guids['CARRY'] = carry['GUID']
    objects.append(carry)
    objects.append(panel())
    objects.append(rail)
    objects += dice_objects()

    save = {
        # THE NAME UNDER THE THUMBNAIL on Games -> Save & Load. Jon
        # reported it blank on 2026-11-30 with the picture fine, which
        # is the shape of a save TTS could not read a name out of
        # rather than one with no name: SaveName has said "The
        # Nobulous Set" since the first build.
        #
        # SO THE THREE EMPTY FIELDS ARE FILLED NOW. TTS writes
        # SaveName, GameMode, Date, EpochTime and VersionNumber into
        # every save of its own and this one wrote two and a half -
        # Date was the empty string and the other two were absent
        # altogether. A reader that expects all five and gives up on
        # the first one missing would show exactly what Jon saw.
        # It is a guess, and it is the cheap one; if the caption is
        # still blank the name is coming from TTS's own index of the
        # Saves folder and nothing in this file can reach it.
        #
        # NOT THE CLOCK, though, because then no two builds of the
        # same tree would match: the date is the commit the art is
        # pinned to, which is the thing a player would want to read
        # off a save anyway.
        "SaveName": "The Nobulous Set",
        "GameMode": "The Nobulous Set - BAT / NAP / AoS / NRJ",
        "VersionNumber": "v13.2.3",
        "EpochTime": save_epoch(),
        "Gravity": 0.5, "PlayArea": 0.8,
        "Date": save_date(),
        # THE RECTANGLE TABLE IS CALLED Table_RPG in the save format.
        # Table_Custom made TTS offer to import a custom table on every
        # load, because the save carries no URL for one; "Table_Rectangle"
        # then looked like the obvious replacement and is not a value TTS
        # has, so it resolved to nothing and the load died on a null
        # reference with no mention of the table. The name came from Jon's
        # own saves of this mod, which is where to look for the next one.
        "Table": "Table_RPG",
        # NO HAND ZONES, AND SO NO SEATS THAT CAN TAKE A CARD. A card
        # dropped near the edge of the table was being flipped and
        # carried off to the rail: that is what a hand zone does with a
        # card, and the two Assignment spaces nearest the back were
        # inside one. This is a solitaire game - every seat but one is
        # scenery - so the zones go rather than the layout.
        "Hands": {"Enable": False, "DisableUnused": False, "Hiding": 0},
        "Sky": "Sky_Museum", "Note": "Fan expansion for 20 Strong. Prototype.",
        "Rules": "See the Notebook.",
        "TabStates": {str(i): t for i, t in enumerate(notebook())},
        "LuaScript": lua_header(box_guids) + io.open(
            os.path.join(os.path.dirname(__file__), 'lua.lua'),
            encoding='utf-8').read(),
        "LuaScriptState": "",
        "XmlUI": "",
        "ObjectStates": objects,
    }
    with open(OUT, 'w') as f:
        json.dump(save, f, indent=1)
    print("wrote", OUT, "-", len(objects), "objects,",
          sum(d['count'] for d in DECKS), "cards in",
          len(BOX_ORDER), "bags")

    # WHAT THE SAVE ACTUALLY ASKS FOR, read out of the save. This list
    # used to be rebuilt here from DECKS plus two names typed in - a
    # second derivation of the same thing, and it fell behind the
    # moment anything that was not a card deck grew an image. It was
    # missing the BAT, AoS and Imposter overlays, both faces of the
    # Chip and the readout's tile: six files it told Jon he did not
    # need to upload, and six that deploy.py --prune would have
    # deleted out of images/ for not being on it.
    need = set()
    base = BASE_URL.rstrip('/') + '/'

    def harvest(node):
        if isinstance(node, dict):
            for k, v in node.items():
                if (isinstance(v, str) and v.startswith(base)
                        and k.endswith('URL')):
                    need.add(v[len(base):])
                else:
                    harvest(v)
        elif isinstance(node, list):
            for v in node:
                harvest(v)

    harvest(save)
    if not need:
        raise SystemExit('the save references no images under BASE_URL')
    with open(os.path.join(os.path.dirname(OUT), 'REQUIRED_IMAGES.txt'), 'w') as f:
        f.write("Upload these to BASE_URL, keeping the filenames:\n\n")
        # WITHOUT THE CACHE TOKEN. These names are harvested out of
        # the save's URLs, which now carry ?v=<hash>, and this list
        # is not decoration: deploy.py reads it to learn which
        # images the mod needs and protects exactly those from
        # --prune. A token on the end makes its regex miss the line,
        # so every tokened image reads as unreferenced - which is
        # 67 of them, and deploy refused to run at all rather than
        # prune them, which is the only reason this was caught here
        # instead of by a missing images/ folder.
        for n in sorted(set(x.split('?')[0] for x in need)):
            p = os.path.join(SHEETS, n)
            f.write("  %-38s %s\n" % (n, 'ok' if os.path.exists(p) else 'MISSING'))
        # THE RULEBOOKS ARE FETCHED BY THE MOD TOO, from rules/ rather
        # than images/. Left off this list they would be the one set of
        # files nobody checked before publishing.
        f.write("\nAnd these to RULES_URL, from rules/:\n\n")
        for g in sorted(RULEBOOK):
            n = RULEBOOK[g]
            p = os.path.join(RULEBOOK_DIR, n)
            f.write("  %-38s %s\n" % (n, 'ok' if os.path.exists(p) else 'MISSING'))
    print("image list ->", os.path.join(os.path.dirname(OUT), 'REQUIRED_IMAGES.txt'))

    if want_install:
        if '--local' in a:
            print("NOTE: a --local build carries file:/// URLs, so the"
                  " rulebook hashes will not match what is published.")
        install(install_tag)
    else:
        print("not installed. --install copies it to", SAVES)


if __name__ == '__main__':
    main()
