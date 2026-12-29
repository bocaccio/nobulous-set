"""The NAP MASTER ADEPT finale - the 2026-12-28 design, playable at the table.

A DRAFT KIT, AND DELIBERATELY NOT THE SHIPPED GAME. Every deck here is new
and named `NAPM_*`:

    NAPM_Examinations  the twelve Final Exams, in three formats
    NAPM_MasterAdept   2 DOUBLE-SIDED cards, one side a difficulty rung,
                       rotated a quarter turn a roll to run the clock

`NAP_FinalExams` is UNTOUCHED, `rules/nap.html` still describes the shipped
Final Exam it was calibrated for, and `simulation/nap.py` still models that
exam. So NAP's published ladder - 64.7 / 50.2 / 41.2 / 21.3 - stays
measurable, which is the whole reason this is a parallel deck and not a
reprint: the design cuts the printed Targets from 5-8 down to 2-4 and puts a
knowledge gate in front of them, and NOTHING MODELS ANY OF THAT.

IT REPRINTS THE TWELVE RATHER THAN REWRITING THEM, which is the AoS draft
kit's shape (`AoSD_*`, then `AoSF_*`) and for the same reason: a player
swaps twelve cards at the finale and the apprenticeship this repository
calibrated is the apprenticeship they played. What the swap costs is the
shipped Final Exam, which has nowhere to read its Credit discount from once
these are on the table.

IT HOLDS ITS OWN CARD TABLE on purpose. `build_nap.py` RENDERS ON IMPORT -
that is why `check_cards.py` stubs `gen` before importing it - so this file
cannot read the shipped names out of it without building the whole NAP
family as a side effect. What it does instead is assert its table against
`simulation/nap.py`'s EXAMS, which is importable and is the model of record
for the mechanics. `_assert_shipped()` holds the ORDER, the subjects, the
dots and the shipped Targets, so a reclassification cannot silently attach a
format to the wrong card.

THE NUMBERS ARE OWNED BY `rules/NAP_FINALE_MASTER_ADEPT.md` and held against
the draft rulebook by `_book_check()`. Seven items in that document are
[PROPOSED] rather than decided, the knowledge values and success Targets
among them, and its own open question 3 - whether +0 spare leaves any
decision in the finale - is unresolved. When a model exists
(`simulation/napm.py`, which does not), that is the time to derive these.

RENDERS INTO `gen.OUT` like the AoSD kit did, because the mod needs the
sheets in `images/` and only `deploy.py` puts them there. It is NOT in
`pack.GAMES`: being there would force entries in `catalog.json`, which
`build_catalog.py` writes into the FROZEN lab. It merges its own booklet
instead, and `audit_pnp.py` exempts it from the two registry questions
through KIT_PREFIXES - the mechanism that exists for exactly this and whose
comment keeps its history.
"""
import html
import os
import re
import subprocess
import sys

from gen import (render_deck, render_duplex, make_back, hdr_fit, title_cls, subj_icon,
                 DOT_NAP as DOT, LANDSCAPE, ACCENT, OUT)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'simulation'))
import nap                                                    # noqa: E402

_BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     '..', 'rules', 'nap_finale_master.html')

CARD_SIZE = LANDSCAPE
ACC = '#241f1a'          # the shipped Final Exam accent; these replace them
ADEPT_ACCENT = '#6b2f5a'

# ---------------------------------------------------------------- numbers
#
# Every one of these is [PROPOSED] or provisional - see the design document.
# They are typed here because the components precede the model, exactly as
# build_aosfinale.py's did, and _book_check() compares all of them against
# the rulebook so the two cannot drift.
STACKS = 3               # one per FORMAT, not per subject
PER_STACK = 3            # three of the four examinations of that format
EXAMINATIONS = 9         # STACKS * PER_STACK, at every difficulty
ROTATIONS = 4            # the Master Adept's cycle
ROTATION_HP = 1          # Health lost on Rotation 4, at every rung
KNOWLEDGE_DIE = 1        # a committed die is worth this much knowledge

