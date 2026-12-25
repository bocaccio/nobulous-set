"""The AoS FINALE DRAFT KIT - the reworked finale, playable at the table.

NOT THE SHIPPED GAME. Everything here is a NEW deck named AoSD_*, so no
shipped deck, rule or mix is touched and `rules/aos.html` still describes the
stages finale it was calibrated for. The gate in AGENTS.md ("do not write the
three-element reprint into generator/aos.py while rules/aos.html still
describes the stages finale") is about the Program CUT; this kit prints no
Program at all.

WHY THIS CAN BE PLAYED WITH THE CARDS IN THE BOX. The finale resolves the
three Assembly BACKS, and neither the three-element cut nor anything else in
the rework changes PROGRAM_TARGETS["Advanced"]["back"]. So the trio you flip
over is the trio already printed. What the reprint buys is the DIFFICULTY of
the construction phase that reaches the finale (measured by aosship.py at 18
points), not the finale's own shape - which is the thing being evaluated here.

THE TARGETS COME FROM THE MODEL, NOT FROM THIS FILE. MISSION_DECK_V5 is
imported and asserted against, so a card and the simulation cannot disagree.
The NAMES and COMPLICATION TEXTS are transcribed from
rules/aos_mission_draft.html, which is their only owner.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                os.pardir, 'simulation'))

from gen import (render_deck, render_duplex, make_back, hdr_fit, title_cls,
                 page, OUT, LANDSCAPE, PORTRAIT, ACCENT)

import aos
import aosdeck

# CONFIGURE THE CELL BEFORE READING ANY NUMBER OFF IT. aos.py's module-level
# FINALE_* are the SHIPPED stages game's defaults - FINALE_TRACK is 0 there,
# and the first version of the payload card read it straight and printed the
# START cell as the losing one. aosdeck.configure() is what sets the reworked
# finale's cell, and it is idempotent (see AGENTS.md), so calling it here is
# safe and is the only way the printed components can agree with the model
# they were measured in.
aosdeck.configure()
assert aos.FINALE_TRACK == 4, aos.FINALE_TRACK
assert aos.FINALE_THREAT_FUSE == 2, aos.FINALE_THREAT_FUSE
assert aos.FINALE_THREAT_CLEAR == 3, aos.FINALE_THREAT_CLEAR
assert aos.FINALE_THREAT_BITE == 1, aos.FINALE_THREAT_BITE
assert aos.FINALE_THREAT_RECOVERY == 2, aos.FINALE_THREAT_RECOVERY
assert aos.FINALE_ALLOWANCE == 2, aos.FINALE_ALLOWANCE
assert aos.FINALE_MISSION_RAISE_CAP == 2, aos.FINALE_MISSION_RAISE_CAP
assert not aos.FINALE_THREAT_CHIP, (
    'damage must NOT persist: the kit prints no chit, and a threat '
    'holding part of a clear is a state no card face can show')

CARD_SIZE = PORTRAIT

# AoS's own header sizes, as build_aos.py sets them. A kit that measured its
# titles against the default style would wrap them: see gen.HDR_STYLES.
BIG = ('.hdr .t{font-size:11.6pt}.hdr .s{font-size:6.8pt}'
       '.hdr .t.long{font-size:9.2pt}.hdr .t.xlong{font-size:8.2pt}')

MISSION_ACCENT = '#8a5a20'
THREAT_ACCENT = '#7a3838'
CALM_ACCENT = '#6b6257'
TRACK_ACCENT = '#2f5966'
REF_ACCENT = '#555555'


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


# ---------------------------------------------------------------- missions

# clause -> (name, complication). The TARGET is not here on purpose: it is
# read from MISSION_DECK_V5 below, so this table cannot drift from the model.
MISSIONS = {
    'payload':   ('Dead Weight',
                  'Advance the payload one step as this card is revealed.'),
    'nopurple':  ('Sealed Corridor',
                  'No <b>purple</b> die may be placed on an Assembly '
                  'funding this mission.'),
    'delay':     ('The Long Haul',
                  'Set this card aside as it is revealed. It is resolved '
                  'after the last mission.'),
    'cap1':      ('Precision Extraction',
                  'Only <b>one</b> Assembly may fund this mission.'),
    'repair':    ('Service Tunnel',
                  'Move the payload <b>back</b> one step as this card is '
                  'revealed.'),
    'nothreat':  ('Open Ground',
                  'No threat arrives this turn.'),
    'noadvance': ('Hard Shoulder',
                  'Standing threats do not advance this turn.'),
    'costs2':    ('Point of No Return',
                  'If this mission fails, it counts as <b>two</b> '
                  'failed missions.'),
}

MISSION_FTR = ('Successes from the Assemblies funding this mission are '
               'compared to the Target. Scoring is binary; surplus '
               'successes are discarded.')

# HOW MANY OVERHEAT CARDS, and they are NOT a deck: they carry
# CardBack_AoSD_Mission and are rendered into AoSD_Missions itself, after
# the eight missions, so a cut sheet gives cards that are indistinguishable
# from a mission face down. That is the entire point of them - the mechanic
# is WHEN one surfaces. The book spent its first day telling players to use
# a Program card turned to its Overheated face, which cannot work: a
# Program card's other face is Regulated, not this back.
#
# SIX, which is a CAP and therefore a rule. The count a game earns is
# unbounded - `self.overheat_cards` in simulation/aos.py, with
# OVERHEAT_SUPPLY = -1 under aosdeck.configure() - and the tail is long:
# measured 2026-12-24 over 1500 games a rung, the most any finale carried
# was 14 at Standard and 26 at Hard. Six covers 97.2 / 94.1 / 89.3% of
# Standard / Hard / Nobulous finales, and past six the Mission deck is more
# than half Overheat cards and almost every mission hits the +2 cap anyway,
# so the seventh card buys very little. "One per Overheated Program, to a
# maximum of six" is the printed rule; it only bites in the heaviest tenth
# of games, and that is worth measuring before it is called settled.
OVERHEATS = 6

OVERHEAT_FTR = ('Keep revealing until a mission appears. No mission rises '
                'by more than +2, however many of these precede it.')


def overheat():
    """Not a mission. Same back, which is what makes it work."""
    body = (
        '<div class="c" style="margin-top:3.0mm">'
        '<div style="font-size:7.0pt;letter-spacing:.18em;'
        'text-transform:uppercase;color:#6b6257">Next Target</div>'
        '<div style="font-size:30pt;line-height:1.02;font-weight:700;'
        'color:var(--a)">+1</div></div>'
        '<div class="sub" style="margin-top:3.4mm">On reveal</div>'
        '<div class="txt" style="margin-top:.6mm;font-size:9.4pt">'
        'Discard this card and reveal again. The <b>next mission</b> '
        'revealed has its Target raised by <b>1</b>.</div>')
    return C('Overheat', 'Mission deck &middot; not a mission', body,
             OVERHEAT_FTR, acc=MISSION_ACCENT)


def mission(target, clause):
    name, text = MISSIONS[clause]
    body = (
        '<div class="c" style="margin-top:3.0mm">'
        '<div style="font-size:7.0pt;letter-spacing:.18em;'
        'text-transform:uppercase;color:#6b6257">Target</div>'
        '<div style="font-size:30pt;line-height:1.02;font-weight:700;'
        'color:var(--a)">%d</div></div>'
        '<div class="sub" style="margin-top:3.4mm">Complication</div>'
        '<div class="txt" style="margin-top:.6mm;font-size:9.4pt">%s</div>'
        % (target, text))
    return C(name, 'Mission', body, MISSION_FTR, acc=MISSION_ACCENT)


# ----------------------------------------------------------------- threats

# THE FUSE IS THE CARD'S FACE, and that is not a simplification: measured
# over 8,000 finale games (scratch, 2026-12-23) a standing threat's fuse
# reads 0 on 67.5% of turns and 1 on 32.5%, and NEVER 2 - because a threat
# activates in the step it reaches the end of its fuse and leaves the table
# in that same step. Two states is the whole range, so two faces carry it
# with no track and no marker.
#
# DAMAGE DOES NOT PERSIST, AND THAT IS WHY THERE IS NO CHIT. It used to:
# FINALE_THREAT_CHIP left part of a clear on a survivor, so a threat read 0,
# 1 or 2 of a 3-point clear - three states, which two card faces cannot show
# (they are already Approaching and Imminent) and a rotation cannot either.
# The kit printed a double-sided chit for it until 2026-12-24, when Jon set
# the component rule: "There should be no chits. Only cards, the 20 dice,
# and the dial chip."
#   SO THE STATE WENT RATHER THAN THE COMPONENT. A threat is cleared in one
# turn or not at all, and there is nothing to mark. Measured over four rungs
# first (simulation/aosrow.txt): 69.9 / 46.3 / 36.0 / 14.1, mean |off| 1.67
# against the 2.1 bar where the carrying version read 1.25, and the payload
# BITES HARDER for it - 6.0% of games against 4.2%. Cutting the clear cost
# to 2 would also have retired the chit and is worse at both, 1.75 and 1.9%.
THREAT_FTR = ('3 damage in one turn clears this threat; damage does not '
              'carry over. An activation exhausts 1 die and advances the '
              'payload.')

THREATS = 4   # at most 3 stand at once (3.5% of turns); the 4th is margin


def threat_face(i, imminent):
    """THE STATE GOES IN THE HEADER BAND, not in the body.

    The one thing a player reads off this card from across the table is
    whether it goes off next turn, and the header is the only part of the
    card that carries colour. Approaching wears the set's muted brown and
    Imminent the Unstable maroon, so a table of threats sorts itself at a
    glance and the fuse needs no track, no marker and no second look.
    """
    if imminent:
        body = ('<div class="txt c" style="margin-top:4.2mm;font-size:10.6pt">'
                'At the next <b>Threats advance</b> step this threat '
                '<b>activates</b>.</div>'
                '<div class="txt c" style="margin-top:3.0mm;font-size:9.2pt">'
                'Exhaust 1 die and advance the payload one step, then '
                'discard this card.</div>')
        return C('Imminent', 'Standing Threat %d &middot; end of fuse' % i,
                 body, THREAT_FTR, acc=THREAT_ACCENT)
    body = ('<div class="txt c" style="margin-top:4.2mm;font-size:10.6pt">'
            'At the next <b>Threats advance</b> step, turn this card '
            'over.</div>'
            '<div class="txt c" style="margin-top:3.0mm;font-size:9.2pt">'
            'Place it this side up when it arrives.</div>')
    return C('Approaching', 'Standing Threat %d &middot; start of fuse' % i,
             body, THREAT_FTR, acc=CALM_ACCENT)


# ----------------------------------------------------------- payload stack

# THE SET PRINTS CARDS AND NOTHING ELSE. Jon, 2026-12-24: "There should be
# no chits. Only cards, the 20 dice, and the dial chip." The shipped games
# already hold to it - rules/aos.html's "overheat marker" is the RING
# PRINTED ON THE PROGRAM, not a component - and this kit was the only place
# in the repository that broke it, in two ways: a damage chit, and a
# payload track whose own rulebook admitted "the payload marker is any
# token. A proper component has not been designed."
#
# A TRACK NEEDS A MARKER; A STACK DOES NOT. The payload is a face-up stack
# of cards and an advance DISCARDS THE TOP ONE. When an advance finds none
# to discard, the payload is away. The height of the stack is the margin,
# which is the thing a track with a borrowed token was trying to show.
PAYLOAD = aos.FINALE_TRACK - 1
# THREE, AND IT IS READ OFF THE MODEL. `track` starts at 0 and the finale
# is lost when it REACHES FINALE_TRACK, so advances 1, 2 and 3 are survived
# and the fourth ends the game - three cards to discard, and the fourth
# discard is the one there is no card for. The old mat printed five cells
# for the same arithmetic (Start, 1, 2, 3, Lost) and needed a token to say
# which one you were on. Do not hardcode either number: aosdeck.configure()
# above is what sets FINALE_TRACK to 4, and the module default is 0.


def payload_card(left):
    """One card of the stack. `left` is how many advances it still absorbs.

    THE NUMBER AND THE HEIGHT SAY THE SAME THING, deliberately. A player who
    knocks the stack over can rebuild it from the faces, and a player who
    never reads the faces can count the pile - the redundancy is the point
    of a stack over a track.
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
            'away and <b>the game is lost</b>. A threat activation '
            'advances it one, and so does <b>Dead Weight</b>; '
            '<b>Service Tunnel</b> returns the last card discarded from '
            'this stack.</div>'
            % (left, '' if left == 1 else 's'))
    return C('Payload', 'Draft finale &middot; stack',
             body, acc=TRACK_ACCENT, size=LANDSCAPE)


