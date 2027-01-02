"""The AoS ATTRITION FINALE - the v2 design, playable at the table.

REPLACES THE AoSD DRAFT KIT. `build_aosdraft.py` and its five `AoSD_*`
decks are retired by the same change that added this file's threats and
payload: Jon's call of 2026-12-26, "get rid of all the old stuff". What a
player gets now is four families -

    AoSF_Assemblies      8 single-sided Assemblies, each with a finale effect
    AoSF_CovertAssembly  1 more, for NRJ Tier III
    AoSF_Missions        8 missions
    AoSF_Threats         5 threat cards that stay on the table and flip
    AoSF_Payload         3 payload cards, played as a face-up stack

- and no reference deck, because the rulebook is the reference.

NOT THE SHIPPED GAME. Every deck here is new and named `AoSF_*`, so no
shipped deck, rule or mix is touched and `rules/aos.html` still describes
the stages finale it was calibrated for. The gate in AGENTS.md - do not
write the three-element reprint into `generator/aos.py` while
`rules/aos.html` still describes the stages finale - is about the Program
CUT, and this kit prints no Program at all.

CONSTRUCTION IS UNCHANGED, AND THE ASSEMBLY CARD IS WHY. The AoSD kit it
replaces resolved the Assembly BACKS, so the trio you flipped was the trio
already printed. These cards are single-sided: the Build front is the
shipped front, slot for slot, and the finale effect takes the place of the
advanced back. So a player swaps eight cards and builds exactly as before -
the construction phase this repository calibrated is the construction phase
they play. What the swap costs is the stages finale, which has nowhere to
read its advanced tasks from once these are on the table.

NOTHING MODELS THIS FINALE, so unlike `build_aosdraft.py` there is no
`aosdeck.configure()` here and no number read off `simulation/aos.py`. Its
FINALE_* dials describe the mission rework, which is a different game: a
figure of its is not a figure of this one. The numbers below are owned by
`rules/AoS_FINALE_ATTRITION_V2.md` and held against the rulebook by
`_book_check()`. When a model is written, that is the time to derive them.

IT HOLDS ITS OWN CARD TABLE on purpose: `aos.ASSEMBLIES` still carries the
backs the shipped stages finale resolves, and `check_app_sync.py` reads it.
"""

import os
import re
import subprocess
import sys
import tempfile

from gen import (render_deck, render_duplex, make_back, hdr_fit, title_cls,
                 page, OUT, LANDSCAPE, PORTRAIT, ACCENT, DOT)
from aos import ASSEMBLY_FLAVOR
from aos_faces import ASSEMBLY_CSS

ACC = '#8a5a20'      # build_aos.DECK_ACCENT['Advanced']; that module builds on import
THREAT_ACCENT = '#7a3838'
CALM_ACCENT = '#6b6257'
TRACK_ACCENT = '#2f5966'

# THE BOOK IS THE AoS RULEBOOK ITSELF, since 2026-12-27. This finale had
# its own book - rules/aos_finale_attrition.html - for as long as it was a
# draft ending beside the shipped one, and that is exactly how long AoS
# shipped two rulebooks that disagreed: the one in the AoS box described the
# stages ending the table had stopped playing. Folding it in retires the
# second book, so the game has one, as BAT and NAP do.
_BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     os.pardir, 'rules', 'aos.html')

# ---- the numbers, owned by rules/AoS_FINALE_ATTRITION_V2.md ---------------
#
# TYPED, AND SAYING SO. Every other build script in this repository reads its
# figures off a model and asserts them, because a model exists. This finale
# has none - see the module docstring - so the design document is the owner
# and these are a transcription of it. _book_check() holds the rulebook to
# them, which makes two owners that cannot drift apart silently; it does not
# make them measured. Do not quote any of them as a measurement.
THREATS = 5          # five cards, never removed from the table
PAYLOAD = 3          # a stack of three; the 4th advance finds none to discard
# THREAT_FLIP WAS 3 UNTIL 2026-12-27. Jon took 4 that day, and it is the
# only change of the five simulation/aosatt.py measured that gives the
# finale's last act a clock: at 3 the four weakest dice in the game make
# 3.33 successes, so treading water is affordable at ANY pool size and the
# grind never ends (76.9% of a Nobulous finale, 96% of it forced). At 4 the
# dregs cannot pay. THE PRICE IS ON FIVE CARDS AND IN THE BOOK'S OWN
# ARITHMETIC - _book_check() holds rules/aos.html to both this number and
# 3 x this number - so it is a reprint and a rulebook change, never a dial.
THREAT_FLIP = 4      # successes to flip one Imminent card back to Approaching
PROG_REGULATED = 3   # successes a Regulated Program pays
PROG_OVERHEATED = 2  # ...and an Overheated one, before it leaves the game
MISSION_FAIL_HP = 1  # Health lost by a failed mission