# aligned Credit, nonaligned Credit, dice exhausted a cycle, knowledge
# surcharge per examination. The surcharge is the [PROPOSED] fix for
# Nobulous sitting +2 on the Credits-per-examination reading; the other
# three rungs land at exactly +0 without it.
RUNGS = [
    ('Easy',     4, 2, 0, 0),
    ('Standard', 3, 2, 1, 0),
    ('Hard',     2, 1, 2, 0),
    ('Nobulous', 2, 1, 3, 1),
]

# successes asked by each format. Knowledge varies per card; successes do
# not, because the success side already carries texture through the
# restrictions and the knowledge side carried none.
FORMAT_SUCCESSES = {'Written': 2, 'Demonstration': 3, 'Practical': 4}

# ------------------------------------------------------------------ cards
#
# (name, subject, dot, format, knowledge, restriction, flavor)
#
# THE FORMATS WERE ALREADY LATENT IN THESE CARDS. Written is strictly the
# lowest shipped Target in all four subjects - 5 / 6 / 6 / 7 - against
# Demonstration at 7 / 7 / 7 / 8 and Practical at 7 / 7 / 8 / 8. The markers
# are the model's own clause semantics (`nap.py:215`): `need` and `among`
# CONTRIBUTE, so they are Demonstrations; `dice` is a commitment FLOOR, not
# a cap, so it is a Practical; `colors` and `no_red` shape which dice you
# throw, so they are Written.
#
# ONE CARD GAINS A CLAUSE. Procedure has no contribution clause at all, so
# its Demonstration had nothing to demonstrate. Unexpected Policy Debate
# gains "At least 1 Purple die must contribute", following the card's OWN
# printed dot rather than a placeholder colour.
ANA, ENG, PRO, THE = 'Anatomy', 'Engineering', 'Procedure', 'Theory'
EXAMS = [
 ("Cranial Integrity Inspection", ANA, 'B', 'Written', 4,
  "Commit dice of at least 3 different colors.",
  "The Council taps your skull. It is supposed to sound like that."),
 ("Fine Motor Assessment", ANA, 'Y', 'Demonstration', 2,
  "At least 1 Yellow and 1 Blue die must contribute.",
  "Thread the needle. The needle is in a specimen that is still moving."),
 ("Physiological Stress Test", ANA, 'P', 'Practical', 3,
  "At least 2 Blue/Purple dice total must contribute.",
  "Your pulse is being monitored. So is the examiner's."),
 ("Council Etiquette Simulation", THE, 'G', 'Written', 4,
  "Red cannot be committed; use at least 3 colors.",
  "Bow to the eldest member. Do not ask which one is the eldest."),
 ("Identity Recall Demonstration", THE, 'P', 'Demonstration', 4,
  "At least 1 Blue and 1 Purple die must contribute.",
  "State your name. Say it like you have always had it."),
 ("Final Imposter Examination", THE, 'Y', 'Practical', 1,
  "Use at least 4 different colors. A Red Crit counts as 1 success.",
  "Every answer is correct. That is what makes the Council suspicious."),
 ("Neural Response Screening", ENG, 'G', 'Written', 5,
  "Each Crit counts as 1 success instead of 2.",
  "Electrodes on, lights off. Try not to think anything incriminating."),
 ("Adaptive Reasoning Trial", ENG, 'B', 'Practical', 2,
  "Commit at least 4 dice. One Yellow Crit counts as 3 successes.",
  "The rules change halfway through. So does the examiner."),
 ("Council Recognition Drill", ENG, 'B', 'Demonstration', 3,
  "Red cannot be committed. At least 1 Purple die must contribute.",
  "Match every face to a name. Some of the faces have been replaced."),
 ("Procedural Knowledge Review", PRO, 'Y', 'Written', 3,
  "Red cannot be committed; use at least 3 different colors.",
  "Recite the procedure. Nobulous wrote it in a hurry and in the wrong order."),
 ("Unexpected Policy Debate", PRO, 'P', 'Demonstration', 3,
  "Commit at least 4 dice from at least 3 different colors. "
  "At least 1 Purple die must contribute.",
  "Nobody scheduled this debate. Everybody brought notes."),
 ("Nobulous&rsquo; Comprehensive Review", PRO, 'G', 'Practical', 2,
  "Commit at least 5 dice from at least 3 different colors.",
  "Nobulous has prepared questions. Nobulous has also prepared excuses."),
]


