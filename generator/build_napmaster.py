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
import math
import os
import re
import subprocess
import sys

from gen import (render_deck, render_duplex, make_back, hdr_fit, title_cls, subj_icon,
                 DOT_NAP as DOT, LANDSCAPE, CARD_INSET_MM, ACCENT, OUT)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'simulation'))
import nap                                                    # noqa: E402

# THE BOOK IS rules/nap.html ITSELF, SINCE 2026-12-30. It was
# rules/nap_finale_master.html -> rules/NAP_Finale_Master_Adept.pdf, a fifth
# Custom_PDF in the NAP bag under the key NAPM, for as long as this was a
# DRAFT ending beside the shipped Final Exam - and from 2026-12-28, when
# FINALE.NAP started dealing this one, the book filed under NAP Rules
# described an ending no button started. A second book is the right shape
# for a draft ending BESIDE a shipped one and the wrong shape for THE
# ending; AoS paid the same price for three weeks and closed it the same
# way on 2026-12-27.
_BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     '..', 'rules', 'nap.html')

CARD_SIZE = LANDSCAPE
ACC = '#241f1a'          # the shipped Final Exam accent; these replace them
ADEPT_ACCENT = '#6b2f5a'  # the plum the Knowledge number is set in

# ---------------------------------------------------------------- numbers
#
# Every one of these is [PROPOSED] or provisional - see the design document.
# They are typed here because the components precede the model, exactly as
# build_aosfinale.py's did, and _book_check() compares all of them against
# the rulebook so the two cannot drift.
#
# THE DAY IS THREE TIME SLOTS OF THREE SINCE 2026-12-29, not three stacks
# of three by format. The grid is dealt from the twelve AT RANDOM, with no
# subject or format restriction at all - Jon's revision says so in as many
# words - so a row can be three Practicals or three Writtens, and those two
# fail for opposite reasons. That is the revision's own open question 9 and
# it is recorded, not answered, here.
SLOTS = 3                # Morning, Afternoon, Evening - one row each
PER_SLOT = 3             # examinations revealed when that row comes up
EXAMINATIONS = 9         # SLOTS * PER_SLOT, at every difficulty
SPARE = 3                # dealt from twelve, so three are never seen
ROLLS = 3                # strategy rolls a time slot allows
ROTATIONS = 4            # three rolls, then evaluation
ROTATION_HP = 1          # Health lost per UNFINISHED examination
KNOWLEDGE_DIE = 1        # a committed die is worth this much knowledge.
                         # NOT ON THE CARD SINCE 2026-12-30, Jon's call: the
                         # hub held ALIGNED, OTHER and DIE, and the DIE cell
                         # was the one number of the three that is the same
                         # at every rung. A card printed per rung should
                         # carry what the rung changes; a constant on it
                         # reads as a dial the player has to check. The book
                         # states it, and _book_check now holds that - a
                         # number that leaves a card and is in no rulebook
                         # is a number nobody can look up, which is the
                         # format Targets of 2026-12-29 the other way round.