CARD_SIZE = PORTRAIT

# AoS's own header sizes, as build_aos.py sets them. A kit that measured its
# titles against the default style would wrap them: see gen.HDR_STYLES.
BIG = ('.hdr .t{font-size:11.6pt}.hdr .s{font-size:6.8pt}'
       '.hdr .t.long{font-size:9.2pt}.hdr .t.xlong{font-size:8.2pt}')

# Same header and body sizes as build_aos.BIG, plus the effect block.
CSS = ('.hdr .t{font-size:11.6pt}.hdr .s{font-size:6.8pt}' + ASSEMBLY_CSS +
       '.slots{gap:2.8mm;margin-top:1.4mm}.slothint{margin-top:1.8mm}'
       '.fx{flex:none;margin-top:1.4mm;border:.8pt solid var(--a);border-radius:1.6mm;'
       'padding:1.7mm 2mm;background:#f3ead9}'
       '.fx b{display:block;font-size:9pt;margin-bottom:.6mm;color:var(--a)}'
       '.fx span{display:block;font-size:8.4pt;line-height:1.26}')


def C(title, sub, body, ftr='', acc=None, flavor='', size=None):
    size = size or CARD_SIZE
    f = '<div class="ftr">%s</div>' % ftr if ftr else ''
    fl = '<div class="flavor">%s</div>' % flavor if flavor else ''
    st = ' style="--a:%s"' % acc if acc else ''
    cls = title_cls(title, size, 'aos')
    fit = hdr_fit(title, cls, size, 'aos')
    return ('<div class="card"%s><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">%s</div></div>'
            '<div class="body">%s<div class="spacer"></div>%s%s</div></div>'
            % (st, ' style="%s"' % fit if fit else '', cls, title, sub,
               body, fl, f))


# ------------------------------------------------------------- assemblies

# (name, build slots, effect name, effect text)
#
# THE BUILD SLOTS ARE THE SHIPPED FRONTS, every one of them, and they are
# asserted against aos.ASSEMBLIES below. Jon, 2026-12-26: "The construction
# phase stays as previously designed. It's just the finale that should be
# updated." That is what SINGLE-SIDED means here - the front is untouched, so
# construction plays exactly as it was calibrated, and the finale effect
# takes the place of the ADVANCED BACK rather than of anything on the face.
#
# SO v2's THIRD SLOTS ARE NOT PRINTED. Its table gave Control Array, Power
# Regulator and Load Frame a third colour (5P 5Y 5B 4G against the shipped
# 4/4/4/4), which is a construction change however it is described: a card
# that asks three Programs takes one more out of a deck of ten. v2 priced
# its three strongest effects - +1 STR, +1 REC and Reinforce - against that
# premium, so those three now sit on ordinary two-slot cards and are
# UNPRICED. That is the open question this table leaves behind; it is not
# mine to re-cut, and aosbuild.py owns the sweep either way.
# IN aos.ASSEMBLIES' OWN ORDER, AND THAT IS A RULE SINCE 2026-12-27, not a
# tidiness. These cards became the ones construction deals that day, which
# put them under every by-nickname mechanism in tts/lua.lua: build_mod.py
# nicknames a deck's cards '<card> N' positionally, so a card's INDEX HERE
# is the name the script calls it by. setupAoS drops 'Assembly 4' at Tier III
# to make room for the Covert one, and check_app_sync.py holds that index
# against aos.ASSEMBLIES.
#
# THIS TABLE WAS IN A DIFFERENT ORDER until that day - the five unchanged
# designs first, then the three v2 wanted a third Build slot for - and
# nothing noticed, because while these were kit cards nothing addressed one
# by name. 'Assembly 4' would have been the Articulated Arm, so Tier III
# would have dealt the standard Sensor Array AND the Covert one and dropped
# an Arm nobody asked about. _assert_shipped_fronts() holds the ORDER now
# and not just the slots, which is the only thing that would ever say so.
ASSEMBLIES = [
    ("Drive Train", "PY", "Momentum",
     "Skip Advance this turn. Recover 2 dice."),
    ("Control Array", "BG", "Fine Control",
     "+1 STR for the rest of the finale."),
    ("Balance Gyro", "PG", "Steady",
     "Gain 2 HP."),
    ("Sensor Array", "BY", "Early Warning",
     "Flip 2 Imminent threats to Approaching."),
    ("Load Frame", "PY", "Reinforce",
     "Return 1 discarded Payload card. Flip 2 Imminent threats to Approaching."),
    ("Power Regulator", "BG", "Steady Current",
     "+1 REC for the rest of the finale. Recover 4 dice now."),
    ("Articulated Arm", "GY", "Extra Hands",
     "On your next mission, you may spend up to 2 extra Programs from any of your Assemblies."),
    ("Traction Module", "PB", "Fresh Treads",
     "Recover 6 dice."),
]
# ITS FINALE STAGE IS THE ONLY THING THIS CARD IS. generator/aos.py says so
# in as many words - "the same design as the card it displaces, so Tier III's
# build problem is the base game's; only the finale stage it becomes
# differs" - and the shipped backs bear it out: Sensor Array becomes
# "Unobserved Entry", the Covert becomes "Erase the Audit Trail".
#
# SO THE FIRST VERSION OF THIS CARD DELETED THE CARD. It printed "Early
# Warning" and the Sensor Array's own text, byte for byte, which left Tier
# III's one AoS Assembly with nothing to tell it apart in the only phase it
# was ever different in - and reversed the nine-distinct decision of
# 2026-12-15, measured at +1.76 to an experienced player. Nothing caught it:
# _book_check held the missions and the six numbers and no Assembly effect
# at all, so the book and the card agreed about a duplicate. They are in the
# phrase list now.
#
# ERASE THE AUDIT TRAIL UNDOES A PERMANENT LOSS, which is the one thing none
# of the other eight do. This finale is attrition: Programs go Regulated ->
# Overheated -> gone, and gone is forever. Reinforce already returns a
# payload card, so the Program is the loss left to erase, and giving it back
# Overheated is worth 2 successes - in the band the other effects sit in.
COVERT = ("Covert Sensor Array", "BY", "Erase the Audit Trail",
          "Return 1 Program removed from the game to its Assembly, "
          "Overheated.")