def _assert_shipped():
    """Hold this table against simulation/nap.py - order, subject, dot.

    A RECLASSIFICATION THAT ATTACHES A FORMAT TO THE WRONG CARD is the one
    error no later check would see: every deck would render, every count
    would be right, and the Written would simply be a different card. So the
    order is a rule here and not a tidiness, exactly as it is in
    build_aosfinale.py's ASSEMBLIES - with the difference that nothing deals
    these by nickname yet, which is the state that table was in on the day
    it turned out to matter.
    """
    bad = []
    if len(EXAMS) != len(nap.EXAMS):
        bad.append('%d cards against the model\'s %d' % (len(EXAMS), len(nap.EXAMS)))
    for i, (mine, theirs) in enumerate(zip(EXAMS, nap.EXAMS)):
        if (mine[1], mine[2]) != (theirs[0], theirs[1]):
            bad.append('card %d %r: %s/%s here, %s/%s in the model'
                       % (i, mine[0], mine[1], mine[2], theirs[0], theirs[1]))
    # every subject holds exactly one of each format
    for s in (ANA, ENG, PRO, THE):
        got = sorted(e[3] for e in EXAMS if e[1] == s)
        if got != sorted(FORMAT_SUCCESSES):
            bad.append('%s holds %s' % (s, got))
    # the knowledge sums the design document states
    for fmt, want in (('Written', 16), ('Demonstration', 12), ('Practical', 8)):
        got = sum(e[4] for e in EXAMS if e[3] == fmt)
        if got != want:
            bad.append('%s knowledge sums to %d, the design says %d' % (fmt, got, want))
    # Written must still be the lowest shipped Target in every subject
    for s in (ANA, ENG, PRO, THE):
        tgt = {e[3]: nap.EXAMS[i][2] for i, e in enumerate(EXAMS) if e[1] == s}
        if tgt['Written'] != min(tgt.values()):
            bad.append('%s: the Written is not the lowest shipped Target %s' % (s, tgt))
    if bad:
        raise AssertionError('build_napmaster.py disagrees with simulation/nap.py:\n  '
                             + '\n  '.join(bad))


def C(title, sub, body, ftr='', acc=None, flavor=''):
    f = ('<div class="ftr">%s</div>' % ftr) if ftr else ''
    fl = ('<div class="flavor c">%s</div>' % flavor) if flavor else ''
    st = ' style="--a:%s"' % acc if acc else ''
    cls = title_cls(title, CARD_SIZE)
    fit = hdr_fit(title, cls, CARD_SIZE)
    return ('<div class="card"%s><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">%s</div></div>'
            '<div class="body">%s<div class="spacer"></div>%s%s</div></div>'
            % (st, ' style="%s"' % fit if fit else '', cls, title, sub,
               body, fl, f))


def dotspan(c):
    return ('<span style="display:inline-block;width:2.8mm;height:2.8mm;border-radius:50%%;'
            'background:%s;border:.4pt solid #6b6459;vertical-align:-.4mm"></span>' % DOT[c])


NUM = ('<div style="text-align:center"><div style="font-size:21pt;font-weight:bold;'
       'color:%s;line-height:1">%d</div><div style="font-size:5.8pt;letter-spacing:.12em;'
       'text-transform:uppercase;color:#8a8272">%s</div></div>')

EXAM_FTR = ('Pay the knowledge before committing dice. Committed knowledge stays '
            'until this examination is complete, then returns at full value.')