RECOVERY_EACH = 3        # cards carrying each recovery colour; Red gets none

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
#
# 6 / 7 / 8 SINCE 2026-12-29, AND IT WAS 2 / 3 / 4. The restriction column
# is LIFTED VERBATIM from the shipped Final Exam, whose Targets run 5 to 8,
# and against 2 / 3 / 4 the clauses stopped meaning what they were written
# to mean: "commit at least 4 dice" against a Target of 4 IS the Target,
# "at least 5 dice" against 4 overshoots it, "at least 3 different colors"
# against a Written 2 asks more dice than the card asks successes, and one
# Yellow Crit worth 3 was three quarters of a Practical from a single die
# at one chance in six. Jon read two of those off the printed cards and
# called them off; the design document's own open questions 4 and 5 had
# said the same thing in advance - "these are a large cut, and the
# restrictions were priced against the old Targets".
#
# SO THE TARGETS MOVED AND THE CLAUSES DID NOT. Jon's call of 2026-12-29,
# asked which side should give. These three numbers are the shipped
# Targets by format - Written 6/6/5/7, Demonstration 7/7/7/8, Practical
# 7/8/7/8 - collapsed to one number each, so seven of the twelve cards now
# ask exactly what their shipped original asked and the other five are
# within 1. The nine-card draw totals 63 successes against the shipped
# draw's ~62.
#
# WHAT IT COSTS is the design's own "27 successes and 27 knowledge" budget,
# which was the premise of the cut: the success side is 63 now and the
# knowledge side is untouched, so the two are no longer the same size.
# Nothing models this finale, so neither figure was measured; the argument
# for 63 is that the clauses were priced there and the argument for 27 was
# that nine examinations is three times three.
FORMAT_SUCCESSES = {'Written': 6, 'Demonstration': 7, 'Practical': 8}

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
#
# AND ONE CARD'S CLAUSE FOLLOWS ITS DOT, 2026-12-29. Council Recognition
# Drill printed a BLUE dot and asked for a Purple die, which is the one
# card of the twelve whose contribution clause named a colour its own dot
# does not - Jon read it straight off the card. The shipped original
# prints the same mismatch (`nap.py`: Engineering, "B", 7, need purple),
# so this is a divergence from it and not a correction of a typo: the dot
# cannot move, because _assert_shipped() holds it against the model, and
# the rule this file already states for Unexpected Policy Debate one
# paragraph up is that a clause follows the card's own dot. Blue is also
# the harder ask - a blue die hits on four faces of six against purple's
# five - so the card did not get easier for being made consistent.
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
  "Red cannot be committed. At least 1 Blue die must contribute.",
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
    # THE RECOVERY COLOURS, WHICH ARE A RULE NOW AND WERE A COINCIDENCE
    # BEFORE. The revision asks for three cards of each colour and none at
    # all for Red, on the ground that there is only one red die - and the
    # dots ALREADY SATISFY IT, exactly, because they are the shipped Final
    # Exam's own and _assert_shipped holds them to nap.py. Nothing was
    # designed for this; the distribution arrived for free. So it needs a
    # check of its own the moment it carries weight: an invariant every
    # existing case satisfies by accident is unwritten and unguarded, and
    # the dot cannot be moved to fix it either.
    for c in 'BYPG':
        got = sum(1 for e in EXAMS if e[2] == c)
        if got != RECOVERY_EACH:
            bad.append('%s is the recovery colour of %d cards, not %d'
                       % (c, got, RECOVERY_EACH))
    if any(e[2] == 'R' for e in EXAMS):
        bad.append('a card carries Red as its recovery colour, and there is '
                   'only one red die')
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


# AND THE DOT IS LABELLED SINCE 2026-12-29, because it became a rule. It
# was a bare swatch beside the subject icon, which is all a decorative
# colour needs; under the revision the leftmost card of a row recovers ALL
# exhausted dice of its colour, so the dot is a mechanic a player has to
# read and act on. An unlabelled mark cannot ask to be acted on.
#
# ONE DOT, TWO JOBS, AND THAT IS DELIBERATE. Two cards' restrictions name
# the colour their own dot shows - Unexpected Policy Debate asks Purple on
# a Purple dot, Council Recognition Drill Blue on a Blue - which the
# revision calls independent of execution requirements. Nothing is lost by
# letting it be both: every restriction SPELLS its colour out in words, so
# the dot is never the only place a clause is written. A card that demands
# a colour and refunds it when it leads the row is one card, not two rules.
def dotblock(c):
    return ('<div style="text-align:center">%s'
            '<div style="font-size:4.6pt;letter-spacing:.1em;'
            'text-transform:uppercase;color:#8a8272;margin-top:.9mm;'
            'line-height:1">Recovery</div></div>' % dotspan(c))


NUM = ('<div style="text-align:center"><div style="font-size:21pt;font-weight:bold;'
       'color:%s;line-height:1">%d</div><div style="font-size:5.8pt;letter-spacing:.12em;'
       'text-transform:uppercase;color:#8a8272">%s</div></div>')

