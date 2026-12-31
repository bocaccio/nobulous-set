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
NAPM_ADEPT_DIE = "weakest"
NAPM_ADEPT_DICE = ("weakest", "strongest")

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
                 "used", "values", "waived", "credits_on", "dice_on", "done")

    def __init__(self, idx):
        self.idx = idx
        self.subject, self.dot = nap.EXAMS[idx][0], nap.EXAMS[idx][1]
        self.fmt, self.cost = CARDS[idx]
        self.rule = CLAUSE_OVERRIDE.get(idx, nap.EXAMS[idx][3])
        self.target = FORMAT_SUCCESSES[self.fmt]
        self.used = []
        self.values = []
        self.waived = set()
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
        g.recover_color(nap.DOT_COLOR[row[0].dot])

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

    def _pay(self, live, partial=False):
        """Pay every paper's knowledge, or pay none of it.

        Credits first - a paper's own subject (aligned, and worth more
        nowhere else) before any other - then available dice from the WEAK
        end, because a die spent as knowledge is a die that cannot be
        rolled and the strong ones are worth keeping for the throwing.
        """
        g = self.g
        cred = dict(g.credits)
        dice = sorted(g.available, key=lambda c: EV[c])
        reserve = _d("NAPM_DIE_RESERVE")
        per_die = _d("NAPM_KNOWLEDGE_DIE")
        plan = []
        for p in live:
            cost = p.cost + self.surcharge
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

    # -- the rolling ------------------------------------------------------

    def _phase(self, live):
        """One strategy roll: up to STR commitments, then sweep and REC."""
        g = self.g
        spent = []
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
            values = self._reprice(p.rule, used,
                                   [roll(c, g.rng) for c in used])
            p.used += used
            p.values += values
            p.waived |= set(waived)
            spent += used
            if p.need() == 0 and p.met():
                p.done = True
            if all(q.done for q in live):
                break
        # 5. "Exhaust every die you committed to a paper during it, then
        # perform REC." Dice committed as KNOWLEDGE are not touched - they
        # are on their cards, not in `spent`, which is what the carve-out
        # means and the reason the sweep can be written this bluntly.
        g.exhausted += spent
        g.recover(g.rec)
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
    elif what == "dials":
        arm_dials(games or 600)
    elif what == "budget":
        arm_budget(games or 600)
    elif what == "fix":
        arm_fix(games or 600)
    else:
        print("arms: check peg shape policy budget fix dials")
        return 2
    print()
    print("  %.0fs" % (time.time() - started))
    return 0


if __name__ == "__main__":
    sys.exit(main())