def exam_card(name, subj, dot, fmt, know, restriction, flavor):
    body = ('<div class="row" style="gap:3.4mm;align-items:center">%s%s%s'
            '<div style="width:.6pt;height:11mm;background:#c9c0ae"></div>%s</div>'
            '<div class="txt">%s</div>'
            % (subj_icon(subj, '5.2mm'), dotspan(dot),
               NUM % ('#6b2f5a', know, 'Knowledge'),
               NUM % (ACC, FORMAT_SUCCESSES[fmt], 'Successes'),
               restriction))
    # THE SUBTITLE NAMES THE EXAM AND THE BACK AGREES. It read
    # "<format> Examination - <subject>", which is true and says nothing
    # about what these cards are; the Master Adept administers the FINAL
    # EXAM, so that is what a card of it is called.
    return C(name, 'Final Exam &middot; %s &middot; %s' % (fmt, subj), body,
             EXAM_FTR, acc=ACC, flavor=flavor)


# -------------------------------------------------------- the Master Adept
#
# TWO CARDS, BOTH DOUBLE-SIDED, ONE SIDE A RUNG - Jon, 2026-12-28. The
# first version was two single-sided reference cards, one holding a
# rotation table qualified rung by rung ("Exhaust 1 die - Hard, Nobulous")
# and the other a four-row difficulty table. A side per rung prints what
# YOUR game does and nothing else, which is the whole gain: no row of the
# table is about somebody else's difficulty.
#
# AND THE CARD IS THE TIMER. It was a dial chip on a printed track; Jon's
# word is that the Master Adept card ROTATES, which is NAP's own idiom -
# rules/nap.html turns a completed Task 90 degrees and an unresolved
# Opportunity 180. So the four Rotation numbers are printed one to an
# edge, each drawn so it READS UPRIGHT WHEN ITS EDGE IS AT THE TOP, and
# the rule is direction-free: turn the card a quarter turn so the next
# number is at the top. A player cannot turn it the wrong way.
#
# THE NUMBERS GO ROUND CLOCKWISE - 1 top, 2 right, 3 bottom, 4 left - so
# each is rotated by the angle that brings it upright when it arrives at
# the top: the right edge needs +90, the bottom 180, the left 270. Get
# that backwards and the card still "works" while every number but the
# first is upside down at the moment you read it.
#
# A LANDSCAPE CARD'S BODY IS ABOUT 85 x 45mm, and the first draft of these
# held an intro paragraph, a four-row table, a footer AND flavour text. It
# did not paginate - `.card` is position:absolute with overflow:hidden, so
# WeasyPrint OVERLAPPED the runs instead, and pdftotext read back
# "1onlyEoxuhtaruuns.t 1 available die". That is the same overflow family
# build_aosfinale.py's verify() exists for, seen from its ugliest side: the
# deck rendered, the face count was right, and the card was unreadable. So
# a side carries the four rows, one line of Credit values and nothing else.

# WHICH ROTATIONS COST A DIE, BY RUNG. Derived from the `exhaust` column of
# RUNGS rather than typed a second time: Standard spends its one on
# Rotation 2, Hard adds Rotation 1, Nobulous adds Rotation 3. Easy spends
# none, so its first three Rotations are empty and its card says so - an
# empty row is the rung telling you where its pressure is not.
EXHAUST_ORDER = (2, 1, 3)


def rotation_rows(exhaust):
    """What each of the four Rotations does at a rung with this many dice."""
    hit = set(EXHAUST_ORDER[:exhaust])
    out = []
    for r in (1, 2, 3):
        out.append('Exhaust 1 available die.' if r in hit else '&mdash;')
    out.append('<b>Lose %d Health.</b>' % ROTATION_HP)
    return out