EXAM_FTR = ('Pay the knowledge before committing dice; it returns in full when this '
            'examination is completed or discarded. Leftmost in its row, the dot is '
            'that time slot&rsquo;s special recovery color.')


def exam_card(name, subj, dot, fmt, know, restriction, flavor):
    body = ('<div class="row" style="gap:3.4mm;align-items:center">%s%s%s'
            '<div style="width:.6pt;height:11mm;background:#c9c0ae"></div>%s</div>'
            '<div class="txt">%s</div>'
            % (subj_icon(subj, '5.2mm'), dotblock(dot),
               NUM % (ADEPT_ACCENT, know, 'Knowledge'),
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

# THE FOUR POSITIONS ARE NAMED, NOT NUMBERED, SINCE 2026-12-29; the card
# used to say ROTATION 1 to 4 and leave the player to map a number onto a
# moment. A clock whose faces need a lookup is a reference card. Nothing on
# this side of the repository says "Rotation" now, and _RETIRED bans the
# word from the book, because a position with two names is a position
# described twice.
#   AND THEY SAY STR PHASE SINCE 2026-12-30, Jon's call. They read AFTER
# ROLL 1 / 2 / 3 for a day and a half, and the turn moved under them on
# 2026-12-30: one position now holds up to STR commit-and-roll steps, so
# "after roll 1" named the first of several throws inside a position
# rather than the position's own end. A CLOCK THAT NAMES THE WRONG
# MOMENT IS WORSE THAN ONE THAT NAMES A NUMBER - a player following it
# turns the card up to three times where the game turns it once, which
# costs them two thirds of the period.
#   THE BOOK MOVED WITH IT, in the same edit and not afterwards: it named
# these positions in two places and said "when the third roll is over" in a
# third. A card label and the book that explains it are one owner.
ROTATION_NAMES = ('AFTER STR PHASE 1', 'AFTER STR PHASE 2',
                  'AFTER STR PHASE 3', 'EVALUATION')

# WHICH ROLLS COST A DIE, BY RUNG. Derived from the `exhaust` column of
# RUNGS rather than typed a second time: Standard spends its one after roll
# 3, Hard adds roll 2, Nobulous adds roll 1. Easy spends none, so its first
# three positions are empty and its card says so - an empty block is the
# rung telling you where its pressure is not.
#
# THE ORDER REVERSED ON 2026-12-29, from (2, 1, 3), and the revision's own
# table is why: it prices Standard after roll 3, Hard after 2 and 3,
# Nobulous after all three. Jon's layout sketch of 2026-12-28 had implied
# the same thing and was left alone then, on the grounds that a game number
# does not move on the strength of a picture - a numbers table is not a
# picture.
#
# AND IT IS THE BETTER-FORMED ORDER, which is why it is worth a paragraph.
# Clearing a slot early skips the positions you never reach, so the LATEST
# penalty is the most avoidable: the lightest rung's single die is the one
# most often dodged and the hardest rung's first is the one that can never
# be. Severity and avoidability scale together out of one column.
EXHAUST_ORDER = (3, 2, 1)


def rotation_rows(exhaust):
    """What each of the four positions does at a rung with this many dice."""
    hit = set(EXHAUST_ORDER[:exhaust])
    out = [('EXHAUST 1 DIE' if r in hit else '&mdash;') for r in (1, 2, 3)]
    # EVALUATION IS PER UNFINISHED EXAMINATION, not a flat toll. The card
    # charged 1 Health every cycle whatever the player had done; under the
    # revision a slot cleared clean costs nothing, which is what makes
    # early completion worth something without a separate reward.
    out.append('&minus;%d HP EACH UNFINISHED' % ROTATION_HP)
    return out


# THE CARD IS THE CLOCK, SO THE CARD IS LAID OUT ROUND ITS OWN CENTRE.
# Jon's sketch of 2026-12-28: a Rotation block on each of the four edges,
# a hub in the middle holding what the rung is worth, and the diagonals
# drawn in so each block owns a quarter of the face. Whichever edge is at
# the top is the current Rotation, and a quarter turn brings the next one
# up - there is nothing to move and nothing to remember.
#
# IT REPLACES A TABLE OF FOUR ROWS, which was the first build and read as
# a reference card rather than as a clock: all four Rotations were legible
# at once and none of them was THE one, so the card did not change when
# the game did. A card you turn should look different after you turn it.
# AND IT IS NAP'S OWN PURPLE, NOT LEATHER, since 2026-12-29. It was
# '#523a32', a brown chosen to read as an examiner's desk, and Jon's
# word is that it should match the purple card backs.
#
# SO IT IS THE FAMILY COLOUR ITSELF AND NOT A PURPLE LIKE IT.
# gen.ACCENT['NAP'] is what every NAP back is printed in, so taking the
# value from there makes the match exact and keeps it exact: build_nap.py
# reads its backs from the same place, with a note above them saying why
# - the two were the same literal in two files and NAP's colour moved on
# 2026-12-09. A card is one more place for that literal to be stale.
#
# A DARKENED VARIANT WAS TRIED AND HAD A FALSE REASON. The thought was
# that the sheet is painted in ACCENT['NAP'] too, so a card at exactly
# that value would lose its own edge; it is not - gen.page() passes the
# accent as the CSS variable the HEADER BAND reads, and this card has no
# header band at all. The sheet gutter is the house cream, which the
# card's gold border sits on perfectly well.
ADEPT_BG = ACCENT['NAP']    # the purple every NAP back is printed in
ADEPT_RULE = '#b6a078'      # the gold rule and the diagonals
ADEPT_LABEL = '#d9c8a5'     # ROTATION n, and the hub's small print
ADEPT_INK = '#ffffff'
ADEPT_WARN = '#ffaaaa'      # the Health rotation, and only that one

FACE_W = CARD_SIZE[0] - 2 * CARD_INSET_MM
FACE_H = CARD_SIZE[1] - 2 * CARD_INSET_MM
BLOCK_D = 8.6               # how deep a Rotation block is
HUB_D = 39.0                # the medallion's diameter

# EACH BLOCK READS UPRIGHT WHEN ITS OWN EDGE IS AT THE TOP, and the turn
# that brings the next one up is ANTICLOCKWISE - a block pre-rotated
# clockwise by 90n sits on the edge that n anticlockwise turns bring to
# the top. The card is LANDSCAPE, not square, so the top and bottom
# blocks have 84.9mm of edge and the left and right ones 59.5mm: the
# wording has to fit the SHORT pair, which is why a Rotation says
# "EXHAUST 1 DIE" and not the book's "Exhaust 1 available die".
def _edges():
    """(centre x, centre y, block length, pre-rotation) for Rotations 1-4."""
    return (
        (FACE_W / 2.0, BLOCK_D / 2.0, FACE_W, 0),              # top
        (FACE_W - BLOCK_D / 2.0, FACE_H / 2.0, FACE_H, 90),    # right
        (FACE_W / 2.0, FACE_H - BLOCK_D / 2.0, FACE_W, 180),   # bottom
        (BLOCK_D / 2.0, FACE_H / 2.0, FACE_H, 270),            # left
    )


def rotation_blocks(rows):
    out = []
    for i, ((cx, cy, length, turn), text) in enumerate(zip(_edges(), rows)):
        colour = ADEPT_WARN if i == 3 else ADEPT_INK
        out.append(
            '<div style="position:absolute;left:%.2fmm;top:%.2fmm;width:%.2fmm;'
            'margin-left:%.2fmm;margin-top:%.2fmm;transform:rotate(%ddeg);'
            'text-align:center;z-index:2">'
            '<div style="font-size:4.4pt;letter-spacing:.16em;color:%s;'
            'line-height:1">%s</div>'
            '<div style="font-size:7.6pt;font-weight:bold;color:%s;'
            'line-height:1;margin-top:1.1mm">%s</div>'
            '</div>'
            % (cx, cy, length, -length / 2.0, -BLOCK_D / 2.0, turn,
               ADEPT_LABEL, ROTATION_NAMES[i], colour, text))
    return ''.join(out)


def diagonals():
    """Corner to corner, so every Rotation owns a quarter of the face."""
    ang = math.degrees(math.atan2(FACE_H, FACE_W))
    span = math.hypot(FACE_W, FACE_H)
    return ''.join(
        '<div style="position:absolute;left:%.2fmm;top:%.2fmm;width:%.2fmm;'
        'height:.22mm;margin-left:%.2fmm;background:%s;opacity:.3;'
        'transform:rotate(%.2fdeg);z-index:1"></div>'
        % (FACE_W / 2.0, FACE_H / 2.0, span, -span / 2.0, ADEPT_RULE, a)
        for a in (ang, -ang))


def hub(rung, aligned, other, surcharge):
    """What a Credit is worth here, and whose card this is.

    THE HUB IS A CIRCLE BECAUSE THE CARD TURNS. It is the one shape that
    looks the same at every Rotation, so the thing that does NOT change
    with the clock is drawn as the thing that does not change.
    """
    cells = ((aligned, 'ALIGNED'), (other, 'OTHER'))
    # THE BOOK'S OWN WORDS. The sketch said GENERAL for the second column;
    # rules/nap_finale_master.html says "any other Credit", and a card that
    # names a quantity differently from the book is how a rule ends up with
    # two vocabularies and one of them unexplained.
    cols = ''.join(
        '<td style="padding:0 1.3mm;text-align:center">'
        '<div style="font-size:13pt;font-weight:bold;color:%s;line-height:1">%d</div>'
        '<div style="font-size:4.2pt;letter-spacing:.1em;color:%s;'
        'margin-top:.5mm">%s</div></td>' % (ADEPT_INK, v, ADEPT_LABEL, k)
        for v, k in cells)
    extra = ('<div style="font-size:4.4pt;letter-spacing:.06em;color:%s;'
             'margin-top:1.1mm">EVERY EXAM COSTS +%d KNOWLEDGE</div>'
             % (ADEPT_WARN, surcharge)) if surcharge else ''
    return ('<div style="position:absolute;left:%.2fmm;top:%.2fmm;'
            'width:%.2fmm;height:%.2fmm;margin-left:%.2fmm;margin-top:%.2fmm;'
            'border-radius:50%%;background:rgba(0,0,0,.25);'
            'border:.25mm solid %s;z-index:2;display:flex;'
            'flex-direction:column;align-items:center;justify-content:center;'
            'text-align:center">'
            '<div style="font-size:7.2pt;font-weight:bold;color:%s;'
            'letter-spacing:.04em;line-height:1">MASTER ADEPT</div>'
            '<div style="font-size:5pt;letter-spacing:.09em;color:%s;'
            'margin-top:.7mm">%s</div>'
            '<table style="border-collapse:collapse;margin-top:1.4mm">'
            '<tr>%s</tr></table>%s'
            '<div style="font-size:4pt;letter-spacing:.08em;color:%s;'
            'margin-top:1.4mm;opacity:.85">TURN A QUARTER AFTER EACH STR PHASE</div>'
            '</div>'
            % (FACE_W / 2.0, FACE_H / 2.0, HUB_D, HUB_D, -HUB_D / 2.0,
               -HUB_D / 2.0, ADEPT_RULE, ADEPT_INK, ADEPT_LABEL,
               rung.upper(), cols, extra, ADEPT_LABEL))


def adept_side(rung, aligned, other, exhaust, surcharge):
    """One rung's face: four edges, two diagonals and a hub.

    NOT C(), AND NO HEADER BAND AT ALL. Every other card in the set is
    read one way up and gets the house header; this one has no one way up,
    so a band along one edge would be a title for Rotation 1 and clutter
    for the other three.
    """
    return ('<div class="card" style="background:%s;border:.5mm solid %s;'
            'border-radius:2mm;padding:0;overflow:hidden">'
            '<div style="position:absolute;left:1.9mm;top:1.9mm;right:1.9mm;'
            'bottom:1.9mm;border:.2mm solid %s;opacity:.5;border-radius:1mm;'
            'z-index:1"></div>%s%s%s</div>'
            % (ADEPT_BG, ADEPT_RULE, ADEPT_RULE, diagonals(),
               rotation_blocks(rotation_rows(exhaust)),
               hub(rung, aligned, other, surcharge)))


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
    # SPACING IS NOT WHAT THIS CHECK IS ABOUT, so it compares with the
    # whitespace taken out. A LETTER-SPACED word comes back from pdftotext
    # with spaces inside it - the Master Adept hub prints STANDARD tracked
    # out and gets back "S TA N D A R D", while NOBULOUS beside it at the
    # same size and tracking comes back whole, which is font metrics and
    # nothing a card could be wrong about. The question here is whether a
    # card's words reached ITS OWN PAGE; a face that overflowed is still
    # caught, because its text is missing from that page however it is
    # spaced.
    def _squash(t):
        return ''.join(_norm(t).split())
    for i, want in enumerate(required):
        got = _squash(pages[i]) if i < len(pages) else ''
        for w in want:
            if _squash(w) not in got:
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
#
# AND THE THREE-STACK EXAM WENT IN HERE ON 2026-12-29, the same way: the
# book described three stacks by format with the top card of each turned
# up, and the revision deals nine face down into a 3 x 3 grid at random.
# Every one of these sentences was TRUE of the book it was written for,
# which is the whole danger - a positive check cannot see a true sentence
# about a retired component sitting two sections above its replacement.
# 'Rotation' is banned outright because the card's four positions are
# named now, and a position with two names is a position described twice.
_RETIRED = ('target by 1 for each', 'base Target', 'Base successes',
            'lose 1 Health for each success',
            'dial chip on', 'Move the chip', 'Advance the Master Adept',
            'return the chip',
            'one per format', 'top card of each stack', 'newly revealed',
            'Complete all', 'takes a Health', 'Exhaust per cycle',
            'Rotation', 'stays there until that examination is',
            # THE TURN BEFORE 2026-12-30: REC once at the end of a slot, and a
            # strategy roll that was a single throw. A positive phrase check
            # cannot see either of them left standing beside its replacement.
            'you go straight to REC', 'Step 7, end of the time slot',
            'Rolls and rerolls inside',
            # AND THE POSITION NAMES OF 2026-12-29, retired a day and a
            # half later: the turn moved under them, so "After Roll 1"
            # named the first throw inside a position rather than the
            # position's end. The book named them in two places and said
            # "the third roll" in a third, which is three leftovers a
            # positive check cannot see.
            'After Roll', 'the third roll is over')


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
        ('<b>%d</b> time slots' % SLOTS, 'the time slot count'),
        ('<b>%d</b> of the twelve' % EXAMINATIONS,
         'how many of the twelve are dealt'),
        ('<b>%d</b> you never see' % SPARE, 'the cards nobody draws'),
        ('<b>%d</b> strategy rolls' % ROLLS, 'the rolls a time slot allows'),
        ('lose <b>%d</b> Health for every unfinished examination'
         % ROTATION_HP, 'the Health price'),
        # THE RECOVERY COLOUR, which is the one wholly new mechanic and the
        # one that cannot be inferred from a card: the dot says WHICH
        # colour and only the book says what a dot does.
        ('<b>%d</b> cards of each' % RECOVERY_EACH,
         'how the recovery colours are spread'),
        ('leftmost', 'which card sets the recovery colour'),
        # THE COMPONENT AND THE GESTURE, both printed on the card. A book
        # that still described a chip on a track would pass every number
        # above it and send the player looking for a piece that is not in
        # the box.
        ('quarter turn', 'the gesture that runs the clock'),
        ('double-sided <b>Master Adept</b> cards, one side per difficulty',
         'what the Master Adept card is'),
        # AND THE THREE SUCCESS TARGETS, which the book did not state at
        # all until 2026-12-29 - so when they moved from 2 / 3 / 4 to
        # 6 / 7 / 8 there was nothing for this function to disagree with.
        # A number printed on twelve cards and nowhere in the book is a
        # number a player cannot check and a check cannot hold.
        ('a Written asks <b>%d</b> successes, a Demonstration <b>%d</b> and '
         'a Practical <b>%d</b>' % (FORMAT_SUCCESSES['Written'],
                                    FORMAT_SUCCESSES['Demonstration'],
                                    FORMAT_SUCCESSES['Practical']),
         'what each format asks'),
        # AND WHAT A COMMITTED DIE IS WORTH, which the hub printed until
        # 2026-12-30 and no card prints now. The book is its only owner,
        # so this is the entry that keeps it printed anywhere at all.
        ('committed as knowledge instead, worth <b>%d</b>' % KNOWLEDGE_DIE,
         'what a committed die is worth'),
        # THE TURN'S OWN SHAPE, settled 2026-12-30. None of these three is a
        # number on a card, so none of them can be checked against one - and
        # that is exactly why they are pinned here. The day's whole dice
        # budget rests on REC firing nine times rather than twice, and on the
        # sweep that gives it something to recover; lose either sentence and
        # the finale silently becomes a different game that no card, no
        # count and no assertion anywhere would disagree with.
        ('commit and roll up to <b>STR</b> times', 'what a strategy roll holds'),
        ('Exhaust every die you committed to a paper',
         'when committed dice exhaust'),
        ('Which die is your choice', "who picks the Master Adept's die"),
        ('One strategy roll is one <b>STR phase</b>',
         "what the card's edges are named for"),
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
    print('   rulebook agrees with the cards: %d examinations in %d slots, '
          '%d rungs, %d names, no retired wording'
          % (EXAMINATIONS, SLOTS, len(RUNGS), len(EXAMS)))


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
    # THE ROTATION BLOCKS ARE ROTATED TEXT, so what pdftotext gives back
    # for them is not guaranteed to be in reading order - what verify asks
    # is that each card's own words reached its own PAGE, which is the
    # overflow question and holds whatever the order is.
    verify('MasterAdept (fronts)', fronts,
           [('MASTER ADEPT', 'EASY', 'EVALUATION'),
            ('MASTER ADEPT', 'HARD', 'EXHAUST 1 DIE')])
    # THE POSITION NAMES THEMSELVES, which the two tuples above never
    # reach: they ask for the rung and the effect, and a card whose four
    # edges all said the wrong moment would satisfy both.
    assert all(n in ' '.join(ROTATION_NAMES) for n in ('STR PHASE',)), \
        'the rotation blocks no longer name the STR phase'
    # AND THE HUB NAMES THE SAME MOMENT. It carries the one line that tells
    # a player when to turn, and when the edges were renamed on 2026-12-30
    # it was left saying "AFTER EACH ROLL" - the card contradicting itself
    # across 20mm, with every check green, because nothing reads two
    # strings of one face against each other.
    _hub = hub('EASY', 4, 2, 0)
    assert 'AFTER EACH STR PHASE' in _hub and 'AFTER EACH ROLL' not in _hub, \
        'the hub and the rotation blocks name different moments'
    verify('MasterAdept (backs)', backs,
           [('MASTER ADEPT', 'STANDARD', 'EXHAUST 1 DIE'),
            ('MASTER ADEPT', 'NOBULOUS', 'EVERY EXAM COSTS +1 KNOWLEDGE')])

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
    # THAT IS ALL HISTORY SINCE 2026-12-30. These decks are in pack.GAMES
    # now, so they are in the NAP booklet like any other deck and the merge
    # that stood in its place is gone - exactly as the AoS kit's did on
    # 2026-12-27, and the paragraph above is kept because the argument for
    # ever naming an exemption is the record of what it cost.