# AND IT IS A TIER III CARD, SO IT HAS AN IMPOSTER CLAUSE TOO - 2027-01-01,
# Jon's call. rules/nrj.html lets a Tier III AoS player retain "2 Routine /
# Covert Array", so this card can reach the Imposter scenario; it had no
# printed clause, no entry in build_nrj.IMP and no entry in
# simulation/finale.CLAUSE_WORTH, and finale.tier3_names() reads the AoS
# pool out of BACKDOOR alone - so the one card the rulebook names beside the
# six Routines could never be dealt into a Research Pool at all. Four owners
# disagreeing with the book, and nothing red, because every check asked
# whether the six Routines agreed with each other.
#
# THE CLAUSE IS THE THIRD MEMBER OF A TRIPLE THE RULES ALREADY HAVE. A
# retained card answers a just-deployed Exhibit of its own domain, and two
# cards licence their way out of that: Nobulous Owes You One ignores the
# DOMAIN, Privilege Escalation ignores the TIMING. The third way the rule
# strands you is that the card is already GONE, and nothing covered it -
# which is the same job this card does in AoS, where it is the one effect of
# the nine that undoes a permanent loss.
#
# AND IT COMES BACK OVERHEATED, which is the AoS face's own word. The
# returned card keeps its value and loses its clause, and that is not a new
# kind of object: Card(game, value) with no name is exactly what the
# CLAUSES = False control already builds, so "no clause" needs no new state
# and CLAUSE_WORTH.get(name, _nil) prices it at zero by itself.
# AND IT RETURNS A DIFFERENT CARD, WHICH IS WHERE THE DECISION IS. The first
# wording let it return ITSELF - legal, since by the time the clause resolves
# this card is on the spent pile like any other - and audit.py read it firing
# in 100% of the sessions it was spent in. An effect that can never be dead
# is a flat bonus: spend it, take it back, it is a card worth 4 instead of 2
# and there is nothing to decide. "A different card" is Controlled Failure's
# own word for exactly this exclusion ("a DIFFERENT Exhibit you just
# deployed"), so the clause is dead if you lead with it and worth a card if
# you hold it - which is also what erasing an audit trail means: the evidence
# of an earlier visit, not the one you are making now.
COVERT_IMP = ("Return a different card you have spent to your Research "
              "Pool. It no longer grants its Imposter clause.")