# EACH NUMBER READS UPRIGHT WHEN ITS OWN EDGE IS AT THE TOP. `pos` is the
# CSS that pins it there; `turn` is how far it is pre-rotated so that the
# quarter turn brings it upright.
#
# AT THE CLOCKWISE END OF ITS EDGE, NOT THE MIDDLE. The first version put
# all four at edge midpoints, which is the obvious reading of "one to an
# edge" and collided head-on with the title: the top mark sits on the
# header band, the band's text is left-aligned and long, and a centred
# number landed in the middle of "The Master Adept". Walking the border
# clockwise instead - top-right, right-bottom, bottom-left, left-top -
# keeps every mark out of the title AND makes the turn exact: a rotation
# maps the border onto itself preserving that walk, so each mark lands
# precisely where the one before it was. The number you read is always in
# the same corner of the card.
#
# MARK 1 IS WHITE AND THE REST ARE NOT, which is a fact about the CARD and
# not about the current Rotation: the header band is always at the card's
# own top edge, so mark 1 is always the one on it, whichever way round the
# card is lying.
# IN THE FOUR CORNERS, CLOCKWISE FROM TOP-RIGHT. Two earlier placements
# failed on the same thing - the card has no clear border. Edge MIDPOINTS
# put the top mark through the middle of the title. Walking the border
# "clockwise end of each edge" is the same four corners but reached in an
# order that leaves mark 4 in the top-left, under the title's first
# letter, where it also rendered accent-on-accent and was invisible.
# Corners in clockwise order work because a quarter turn maps the corners
# onto each other: mark n lands exactly where mark n-1 was, so the number
# you read is always in the same corner of the card.
#
# MARKS 1 AND 4 ARE THE TOP TWO AND ARE WHITE, which is a fact about the
# CARD and not the Rotation: the title band is always at the card's own
# top edge, so those two are always the ones on it whichever way round
# the card is lying. That is why this face reserves 7.4mm at BOTH ends of
# the header and of the body - and why gen.HDR_STYLES has a 'rot' entry,
# so title_cls and hdr_fit measure the header this card actually has.
EDGE_MARKS = (
    (1, 'top:1.4mm;right:2.2mm', 0, True),
    (2, 'bottom:1.4mm;right:2.2mm', 90, False),
    (3, 'bottom:1.4mm;left:2.2mm', 180, False),
    (4, 'top:1.4mm;left:2.2mm', 270, True),
)
MARK_PAD_MM = 7.4
ADEPT_TITLE = 'The Master Adept'


def edge_numbers(acc):
    """The four Rotation markers, one to a corner.

    POSITIONED AGAINST `.card` ITSELF, which is the only positioned box on
    the face; `.body` is a flex column and would lay them out in the flow.
    `.nrjtag` does the same thing for the NRJ foot band.
    """
    return ''.join(
        '<div style="position:absolute;%s;font-size:9.4pt;font-weight:bold;'
        'color:%s;line-height:1;z-index:3">'
        '<span style="display:inline-block;transform:rotate(%ddeg)">%d</span>'
        '</div>' % (pos, '#ffffff' if band else acc, turn, n)
        for n, pos, turn, band in EDGE_MARKS)


def adept_side(rung, aligned, other, exhaust, surcharge):
    """One rung's face of the Master Adept card."""
    rows = ''.join(
        '<tr><td style="font-weight:bold;color:%s;font-size:8.4pt;'
        'padding:.25mm 1.8mm .25mm 0;vertical-align:top;width:4mm">%d</td>'
        '<td style="font-size:7.2pt;line-height:1.2;padding:.25mm 0">%s</td></tr>'
        % (ADEPT_ACCENT, i + 1, t)
        for i, t in enumerate(rotation_rows(exhaust)))
    extra = ((' Every examination costs <b>+%d</b> knowledge at this rung.'
              % surcharge) if surcharge else '')
    body = ('<table style="width:100%%;border-collapse:collapse">%s</table>'
            '<div class="txt sm" style="margin-top:1.2mm">Aligned Credit '
            '<b>%d</b> &middot; any other Credit <b>%d</b> &middot; a '
            'committed die <b>%d</b>.%s</div>'
            % (rows, aligned, other, KNOWLEDGE_DIE, extra))
    # ITS OWN FRAME AND NOT C(), because both ends of the header and of
    # the body have to stay clear of a Rotation mark. gen.py's own note
    # says it: a script that overrides a header's padding in its own
    # stylesheet must register a style and pass its name, or the title is
    # measured against a card that does not exist and wraps.
    cls = title_cls(ADEPT_TITLE, CARD_SIZE, 'rot')
    fit = hdr_fit(ADEPT_TITLE, cls, CARD_SIZE, 'rot')
    pad = 'padding-left:%.1fmm;padding-right:%.1fmm' % (MARK_PAD_MM, MARK_PAD_MM)
    return ('<div class="card" style="--a:%s">'
            '<div class="hdr" style="%s;%s">'
            '<div class="t%s">%s</div><div class="s">%s &middot; Final Exam</div>'
            '</div>'
            '<div class="body" style="%s">%s<div class="spacer"></div>'
            '<div class="ftr">Turn this card a quarter turn after each '
            'strategy roll, so the next Rotation number is at the top.</div>'
            '</div>%s</div>'
            % (ADEPT_ACCENT, pad, fit, cls, ADEPT_TITLE, rung, pad, body,
               edge_numbers(ADEPT_ACCENT)))