# ------------------------------------------------------------- reference

TURN = [
    ('Reveal', 'Reveal from the Mission deck. Each Overheat card raises '
               'that mission&rsquo;s Target by +1, max +2, then is '
               'discarded.'),
    ('Threats advance', 'Turn each Approaching threat to Imminent. Each '
                        'Imminent threat <b>activates</b>: exhaust 1 die '
                        'and advance the payload one step.'),
    ('A threat arrives', 'Place one threat card Approaching side up.'),
    ('Commit', 'Before any dice are placed, for <b>each</b> Assembly: '
               'fund the revealed mission&rsquo;s Target, or hold the '
               'line.'),
    ('Allocate and roll', 'A slot holds as many dice as its number &mdash; '
                          'not a Target. Colour dots first, then the funding '
                          'slots and the holding ones. Roll both groups.'),
    ('Resolve the mission', 'Compare the funding Assemblies&rsquo; successes '
                            'to the Target. Binary: surplus is discarded.'),
    ('Resolve the line', 'The holding Assemblies&rsquo; successes are damage '
                         'on the most advanced threat. 3 in one turn clears '
                         'it; otherwise none of it sticks.'),
    ('Recover', 'Return 2 dice from the exhausted pile.'),
]

# The nine Assembly backs and their drafted alternative uses, transcribed
# from rules/aos_mission_draft.html. THAT SECTION MARKS THESE OPEN: "these
# nine are drafts ... do not treat the list as final". They are printed on a
# REFERENCE card and not onto the Assembly cards for exactly that reason -
# the shipped Assemblies stay as they are, and this kit is what changes.
USES = [
    ('Rapid Approach', 'Spends <b>before</b> threats advance.'),
    ('Correct a Heading', 'Move successes between Assemblies <b>after</b> '
                          'the roll.'),
    ('Recover from a Stumble', 'Absorb one threat activation.'),
    ('Unobserved Entry', 'Stop a threat arriving, or remove one before it '
                         'advances.'),
    ('Carry a Moving Load', 'Carries the payload; the reserved die comes '
                            'off this Assembly, not the pool.'),
    ('Sustain Peak Output', 'Recover exhausted dice.'),
    ('Place a Fragile Load', 'Bank successes between turns.'),
    ('Cross Broken Ground', 'Ignore an Overheat rise on a mission it funds, '
                            'and take the cost.'),
    ('Erase the Audit Trail', 'Remove an Overheat card from the Mission '
                              'deck.'),
]