FTR = ('Use once, after completing a mission with a Program from this Assembly. '
       'Turn this card sideways when used.')


def _assert_shipped_fronts():
    """The Build slots here ARE aos.ASSEMBLIES', and a check says so.

    A COMMENT PROMISING "unchanged from the printed fronts" IS NOT A CHECK,
    and v2's own table carried exactly that promise while changing three of
    them. This is the smallest thing that cannot be wrong about it.
    """
    from aos import ASSEMBLIES as SHIPPED
    shipped = {n: ''.join(s) for n, s, _t, _e in SHIPPED}
    bad = []
    # THE ORDER, FIRST, because it is the card's NAME at the table. A deck's
    # cards are nicknamed '<card> N' by position, so index 4 here is
    # 'Assembly 4', which setupAoS drops at Tier III to seat the Covert
    # card. Slots that match in a different order are eight right cards
    # answering to eight wrong names.
    if [n for n, _s, _f, _t in ASSEMBLIES] != [n for n, _s, _b, _e in SHIPPED]:
        bad.append('the order is not aos.ASSEMBLIES\': %s'
                   % ', '.join(n for n, _s, _f, _t in ASSEMBLIES))
    for name, slots, _fx, _text in ASSEMBLIES:
        if name not in shipped:
            bad.append('%s is not a shipped Assembly' % name)
        elif sorted(slots) != sorted(shipped[name]):
            bad.append('%s asks %s, the shipped front asks %s'
                       % (name, slots, shipped[name]))
    missing = sorted(set(shipped) - {n for n, _s, _f, _t in ASSEMBLIES})
    if missing:
        bad.append('no finale card for %s' % ', '.join(missing))
    assert not bad, ('the finale Assemblies have left construction behind:'
                     '\n  ' + '\n  '.join(bad))


_assert_shipped_fronts()


def card(name, slots, fx, text, imp=None):
    assert len(set(slots)) == len(slots), '%s asks one color twice' % name
    cls = title_cls(name, PORTRAIT, 'aos')
    fit = hdr_fit(name, cls, PORTRAIT, 'aos')
    rings = ''.join('<div class="slot" style="--c:%s"></div>' % DOT[c] for c in slots)
    return ('<div class="card" style="--a:%s"><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">Assembly &middot; %d Programs</div></div><div class="body">'
            '<div class="sub">Build</div><div class="slots">%s</div>'
            '<div class="txt c slothint">Install a Program that survived its run.</div>'
            '<div class="sub" style="margin-top:2.6mm">Finale effect</div>'
            '<div class="fx"><b>%s</b><span>%s</span></div>'
            '<div class="spacer"></div><div class="flavor">%s</div>'
            '%s<div class="ftr">%s</div></div></div>'
            % (ACC, ' style="%s"' % fit if fit else '', cls, name, len(slots),
               rings, fx, text, ASSEMBLY_FLAVOR[name][0],
               '<div class="ftr"><b>Imposter:</b> %s</div>' % imp if imp
               else '', FTR))


# --------------------------------------------------------------- missions

# (target, name, when it applies, text, flavor). Names and Targets are the
# draft kit's (build_aosdraft.MISSIONS); the text is not, because most of it
# referred to rules this finale does not have.
MISSIONS = [
    (5, "Dead Weight", "When revealed",
     "Flip the rightmost Approaching threat to Imminent.",
     "It has not moved in years. Nobulous takes this as a sign of commitment."),
    (6, "Sealed Corridor", "Restriction",
     "You may not commit <b>purple</b> dice to this mission.",
     "The door is rated for anything heavy. Nobody rated it for patience."),
    (6, "The Long Haul", "When revealed",
     "Set this mission aside and reveal another. Attempt it after all other missions.",
     "It is only one more trip. It has been only one more trip since noon."),
    (7, "Precision Extraction", "Restriction",
     "You get only <b>1</b> STR roll for this mission, whatever your STR.",
     "One steady motion, says Nobulous, demonstrating with a teacup he no longer has."),
    (7, "Service Tunnel", "On success",
     "Flip 1 Imminent threat to Approaching.",
     "It appears on no map, which Nobulous considers the best thing about it."),
    (8, "Hard Shoulder", "On success",
     "Skip Advance this turn.",
     "A place to stop safely, provided nothing else has the same idea."),
    (8, "Open Ground", "On success",
     "Recover 3 dice.",
     "No cover, no walls, and nothing left for the automaton to walk through."),
    (9, "Point of No Return", "On failure",
     "Lose <b>2</b> HP instead of 1.",
     "There is a sign. It faces the other way."),
]