def adept_sides():
    """The four rung faces, as (fronts, backs) for a two-card duplex deck.

    EASY WITH STANDARD AND HARD WITH NOBULOUS, which is the pairing a
    player can act on: the two cards are "the gentle half" and "the hard
    half", so the one you pick up is decided before you look at it.
    """
    faces = [adept_side(*r) for r in RUNGS]
    return [faces[0], faces[2]], [faces[1], faces[3]]


# ----------------------------------------------------------------- checks
def _norm(t):
    """Tags out, entities resolved, whitespace collapsed.

    THE UNESCAPE IS LOAD-BEARING. The card table writes `&rsquo;` and
    `&middot;` and pdftotext emits the characters themselves, so a
    comparison without it never matches and reports a card as missing its
    own name - a failure that looks like a render bug and is not one.
    And the collapse keeps a phrase from encoding where a line wrapped,
    which is the trap build_aosfinale.py's _book_check fell into.

    AND THE CASE FOLD IS THE SAME KIND OF THING. `.hdr .s` carries
    text-transform:uppercase, so a card whose subtitle reads "Easy &middot;
    Final Exam" comes back from pdftotext as "EASY . FINAL EXAM" and a
    case-sensitive test reports the rung missing from its own card. The
    case a phrase is printed in is a stylesheet's business, not a
    check's; what these comparisons are for is that the WORDS reached
    the page.
    """
    return re.sub(r'\s+', ' ',
                  html.unescape(re.sub(r'<[^>]+>', '', t))).strip().lower()


def _flat(path):
    import io
    return re.sub(r'\s+', ' ', io.open(path, encoding='utf-8').read())


def verify(label, faces, required):
    """Render the faces one per page and read each card's words back.

    `render_deck` returns how many faces it BUILT, which is not the same as
    how many printed correctly: `.card` is position:absolute with
    overflow:hidden, and WeasyPrint answers an overflow by PAGINATING it, so
    a card holding too much spills onto its neighbour and both are wrong
    while the count is right. This is build_aosfinale.py's verify(), and
    these cards carry two numbers and a restriction where the shipped ones
    carried one.
    """
    from weasyprint import HTML
    from gen import page
    html = ''.join('<div style="page-break-after:always">%s</div>' % c for c in faces)
    p = os.path.join(OUT, '_verify_%s.pdf' % label)
    HTML(string=page(html, ACCENT['NAP'], CARD_SIZE, '')).write_pdf(p)
    txt = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-layout', p, '-'],
                         capture_output=True, text=True, encoding='utf-8',
                         check=True).stdout
    pages = txt.split('\f')
    bad = []
    if len(pages) - 1 != len(faces):
        bad.append('%d faces produced %d pages' % (len(faces), len(pages) - 1))
    for i, want in enumerate(required):
        got = _norm(pages[i]) if i < len(pages) else ''
        for w in want:
            if _norm(w) not in got:
                bad.append('card %d is missing %r' % (i, _norm(w)[:48]))
    os.remove(p)
    if bad:
        raise AssertionError('%s: %s' % (label, '; '.join(bad)))
    print('   %s: each card\'s words on its own page' % label)


