"""FINAL EXAMINATION DAY - the first model of the ending NAP actually plays.

`rules/nap.html` has described the Master Adept's day since 2026-12-30 and
the table has dealt it since 2026-12-28. Until this file nothing modelled it,
which is why AGENTS.md says of every NAP figure in the repository that it was
measured through the shipped Final Exam - the one the book stopped
describing. So the NAP ladder peg.LADDERS publishes is not this game's
ladder, and nothing here should be read as confirming or refuting it: it is a
FIRST measurement of a different ending, against the same peg.

AND IT DOES NOT TYPE THAT LADDER EITHER. check_app_sync.py refuses any
simulation/*.py but peg.py carrying all four of a published ladder's figures
on one line, and quoting the ending this file REPLACES is as stale-able as
quoting the peg. Read both out of peg.py; simulation/napm.txt is where the
comparison is written down, dated.

WHY IT IS A FILE AND NOT A DIAL, which is `aosatt.py`'s argument over again.
`simulation/nap.py` carries the shipped Final Exam and cannot represent this
one:

    - THREE PAPERS AT ONCE, not one. The shipped exam sits three exams in
      sequence, each against a Target reduced by Credits; here a row of three
      is prepared together, out of one pool, and successes sit on cards.
    - CREDITS BUY THE DOOR, not a discount. `nap.py` does
      `target = max(1, base - self.credits[subject])`; here the Target is the
      format's - 6 / 7 / 8 - and a Credit pays KNOWLEDGE, which is a toll on
      attempting the paper at all.
    - STR IS COMMITMENTS, not a reroll. `nap.py` reads STR 2 as one roll plus
      a reroll of the misses. The book prints "you may commit and roll up to
      STR times", so a phase is two throws of different dice and never a
      second chance at the same ones.
    - DICE EXHAUST AND REC FIRES NINE TIMES. The shipped exam recovers at the
      end of each exam; here the sweep-then-REC pair closes every one of the
      nine strategy rolls, and the Master Adept's turn takes an available die
      at the harder rungs.
    - THE LOSS CONDITION IS HEALTH ALONE, 1 per forfeit and 1 per unfinished
      paper at Evaluation, against the shipped exam's per-success shortfall.

HOW IT REUSES THE APPRENTICESHIP, WHICH IS THE POINT. The apprenticeship is
UNCHANGED - it is the phase every published NAP figure's construction half was
measured through - so this file must not re-implement it. `Game` subclasses
`nap.Game` and overrides ONE method, `final_exam()`, which `play()` calls at
the boundary. `nap.py` needed no dial for that: the call was already
polymorphic. `check()` proves construction is untouched by running both
classes on identical seeds and asserting the same Credits, Health and dice
arrive at the boundary.

AND IT REUSES THE CLAUSES, which matters more. The twelve examinations carry
the shipped Final Exam's restrictions VERBATIM - AGENTS.md's "a clause
carries its target" - so their semantics have ONE owner, `nap.exam_commit`,
`nap.exam_need_met` and `nap.crit_worth`, read live. Two of the twelve
diverge and only two; CLAUSE_OVERRIDE below names them with the reason.

WHAT CARRIES OVER, and the book is blunt about it: "Your Health, STR, REC,
dice and every Credit you earned carry into the day exactly as they stand.
Nothing is topped up and nothing is taken away." So there is no Health floor
here - AoS's attrition finale raises Health to 3 at its boundary and this one
does not - and a game that arrives at 1 Health sits the day at 1 Health.

THREE THINGS THE BOOK DOES NOT SAY, each a dial defaulting to the book as
WRITTEN rather than to the reading that flatters it:

    NAPM_PREP_FREE    the shipped exam's free Preparation die. The Master
                      Adept's step 1 says only "Recover 1 further exhausted
                      die per Credit above your goal", so this is 0.
    NAPM_PREP_QUEUED  the apprenticeship's queued Special Recovery. The
                      chapter never resolves it, so False.
    NAPM_EARLY_TURN   whether the Master Adept still turns on the strategy
                      roll that finishes the row. "The slot ends at once"
                      against step 6 being a step of its own; False.

EVERY NUMBER IS TYPED, and typed FROM THE CARDS AND THE BOOK, because the
components shipped first. `generator/build_napmaster.py` is the other owner
of all of them, and `check()` compares - reading that script as SOURCE, never
importing it, since it renders at import and needs WeasyPrint.

    python napm.py check      the hook is inert; the clauses are the cards'
    python napm.py peg        the four rungs against the peg
    python napm.py shape      where the games are lost, and in which phase
    python napm.py policy     what reading the row is worth
    python napm.py dials      the open numbers, one at a time

READ `peg` AND `shape` TOGETHER, for the FINALE_ROW_GAPS reason AGENTS.md
gives: a ladder that lands while one loss condition never fires has not
landed. EVERY ARM SHARES ITS SEEDS, so differences are paired, and nothing
here places a cell.
"""
import collections
import inspect
import random
import sys
import time

import nap
import peg
from dice import EV, roll


# --------------------------------------------------------------- the cards
#
# (format, knowledge) in generator/build_napmaster.py's EXAMS order, which
# its own _assert_shipped() holds to nap.EXAMS - same order, same subject,
# same dot - so index i here is index i there and index i in the model. The
# NAMES are not repeated here: a thirteenth copy of twelve strings is a
# thirteenth thing to get wrong, and check() compares the pairs below
# against the generator by position.
CARDS = [
    ("Written", 4),         # Cranial Integrity Inspection
    ("Demonstration", 2),   # Fine Motor Assessment
    ("Practical", 3),       # Physiological Stress Test
    ("Written", 4),         # Council Etiquette Simulation
    ("Demonstration", 4),   # Identity Recall Demonstration
    ("Practical", 1),       # Final Imposter Examination
    ("Written", 5),         # Neural Response Screening
    ("Practical", 2),       # Adaptive Reasoning Trial
    ("Demonstration", 3),   # Council Recognition Drill
    ("Written", 3),         # Procedural Knowledge Review
    ("Demonstration", 3),   # Unexpected Policy Debate
    ("Practical", 2),       # Nobulous' Comprehensive Review
]

FORMAT_SUCCESSES = {"Written": 6, "Demonstration": 7, "Practical": 8}

# TWO CLAUSES ARE NOT THE SHIPPED ONES, and both divergences are deliberate:
# generator/build_napmaster.py states each in a comment above its own table.
#
#   8  Council Recognition Drill asks BLUE where the shipped card asks
#      Purple. It is the one card of the twelve whose contribution clause
#      named a colour its own dot does not - Jon read it off the card on
#      2026-12-29 - and the dot cannot move, _assert_shipped() holding it
#      against nap.py. Blue is also the harder ask: four faces of six
#      against purple's five.
#   10 Unexpected Policy Debate GAINS "At least 1 Purple die must
#      contribute". Procedure has no contribution clause in the shipped
#      twelve, so its Demonstration had nothing to demonstrate; the colour
#      follows the card's own printed dot rather than a placeholder.
#
# EXACTLY TWO, and check() asserts the set, because an override table is how
# a "verbatim" column quietly stops being verbatim.
CLAUSE_OVERRIDE = {
    8: {"no_red": True, "need": ("blue",)},
    10: {"dice": 4, "colors": 3, "need": ("purple",)},
}

# aligned Credit, other Credit, dice the turns exhaust, knowledge surcharge.
# generator/build_napmaster.py's RUNGS, and rules/nap.html's "Difficulty at
# the exam" table.
RUNGS = {
    "Easy":     (4, 2, 0, 0),
    "Standard": (3, 2, 1, 0),
    "Hard":     (2, 1, 2, 0),
    "Nobulous": (2, 1, 3, 1),
}

# WHICH turns cost a die, LATEST FIRST. Clearing a slot early skips the
# positions you never reach, so the latest penalty is the most avoidable:
# the lightest rung's single die is the one most often dodged and the
# hardest rung's first can never be.
EXHAUST_ORDER = (3, 2, 1)


# --------------------------------------------------------------- the dials

NAPM_DEALT = 9            # of the twelve; three are never seen
NAPM_PER_ROW = 3          # papers in a period's row
NAPM_PHASES = 3           # strategy rolls a slot - nine in a day
NAPM_KNOWLEDGE_DIE = 1    # knowledge an available die pays
NAPM_EVAL_HP = 1          # Health per unfinished paper at Evaluation
NAPM_FORFEIT_HP = 1       # Health a forfeit costs, at once

# The three the book does not say; see the docstring.
NAPM_PREP_FREE = 0
NAPM_PREP_QUEUED = False
NAPM_EARLY_TURN = False

# ------ the player, which is where every remaining number lives ------
#
# NAPM_POLICY is which paper a commitment pushes:
#   concentrate  the one closest to finishing. An unfinished paper costs the
#                same Health whatever progress it holds, so finishing beats
#                spreading - which is the book's own "Where the pressure
#                actually is" sidebar.
#   spread       the one furthest from finishing. The control.
#   order        row order, refusing to read the board at all. AGENTS.md's
#                "price against two policies": the gap between this and
#                `concentrate` IS what reading the row is worth.
NAPM_POLICY = "concentrate"
NAPM_POLICIES = ("concentrate", "spread", "order")

# When to give a paper up, which the book allows only while preparing:
#   triage     also when the slot plainly cannot finish the row. A forfeit
#              and an unfinished paper cost the SAME 1 Health, and a forfeit
#              hands its knowledge back, so this is arithmetic rather than
#              daring - and it is what the book teaches.
#   unpayable  only when the knowledge cannot be paid at all.
#   never      the control. Nothing is ever given up.
NAPM_FORFEIT = "triage"
NAPM_FORFEITS = ("triage", "unpayable", "never")
# A FORFEIT THAT KILLS YOU BUYS NOTHING, which is a rule about ORDER and not
# about arithmetic. Forfeiting and leaving a paper unfinished cost the same 1
# Health, and a forfeit hands its knowledge back, so forfeiting is never the
# dearer of the two - EXCEPT that it is paid NOW and Evaluation is paid at the
# end of the slot. A player who forfeits down to 0 Health never reaches the
# roll that might have finished the paper they kept. At HP_START 2 that is not
# a corner case: it is most of the day. False is the control, and it is what
# this model did for its first hour - it reported a player committing suicide
# by triage and called the result the game's.
NAPM_FORFEIT_GUARD = True
# How much of the slot's expected output triage insists on seeing before it
# commits to a row. 1.0 is "the row must look payable in successes".
NAPM_TRIAGE_FACTOR = 1.0

# Available dice held back from knowledge. Dice pay 1 knowledge each and a
# die spent on a card is a die that cannot be rolled, so a player who pays
# the row in dice arrives with nothing to throw.
NAPM_DIE_RESERVE = 6

# Which die the Master Adept's turn takes. "Which die is your choice, from
# any you have available."
# THE DAY'S OWN RECOVERY. None is "whatever the apprenticeship left", which
# is nap.REC_START printed on all six Apprentice cards. A number here is a
# FINALE-ONLY rule, which is the shape AoS's attrition finale already has
# (ATT_REC) and the shape this one would need: changing REC_START re-ladders
# the apprenticeship, and the apprenticeship is the half every published NAP
# figure's construction was measured through.
NAPM_REC = None
# AND THE DAY'S STARTING POOL. False is the book: "Nothing is topped up and
# nothing is taken away", which at the measured 3.1 available dice means the
# day begins with a fifth of a pool. True is AoS's attrition boundary - "All
# 17 unit dice are available" - and is the other half of the only
# combination that reads like a ladder. It is a BOUNDARY rule and not a
# recovery, so it is a dial of its own: a one-off refill and a per-turn
# income are not substitutes, and measuring them apart is the only way to
# see that the refill alone is worth nothing.
NAPM_PREP_POOL = False