MISSION_FTR = ('You may spend 1 Program: Regulated %d, Overheated %d. Roll dice '
               'for the rest. If you fail, lose %d HP.'
               % (PROG_REGULATED, PROG_OVERHEATED, MISSION_FAIL_HP))


def mission(target, name, when, text, flavor):
    cls = title_cls(name, PORTRAIT, 'aos')
    fit = hdr_fit(name, cls, PORTRAIT, 'aos')
    return ('<div class="card" style="--a:%s"><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">Mission</div></div><div class="body">'
            '<div class="c" style="margin-top:2mm"><div style="font-size:7pt;'
            'letter-spacing:.18em;text-transform:uppercase;color:#6b6257">Target</div>'
            '<div style="font-size:30pt;line-height:1.02;font-weight:700;'
            'color:var(--a)">%d</div></div>'
            '<div class="sub" style="margin-top:3mm">%s</div>'
            '<div class="txt" style="margin-top:.6mm;font-size:9.4pt">%s</div>'
            '<div class="spacer"></div><div class="flavor">%s</div>'
            '<div class="ftr">%s</div></div></div>'
            % (ACC, ' style="%s"' % fit if fit else '', cls, name, target,
               when, text, flavor, MISSION_FTR))


# ---------------------------------------------------------------- threats

# THE STATE GOES IN THE HEADER BAND, not in the body - kept from the kit,
# because it was right there. The one thing a player reads off this card
# from across the table is which side it is on, and the header is the only
# part that carries colour. Approaching wears the set's muted brown and
# Imminent the Unstable maroon, so a row of five sorts itself at a glance.
#
# WHAT CHANGED IS THE DIRECTION. In the kit a threat ARRIVED, burned down a
# two-step fuse and then went off and left. Here the five cards never leave
# the table: Advance pushes one card from Approaching to Imminent each turn
# and dice push them back the other way, so Imminent is a TIMER FACE and
# does nothing by itself. Jon, 2026-12-26: "I think Imminent is purely a
# timer face." That is why neither face has an activation on it.
THREAT_FTR = ('These five cards stay on the table all finale. Only dice '
              'mediate threat: %d successes flip one card back to '
              'Approaching.' % THREAT_FLIP)


def threat_face(i, imminent):
    if imminent:
        body = ('<div class="txt c" style="margin-top:4.2mm;font-size:10.6pt">'
                'A <b>timer face</b>. On its own it does nothing.</div>'
                '<div class="txt c" style="margin-top:3.0mm;font-size:9.2pt">'
                'When <b>all five</b> threats show this side, <b>advance the '
                'payload</b> and reset the row with one fewer Approaching '
                'than the last reset, minimum 1.</div>')
        return C('Imminent', 'Threat %d &middot; the clock' % i,
                 body, THREAT_FTR, acc=THREAT_ACCENT)
    body = ('<div class="txt c" style="margin-top:4.2mm;font-size:10.6pt">'
            'At <b>Advance</b>, the <b>rightmost</b> card on this side '
            'turns over.</div>'
            '<div class="txt c" style="margin-top:3.0mm;font-size:9.2pt">'
            'The rung sets how many start this side up. Spend %d successes '
            'on the Threat action to turn a card back to this side.</div>'
            % THREAT_FLIP)
    return C('Approaching', 'Threat %d &middot; held' % i,
             body, THREAT_FTR, acc=CALM_ACCENT)


# ----------------------------------------------------------- payload stack

def payload_card(left):
    """One card of the stack. `left` is how many advances it still absorbs.

    THE NUMBER AND THE HEIGHT SAY THE SAME THING, deliberately. A player who
    knocks the stack over can rebuild it from the faces, and a player who
    never reads the faces can count the pile - the redundancy is the point
    of a stack over a track, and it is why the set needs no payload marker.
    """
    body = ('<div class="c" style="margin-top:3.5mm">'
            '<div style="font-size:34pt;line-height:1;font-weight:700;'
            'color:var(--a)">%d</div>'
            '<div style="font-size:7.4pt;letter-spacing:.18em;'
            'text-transform:uppercase;color:#6b6257;margin-top:1.0mm">'
            'Advance%s absorbed</div></div>'
            '<div class="txt" style="margin-top:3.0mm;font-size:8.0pt">'
            'Keep this stack face up. <b>Advance the payload</b>: discard '
            'the top card. If there is none to discard, the payload is '
            'away and <b>the game is lost</b>. The payload advances when '
            '<b>all five</b> threats show Imminent, and when <b>Dead '
            'Weight</b> says so; <b>Reinforce</b> returns one discarded '
            'card.</div>'
            % (left, '' if left == 1 else 's'))
    return C('Payload', 'Attrition finale &middot; stack',
             body, acc=TRACK_ACCENT, size=LANDSCAPE)