def _rows(pairs, lead_pt=7.4):
    return ''.join(
        '<div style="display:flex;gap:1.6mm;margin-bottom:1.0mm">'
        '<div style="flex:0 0 26mm;font-weight:700;font-size:%.1fpt;'
        'color:var(--a)">%s</div>'
        '<div style="flex:1;font-size:%.1fpt;line-height:1.22">%s</div></div>'
        % (lead_pt, a, lead_pt, b) for a, b in pairs)


def reference():
    # THE TURN TAKES TWO CARDS. All eight steps on one card overflowed it,
    # and because .card is overflow:hidden the last four were simply not
    # there - the face rendered, the deck counted 3, and the PnP was a
    # plausible size. Only looking at the card showed it. Four steps a card
    # is what fits at this size; adding a ninth step needs a third card.
    cards = []
    for half, part in ((TURN[:4], '1 of 2'), (TURN[4:], '2 of 2')):
        cards.append(C('The turn', 'Draft finale &middot; %s' % part,
                       '<div style="margin-top:1.6mm">%s</div>' % _rows(half),
                       acc=REF_ACCENT, size=LANDSCAPE))
    # WINNING GETS ITS OWN CARD. It was three more lines at the foot of the
    # second turn card, and it did not fit: WeasyPrint did not clip the
    # overflow, it PAGINATED it, so the text landed on the NEXT card's page
    # and printed across the top of an Assembly uses card. overflow:hidden
    # on .card does not save you here. verify() below is what catches it.
    cards.append(C('Winning', 'Draft finale &middot; end of the finale',
                   '<div style="margin-top:2.2mm">%s</div>'
                   '<div class="txt" style="margin-top:2.4mm;font-size:7.6pt">'
                   'A third failed mission loses the game, as does the '
                   'payload arriving. The allowance is 2 at every rung.</div>'
                   % _rows([
                       ('Missions', 'At most <b>two failed</b>.'),
                       ('Payload', '<b>Not at step 4.</b>'),
                       ('Health', '<b>At least 1.</b> Threat activations '
                                  'cost no Health.'),
                   ], 8.2),
                   acc=REF_ACCENT, size=LANDSCAPE))
    for half, part in ((USES[:5], '1 of 2'), (USES[5:], '2 of 2')):
        cards.append(C('Assembly uses',
                       'Draft finale &middot; %s' % part,
                       '<div style="margin-top:1.6mm">%s</div>'
                       '<div class="txt" style="margin-top:1.6mm;'
                       'font-size:6.8pt">Each Assembly may <b>always</b> send '
                       'its successes to the mission. This is the one named '
                       'alternative. DRAFT: not final.</div>'
                       % _rows(half, 7.6),
                       acc=REF_ACCENT, size=LANDSCAPE))
    return cards