# ------ the SHAPE of recovery, as against its level ------
#
# WHICH DICE REC TAKES BACK. "recover exhausted dice up to your REC value,
# YOUR CHOICE OF COLORS" - and nap.recover() pops off the end of the
# exhausted pile, which is whatever order the sweep happened to append in.
# That is not a rule, it is the model declining a choice the book grants, so
# "best" is not a rules change and costs nothing to print: it is the player
# exercising what they already have.
#
# AND "any" IS THE DEFAULT, JON'S CALL OF 2026-12-31, asked directly - so
# this is settled and not merely defensible. It is nap.recover()'s own
# behaviour, so every figure here stays comparable with the shipped exam's
# published ladder - and defaulting to "best" would be TUNING THE PLAYER to
# make the day look less broken, which is the move AGENTS.md names about
# AoS's ATT_THREAT_WHEN: re-defaulting to the better arm "would have taken
# |off| from 3.94 to 2.81 without changing one card, which is clearing a
# check by tuning the player". It is worth 19 points at Standard at a live
# recovery, so this is not a small preference.
#   AND recover() IS NOT ADVERSE, which was the first guess and was wrong.
# Measured over 7,970 calls: it returns purple 31.9% against 22.7% of the
# pile and yellow 16.5% against 23.3%, mean EV 0.801 against the pile's own
# 0.778 - a slight tilt TOWARDS the strong dice, because strong dice are
# committed more often and so sit nearer the end of the pile. So it is a
# near-neutral pick and not a bad one, and the gap to "best" is the choice
# going unexercised rather than being made badly.
NAPM_REC_PICK = "any"
NAPM_REC_PICKS = ("best", "any", "worst")

# WHEN SPECIAL RECOVERY FIRES. "slot" is the book: once, at the top of a
# period, from the LEFTMOST examination's dot. "phase" fires it before every
# strategy roll instead, which is a rulebook line and not a dial.
NAPM_SPECIAL_WHEN = "slot"
NAPM_SPECIAL_WHENS = ("slot", "phase")

# WHICH COLOUR SPECIAL RECOVERY READS. "leftmost" is the card's dot, which is
# the printed rule and the reason the colour is unknown until the row turns
# over. "best" lets the player pick the colour they have most of exhausted -
# a different game, because it deletes the spread-your-exhaustion decision
# the design document argues this timing exists to create.
NAPM_SPECIAL_COLOR = "leftmost"
NAPM_SPECIAL_COLORS = ("leftmost", "best")

# A FLAT REFILL AT THE TOP OF EACH PERIOD, which the book has none of. 0 is
# printed. It is the per-SLOT carrier, between the per-phase REC and the
# once-a-day boundary, and it exists in this sweep because stock and flow
# are different things and the boundary arm already proved the stock end
# worth nothing.
NAPM_SLOT_REFILL = 0

# RECOVERY TO A FLOOR, rather than a flat count. 0 is off. A flat "recover
# 12" is most of the pool and reads as a big number; "recover until you hold
# N" says the same thing as a rule a player can follow without counting what
# they spent, and it SELF-REGULATES - a cheap roll recovers little, an
# expensive one recovers a lot - which is the shape of a rule rather than the
# shape of a dial. Measured because the flat form landed first.
NAPM_REC_FLOOR = 0

# WHAT THE SWEEP TAKES, which is the other side of recovery's budget and
# belongs in the same sweep: REC's workload is set by step 5, not by step 5's
# value. "all" is the book - "Exhaust every die you committed to a paper
# during it". The other two are rulebook lines:
#   missed      only dice that rolled a blank exhaust. A die that scored is
#               a die you answered with, and it stays.
#   unfinished  only dice on papers still in the row exhaust, so completing
#               a paper hands its dice back - which rewards the one
#               behaviour the day wants and currently cannot afford.
# BOTH ARE NARROWER THAN "all", so neither can make the day harder; what the
# sweep answers is whether either is ENOUGH, and at what shape.
NAPM_SWEEP = "all"
NAPM_SWEEPS = ("all", "missed", "unfinished")
NAPM_ADEPT_DIE = "weakest"
NAPM_ADEPT_DICE = ("weakest", "strongest")

# THE NRJ CARRYOVER. Four Tier III Devious Opportunities - Raid the Supply
# Cabinet, Helpful Test Subject, Nobulous Owes You One and Definitely
# Curriculum-Approved - print "spend it once during the Final Exam, or
# discard it during the apprenticeship to ignore one Setback's restrictions
# for the rest of the game". All four are spent inside nap.final_exam(),
# which this file's Game REPLACES WHOLESALE, so until 2027-01-01 a player
# who bought the overlay, earned a coupon and carried it past Preparation
# reached a day with no moment to spend it in.
#
# NOTHING WAS WRONG IN ANY OWNER, which is why it sat there. The cards print
# "Final Exam", the ending IS the Final Exam, check() passed, and the model
# simply had no code for them. So every tier III figure in napm.txt dated
# before today was measured with NAP's only carryover switched off - and
# that matters more here than in AoS, because this day reads 0.0% at every
# rung and the coupons are among the few things that could put slack into
# it.
#
#   spend  the four act, on the papers final_exam() would have chosen
#   none   they reach nothing, which is how a figure recorded before
#          2027-01-01 is reproduced. Not a design option.
# WHICH HALF Nobulous Owes You One BUYS. The card prints a choice - cut one
# examination's success target by 3, or pay its knowledge cost in full - so
# the model needs a policy, and a policy this repository can measure both
# ways rather than a preference compiled in.
#   "auto" asks the row: if it cannot be paid in full the coupon pays the
# knowledge, otherwise it cuts the target. That is what the card is FOR -
# it rescues a forfeit where knowledge is the binding constraint and buys
# successes where it is not - and it is the only arm that reads the board.
NAPM_OWED = "auto"
NAPM_OWED_MODES = ("auto", "target", "knowledge")
NAPM_COUPONS = "spend"
NAPM_COUPON_MODES = ("spend", "none")

_DEFAULTS = dict((k, v) for k, v in list(globals().items())
                 if k.startswith("NAPM_"))


def configure(**kw):
    """Apply an arm's dials, resetting every dial this file owns first.

    IDEMPOTENT, AND THAT IS A RULE HERE - AGENTS.md records a whole day lost
    to a configure() that was not. AND IT RESETS EVERYTHING IT OWNS, because
    aosrow.py's first version let an arm that named no dial inherit the
    previous arm's; the tell was a baseline line and an arm line agreeing to
    the decimal. There is no hook to set: nap.play() already calls
    self.final_exam(), so subclassing IS the dispatch.
    """
    mod = sys.modules[__name__]
    for k, v in _DEFAULTS.items():
        setattr(mod, k, dict(v) if isinstance(v, dict) else v)
    for k, v in kw.items():
        assert hasattr(mod, k), k
        setattr(mod, k, v)


def _d(name):
    """Read a dial live, so a sweep's setattr is seen inside a game."""
    return getattr(sys.modules[__name__], name)


def rung():
    """Which rung is set, read off nap.py rather than passed in.

    DERIVED, NEVER TYPED. A NAP rung is `nap.CREDITS_TO_LEAVE,
    nap.SETBACKS_IN_DECK = nap.LEVELS[level]` and nothing else - every NAP
    harness in this directory sets it that way - so taking a `level`
    argument here would make a second owner that could disagree with the
    apprenticeship actually being played. The four Credit goals are
    distinct, which is what makes the inversion sound; check() asserts it.
    """
    for lvl, (goal, _sb) in nap.LEVELS.items():
        if goal == nap.CREDITS_TO_LEAVE:
            return lvl
    raise AssertionError("no rung has a Credit goal of %r"
                         % nap.CREDITS_TO_LEAVE)


def knowledge_asked(rng=None):
    """What a nine-card day asks in knowledge and in successes, at a rung.

    ARITHMETIC THE BOOK DOES NOT PRINT and this file owns, the way
    aosatt.turns_before_loss() owns the row. Returns (knowledge, successes)
    for the whole deal, which is the pair the design document's own budget
    was written against.
    """
    sur = RUNGS[rung()][3]
    k = sum(c[1] + sur for c in CARDS) * _d("NAPM_DEALT") / float(len(CARDS))
    s = (sum(FORMAT_SUCCESSES[c[0]] for c in CARDS)
         * _d("NAPM_DEALT") / float(len(CARDS)))
    return k, s


# ---------------------------------------------------------------------------


class Paper(object):
    """One examination on the felt, with what has been spent on it."""
    __slots__ = ("idx", "subject", "dot", "fmt", "cost", "rule", "target",
                 "used", "values", "waived", "vouched", "credits_on",
                 "dice_on", "done")

    def __init__(self, idx):
        self.idx = idx
        self.subject, self.dot = nap.EXAMS[idx][0], nap.EXAMS[idx][1]
        self.fmt, self.cost = CARDS[idx]
        self.rule = CLAUSE_OVERRIDE.get(idx, nap.EXAMS[idx][3])
        self.target = FORMAT_SUCCESSES[self.fmt]
        self.used = []
        self.values = []
        self.waived = set()
        # Nobulous Owes You One's knowledge half. NOT `waived`, which is
        # taken and means a restriction clause the POOL cannot answer - a
        # different thing that also forgives a cost, which is exactly why
        # it gets its own name rather than a second meaning.
        self.vouched = False
        self.credits_on = collections.Counter()
        self.dice_on = []
        self.done = False

    def score(self):
        return sum(self.values)

    def need(self):
        return max(0, self.target - self.score())

    def met(self):
        """Are the CONTRIBUTE clauses answered by the dice that landed?

        Read through nap.EXAM_NEED live, so the Master Adept reads a clause
        exactly as the shipped exam does. The printed text is the same text;
        giving it a second reading here would be a second owner of twelve
        restrictions.
        """
        if nap.EXAM_NEED in ("success", "success_soft"):
            return nap.exam_need_met(self.rule, self.used, self.values,
                                     self.waived)
        return True