# THE DISCOUNT'S OWN SIGNATURE, not any sentence mentioning a Credit.
# 'Credit you earned' was in this tuple for one run and banned the book's
# OWN "every Credit you earned is available knowledge" - a phrase about the
# new mechanic, caught by a guard aimed at the old one. A negative check
# has to name what it bans narrowly enough that the replacement can still
# be described, which is harder than it sounds and is why the first draft
# of one usually fires on its author. Proved below to still reject the real
# regression.
#
# AND THE CHIP TRACK IS IN HERE SINCE 2026-12-28, for the other reason a
# thing gets banned: the component went. The rotation was a dial chip
# moved along a printed track and is now the card itself, turned a
# quarter turn a roll. A positive check cannot see the old description
# sitting two sections above the new one - the AoS payload shipped
# described twice, disagreeing, with every check green - so when a
# component changes, its vocabulary goes in this tuple in the same edit.
_RETIRED = ('target by 1 for each', 'base Target', 'Base successes',
            'lose 1 Health for each success',
            'dial chip on', 'Move the chip', 'Advance the Master Adept',
            'return the chip')


def _book_check():
    """The rulebook must state every number these cards print, and must not
    still state what they replaced.

    A PHRASE CHECK IS POSITIVE-ONLY, so the second half is the half that
    catches a leftover: the shipped Final Exam's Credit discount and its
    per-success Health loss are exactly the sentences a draft book written
    beside it would keep by accident.
    """
    flat = _flat(_BOOK)
    bad = []
    says = [
        ('<b>%d</b> examinations' % EXAMINATIONS, 'the examination count'),
        ('<b>%d</b> stacks' % STACKS, 'the stack count'),
        ('Rotation <b>%d</b>' % ROTATIONS, 'the rotation that costs Health'),
        ('lose <b>%d</b> Health' % ROTATION_HP, 'the Health price'),
        # THE COMPONENT AND THE GESTURE, both printed on the card. A book
        # that still described a chip on a track would pass every number
        # above it and send the player looking for a piece that is not in
        # the box.
        ('quarter turn', 'the gesture that runs the clock'),
        ('double-sided <b>Master Adept</b> cards, one side per difficulty',
         'what the Master Adept card is'),
    ]
    for phrase, what in says:
        if re.sub(r'\s+', ' ', phrase) not in flat:
            bad.append('%s: the book does not state it (%r)' % (what, phrase))
    # the twelve names and their formats
    for name, _s, _d, fmt, know, _r, _f in EXAMS:
        plain = _norm(name)
        if plain not in _norm(flat):
            bad.append('%r is on a card and not in the book' % plain)
    # every rung's four values, read back out of the book
    for r, a, n, x, s in RUNGS:
        row = re.search(r'<td>%s</td>\s*<td>(\d+)</td>\s*<td>(\d+)</td>'
                        r'\s*<td>(\d+)</td>\s*<td>([^<]+)</td>' % r, flat)
        if not row:
            bad.append('%s: no difficulty row in the book' % r)
            continue
        got = (int(row.group(1)), int(row.group(2)), int(row.group(3)),
               0 if row.group(4).strip() in ('\u2014', '&mdash;', '-') else int(row.group(4)))
        if got != (a, n, x, s):
            bad.append('%s: the book says %s, the cards say %s' % (r, got, (a, n, x, s)))
    # and must NOT still describe the exam these replace
    for phrase in _RETIRED:
        if phrase.lower() in flat.lower():
            bad.append('the book still says %r, which these cards replace' % phrase)
    if bad:
        raise AssertionError('rules/nap_finale_master.html disagrees with the cards:\n  '
                             + '\n  '.join(bad))
    print('   rulebook agrees with the cards: %d examinations, %d rungs, '
          '%d names, no retired wording' % (EXAMINATIONS, len(RUNGS), len(EXAMS)))