# ----------------------------------------------------------------- verify

def _norm(t):
    """Letters and digits only, lowercased, single-spaced."""
    return ' '.join(''.join(
        c.lower() if c.isalnum() else ' ' for c in t).split())


def verify(label, faces, size, required):
    """Assert each face's own words reached its own page.

    THE CHECK THAT COUNTING FACES CANNOT DO. render_deck returns how many
    card images it built, and on 2026-12-23 that was right while two cards
    were wrong: the turn sequence overflowed its card and the last four
    steps were gone, and the winning text overflowed the NEXT card and
    printed across the top of an unrelated face. .card is position:absolute
    with overflow:hidden, and WeasyPrint answers an overflow by paginating
    it, not by clipping - so a card that holds too much quietly spills onto
    its neighbour. Rendering the faces to their own pages and reading the
    text back is the only thing here that sees either failure.

    `required[i]` is the short tokens that must appear on page i. There is
    deliberately NO "this token appears on a page that did not ask for it"
    arm: the first version had one and it fired on the Assembly uses card,
    because "threats advance" is both a step of the turn and three words of
    Rapid Approach's prose. A check that cannot tell shared vocabulary from
    overflow is worse than no check. Spill is caught anyway - text that
    overflows onto the next page is MISSING from its own.
    """
    import subprocess
    import tempfile
    from weasyprint import HTML
    html = ''.join('<div style="page-break-after:always">%s</div>' % f
                   for f in faces)
    fd, tmp = tempfile.mkstemp(suffix='.pdf')
    os.close(fd)
    try:
        HTML(string=page(html, ACCENT['AoS'], size, BIG)).write_pdf(tmp)
        out = subprocess.run(['pdftotext', tmp, '-'],
                             capture_output=True, text=True, check=True)
    finally:
        os.remove(tmp)
    pages = [_norm(x) for x in out.stdout.split('\f')]
    pages = [x for x in pages if x]
    bad = []
    if len(pages) != len(faces):
        bad.append('%d pages of text for %d faces' % (len(pages), len(faces)))
    for i, want in enumerate(required):
        if i >= len(pages):
            bad.append('face %d: no page' % (i + 1))
            continue
        for tok in want:
            if _norm(tok) not in pages[i]:
                bad.append('face %d: missing %r' % (i + 1, tok))
    assert not bad, '%s did not reach the page:\n  %s' % (
        label, '\n  '.join(bad))