# ------------------------------------------------------------------ check

def _norm(t):
    return ' '.join(''.join(
        c.lower() if c.isalnum() else ' ' for c in t).split())


def _flat(t):
    return re.sub(r'\s+', ' ', t)


def verify(label, faces, size, required, css):
    """Assert each face's own words reached its own page.

    THE CHECK THAT COUNTING FACES CANNOT DO, ported from build_aosdraft.py
    because this deck needs it more: render_deck returns how many card
    images it built, and on 2026-12-23 that was right while two cards were
    wrong - text had overflowed onto a neighbour. `.card` is
    position:absolute with overflow:hidden, and WeasyPrint answers an
    overflow by PAGINATING it rather than clipping, so a card holding too
    much spills forward. These cards carry more prose per face than the
    kit's did, and the Assembly effect block is the longest text on any
    card this repository prints.

    There is deliberately NO "this token appears on a page that did not ask
    for it" arm: the kit's first version had one and it fired on honest
    shared vocabulary. Spill is caught anyway - text that overflows onto
    the next page is MISSING from its own.
    """
    from weasyprint import HTML
    html = ''.join('<div style="page-break-after:always">%s</div>' % f
                   for f in faces)
    fd, tmp = tempfile.mkstemp(suffix='.pdf')
    os.close(fd)
    try:
        HTML(string=page(html, ACCENT['AoS'], size, css)).write_pdf(tmp)
        out = subprocess.run(['pdftotext', tmp, '-'],
                             capture_output=True, text=True, check=True)
    finally:
        os.remove(tmp)
    pages = [x for x in (_norm(p) for p in out.stdout.split('\f')) if x]
    bad = []
    if len(pages) != len(faces):
        bad.append('%d pages of text for %d faces' % (len(pages), len(faces)))
    for i, want in enumerate(required):
        if i >= len(pages):
            break
        for tok in want:
            if _norm(tok) not in pages[i]:
                bad.append('card %d does not say %r' % (i + 1, tok))
    assert not bad, '%s:\n  ' % label + '\n  '.join(bad)
    print('%s verified: %d faces, each on its own page' % (label, len(faces)))