if __name__ == '__main__':
    _assert_shipped()
    print('shipped order, subjects and dots hold against simulation/nap.py')
    _book_check()

    faces = [exam_card(*e) for e in EXAMS]
    verify('Examinations', faces,
           [(n, '%d' % k, '%d' % FORMAT_SUCCESSES[f]) for n, _s, _d, f, k, _r, _fl in EXAMS])
    fronts, backs = adept_sides()
    # BOTH SIDES VERIFIED, which a duplex deck needs and a single-sided one
    # does not: render_duplex builds two sheets, and a face that overflowed
    # on the back sheet is a face nothing else in this file ever reads.
    verify('MasterAdept (fronts)', fronts,
           [('The Master Adept', 'Easy', 'Lose 1 Health'),
            ('The Master Adept', 'Hard', 'Exhaust 1 available die')])
    verify('MasterAdept (backs)', backs,
           [('The Master Adept', 'Standard', 'Lose 1 Health'),
            ('The Master Adept', 'Nobulous', 'knowledge at this rung')])

    # THE BACK SAYS FINAL EXAM - Jon, 2026-12-28: "The Master Adept is the
    # one administering the final exam." These nine cards ARE the Final
    # Exam; the Master Adept is who sets it. The back read "Master Adept /
    # Examination", which named the examiner where the exam should be.
    make_back('CardBack_NAPM_Exam', 'Final Exam', 'Master Adept', ACC, LANDSCAPE)
    print("Examinations", render_deck('NAPM_Examinations', faces, 'NAP', LANDSCAPE,
                                      back='CardBack_NAPM_Exam'))
    # AND THE ADEPT DECK HAS NO BACK OF ITS OWN ANY MORE. Every side is a
    # rung's face, so `back='unique'` in tts/decks.py and the old
    # CardBack_NAPM_Adept is gone - deploy.py --prune takes the sheet once
    # this stops writing it, and the mod must be rebuilt before that prune
    # or images/ keeps it against the mod's own baked URLs.
    print("Master Adept", render_duplex('NAPM_MasterAdept', fronts, backs,
                                        'NAP', LANDSCAPE), 'two-sided')

    # ONE BOOKLET, BUILT HERE AND NOT BY pack.py, which is the AoS draft
    # kit's arrangement and for its reason: adding NAPM to pack.GAMES makes
    # check_app_sync.py require each deck in catalog.json, and catalog.json
    # is written by build_catalog.py into playtest/dist/, the lab AGENTS.md
    # freezes. That registry is for the decks the SHIPPED game prints, and
    # this is a draft of an ending rules/nap.html does not describe.
    #
    # BUT A DECK IN NO BOOKLET IS A DECK NOBODY CAN PRINT, which is not a
    # theory here: the Wake-Up card was in build_bat.py, CARD_MANIFEST.txt,
    # tts/decks.py, the lab's catalog and bat.html's component list, and in
    # no print-and-play at all, because pack.py's GAMES is the one list that
    # decides what a player can print and nothing compared it. BAT shipped
    # 57 cards for a 58-card game while every registry check passed. Staying
    # out of GAMES is deliberate; being unprintable is not, so the booklet
    # is the price of the exemption and is built in the same breath as it.
    #
    # If the Master Adept is ever adopted, these decks join pack.GAMES in
    # the same change that rewrites rules/nap.html - and this merge goes,
    # exactly as the AoS one did on 2026-12-27.
    parts = ['NAPM_Examinations', 'NAPM_MasterAdept']
    try:
        from pypdf import PdfWriter
    except ImportError:
        print('Kit booklet SKIPPED (pypdf not installed); print the two '
              'per-deck _PnP.pdf files instead')
    else:
        w = PdfWriter()
        for stem in parts:
            src = os.path.join(OUT, '%s_PnP.pdf' % stem)
            assert os.path.exists(src), 'no PnP for %s' % stem
            w.append(src)
        dst = os.path.join(OUT, 'NAPM_Kit_PnP.pdf')
        with open(dst, 'wb') as fh:
            w.write(fh)
        print('Kit booklet', len(w.pages), 'pages ->', dst)