# ------------------------------------------------------------------ build

# THE MODEL IS THE OWNER OF THE TARGETS. If MISSION_DECK_V5 changes, these
# assertions fail and the cards are rebuilt rather than silently drifting.
deck = list(aos.MISSION_DECK_V5)
assert len(deck) == 8, 'MISSION_DECK_V5 is %d cards, not 8' % len(deck)
missing = sorted(set(c for _t, c in deck) - set(MISSIONS))
assert not missing, 'no printed text for clause(s): %s' % ', '.join(missing)
extra = sorted(set(MISSIONS) - set(c for _t, c in deck))
assert not extra, 'printed text for clause(s) not in the deck: %s' % \
    ', '.join(extra)
assert sorted(t for t, _c in deck) == [5, 6, 6, 7, 7, 8, 8, 9], \
    'the Targets moved: %s' % sorted(t for t, _c in deck)


# ------------------------------------------------- and the book agrees

# THE THIRD COPY OF THE MISSION TEXT, which is the one that can rot
# quietly. MISSIONS above is transcribed from rules/aos_mission_draft.html
# and asserted against the model; rules/aos_finale_draft.html prints the
# same eight cards as a table, because a player reading the rules needs to
# see what is in the deck without dealing it. Three owners of one sentence
# is exactly the shape this repository keeps being bitten by, so the two
# that are not the model are both held against it HERE, where the model is
# live and the pairing of Target to card can be checked - nothing that
# walks source can resolve MISSION_DECK_V5, which is a comprehension over
# a comprehension.
#
# IT RUNS BEFORE ANY RENDERING, on purpose: a reworded complication fails
# in under a second rather than after the decks are built. check_app_sync
# holds the names and texts on its own, out of MISSIONS, so a drift is
# still caught by a check that needs neither WeasyPrint nor this script.
_BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir,
                     'rules', 'aos_finale_draft.html')