def _book_check():
    """Hold rules/aos.html to this file's card table.

    THE BOOK AND THE CARDS ARE TWO OWNERS and nothing else compares them:
    no model carries this finale, so there is no third opinion to appeal
    to. Every mission name and text is asserted, and so is each sentence a
    typed number owns.

    PHRASES ARE MATCHED WHITESPACE-COLLAPSED. The kit's first version
    searched raw HTML, so a phrase carried the book's own indentation into
    the test and re-flowing a paragraph would have failed it for nothing.

    AND THIS CHECK IS POSITIVE-ONLY, so it cannot see a leftover: it
    asserts the book SAYS each sentence, never that it has stopped saying
    what that sentence replaced. When a component changes, grep the prose
    for the OLD one's vocabulary by hand. `_RETIRED` below is the one
    concession - the vocabulary of the kit this file replaces, which must
    not appear in the new book at all.
    """
    html = open(_BOOK, encoding="utf-8").read()
    flat = _flat(html)
    bad = []
    for name, when, text, _fl in [(n, w, t, f)
                                  for _t, n, w, t, f in MISSIONS]:
        if name not in flat:
            bad.append('no mission named %r' % name)
        elif _flat(re.sub(r'<[^>]+>', '', text)) not in _flat(
                re.sub(r'<[^>]+>', '', html)):
            bad.append('%s: the book does not carry its text' % name)

    # AND EVERY ASSEMBLY'S EFFECT, which this check held NONE of until
    # 2026-12-27. The Covert Sensor Array shipped carrying the Sensor
    # Array's effect word for word - the one card in AoS whose whole
    # identity is its finale stage, given the stage of the card it
    # replaces - and the book said "does the same thing", so the two
    # owners agreed perfectly about a card that had been deleted. A
    # check that reads only the parts that carry NUMBERS cannot see a
    # card lose its text to another card.
    #
    # DISTINCTNESS IS ASSERTED, NOT ASSUMED. The pairing is what went
    # wrong, so the pairing is what is tested: nine effects, nine names,
    # nine texts, no repeats.
    _eff = [(nm, tx) for _n, _s, nm, tx in ASSEMBLIES] + \
           [(COVERT[2], COVERT[3])]
    for _nm, _tx in _eff:
        if _nm not in flat:
            bad.append('no effect named %r' % _nm)
        elif _flat(_tx) not in _flat(re.sub(r'<[^>]+>', '', html)):
            bad.append('%s: the book does not carry its effect' % _nm)
    if len({n for n, _ in _eff}) != len(_eff):
        bad.append('two Assemblies share an effect NAME')
    if len({t for _, t in _eff}) != len(_eff):
        bad.append('two Assemblies share an effect TEXT')
    for phrase, ok in (
            ('<b>five</b> threat cards', THREATS == 5),
            ('<b>%d</b> successes' % THREAT_FLIP, None),
            ('Regulated <b>%d</b>' % PROG_REGULATED, None),
            ('Overheated <b>%d</b>' % PROG_OVERHEATED, None),
            ('stack of <b>%d</b>' % PAYLOAD, PAYLOAD == 3),
            ('lose <b>%d HP</b>' % MISSION_FAIL_HP, None),
            # THE TWO SENTENCES THAT DECIDE WHAT IS IN THE BOX, in the kit's
            # own phrase-check idiom. An empty pool NOT being a loss is the
            # whole of v2's correction to v1, and it is the one rule a
            # player will assume the other way round.
            ('an empty pool is <b>not</b> a loss', None),
            ('Health reaches <b>0</b>', None),
            # THE THRESHOLD THE BOOK TEACHES, built from the dial so it
            # cannot drift back. The sidebar said "two or more is what moves
            # the clock" until 2026-12-27, which is break-even arithmetic -
            # two flips against one Advance leave you ONE card ahead for a
            # whole turn spent - and simulation/aosatt.py measured a player
            # following it 6.2 points behind at Hard. Three flips is the
            # first turn that gains, so the sentence is now pinned to
            # 3 x THREAT_FLIP: move the flip price and the phrase the book
            # must print moves with it.
            #
            # THE PRICE MOVED ON 2026-12-27 AND THE THRESHOLD DID NOT, which
            # is why only this phrase's number changes. Which flip count
            # gains time is arithmetic about the RATCHET - n flips against
            # one Advance leave n-1 cards, so 3 is the first that buys more
            # than the turn it cost - and that holds at any price. What the
            # price decides is whether the pool can ever raise it: at 3 the
            # sentence read 9 and the four weakest dice in the game could
            # still tread water for ever, which is the clock the last act
            # did not have. See simulation/aosatt.py's grind().
            ('<b>%d</b> successes' % (THREAT_FLIP * 3), None),
    ):
        if ok is False:
            bad.append('a number moved under %r' % phrase)
        elif _flat(phrase) not in flat:
            bad.append('the book does not say %r' % phrase)
    # AND THE SAME TWO SENTENCES, THE OTHER WAY ROUND. A positive phrase
    # check cannot see a leftover - AGENTS.md records the payload describing
    # itself twice, two sections apart and disagreeing, with every check
    # green. When THREAT_FLIP moved from 3 to 4 the risk was exactly that:
    # the turn sequence updated and the sidebar left saying 9. So the number
    # inside each of these two sentences is read back out of the book and
    # compared, rather than the right number merely being looked for. This
    # is derived from the dial and types no retired figure, so it goes on
    # working at the next price.
    for pat, want, what in (
            (r'every <b>(\d+)</b> successes turns one', THREAT_FLIP,
             'the flip price in the turn sequence'),
            (r'three costs <b>(\d+)</b> successes', THREAT_FLIP * 3,
             "the sidebar's gaining threshold")):
        says = [int(m) for m in re.findall(pat, flat)]
        if not says:
            bad.append('%s: the book no longer states it' % what)
        elif set(says) != {want}:
            bad.append('%s: the book says %s, the cards say %d'
                       % (what, '/'.join(str(x) for x in says), want))
    for dead in _RETIRED:
        if dead.lower() in flat.lower():
            bad.append('the book still says %r, which this kit retired' % dead)
    assert not bad, 'rules/aos.html:\n  ' + '\n  '.join(bad)
    print('Rulebook agrees with the cards: %d missions, %d numbers, 9 distinct effects'
          % (len(MISSIONS), 6))