class Day(object):
    """The three periods, their rows, and the clock in the middle of them."""

    def __init__(self, game):
        self.g = game
        self.rung = rung()
        (self.aligned, self.other,
         self.dice_out, self.surcharge) = RUNGS[self.rung]
        self.hit = set(EXHAUST_ORDER[:self.dice_out])
        self.grid = []
        self.forfeits = 0
        self.unfinished = 0
        self.rows_cleared = 0
        self.strategy_rolls = 0
        self.adept_dice = 0
        self.knowledge_dice = 0
        self.knowledge_credits = 0
        # WHAT WAS SPENT IS NOT WHAT WAS AVAILABLE. knowledge_credits and
        # knowledge_dice have been reported by arm_shape since this file was
        # written and say the mix - about 4 Credits to half a die - while
        # saying nothing about whether a row COULD be paid. These four are
        # the constraint rather than the spend: how much a row asked, how
        # much was held, and whether Credits alone could have covered it
        # both as dealt and at perfect alignment.
        self.rows_met = 0
        self.knowledge_asked = 0
        self.credits_at_row = 0
        self.dice_at_row = 0
        self.rows_credit_cover = 0
        self.rows_aligned_cover = 0
        self.coupons = collections.Counter()   # the NRJ carryover, spent
        self.dead = None            # which step took the game
        self.dead_slot = None       # 0 Morning, 1 Afternoon, 2 Evening
        self.low_water = len(game.available)

    # -- setup ------------------------------------------------------------

    def deal(self):
        """Nine of the twelve, face down, three to a row. No sorting."""
        pool = list(range(len(CARDS)))
        self.g.rng.shuffle(pool)
        per = _d("NAPM_PER_ROW")
        dealt = pool[:_d("NAPM_DEALT")]
        self.grid = [[Paper(i) for i in dealt[r * per:(r + 1) * per]]
                     for r in range(len(dealt) // per)]

    # -- a time slot ------------------------------------------------------

    def play(self):
        self.deal()
        for n, row in enumerate(self.grid):
            if not self.slot(n, row):
                return False
        return self.g.hp > 0

    def slot(self, n, row):
        g = self.g
        before = len(row)

        # 1. Reveal, and 2. Special recovery from the LEFTMOST card's dot.
        # It happens HERE, at the top of the period, and the design document
        # argues the point: the apprenticeship's recovery is steerable only
        # because you chose the colour, and this row is DEALT, so leaving the
        # colour unknown until it arrives is what makes spreading exhaustion
        # across colours the live decision.
        self._special(row)
        if _d("NAPM_SLOT_REFILL"):
            self._rec(_d("NAPM_SLOT_REFILL"))
        self._coupons(row)

        # 3. Prepare knowledge, in full, for the whole row - or forfeit.
        gave = self.forfeits
        live = self._prepare(row)
        if g.hp <= 0:
            self.dead, self.dead_slot = "forfeit", n
            return False

        # 4-6. Up to NAPM_PHASES strategy rolls, each holding up to STR
        # commit-and-roll steps, each closed by the sweep, REC, and a turn.
        for phase in range(1, _d("NAPM_PHASES") + 1):
            if not live:
                break
            if phase > 1 and _d("NAPM_SPECIAL_WHEN") == "phase":
                self._special(live)
            self._phase(live)
            for p in [q for q in live if q.done]:
                self._release(p)
                live.remove(p)
            if not live:
                # "If the last examination in the row is completed during a
                # strategy roll, the slot ends at once." The sweep and REC
                # have run inside _phase; whether the Adept still turns is
                # NAPM_EARLY_TURN, and the book does not say.
                if _d("NAPM_EARLY_TURN"):
                    self._turn(phase)
                break
            self._turn(phase)
            self.low_water = min(self.low_water, len(g.available))

        # 7. Evaluation: 1 Health for every unfinished paper, then discard.
        if live:
            self.unfinished += len(live)
            g.hp -= _d("NAPM_EVAL_HP") * len(live)
            for p in list(live):
                self._release(p)
            if g.hp <= 0:
                self.dead, self.dead_slot = "evaluation", n
                return False
        elif self.forfeits == gave:
            # A ROW FORFEITED TO NOTHING IS NOT A ROW CLEARED. With no
            # papers left, Evaluation charges nothing and the `else` below
            # read that as a clean slot - so a player who gave up all three
            # scored the same as one who passed all three, and the figure
            # that said so was `clear`, the one thing this model reports
            # about how the day actually went.
            self.rows_cleared += 1
        # 8. Move on. Nothing follows the Adept down - the model has no use
        # for its position, only for which turns of a slot cost a die.
        return True

    # -- the NRJ carryover ------------------------------------------------

    def _coupons(self, row):
        """The two Devious Opportunities that act on a revealed paper.

        NOTHING IS REWORDED, AND THAT IS THE FINDING. The nine papers ARE
        the twelve examinations - same names, same restriction clauses, read
        through nap.EXAM_NEED - so "one exam's Target" is one paper's Target
        and "one exam's printed restriction" is one paper's rule. The unit
        moved from an exam to a paper and the cards did not have to move
        with it, which is why this is a model fix and not a reprint.

        AND THE ROW IS REVEALED TOGETHER, which is the one place this is not
        a transcription. nap.final_exam() turns its exams over one at a time
        and spends on the FIRST that qualifies, because it cannot look
        ahead; here three arrive at once, so spending on the dearest of the
        three is a choice this table actually offers - and is still blind to
        the two rows behind it.

        BEFORE KNOWLEDGE, NOT AFTER. _prepare() forfeits from the cheap end
        by printed Target, so a Target cut here can save a paper from being
        given up - and the book's own order is that the row is revealed,
        then paid for, then rolled.
        """
        g = self.g
        if _d("NAPM_COUPONS") == "none" or not g.devious_coupons:
            return
        # "Ignore one Final Exam's printed restriction." Worth it on the
        # same restrictions final_exam() spends it on - nap.ignore_worth is
        # that predicate, extracted rather than copied, because a second
        # reading here would be a second owner of what the card is for.
        if "exam_ignore" in g.devious_coupons:
            worth = [p for p in row if nap.ignore_worth(p.rule)]
            if worth:
                p = max(worth, key=lambda q: q.target)
                g.devious_coupons.remove("exam_ignore")
                p.rule = {}
                self.coupons["ignore"] += 1
        # Nobulous Owes You One, REVISED 2027-01-01 and now two-sided:
        # "reduce one examination's success target by 3, or pay its
        # knowledge cost in full instead". The target half is gated at 3 as
        # final_exam() gates it - every printed Target here is 6, 7 or 8, so
        # it never binds, and it is kept because the Targets are a dial and
        # an arm that lowers them must not start paying this out in full.
        #   THE KNOWLEDGE HALF EXISTS ONLY HERE, and that is not an
        # oversight: nap.py's shipped Final Exam has no knowledge step at
        # all, so there is nothing for it to pay there. Both halves are
        # implemented in the ending that owns the mechanic, which is the
        # Root Access shape of the same morning - a clause inert in one
        # ending because that ending does not have the thing it names.
        if "exam_target" in g.devious_coupons:
            how = _d("NAPM_OWED")
            if how == "auto":
                # Blind to the rolls, as the card is: the only question it
                # can ask here is whether step 3 is about to forfeit.
                how = "target" if self._pay(row, dry=True) else "knowledge"
            if how == "knowledge":
                worth = [p for p in row
                         if not p.vouched and p.cost + self.surcharge > 0]
                if worth:
                    p = max(worth, key=lambda q: q.cost)
                    g.devious_coupons.remove("exam_target")
                    p.vouched = True
                    self.coupons["knowledge"] += 1
            else:
                worth = [p for p in row if p.target >= 3]
                if worth:
                    p = max(worth, key=lambda q: q.target)
                    g.devious_coupons.remove("exam_target")
                    p.target = max(1, p.target - 3)
                    self.coupons["target"] += 1

    def _recover_coupon(self, live):
        """"Recover 3 exhausted dice of different colors before any exam."

        THE GATE IS THE DIFFICULT PART. final_exam() spends this when the
        pool is shorter than the Target it is about to pay; this day is
        SHORT OF DICE FROM THE MORNING ON - 3.1 available of 17 at the
        boundary - so the same wording would fire on the first strategy
        roll of every game and the coupon would become a one-off refill
        rather than a rescue. The analogue kept here is a pool that cannot
        finish ANYTHING: fewer dice than the cheapest open paper still
        needs.
        """
        g = self.g
        if _d("NAPM_COUPONS") == "none":
            return
        if "exam_recover" not in g.devious_coupons:
            return
        short = min([p.need() for p in live if not p.done] or [0])
        if not short or len(g.available) >= short:
            return
        g.devious_coupons.remove("exam_recover")
        seen = set()
        for c in list(g.exhausted):
            if c not in seen and len(seen) < 3:
                g.exhausted.remove(c)
                g.available.append(c)
                seen.add(c)
        self.coupons["recover"] += 1

    def _reroll_coupon(self, p, used, values):
        """"After rolling one exam, reroll any number of failed dice."

        ON THE RAW VALUES AND BEFORE REPRICING, which is final_exam()'s own
        order: a Crit a restriction reads down is still a Crit on the die,
        and rerolling a hit to chase a better reading is not what the card
        says. The gate is final_exam()'s too - this commitment came up
        short of what the paper still needed.
        """
        g = self.g
        if (_d("NAPM_COUPONS") == "none"
                or "exam_reroll" not in g.devious_coupons
                or sum(values) >= p.need() or 0 not in values):
            return values
        g.devious_coupons.remove("exam_reroll")
        self.coupons["reroll"] += 1
        return [roll(c, g.rng) if v == 0 else v
                for c, v in zip(used, values)]

    # -- knowledge --------------------------------------------------------

    def _prepare(self, row):
        """Pay the row in full, forfeiting from the cheap end until it fits.

        THE ONE PLACE A FORFEIT CAN HAPPEN. "Once the first strategy roll
        begins, nothing can be given up: a paper you have paid for and cannot
        finish is settled at Evaluation instead, at the same price." So a
        policy that wants to abandon a paper must decide here, blind to every
        roll - which is what makes triage a judgement and not hindsight.
        """
        g = self.g
        live = list(row)
        mode = _d("NAPM_FORFEIT")
        while live:
            paid = self._pay(live)
            if paid and (mode != "triage" or self._reachable(live)):
                return live
            if mode == "never":
                # Nothing is given up, so an unpayable row is simply sat
                # with whatever was paid for. _pay() has already put back
                # anything it could not complete.
                self._pay(live, partial=True)
                return live
            if _d("NAPM_FORFEIT_GUARD") and g.hp <= _d("NAPM_FORFEIT_HP"):
                # Cannot afford to give anything else up: sit the row with
                # what has been paid for and let Evaluation settle it.
                self._pay(live, partial=True)
                return live
            p = self._cheapest(live)
            live.remove(p)
            self.forfeits += 1
            g.hp -= _d("NAPM_FORFEIT_HP")
            if g.hp <= 0:
                return live
        return live

    def _cheapest(self, live):
        """The lowest printed Target of those left; ties to the dearest door.

        "only the one with the lowest printed success target of those left in
        the row. If two or more are tied at the lowest, choose between them."
        Tied papers are separated by knowledge cost, descending: giving up the
        dearest of the cheapest frees the most.
        """
        return sorted(live, key=lambda p: (p.target, -p.cost))[0]

    def _note_row(self, live):
        """Record what this row asked and what was held to pay it.

        Credits-only, twice: AS DEALT, walking the same aligned-then-other
        order _pay() walks, and at PERFECT ALIGNMENT, where every Credit in
        hand pays the aligned rate. The second is a ceiling no play can beat,
        so a row short of it is short by arithmetic and not by allocation.
        """
        g = self.g
        need = sum(0 if p.vouched else p.cost + self.surcharge for p in live)
        held = sum(g.credits.values())
        c2 = dict(g.credits)
        short = 0
        for p in live:
            cost = 0 if p.vouched else p.cost + self.surcharge
            while cost > 0 and c2.get(p.subject, 0) > 0:
                c2[p.subject] -= 1
                cost -= self.aligned
            if cost > 0:
                for s in nap.SUBJECT_LIST:
                    while cost > 0 and c2.get(s, 0) > 0:
                        c2[s] -= 1
                        cost -= self.other
                    if cost <= 0:
                        break
            short += max(0, cost)
        self.rows_met += 1
        self.knowledge_asked += need
        self.credits_at_row += held
        self.dice_at_row += len(g.available)
        self.rows_credit_cover += 1 if short == 0 else 0
        self.rows_aligned_cover += 1 if held * self.aligned >= need else 0

    def _pay(self, live, partial=False, dry=False):
        """Pay every paper's knowledge, or pay none of it.

        `dry` answers "could this row be paid?" and mutates NOTHING, which
        _coupons needs before the row is paid for real. The plan was always
        built before anything moved - a short row returned False having
        touched nothing - so the dry arm is that same early return made
        reachable on success too, and not a second copy of the arithmetic.

        Credits first - a paper's own subject (aligned, and worth more
        nowhere else) before any other - then available dice from the WEAK
        end, because a die spent as knowledge is a die that cannot be
        rolled and the strong ones are worth keeping for the throwing.
        """
        g = self.g
        if not dry and not partial and live:
            self._note_row(live)
        cred = dict(g.credits)
        dice = sorted(g.available, key=lambda c: EV[c])
        reserve = _d("NAPM_DIE_RESERVE")
        per_die = _d("NAPM_KNOWLEDGE_DIE")
        plan = []
        for p in live:
            cost = 0 if p.vouched else p.cost + self.surcharge
            spend = collections.Counter()
            take = []
            while cost > 0 and cred.get(p.subject, 0) > 0:
                cred[p.subject] -= 1
                spend[p.subject] += 1
                cost -= self.aligned
            if cost > 0:
                for s in nap.SUBJECT_LIST:
                    while cost > 0 and cred.get(s, 0) > 0:
                        cred[s] -= 1
                        spend[s] += 1
                        cost -= self.other
                    if cost <= 0:
                        break
            while cost > 0 and len(dice) > reserve and dice:
                take.append(dice.pop(0))
                cost -= per_die
            if cost > 0 and not partial:
                return False
            if cost <= 0:
                plan.append((p, spend, take))
        if dry:
            return True
        for p, spend, take in plan:
            for s, k in spend.items():
                g.credits[s] -= k
                g.credit_total -= k
                p.credits_on[s] += k
                self.knowledge_credits += k
            for c in take:
                g.available.remove(c)
                p.dice_on.append(c)
                self.knowledge_dice += 1
        return True

    def _release(self, p):
        """A paper leaving the row hands everything back, at full value.

        "a die coming back AVAILABLE rather than exhausted" - which is the
        whole reason a die is worth paying as knowledge at all, and the
        reason the end-of-phase sweep must never see one.
        """
        for s, k in p.credits_on.items():
            self.g.credits[s] += k
            self.g.credit_total += k
        p.credits_on.clear()
        self.g.available += p.dice_on
        del p.dice_on[:]

    def _reachable(self, live):
        """Can this slot plausibly finish the row it has just paid for?"""
        want = sum(p.need() for p in live)
        return want <= self._slot_power() * _d("NAPM_TRIAGE_FACTOR")

    def _slot_power(self):
        """Expected successes a slot can still produce.

        The pool as it stands, plus what REC hands back between the phases
        that are left. A rough number on purpose: it prices a decision the
        player makes blind, before a die is thrown.
        """
        g = self.g
        mean = sum(EV.values()) / float(len(EV))
        return (sum(EV[c] for c in g.available)
                + _d("NAPM_PHASES") * g.rec * mean)

    def _rec(self, n):
        """REC, with the colour choice the book grants actually exercised.

        nap.recover() pops the END of the exhausted pile, which is append
        order and not a choice. Under "best" the strongest exhausted dice
        come back first, which is what a player reading their own row does.
        """
        g = self.g
        floor = _d("NAPM_REC_FLOOR")
        if floor:
            n = max(n, floor - len(g.available))
        if n <= 0:
            return
        pick = _d("NAPM_REC_PICK")
        if pick == "any":
            g.recover(n)
            return
        back = sorted(g.exhausted, key=lambda c: EV[c],
                      reverse=(pick == "best"))[:n]
        for c in back:
            g.exhausted.remove(c)
            g.available.append(c)

    def _special(self, row):
        """Special Recovery: every exhausted die of one colour."""
        if _d("NAPM_SPECIAL_COLOR") == "best" and self.g.exhausted:
            # ONLY A COLOUR A DOT CAN SHOW, derived from the deck rather
            # than typed: the twelve print three each of Purple, Blue, Green
            # and Yellow and NONE for Red, because there is one red die to
            # recover. Letting this pick red also walks straight into
            # nap.recover_color's Savant branch, which indexes NEIGHBOURS -
            # a dict with no red key - and takes the whole arm down with a
            # KeyError. An alternative rule has to stay inside the printed
            # vocabulary even when it is only a sweep arm.
            dots = set(nap.DOT_COLOR.values())
            counts = collections.Counter(c for c in self.g.exhausted
                                         if c in dots)
            if not counts:
                return
            # the colour worth most in successes, not merely the commonest
            colour = max(counts, key=lambda c: counts[c] * EV[c])
        else:
            live = [p for p in row if not p.done]
            colour = nap.DOT_COLOR[(live or row)[0].dot]
        self.g.recover_color(colour)

    # -- the rolling ------------------------------------------------------

    def _phase(self, live):
        """One strategy roll: up to STR commitments, then sweep and REC."""
        g = self.g
        # (colour, value, paper) a commitment at a time. A DIE IS A COLOUR
        # STRING AND NOT AN OBJECT, and Python interns those, so id() is
        # shared by every die of a colour - the first version of the sweep
        # readings below matched on it and spared dice at random. Carry the
        # paper and the value with the colour instead.
        spent = []
        self._recover_coupon(live)
        for _ in range(g.str_):
            p = self._pick(live)
            if p is None:
                break
            used, waived = nap.exam_commit(g.available, p.need(), p.rule,
                                           g.rng)
            if not used:
                break
            for c in used:
                g.available.remove(c)
            values = self._reprice(
                p.rule, used,
                self._reroll_coupon(p, used,
                                    [roll(c, g.rng) for c in used]))
            p.used += used
            p.values += values
            p.waived |= set(waived)
            spent += list(zip(used, values, [p] * len(used)))
            if p.need() == 0 and p.met():
                p.done = True
            if all(q.done for q in live):
                break
        # 5. "Exhaust every die you committed to a paper during it, then
        # perform REC." Dice committed as KNOWLEDGE are not touched - they
        # are on their cards, not in `spent`, which is what the carve-out
        # means and the reason the sweep can be written this bluntly.
        mode = _d("NAPM_SWEEP")
        if mode == "missed":
            spare = lambda c, v, q: bool(v)
        elif mode == "unfinished":
            spare = lambda c, v, q: q.done
        else:
            spare = lambda c, v, q: False
        # A DIE THE SWEEP SPARES GOES BACK TO `available`, NOT NOWHERE. The
        # commitment already took it out of the pool, so leaving it off both
        # piles DELETES it - and the first version of these readings did
        # exactly that, which is why a strictly NARROWER sweep read 0.0%
        # against the printed sweep's 66.7%. A dial that can only be
        # generous and measures as ruinous is a bug report and not a
        # finding; AGENTS.md says so under "a monotone dial is a bug
        # report", and the invariant was cheap enough to check by hand.
        for c, v, q in spent:
            if spare(c, v, q):
                g.available.append(c)
            else:
                g.exhausted.append(c)
        self._rec(g.rec)
        self.strategy_rolls += 1

    def _pick(self, live):
        """Which paper this commitment pushes."""
        open_ = [p for p in live if not p.done]
        if not open_:
            return None
        pol = _d("NAPM_POLICY")
        if pol == "concentrate":
            open_ = sorted(open_, key=lambda p: (p.need(), p.target))
        elif pol == "spread":
            open_ = sorted(open_, key=lambda p: (-p.need(), p.target))
        return open_[0]

    def _reprice(self, rule, used, values):
        """A Crit is 2 unless this card says otherwise.

        Lifted from nap.final_exam's own repricing, because the clauses are
        the same clauses: "A Red Crit counts as 1 success", "One Yellow Crit
        counts as 3", and the colour key "any" for the card that reads every
        Crit down.
        """
        if nap.EXAM_CRIT_GATE and rule.get("crit"):
            return values if 2 in values else [0] * len(values)
        for col, worth in (rule.get("crit_val") or {}).items():
            if col == "any":
                worth = nap.crit_worth(rule)
            values = [worth if (v == 2 and col in ("any", c)) else v
                      for c, v in zip(used, values)]
        return values

    def _turn(self, phase):
        """6. Turn the Master Adept, and resolve what the new edge says."""
        if phase not in self.hit:
            return
        g = self.g
        if not g.available:
            return
        order = sorted(g.available, key=lambda c: EV[c])
        if _d("NAPM_ADEPT_DIE") == "strongest":
            order.reverse()
        c = order[0]
        g.available.remove(c)
        g.exhausted.append(c)
        self.adept_dice += 1


class Game(nap.Game):
    """The apprenticeship exactly as shipped, then the Master Adept's day."""

    def final_exam(self):
        self._leave_apprenticeship(free=_d("NAPM_PREP_FREE"),
                                  queued=_d("NAPM_PREP_QUEUED"))
        if _d("NAPM_PREP_POOL"):
            self.available = nap.fresh_dice()
            self.exhausted = []
        if _d("NAPM_REC") is not None:
            self.rec = _d("NAPM_REC")
        self.exam_day = Day(self)
        return self.exam_day.play()


# ---------------------------------------------------------------------------


def run(level="Standard", apprentice="Prodigy", games=2000, seed=20,
        tier="none", stats=None):
    """Win rate at one rung, with the rung set the way every NAP harness
    sets it - and put back afterwards, because a module global left behind
    is the next arm's silent baseline."""
    old = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
    nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS[level]
    rng = random.Random(seed)
    wins = 0
    try:
        for _ in range(games):
            g = Game(apprentice, "-1", rng, tier)
            won = g.play()
            wins += bool(won)
            if stats is not None:
                _tally(stats, g, won)
    finally:
        nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = old
    return wins / float(games)


def _tally(stats, g, won):
    stats["games"] += 1
    stats["won"] += bool(won)
    day = getattr(g, "exam_day", None)
    if day is None:
        stats["no_day"] += 1          # died in the apprenticeship
        return
    stats["reached"] += 1
    stats["forfeits"] += day.forfeits
    stats["unfinished"] += day.unfinished
    stats["cleared"] += day.rows_cleared
    stats["rolls"] += day.strategy_rolls
    stats["adept"] += day.adept_dice
    stats["kdice"] += day.knowledge_dice
    stats["kcred"] += day.knowledge_credits
    stats["rows_met"] += day.rows_met
    stats["asked"] += day.knowledge_asked
    stats["cred_at_row"] += day.credits_at_row
    stats["dice_at_row"] += day.dice_at_row
    stats["cover"] += day.rows_credit_cover
    stats["cover_aligned"] += day.rows_aligned_cover
    for k, v in day.coupons.items():
        stats["coupon_" + k] += v
    stats["coupons"] += sum(day.coupons.values())
    stats["coupons_held"] += len(g.devious_coupons) + sum(day.coupons.values())
    stats["hp_in"] += g.hp + day.forfeits + day.unfinished
    if day.dead:
        stats["dead_" + day.dead] += 1
        stats["slot_%d" % day.dead_slot] += 1


def fresh():
    return collections.defaultdict(int)


APPS = nap.APPRENTICES
ORDER = ["Easy", "Standard", "Hard", "Nobulous"]


def cell(level, games, seed=20, tier="none", stats=None):
    """The mean of the six Apprentices, which is NAP's own cell - napgrid.py
    divides a cell's games between them and this must match or the figures
    are not comparable."""
    each = max(1, games // len(APPS))
    return 100.0 * sum(run(level, a, each, seed, tier, stats)
                       for a in APPS) / len(APPS)


def ladder(games=1200, seed=20, tier="none", stats=None):
    return [cell(l, games, seed, tier, stats) for l in ORDER]


# ---------------------------------------------------------------------------


def check():
    """Assert what this file claims, before any figure of its is quoted."""
    bad = []
    configure()

    # 1. THE APPRENTICESHIP IS UNTOUCHED. The whole argument for subclassing
    # rather than copying is that construction is the shipped phase, so prove
    # it: the same seed through nap.Game and through this one must arrive at
    # the boundary with the same Credits, Health and dice. The hook is a
    # method override, so there is no dial to check for other readers.
    import copy
    for i in range(80):
        a = nap.Game("Prodigy", "-1", random.Random(5000 + i), "none")
        seen = {}

        def _grab(self=a, store=seen):
            store["hp"] = self.hp
            store["cr"] = dict(self.credits)
            store["av"] = sorted(self.available)
            store["ex"] = sorted(self.exhausted)
            return True
        a.final_exam = _grab
        a.play()
        b = Game("Prodigy", "-1", random.Random(5000 + i), "none")
        got = {}

        def _grab2(self=b, store=got):
            store["hp"] = self.hp
            store["cr"] = dict(self.credits)
            store["av"] = sorted(self.available)
            store["ex"] = sorted(self.exhausted)
            return True
        b.final_exam = _grab2
        b.play()
        if seen != got:
            bad.append("seed %d: the apprenticeship diverged at the boundary"
                       % i)
            break

    # 2. CONFIGURE IS IDEMPOTENT, and resets a dial an arm set.
    configure(NAPM_PHASES=2)
    configure()
    one = dict((k, _d(k)) for k in _DEFAULTS)
    configure()
    two = dict((k, _d(k)) for k in _DEFAULTS)
    if one != two:
        bad.append("configure() is not idempotent")
    if one["NAPM_PHASES"] != 3:
        bad.append("configure() did not reset a dial an arm had set")

    # 3. THE RUNG IS DERIVABLE. rung() inverts nap.LEVELS on the Credit
    # goal, which is sound only while the four goals are distinct.
    goals = [g for g, _s in nap.LEVELS.values()]
    if len(set(goals)) != len(goals):
        bad.append("two rungs share a Credit goal: rung() cannot invert")
    for lvl in ORDER:
        old = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
        nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS[lvl]
        try:
            if rung() != lvl:
                bad.append("rung() read %r as %r" % (lvl, rung()))
        finally:
            nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = old

    # 4. THE CARDS ARE THE GENERATOR'S. generator/build_napmaster.py types
    # the same formats, knowledge costs, Targets and rung values, because
    # the components shipped before this model existed. Two typed copies
    # that nothing compares is how a component and its model drift - so
    # compare them, AND READ THAT SCRIPT AS SOURCE: it renders at import
    # and needs WeasyPrint.
    import os
    import re
    here = os.path.dirname(os.path.abspath(__file__))
    gen = os.path.join(here, "..", "generator", "build_napmaster.py")
    src = open(gen).read()

    m = re.search(r"^FORMAT_SUCCESSES = (\{[^}]*\})", src, re.M)
    if not m:
        bad.append("build_napmaster.py: FORMAT_SUCCESSES is not where this "
                   "check looks")
    elif eval(m.group(1)) != FORMAT_SUCCESSES:
        bad.append("FORMAT_SUCCESSES: %r here, %r in the generator"
                   % (FORMAT_SUCCESSES, eval(m.group(1))))

    m = re.search(r"^RUNGS = \[(.*?)^\]", src, re.M | re.S)
    if not m:
        bad.append("build_napmaster.py: RUNGS is not where this check looks")
    else:
        theirs = dict((r[0], tuple(r[1:])) for r in eval("[%s]" % m.group(1)))
        if theirs != RUNGS:
            bad.append("RUNGS: %r here, %r in the generator"
                       % (RUNGS, theirs))

    m = re.search(r"^EXHAUST_ORDER = (\([^)]*\))", src, re.M)
    if not m or eval(m.group(1)) != EXHAUST_ORDER:
        bad.append("EXHAUST_ORDER: %r here, %r in the generator"
                   % (EXHAUST_ORDER, m and m.group(1)))

    m = re.search(r"^KNOWLEDGE_DIE = (\d+)", src, re.M)
    if not m or int(m.group(1)) != NAPM_KNOWLEDGE_DIE:
        bad.append("a committed die pays %r here, %r in the generator"
                   % (NAPM_KNOWLEDGE_DIE, m and m.group(1)))

    # The twelve (format, knowledge) pairs, BY POSITION, which is the only
    # thing that can catch a format attaching to the wrong card - every
    # count would still be right and the Written would be a different paper.
    pairs = re.findall(
        r"^ \(\"[^\"]+\", \w+, '[PBGY]', '(\w+)', (\d+),", src, re.M)
    pairs = [(f, int(k)) for f, k in pairs]
    if pairs != CARDS:
        bad.append("the twelve (format, knowledge) pairs disagree with the "
                   "generator: %r" % (pairs,))

    # 5. THE CLAUSES ARE THE SHIPPED ONES, bar exactly two. An override
    # table is how a "verbatim" column quietly stops being verbatim.
    if set(CLAUSE_OVERRIDE) != set((8, 10)):
        bad.append("CLAUSE_OVERRIDE is no longer the two cards the generator "
                   "documents: %r" % sorted(CLAUSE_OVERRIDE))
    for i in range(len(CARDS)):
        want = CLAUSE_OVERRIDE.get(i, nap.EXAMS[i][3])
        if Paper(i).rule != want:
            bad.append("card %d reads a clause neither owner states" % i)
    # ...and the generator's own restriction STRINGS still say what those
    # two overrides encode, which is the half a dict cannot check.
    if "At least 1 Blue die must contribute" not in src:
        bad.append("the Council Recognition Drill no longer asks Blue")
    if "At least 1 Purple die must contribute" not in src:
        bad.append("the Unexpected Policy Debate no longer asks Purple")

    # 6. THE BOOK AND THE MODEL AGREE ABOUT THE DAY. Six numbers, read out
    # of rules/nap.html, which is the ending's rulebook since 2026-12-30.
    book = open(os.path.join(here, "..", "rules", "nap.html")).read()
    book = re.sub(r"\s+", " ", book)
    says = [
        ("<b>9</b> examinations across three", "nine papers"),
        ("deal <b>9</b> of", "nine of the twelve"),
        ("at most <b>3</b> strategy rolls", "three strategy rolls a slot"),
        ("a Written asks <b>6</b> successes, a Demonstration <b>7</b> and a "
         "Practical <b>8</b>", "the format Targets"),
        ("worth <b>1</b>", "a committed die's knowledge"),
        ("lose <b>1</b> Health for every unfinished examination",
         "Evaluation"),
    ]
    for phrase, what in says:
        if phrase not in book:
            bad.append("rules/nap.html does not state %s" % what)
    # ...AND THE NUMBERS IN THOSE SENTENCES ARE THIS FILE'S NUMBERS. A
    # positive phrase check cannot see the book left saying 9 beside a new
    # dial, which is build_aosfinale.py's lesson about the threat-flip
    # sidebar - so read the number back out and compare it.
    if ("<b>%d</b> examinations across three" % _d("NAPM_DEALT")) not in book:
        bad.append("the book and NAPM_DEALT disagree")
    if ("at most <b>%d</b> strategy rolls" % _d("NAPM_PHASES")) not in book:
        bad.append("the book and NAPM_PHASES disagree")

    # 7. THE DAY IS REACHED AND THE MODEL RUNS. A finale nothing enters is
    # a finale nothing measures - AGENTS.md's inert-check lesson, which is
    # about exactly this.
    st = fresh()
    run("Standard", "Prodigy", 200, 777, stats=st)
    if st["reached"] < 20:
        bad.append("only %d of 200 games reached the day" % st["reached"])
    if st["rolls"] == 0:
        bad.append("no strategy roll was ever taken")
    if st["kcred"] == 0 and st["kdice"] == 0:
        bad.append("no knowledge was ever paid")

    # 8. THE TIER GUARD, ported from batrev.py's tiers() - the only place in
    # this repository that has ever asserted "a tier must never make its own
    # game easier". Two things are checked here and the table is the arm's:
    # that the guard rejects a bent table, and that a tier is not INERT in
    # this model, since a guard over a dial that cannot act is a guard over
    # nothing. A zero means did not act, never cannot act.
    # 9. THE FOUR COUPONS REACH THIS DAY. They printed "Final Exam:" and
    # reached nothing for as long as this model existed, and every check in
    # this file passed throughout - the cards were right, the ending really
    # is the Final Exam, and there was simply no code. So assert the two
    # halves a clause needs to be implemented: it must CHANGE SOMETHING at
    # the tier that prints it and NOTHING at the tiers that do not, and
    # EVERY ONE OF THE FOUR must fire, because four counters is the only
    # thing that can tell one implemented coupon from four.
    nrj = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "generator", "build_nrj.py")
    try:
        cards = open(nrj, encoding="utf-8").read()
    except IOError:
        cards = ""
        bad.append("build_nrj.py is not where this check expects it")
    # THE FOUR CARD TEXTS, not the shared footer - the footer is wrapped
    # across two source lines and a phrase that encodes where a line broke
    # is a check that fails when somebody reflows a paragraph. Each clause
    # below is the one this day implements, so losing any of them should
    # stop the model reading it.
    for want in (
            "Final Exam: before a strategy roll, recover up to 3 exhausted "
            "dice of different colors.",
            "Final Exam: after a roll, reroll any number of its misses.",
            "Final Exam: before a strategy roll, reduce one examination's "
            "success target by 3, or pay its knowledge cost in full instead.",
            "Final Exam: ignore one examination's printed restriction."):
        if cards and want not in cards:
            bad.append("no Devious Opportunity prints %r any more" % want)
    # AND NOT THE WORDS THEY REPLACED, 2027-01-01. A positive phrase check
    # cannot see a card left saying both - the AoS payload shipped described
    # twice, two sections apart and disagreeing, with every check green - and
    # the thing that moved here is a VOCABULARY, so the retired words are
    # banned outright. "exam roll" is the moment rules/nap.html stopped
    # having a name for; "reduce its Target" is the clause whose antecedent
    # went when one strategy roll began allocating among three papers.
    for gone in ("an exam roll", "reduce its Target",
                 "all dice of one non-Red color", "one exam's printed"):
        if cards and gone in cards:
            bad.append("a Devious Opportunity still prints the retired "
                       "%r" % gone)
    if set(nap.EXAM_COUPONS) != set(("exam_recover", "exam_reroll",
                                     "exam_target", "exam_ignore")):
        bad.append("nap.EXAM_COUPONS is no longer the four cards this day "
                   "spends: %r" % (nap.EXAM_COUPONS,))

    def _coup(tier, how, seeds=150, owed=None):
        """The day's own progress at one tier under one coupon setting.

        IT TAKES `owed` BECAUSE configure() RESETS EVERY DIAL. The first
        version of the two-arm assertion below set NAPM_OWED outside this
        helper, and the helper's own configure() put it straight back to the
        default - so both arms read an identical (5, 13) and the dial looked
        inert when it was simply being overwritten. aosrow.py's baseline
        inheritance, running the other way: there an arm that named nothing
        inherited the last arm's dials, here an arm that named something had
        it taken away. A HARNESS THAT SWEEPS A DIAL HAS TO CARRY IT THROUGH
        EVERY configure() BETWEEN THE SWEEP AND THE GAME.

        ONE STREAM PER GAME, for arm_carry's reason: a day that consumes a
        different amount of randomness would move the apprenticeship of
        every later game on a shared stream, and `reached` is the control
        this assertion leans on.
        """
        configure(NAPM_COUPONS=how, NAPM_REC=12,
                  **({} if owed is None else {"NAPM_OWED": owed}))
        st = fresh()
        old = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
        nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS["Hard"]
        try:
            for k in range(seeds):
                g = Game("Prodigy", "-1", random.Random(77000 + k), tier)
                _tally(st, g, g.play())
        finally:
            nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = old
        return st

    # AT A LIVE REC, because at the printed REC 3 nothing wins at any rung
    # and a dial measured in a game nobody wins has not been measured. This
    # file's own standing rule, applied to its own assertion.
    on, off = _coup("III", "spend"), _coup("III", "none")
    configure()
    if on["reached"] != off["reached"]:
        bad.append("the coupons moved the apprenticeship: %d days against %d"
                   % (on["reached"], off["reached"]))
    if on["coupons"] == 0:
        bad.append("no coupon was spent in %d tier III days" % on["reached"])
    for k in ("ignore", "recover", "reroll"):
        if not on["coupon_" + k]:
            bad.append("the %s coupon never fires: implemented and "
                       "unreachable" % k)
    # NOBULOUS OWES YOU ONE IS TWO COUNTERS SINCE IT BECAME TWO HALVES, and
    # under "auto" the row decides which, so a single counter could read
    # zero with the card working perfectly. Both halves are therefore proved
    # to fire, each under the arm that forces it, and "auto" is proved to
    # reach BOTH - which is the whole claim that the choice is a choice and
    # not a compiled-in preference wearing a dial.
    if not (on["coupon_target"] or on["coupon_knowledge"]):
        bad.append("Nobulous Owes You One never fires on either half")
    seen = {}
    for how in ("target", "knowledge", "auto"):
        st = _coup("III", "spend", seeds=120, owed=how)
        seen[how] = (st["coupon_target"], st["coupon_knowledge"])
    configure()
    if not seen["target"][0] or seen["target"][1]:
        bad.append("NAPM_OWED 'target' did not buy targets alone: %r"
                   % (seen["target"],))
    if not seen["knowledge"][1] or seen["knowledge"][0]:
        bad.append("NAPM_OWED 'knowledge' did not buy knowledge alone: %r"
                   % (seen["knowledge"],))
    if not (seen["auto"][0] and seen["auto"][1]):
        bad.append("NAPM_OWED 'auto' never reached both halves: %r"
                   % (seen["auto"],))
    # AND THE KNOWLEDGE HALF MUST BE INERT IN THE SHIPPED EXAM, which is the
    # reason it was safe to add at all: nap.final_exam() has no knowledge
    # step, so the clause names nothing there and NAP's published Tier III
    # ladder - whose Nobulous rung clears its own solo cell by 0.2 points -
    # cannot move. Asserted rather than trusted.
    #   IT READS THE FUNCTION AND NOT THE FILE, and the first version read
    # the file: it went red the moment a COMMENT was added to nap.py saying
    # this clause is inert there. That is this repository's own lesson about
    # explaining a retirement in words a substring check cannot tell from a
    # registration - build.py quoting the retired book key, and this day's
    # own build_nrj.py comments twice - so the predicate names the function
    # whose absence of a knowledge step is the actual claim, and strips the
    # comment lines out of it.
    exam = inspect.getsource(nap.Game.final_exam)
    exam = "\n".join(l for l in exam.splitlines()
                      if not l.lstrip().startswith("#"))
    if "knowledge" in exam.lower():
        bad.append("nap.final_exam() has grown a knowledge step, so Nobulous "
                   "Owes You One is no longer inert in the shipped exam")
    if on["cleared"] <= off["cleared"]:
        bad.append("the coupons cleared no extra row: %d against %d"
                   % (on["cleared"], off["cleared"]))
    # AND THEY ARE THE CARDS' TIER AND NOT THE DAY'S. The coupons are earned
    # off Devious Opportunities, which are Tier III's deck, so a day at any
    # other tier must never spend one.
    for tier in ("none", "I", "II"):
        st = _coup(tier, "spend", seeds=60)
        if st["coupons"]:
            bad.append("a coupon was spent at tier %s, which does not print "
                       "one" % tier)
    configure()

    bad += prove_tiers()
    st_none, st_iii = fresh(), fresh()
    run("Standard", "Prodigy", 120, 901, "none", st_none)
    run("Standard", "Prodigy", 120, 901, "III", st_iii)
    r_none = 100.0 * st_none["reached"] / max(1, st_none["games"])
    r_iii = 100.0 * st_iii["reached"] / max(1, st_iii["games"])
    if abs(r_none - r_iii) < 0.01:
        bad.append("tier III changes nothing: both reach %.1f%%" % r_none)
    if r_iii > r_none + noise_band(120):
        bad.append("tier III reaches %.1f%% against %.1f%% at no tier"
                   % (r_iii, r_none))

    print("napm.check: %d failed" % len(bad))
    for b in bad:
        print("   - %s" % b)
    if not bad:
        k, s = knowledge_asked()
        print("   apprenticeship untouched at the boundary over 80 seeds; "
              "cards and book agree")
        print("   a Standard day asks %.0f knowledge and %.0f successes"
              % (k, s))
    return len(bad)


def arm_peg(games):
    st = [fresh() for _ in ORDER]
    got = [cell(l, games, 20, "none", st[i]) for i, l in enumerate(ORDER)]
    print("  %-10s %7s %7s %7s   %s"
          % ("rung", "peg", "got", "off", "reach  clear  forfeit  unfin"))
    for i, l in enumerate(ORDER):
        s = st[i]
        r = 100.0 * s["reached"] / max(1, s["games"])
        per = max(1, s["reached"])
        print("  %-10s %6.1f%% %6.1f%% %+6.1f   %5.1f%% %6.2f %7.2f %6.2f"
              % (l, peg.HOUSE[l], got[i], got[i] - peg.HOUSE[l], r,
                 s["cleared"] / float(per), s["forfeits"] / float(per),
                 s["unfinished"] / float(per)))
    offs = peg.off(got)
    print()
    print("  |off| %.2f against the 2.10 bar" % (sum(abs(o) for o in offs)
                                                 / len(offs)))
    return got


def arm_shape(games):
    print("  where a day is lost, and which period took it."
          " %d games a rung." % games)
    print("  %-10s %7s %8s %8s   %7s %7s %7s   %6s %6s"
          % ("rung", "reach", "forfeit", "evaluat", "Morning", "Aftern",
             "Evening", "kcred", "kdice"))
    for l in ORDER:
        s = fresh()
        cell(l, games, 20, "none", s)
        g = float(max(1, s["games"]))
        per = float(max(1, s["reached"]))
        print("  %-10s %6.1f%% %7.1f%% %7.1f%%   %6.1f%% %6.1f%% %6.1f%%   "
              "%6.2f %6.2f"
              % (l, 100 * s["reached"] / g,
                 100 * s["dead_forfeit"] / g, 100 * s["dead_evaluation"] / g,
                 100 * s["slot_0"] / g, 100 * s["slot_1"] / g,
                 100 * s["slot_2"] / g,
                 s["kcred"] / per, s["kdice"] / per))


def arm_knowledge(games):
    """STEP 3: what the row asks and what the player holds to pay it.

    WRITTEN BECAUSE THE RECORD BLAMED THE WRONG RESOURCE. napm.txt said the
    day "IS SHORT OF DICE FROM THE MORNING ON - 3.1 available of 17 at the
    boundary", and 3.1 is the ROLLING pool at the construction boundary,
    before the period's own Special Recovery. Knowledge is paid from
    CREDITS - aligned first, then other, dice only as a fallback above
    NAPM_DIE_RESERVE - and arm_shape has always printed that mix at about 4
    Credits to half a die. A figure about the wrong resource, quoted beside
    a table that disagreed with it.

    THE CEILING COLUMN IS THE POINT. "Credits cover" walks the same order
    _pay() walks; "at perfect alignment" gives every Credit in hand the
    aligned rate, which no play can beat. A rung short of THAT is short by
    arithmetic, and no policy, deal or recovery rule reaches it.
    """
    print("  step 3, the knowledge wall. %d games a rung, seed 20." % games)
    print("  a row is every non-dry call on _pay(), so a period can show"
          " more than one.")
    print("  %-10s %6s %7s %8s %8s  %9s %11s"
          % ("rung", "al/oth", "asks", "Credits", "dice", "Credits",
             "at perfect"))
    print("  %-10s %6s %7s %8s %8s  %9s %11s"
          % ("", "", "", "held", "held", "cover", "alignment"))
    for l in ORDER:
        s = fresh()
        cell(l, games, 20, "none", s)
        rows = float(max(1, s["rows_met"]))
        al, oth, _dice_out, sur = RUNGS[l]
        print("  %-10s  %d/%d%-2s %7.1f %8.1f %8.1f  %8.0f%% %10.0f%%"
              % (l, al, oth, ("%+d" % sur) if sur else "",
                 s["asked"] / rows, s["cred_at_row"] / rows,
                 s["dice_at_row"] / rows,
                 100.0 * s["cover"] / rows,
                 100.0 * s["cover_aligned"] / rows))
        sys.stdout.flush()
    print()
    print("  dice held is what was IN HAND at the row, not what was spent -"
          " arm_shape's")
    print("  kdice is the spend, about half a die a day, because"
          " NAPM_DIE_RESERVE holds")
    print("  the rest back. Reserve 3 and 10 both read 0.0% at every rung in"
          " arm_dials,")
    print("  so the fallback is inert either way and the reserve is not what"
          " binds.")


def arm_policy(games):
    print("  what reading the row is worth. %d games a rung a policy."
          % games)
    print("  %-26s %7s %7s %7s %7s   %6s"
          % ("policy", "Easy", "Std", "Hard", "Nobul", "|off|"))
    base = None
    for pol in NAPM_POLICIES:
        for forf in NAPM_FORFEITS:
            if pol != "concentrate" and forf != "triage":
                continue
            configure(NAPM_POLICY=pol, NAPM_FORFEIT=forf)
            got = ladder(games)
            offs = peg.off(got)
            label = "%s / %s" % (pol, forf)
            print("  %-26s %6.1f%% %6.1f%% %6.1f%% %6.1f%%   %5.2f"
                  % (label, got[0], got[1], got[2], got[3],
                     sum(abs(o) for o in offs) / len(offs)))
            if base is None:
                base = got
            sys.stdout.flush()
    configure()


def _row(label, games, targets=None, **kw):
    """One arm, every rung, sharing the stream. Prints clear and unfin
    beside the ladder because a level figure cannot say whether the papers
    are being PASSED or merely survived - AGENTS.md's own rule about
    reading peg and shape together."""
    configure(**kw)
    saved = dict(FORMAT_SUCCESSES)
    if targets:
        FORMAT_SUCCESSES.update(targets)
    st = fresh()
    got = [cell(l, games, 20, "none", st) for l in ORDER]
    offs = peg.off(got)
    per = float(max(1, st["reached"]))
    print("  %-40s %6.1f%% %6.1f%% %6.1f%% %6.1f%%  %5.2f  %.2f %.2f"
          % (label, got[0], got[1], got[2], got[3],
             sum(abs(o) for o in offs) / len(offs),
             st["cleared"] / per, st["unfinished"] / per))
    sys.stdout.flush()
    FORMAT_SUCCESSES.clear()
    FORMAT_SUCCESSES.update(saved)
    configure()
    return got


def _rowoff(label, games, targets=None, rec_start=None, **kw):
    """As _row, but printing the FOUR OFFSETS and not just their mean.

    A recovery arm needs them. |off| 3.48 can be four rungs a little out or
    two spot on and two badly out, and the REC sweep turns out to be the
    second - so the mean would have hidden the only thing wrong with the
    arm that lands.
    """
    configure(**kw)
    saved = (dict(FORMAT_SUCCESSES), nap.REC_START)
    if targets:
        FORMAT_SUCCESSES.update(targets)
    if rec_start is not None:
        nap.REC_START = rec_start
    st = fresh()
    got = [cell(l, games, 20, "none", st) for l in ORDER]
    offs = peg.off(got)
    per = float(max(1, st["reached"]))
    print("  %-30s %6.1f%% %6.1f%% %6.1f%% %6.1f%%   %+5.1f %+5.1f %+5.1f "
          "%+5.1f  %5.2f  %.2f"
          % ((label,) + tuple(got) + tuple(offs)
             + (sum(abs(o) for o in offs) / len(offs),
                st["cleared"] / per)))
    sys.stdout.flush()
    FORMAT_SUCCESSES.clear()
    FORMAT_SUCCESSES.update(saved[0])
    nap.REC_START = saved[1]
    configure()
    return got


def _offhead():
    print("  %-30s %7s %7s %7s %7s   %5s %5s %5s %5s  %6s  %s"
          % ("", "Easy", "Std", "Hard", "Nobul",
             "E", "S", "H", "N", "|off|", "clear"))


def arm_recovery(games):
    """RECOVERY, every axis it has. The one lever the budget arm left alive.

    READ THE PER-RUNG OFFSETS AND NOT THE MEAN. The arm that lands on |off|
    does it with two rungs spot on and the two ENDS out, which is a shape
    problem a mean cannot show.

    AND READ THE ZEROS AT A LIVE SETTING. Every shape dial is measured at a
    recovery where games are actually won as well as at the printed one: a
    dial that reads 0.0% in a game nobody wins has not been measured, it has
    been asked a question with no answer - AGENTS.md's "a zero means it did
    not act here, never that it cannot".
    """
    print("  recovery, every axis. %d games a rung." % games)
    print()
    print("  THE LEVEL, on the carrier that feeds BOTH phases")
    print("  (nap.REC_START, printed on all six Apprentice cards)")
    _offhead()
    _rowoff("printed - REC 3", games)
    for r in (7, 8, 9, 10, 11):
        _rowoff("REC %d" % r, games, rec_start=r)
    print()
    print("  THE LEVEL, on a FINALE-ONLY rule (the apprenticeship untouched)")
    _offhead()
    for r in (8, 10, 12, 14, 16):
        _rowoff("the day alone recovers %d" % r, games, NAPM_REC=r)
    print()
    print("  THE SHAPE, at the printed REC 3 and again at a live REC 9")
    _offhead()
    for rs, tag in ((None, "REC 3"), (9, "REC 9")):
        for pick in ("best", "worst"):
            _rowoff("%s, REC picks %s" % (tag, pick), games,
                    rec_start=rs, NAPM_REC_PICK=pick)
        _rowoff("%s, Special every phase" % tag, games, rec_start=rs,
                NAPM_SPECIAL_WHEN="phase")
        _rowoff("%s, Special picks the colour" % tag, games, rec_start=rs,
                NAPM_SPECIAL_COLOR="best")
        for n in (3, 6):
            _rowoff("%s, +%d at the top of a period" % (tag, n), games,
                    rec_start=rs, NAPM_SLOT_REFILL=n)
    print()
    print("  WHAT THE SWEEP TAKES, which sets recovery's workload.")
    print("  A NARROWER SWEEP CAN NEVER READ WORSE than `all`, and that")
    print("  invariant is printed rather than assumed: it is what caught a")
    print("  leak that deleted every die the sweep spared.")
    _offhead()
    for rs, tag in ((None, "REC 3"), (9, "REC 9")):
        _rowoff("%s, sweep all (printed)" % tag, games, rec_start=rs)
        _rowoff("%s, sweep only the misses" % tag, games, rec_start=rs,
                NAPM_SWEEP="missed")
        _rowoff("%s, sweep only unfinished" % tag, games, rec_start=rs,
                NAPM_SWEEP="unfinished")
    print()
    print("  AND THE SAME CHOICE IN THE SHIPPED FINAL EXAM, which is where")
    print("  it stops being about this ending. nap.recover() pops the END of")
    print("  the exhausted pile - append order - and rules/nap.html grants")
    print("  the player 'your choice of colors'. So NAP's published ladder")
    print("  is a figure about a player who does not take that choice.")
    print("  %-30s %7s %7s %7s %7s  %6s"
          % ("the SHIPPED exam, recovery...", "Easy", "Std", "Hard", "Nobul",
             "|off|"))
    _real_rec = nap.Game.recover

    def _choosing(self, n, distinct=0):
        if distinct:                      # excess-Credit recovery is already
            return _real_rec(self, n, distinct)   # a no-repeat rule
        for c in sorted(self.exhausted, key=lambda c: EV[c],
                        reverse=True)[:n]:
            self.exhausted.remove(c)
            self.available.append(c)

    for label, fn in (("as nap.py has it", _real_rec),
                      ("a player who chooses", _choosing)):
        nap.Game.recover = fn
        try:
            got = []
            for l in ORDER:
                o = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
                nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS[l]
                each = max(1, games // len(APPS))
                got.append(100.0 * sum(nap.run(a, "-1", each, 20)
                                       for a in APPS) / len(APPS))
                nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = o
        finally:
            nap.Game.recover = _real_rec
        offs = peg.off(got)
        print("  %-30s %6.1f%% %6.1f%% %6.1f%% %6.1f%%  %5.2f"
              % (label, got[0], got[1], got[2], got[3],
                 sum(abs(o) for o in offs) / len(offs)))
        sys.stdout.flush()
    print()
    print("  WHAT THE GLOBAL CARRIER COSTS. REC is printed on the Apprentice")
    print("  cards, so raising it re-ladders the APPRENTICESHIP - the phase")
    print("  every published NAP figure's construction was measured through.")
    print("  %-30s %7s %7s %7s %7s  %6s"
          % ("the SHIPPED Final Exam at...", "Easy", "Std", "Hard", "Nobul",
             "|off|"))
    import nap as _n
    for r in (3, 7, 8, 9, 10, 11):
        old = _n.REC_START
        _n.REC_START = r
        try:
            got = []
            for l in ORDER:
                o = (_n.CREDITS_TO_LEAVE, _n.SETBACKS_IN_DECK)
                _n.CREDITS_TO_LEAVE, _n.SETBACKS_IN_DECK = _n.LEVELS[l]
                each = max(1, games // len(APPS))
                got.append(100.0 * sum(_n.run(a, "-1", each, 20)
                                       for a in APPS) / len(APPS))
                _n.CREDITS_TO_LEAVE, _n.SETBACKS_IN_DECK = o
        finally:
            _n.REC_START = old
        offs = peg.off(got)
        print("  %-30s %6.1f%% %6.1f%% %6.1f%% %6.1f%%  %5.2f"
              % ("REC %d%s" % (r, "  (printed)" if r == 3 else ""),
                 got[0], got[1], got[2], got[3],
                 sum(abs(o) for o in offs) / len(offs)))
        sys.stdout.flush()


def _head():
    print("  %-40s %7s %7s %7s %7s  %6s  %s"
          % ("", "Easy", "Std", "Hard", "Nobul", "|off|", "clear unfin"))


def arm_dials(games):
    """The three readings the book does not fix, and the player's own."""
    print("  the readings the book leaves open. %d games a rung." % games)
    _head()
    _row("printed - as rules/nap.html is written", games)
    _row("+ the shipped free Preparation die", games, NAPM_PREP_FREE=1)
    _row("+ the queued Special Recovery too", games,
         NAPM_PREP_FREE=1, NAPM_PREP_QUEUED=True)
    _row("the Adept turns on the last roll too", games, NAPM_EARLY_TURN=True)
    _row("die reserve 3", games, NAPM_DIE_RESERVE=3)
    _row("die reserve 10", games, NAPM_DIE_RESERVE=10)
    _row("triage at 0.75 of the slot", games, NAPM_TRIAGE_FACTOR=0.75)
    _row("triage at 1.25", games, NAPM_TRIAGE_FACTOR=1.25)
    _row("the Adept takes the strongest die", games,
         NAPM_ADEPT_DIE="strongest")
    _row("forfeit down to 0 Health (the control)", games,
         NAPM_FORFEIT_GUARD=False)


def arm_budget(games):
    """ONE AXIS AT A TIME, which is the arm that answers what is binding.

    Read it for the ZEROS as much as the numbers: STR moves nothing at all,
    and the targets - the axis a hand-worked budget pointed at - barely
    move it either.
    """
    print("  what the day is short of, one axis at a time. %d games a rung."
          % games)
    _head()
    _row("printed", games)
    # REC_START and the format Targets are nap.py's and this file's own
    # table, not dials of ours, so they are set around the arm.
    for r in (5, 7, 9, 11):
        old = nap.REC_START
        nap.REC_START = r
        try:
            _row("REC %d (the Apprentice card, both phases)" % r, games)
        finally:
            nap.REC_START = old
    for r in (6, 8, 10):
        _row("the DAY alone recovers %d" % r, games, NAPM_REC=r)
    for t in (5, 4, 3):
        _row("Targets %d / %d / %d" % (t, t + 1, t + 2), games,
             targets={"Written": t, "Demonstration": t + 1,
                      "Practical": t + 2})
    for h in (4, 6, 8):
        old = nap.HP_START
        nap.HP_START = h
        try:
            _row("HP_START %d" % h, games)
        finally:
            nap.HP_START = old
    for v in (3, 4):
        old = nap.STR_START
        nap.STR_START = v
        try:
            _row("STR %d - commitments inside a roll" % v, games)
        finally:
            nap.STR_START = old
    _row("5 strategy rolls a slot", games, NAPM_PHASES=5)
    _row("all 17 dice at the boundary", games, NAPM_PREP_POOL=True)


def arm_fix(games):
    """CANDIDATES, NEVER PLACEMENTS. A sweep cannot place a cell - cheap
    cells misorder by more than the gap between them - and every row here
    changes a printed number or a rulebook line."""
    print("  combinations that reach the ladder. %d games a rung." % games)
    print("  NOTHING HERE IS PLACED: they are candidates, and each one is")
    print("  a printed number or a line of rules/nap.html.")
    _head()
    _row("printed", games)
    _row("17 dice at the boundary + day REC 8", games,
         NAPM_PREP_POOL=True, NAPM_REC=8)
    _row("17 dice at the boundary + day REC 10", games,
         NAPM_PREP_POOL=True, NAPM_REC=10)
    _row("day REC 8 + Targets 4 / 5 / 6", games, NAPM_REC=8,
         targets={"Written": 4, "Demonstration": 5, "Practical": 6})
    _row("day REC 10 + Targets 5 / 6 / 7", games, NAPM_REC=10,
         targets={"Written": 5, "Demonstration": 6, "Practical": 7})
    _row("17 dice + day REC 8 + Targets 5 / 6 / 7", games,
         NAPM_PREP_POOL=True, NAPM_REC=8,
         targets={"Written": 5, "Demonstration": 6, "Practical": 7})


# ---------------------------------------------------------------------------
# THE NRJ OVERLAY TIERS. Ported from batrev.py's tiers() on 2026-12-31.
#
# A TIER MUST NEVER MAKE ITS OWN GAME EASIER. That is the campaign's own
# rule - rules/nrj.html records NAP's Tier I doing exactly that and being
# fixed for it - and batrev.py has been the ONLY harness in this repository
# that ever checked it. Its tiers() prints a rung-by-tier table and a human
# reads the column, and that is how BAT caught a real inversion: an arm
# reading 27.2% at one Note against 26.2% at no tier.
#
# SO THE PORT ASSERTS IT INSTEAD OF PRINTING IT. This file's own standard is
# that a guard no test can reject is a guard nobody can trust, so
# tier_inversions() returns complaints, check() calls it, and prove_tiers()
# feeds it a bent table to show it rejects. The printed arm stays, because a
# complaint says THAT a tier inverted and the table says by how much.
#
# AND THE MEASURE IS REACH, NOT THE WIN RATE - which is the one thing that
# could not be copied across. Final Examination Day reads 0.0% at every rung
# as printed, so a win-rate comparison between two tiers is 0.0 against 0.0,
# and an assertion that cannot fail is not an assertion. What CAN see NAP's
# tiers is the rate at which a player survives the apprenticeship to reach
# the day at all - which is where Tier I's Following Setbacks and Tier II's
# Imposter Tasks act in the first place, so it is not a proxy, it is the
# phase the cards are in. Both columns are reported and both are asserted;
# the win one only starts carrying weight the day the day is winnable.
#
# WHAT THIS GUARD CANNOT SEE is the finale carryover, because there is none.
# Four Tier III Devious Opportunities print "Final Exam:" and all four still
# read correctly against this ending, and nap.final_exam() is where they are
# spent - a method Day replaces wholesale. So every figure this file has ever
# printed is a no-tier figure in the finale even when a tier is set, and that
# is a hole in the MODEL rather than in the cards. See arm_tiers' footer.

TIERS = ("none", "I", "II", "III")


def tier_cells(games, seed=20, stats=None):
    """Win and reach at every (rung, tier), one stream per rung.

    Every tier of a rung draws from the SAME seed, because a tier is read
    against its own solo cell and two streams would put noise between the
    two figures being compared. That is shared-seed-correlates-sweeps from
    the other side: here the correlation is the point, not the hazard.
    """
    out = {}
    for lvl in ORDER:
        for tier in TIERS:
            st = fresh()
            win = cell(lvl, games, seed, tier, st)
            reach = 100.0 * st["reached"] / max(1, st["games"])
            per = float(max(1, st["reached"]))
            out[(lvl, tier)] = (win, reach, st["cleared"] / per,
                               st["unfinished"] / per)
            if stats is not None:
                stats[(lvl, tier)] = st
    return out


# noise_band LIVES IN peg.py, because aosatt.py's tier guard needs the same
# answer and a statistical helper copied into two harnesses is two helpers.
# Its docstring carries the story of this file's own false positive.
noise_band = peg.noise_band


def tier_inversions(cells, games, sigma=3.0):
    """THE GUARD. No tier may stand above its own solo cell.

    IT CATCHES GROSS INVERSIONS AND NOT FINE ONES, and that is a limit worth
    stating rather than hiding: at 600 games a cell the band is about 8.7
    points, so BAT's own historical +1.0 would pass here. batrev.py's tiers()
    is a human reading a table, and a human who sees a consistent +1.0 across
    several arms is doing something no per-cell test can do. So the printed
    arm is not redundant with this - the assertion catches the kind of
    inversion that is a BUG, the table catches the kind that is a tuning
    question, and only the first can live in check().
    """
    slack = noise_band(games, sigma)
    bad = []
    for lvl in ORDER:
        base_win, base_reach = cells[(lvl, "none")][:2]
        for tier in TIERS[1:]:
            win, reach = cells[(lvl, tier)][:2]
            if reach > base_reach + slack:
                bad.append("%s tier %s REACHES the day %.1f%% against %.1f%%"
                           " at no tier (band %.1f)"
                           % (lvl, tier, reach, base_reach, slack))
            if win > base_win + slack:
                bad.append("%s tier %s WINS %.1f%% against %.1f%% at no tier"
                           " (band %.1f)" % (lvl, tier, win, base_win, slack))
    return bad


def prove_tiers():
    """Feed the guard a flat table and two bent ones, so its silence in
    check() means something. Proved to reject rather than assumed to."""
    flat = dict(((l, t), (10.0, 50.0, 1.0, 1.0))
                for l in ORDER for t in TIERS)
    out = []
    n = 2400
    if tier_inversions(flat, n):
        out.append("the tier guard complains about a flat table")
    # INSIDE the band must pass and OUTSIDE it must fail, because a guard
    # proved only on a gross case says nothing about where its edge is.
    band = noise_band(n)
    for d, want in ((band * 0.5, False), (band * 2.0, True)):
        bent = dict(flat)
        bent[("Hard", "III")] = (10.0, 50.0 + d, 1.0, 1.0)
        if bool(tier_inversions(bent, n)) is not want:
            out.append("the tier guard %s a reach gap of %.1f (band %.1f)"
                       % ("misses" if want else "fires on", d, band))
        bent = dict(flat)
        bent[("Easy", "I")] = (10.0 + d, 50.0, 1.0, 1.0)
        if bool(tier_inversions(bent, n)) is not want:
            out.append("the tier guard %s a win gap of %.1f (band %.1f)"
                       % ("misses" if want else "fires on", d, band))
    return out


def arm_tiers(games):
    """The NRJ overlay modules against Final Examination Day.

    Read the REACH column. The win column is 0.0 across the board as this
    ending is printed, and a table of zeroes says nothing about a tier.
    """
    print("  a tier must never make its own game easier."
          " %d games a cell, seed 20." % games)
    print("  two cells of this size differ by up to %.1f points on noise"
          " alone, so read" % noise_band(games))
    print("  a smaller gap as nothing. THE TABLE IS THE POINT; the"
          " assertion below only catches gross ones.")
    print("  %-10s %-6s %8s %8s   %6s %6s"
          % ("rung", "tier", "win", "reach", "clear", "unfin"))
    cells = tier_cells(games)
    for lvl in ORDER:
        for tier in TIERS:
            win, reach, clear, unfin = cells[(lvl, tier)]
            base = cells[(lvl, "none")][1]
            mark = "" if tier == "none" else "  %+5.1f" % (reach - base)
            print("  %-10s %-6s %7.1f%% %7.1f%% %7.2f %6.2f%s"
                  % (lvl, tier, win, reach, clear, unfin, mark))
        print()
        sys.stdout.flush()
    bad = tier_inversions(cells, games)
    if bad:
        print("  INVERTED - a tier is standing above its own solo cell:")
        for b in bad:
            print("    - %s" % b)
    else:
        print("  no tier stands above its own solo cell at any rung.")
    print()
    print("  THE FINALE CARRIES THE TIER SINCE 2027-01-01, and the reach")
    print("  column is no longer the whole of what a tier does here. The")
    print("  four Tier III coupons that print \"Final Exam:\" reached")
    print("  nothing until then - they are spent in nap.final_exam(), which")
    print("  Day replaces - so every tier III figure above this date was")
    print("  measured with NAP's only carryover switched off. `carry` is")
    print("  what they are worth; NAPM_COUPONS = \"none\" reproduces the old")
    print("  reading.")
    return cells


def arm_carry(games):
    """THE NRJ CARRYOVER: the four coupons whose text names the Final Exam.

    TWICE, AT THE PRINTED REC AND AT A LIVE ONE, which is this file's own
    standing rule: every shape dial here reads 0.0% at the printed REC
    because nothing wins at the printed REC, and a dial measured in a game
    nobody wins has not been measured. The live block runs NAPM_REC 12, the
    one cell found anywhere that lands this ladder.

    TIER III ONLY, BECAUSE THE CARDS ONLY EXIST THERE. A coupon arm at
    another tier measures nothing and would read as the clause being
    worthless - the zero that means "did not act here" and never "cannot
    act".

    ONE STREAM PER GAME, NOT ONE PER APPRENTICE. run() plays a whole cell
    off one Random, so a day that consumes a different amount of randomness
    moves every LATER game's apprenticeship; seeded per game, `reach` is
    identical down each block BY CONSTRUCTION, which makes it the control.
    The coupons are spent after Preparation and must not touch what comes
    before it.
    """
    print("  Tier III, %d games a cell, one stream per game." % games)
    print("  `reach` is the control: it must not move. `clear` is rows of")
    print("  three completed per day and `unfin` papers left at Evaluation,")
    print("  which are what can move when the win column cannot.")
    print("  held/spent are coupons PER DAY REACHED.")
    print()
    for label, kw in (("printed REC 3", {}),
                      ("NAPM_REC 12 - the landing cell", {"NAPM_REC": 12})):
        print("  %s" % label)
        print("    %-7s %8s %8s  %6s %6s  %6s %6s"
              % ("coupons", "win", "reach", "clear", "unfin",
                 "held", "spent"))
        for lvl in ORDER:
            base = None
            for how in NAPM_COUPON_MODES[::-1]:
                configure(NAPM_COUPONS=how, **kw)
                st = fresh()
                wins = n = 0
                old = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
                nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS[lvl]
                try:
                    each = max(1, games // len(APPS))
                    for ai, a in enumerate(APPS):
                        for k in range(each):
                            g = Game(a, "-1",
                                     random.Random(20000 + ai * 1000 + k),
                                     "III")
                            won = g.play()
                            wins += bool(won)
                            n += 1
                            _tally(st, g, won)
                finally:
                    nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = old
                per = float(max(1, st["reached"]))
                w = 100.0 * wins / n
                tail = "" if base is None else "  %+5.1f" % (w - base)
                if base is None:
                    base = w
                print("    %-7s %7.1f%% %7.1f%%  %6.2f %6.2f  %6.2f %6.2f%s"
                      % (how, w, 100.0 * st["reached"] / n,
                         st["cleared"] / per, st["unfinished"] / per,
                         st["coupons_held"] / per, st["coupons"] / per,
                         tail))
            print("    %-7s %s" % ("", "^ " + lvl))
            sys.stdout.flush()
        print()
    configure()
    print("  `none` is each block's baseline, so the signed column is what")
    print("  four printed cards are worth to a day that reaches them.")


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    games = int(sys.argv[2]) if len(sys.argv) > 2 else None
    started = time.time()
    if what == "check":
        return check()
    print("FINAL EXAMINATION DAY - %s. Nothing here places a cell." % what)
    print()
    if what == "peg":
        arm_peg(games or 1200)
    elif what == "shape":
        arm_shape(games or 1200)
    elif what == "policy":
        arm_policy(games or 600)
    elif what == "knowledge":
        arm_knowledge(games or 600)
    elif what == "dials":
        arm_dials(games or 600)
    elif what == "budget":
        arm_budget(games or 600)
    elif what == "fix":
        arm_fix(games or 600)
    elif what == "recovery":
        arm_recovery(games or 1200)
    elif what == "tiers":
        arm_tiers(games or 600)
    elif what == "carry":
        arm_carry(games or 600)
    else:
        print("arms: check peg shape policy budget recovery tiers carry "
              "fix dials knowledge")
        return 2
    print()
    print("  %.0fs" % (time.time() - started))
    return 0


if __name__ == "__main__":
    sys.exit(main())