# A PHRASE MUST NOT ENCODE WHERE THE LINE WRAPPED. The first version of
# this check searched the raw HTML, so 'at most two failed\n  missions'
# carried the book's own indentation into the test and re-flowing a
# paragraph would have failed it for no reason at all. Phrases are written
# naturally and matched against whitespace-collapsed HTML.
_ORD = {1: 'first', 2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth',
        6: 'sixth', 7: 'seventh', 8: 'eighth'}


def _flat(t):
    return re.sub(r'\s+', ' ', t)


def _book_check():
    html = open(_BOOK, encoding="utf-8").read()
    flat = _flat(html)
    rows = re.findall(r'<tr><td>(\d)</td><td>([^<]+)</td><td>(.*?)</td></tr>',
                      html)
    want = [(t, MISSIONS[c][0], _plain(MISSIONS[c][1]))
            for t, c in sorted(deck, key=lambda tc: (tc[0], MISSIONS[tc[1]][0]))]
    got = [(int(t), n, _plain(x)) for t, n, x in rows]
    bad = []
    if got != want:
        bad.append('the mission table does not match the cards:\n'
                   '    book  %s\n    cards %s' % (got, want))
    # THE NUMBERS THE BOOK PRINTS IN PROSE, each against the constant that
    # owns it. These are the sentences a player plays from, and every one
    # of them is a model dial that has moved at least once.
    for phrase, ok in (
            # THE STACK REPLACED A TRACK, so the win condition names a
            # card and not a cell - there is no step 4 to be short of any
            # more. What still owns FINALE_TRACK is the advance that finds
            # nothing left to discard, which is why this reads as a word.
            ('a Payload card still in the stack', None),
            ('the <b>%s</b> advance loses the game'
             % _ORD[aos.FINALE_TRACK], None),
            ('<b>3 damage clears it</b>', aos.FINALE_THREAT_CLEAR == 3),
            # THE SENTENCE THAT RETIRED A COMPONENT. If damage ever carries
            # again the kit needs a chit back, and the set does not print
            # one - so this phrase is load-bearing in a way the others are
            # not: it is the only one whose dial decides what is in the box.
            ('arrive in <b>one turn</b>', not aos.FINALE_THREAT_CHIP),
            ('<b>3</b> showing', aos.FINALE_TRACK - 1 == 3),
            ('<b>Recover 2 dice</b>', aos.FINALE_THREAT_RECOVERY == 2),
            ('maximum of <b>+%d</b>' % aos.FINALE_MISSION_RAISE_CAP, None),
            ('at most two failed missions', aos.FINALE_ALLOWANCE == 2),
            ('<b>exhaust 1 die</b>', aos.FINALE_THREAT_BITE == 1),
    ):
        if ok is False:
            bad.append('the model moved under %r' % phrase)
        elif _flat(phrase) not in flat:
            bad.append('the book does not say %r' % phrase)
    assert not bad, 'rules/aos_finale_draft.html:\n  ' + '\n  '.join(bad)
    print('Rulebook', len(rows), 'missions agree with the cards')