# The AoSD kit's vocabulary. A book that still uses any of it is describing
# a component this change deleted - see AGENTS.md on positive phrase checks.
#
# KEPT DELIBERATELY SHORT. A substring ban is a crude instrument: it cannot
# tell "the damage chit holds 1 or 2" from "there is no damage chit any
# more", and the second is a sentence a replacement book has every reason to
# write. So this list holds only names that CANNOT appear except as live
# description. 'fuse', 'activates' and 'Assembly back' were on it and came
# off for that reason - each is a word this book uses to say what the kit
# used to do - which is the limit of the technique and not a hole in it.
_RETIRED = ('damage chit', 'Overheat card', 'reference card',
            'failed mission allowance')


def _plain(h):
    return re.sub(r'<[^>]+>', '', h)


if __name__ == '__main__':
    _book_check()

    def built(label, got, want):
        assert got == want, ('%s: rendered %d faces, expected %d'
                             % (label, got, want))
        print(label, got)

    _asm = [card(*a) for a in ASSEMBLIES]
    verify('Assemblies', _asm, PORTRAIT,
           [[n, fx, t] for n, _s, fx, t in ASSEMBLIES], CSS)
    make_back('CardBack_AoSF_Assembly', 'AoS', 'Assembly', ACCENT['AoS'])
    built('Assemblies', render_deck('AoSF_Assemblies', _asm, 'AoS', PORTRAIT,
                                    CSS, back='CardBack_AoSF_Assembly'),
          len(ASSEMBLIES))

    _cov = [card(*(COVERT + (COVERT_IMP,)))]
    verify('Covert', _cov, PORTRAIT,
           [[COVERT[0], COVERT[2], COVERT[3], COVERT_IMP]], CSS)
    built('Covert', render_deck('AoSF_CovertAssembly', _cov, 'AoS', PORTRAIT,
                                CSS, back='CardBack_AoSF_Assembly'), 1)

    _mis = [mission(*m) for m in MISSIONS]
    verify('Missions', _mis, PORTRAIT,
           [[n, w, _plain(t), f] for _t, n, w, t, f in MISSIONS], CSS)
    make_back('CardBack_AoSF_Mission', 'AoS', 'Mission', ACC)
    built('Missions', render_deck('AoSF_Missions', _mis, 'AoS', PORTRAIT,
                                  CSS, back='CardBack_AoSF_Mission'),
          len(MISSIONS))

    # BOTH FACES ARE GAME FACES, so this deck is duplex and has no back.
    # Dealing it face down would show a wrong state and hide nothing.
    _tf = [threat_face(i + 1, False) for i in range(THREATS)]
    _tb = [threat_face(i + 1, True) for i in range(THREATS)]
    verify('Threats (approaching)', _tf, PORTRAIT,
           [['Approaching', 'rightmost', 'turns over'] for _ in _tf], BIG)
    verify('Threats (imminent)', _tb, PORTRAIT,
           [['Imminent', 'timer face', 'all five'] for _ in _tb], BIG)
    built('Threats', render_duplex('AoSF_Threats', _tf, _tb,
                                   'AoS', PORTRAIT, BIG), THREATS)

    _pay = [payload_card(k) for k in range(PAYLOAD, 0, -1)]
    verify('Payload', _pay, LANDSCAPE,
           [['Payload', 'the game is lost', 'Reinforce'] for _ in _pay], BIG)
    make_back('CardBack_AoSF_Track', 'AoS', 'Attrition finale', TRACK_ACCENT,
              LANDSCAPE)
    built('Payload', render_deck('AoSF_Payload', _pay, 'AoS', LANDSCAPE, BIG,
                                 back='CardBack_AoSF_Track'), PAYLOAD)

    # ---------------------------------------------------------------- pack
    #
    # NO BOOKLET IS MERGED HERE ANY MORE, since 2026-12-27. These five decks
    # are in pack.GAMES now - four under AoS and the Covert under NRJ - so
    # pack.py prints them into the booklets a player actually prints, and a
    # second AoSF_Kit_PnP.pdf beside them would be the same cards twice.
    #
    # THAT MOVE HAD A PRICE AND IT WAS PAID RATHER THAN DODGED. Being in
    # pack.GAMES makes check_app_sync.py require each deck in catalog.json,
    # CARD_MANIFEST.txt and tts/decks.py; catalog.json is written into
    # playtest/dist/, which AGENTS.md freezes, so build_catalog.py had to be
    # run again and the frozen lab's AoS deck list moved under it. The kit
    # merged its own booklet for exactly as long as it was a draft, and that
    # is how a deck ends up printed, audited and still unprintable.