make_back('CardBack_AoSD_Mission', 'AoS', 'Mission', MISSION_ACCENT)
make_back('CardBack_AoSD_Track', 'AoS', 'Finale draft', TRACK_ACCENT, LANDSCAPE)

def _plain(h):
    return re.sub(r'<[^>]+>', '', h)


_book_check()

order = sorted(deck, key=lambda tc: (tc[0], MISSIONS[tc[1]][0]))
cards = [mission(t, c) for t, c in order]
# AFTER the missions, so the sheet's first eight cells are the eight
# missions and build_mod.py's positional card nicknames stay readable.
cards += [overheat() for _ in range(OVERHEATS)]
verify('Missions', cards, PORTRAIT,
       [[MISSIONS[c][0], _plain(MISSIONS[c][1])] for _t, c in order]
       + [['Overheat', 'next mission', 'Target raised by']
          for _ in range(OVERHEATS)])
def built(label, got, want):
    assert got == want, '%s: rendered %d faces, expected %d' % (label, got, want)
    print(label, got)


built('Missions', render_deck('AoSD_Missions', cards, 'AoS', PORTRAIT, BIG,
                              back='CardBack_AoSD_Mission'),
      8 + OVERHEATS)

_tf = [threat_face(i + 1, False) for i in range(THREATS)]
_tb = [threat_face(i + 1, True) for i in range(THREATS)]
verify('Threats (approaching)', _tf, PORTRAIT,
       [['Approaching', 'turn this card over'] for _ in _tf])
verify('Threats (imminent)', _tb, PORTRAIT,
       [['Imminent', 'advance the payload one step'] for _ in _tb])
built('Threats', render_duplex('AoSD_Threats', _tf, _tb,
                               'AoS', PORTRAIT, BIG), THREATS)

_pay = [payload_card(k) for k in range(PAYLOAD, 0, -1)]
verify('Payload', _pay, LANDSCAPE,
       [['Payload', 'the game is lost', 'Service Tunnel'] for _ in _pay])
built('Payload', render_deck('AoSD_Payload', _pay, 'AoS',
                             LANDSCAPE, BIG, back='CardBack_AoSD_Track'),
      PAYLOAD)

_ref = reference()
verify('Reference', _ref, LANDSCAPE,
       [[a for a, _b in TURN[:4]],
        [a for a, _b in TURN[4:]],
        ['Winning', 'At most two failed', 'Not at step 4'],
        [n for n, _u in USES[:5]],
        [n for n, _u in USES[5:]]])
built('Reference', render_deck('AoSD_Reference', _ref, 'AoS',
                               LANDSCAPE, BIG, back='CardBack_AoSD_Track'),
      len(_ref))


# ------------------------------------------------------------------- pack

# ONE BOOKLET, BUILT HERE AND NOT BY pack.py. Adding AoSD to pack.GAMES
# makes check_app_sync.py require each deck in catalog.json, CARD_MANIFEST
# and tts/decks.py - and catalog.json is written by build_catalog.py into
# playtest/dist/, which AGENTS.md freezes. That registry is for the decks
# the SHIPPED game prints; this kit is a draft of a finale the shipped
# rulebook does not describe, so it keeps its own booklet and leaves the
# shipped registry, and the frozen lab, alone. If the rework is ever
# adopted, these decks join pack.GAMES in the same change that rewrites
# rules/aos.html - not before.
_parts = ['AoSD_Missions', 'AoSD_Threats',
          'AoSD_Payload', 'AoSD_Reference']
try:
    from pypdf import PdfWriter
except ImportError:
    print('Kit booklet SKIPPED (pypdf not installed); print the five '
          'per-deck _PnP.pdf files instead')
else:
    w = PdfWriter()
    for stem in _parts:
        src = os.path.join(OUT, '%s_PnP.pdf' % stem)
        assert os.path.exists(src), 'no PnP for %s' % stem
        w.append(src)
    dst = os.path.join(OUT, 'AoSD_Kit_PnP.pdf')
    with open(dst, 'wb') as fh:
        w.write(fh)
    print('Kit booklet', len(w.pages), 'pages ->', dst)
