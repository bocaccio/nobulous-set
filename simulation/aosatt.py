"""THE ATTRITION FINALE - the first model of the ending AoS actually plays.

`rules/aos.html` has described this finale since 2026-12-27 and the table
has dealt it since 2026-12-26. Until this file nothing modelled it, which
is why AGENTS.md says of every AoS figure in the repository that it was
measured through the STAGES ending - the one the book stopped describing.
So the AoS ladder peg.LADDERS publishes is not this game's ladder, and
nothing here should be read as confirming or refuting it: it is a FIRST
measurement of a different ending, against the same peg.

AND IT DOES NOT TYPE THAT LADDER EITHER. check_app_sync.py refuses any
simulation/*.py but peg.py carrying all four of a published ladder's figures
on one line, and the first draft of this docstring tripped it - quoting the
ending this file REPLACES is as stale-able as quoting the peg. Read both out
of peg.py; simulation/aosatt.txt is where the comparison is written down,
dated.

WHY IT IS A FILE AND NOT A DIAL. `simulation/aos.py` carries the stages
finale and the mission rework, and it cannot represent this one:

    - dice DEPLETE. Committed dice exhaust whether they hit or not and
      Recovery returns a fixed few; aos.py's finale returns the whole
      allocation (FINALE_DICE_RETURN) or at best shrinks a pool it never
      measured - 42% of its finales never lose a die at all.
    - threats are DELAYED, never cleared. aos.py's threats are removed at
      3 successes; here the five cards never leave the table.
    - PROGRAMS reach the finale. aos.py's finale resolves Assembly BACKS
      and the Programs you installed are spent; here they are the fuel,
      Regulated 3 then Overheated 2 then gone.
    - the win condition is EVERY mission, not an allowance.

AGENTS.md says it in as many words: "It is a new model beside `aos.py`,
not a guard inside `_finale_*`."

HOW IT REUSES CONSTRUCTION, WHICH IS THE POINT. Construction is UNCHANGED -
Jon, 2026-12-26: "the construction phase stays as previously designed" - and
the finale inherits its result, so this file must not re-implement it. It
subclasses `aos.Game` and overrides ONE method, `_finale_missions`, which
`play()` calls at the construction boundary when `FINALE_MODE` is
"missions". Nothing else in `aos.py` reads that dial (checked: one call
site), so the mode is a pure hook here and the construction phase that runs
is byte-for-byte the shipped one. `check()` proves that by running both
classes on identical seeds and asserting the same Assemblies get built.

WHAT CARRIES OVER, and it is a short list the rulebook fixes: the three
Assemblies with their installed Programs, each on the face construction left
it; REC and STR; Health, floored at 3. NOT the dice - "All 17 unit dice are
available" - and not the technician, whose abilities stop at construction.

EVERY NUMBER IN THE FINALE IS TYPED, and it is typed FROM THE RULEBOOK and
the cards, which `generator/build_aosfinale.py` holds to each other. That is
the opposite of the usual direction in this repository: normally the build
script reads the model. Here the components shipped first and the model came
second, so ATT_* below is a transcription, and `check()` asserts the ones
the generator also carries rather than trusting the comment.

    python aosatt.py check      the hook is inert; construction is shipped
    python aosatt.py peg        the four rungs against the peg
    python aosatt.py shape      where the games are lost, by rung
    python aosatt.py policy     what reading the board is worth
    python aosatt.py dials      the open numbers, one at a time

READ `peg` AND `shape` TOGETHER. A ladder that lands in band on a finale
where one loss condition never fires is the FINALE_ROW_GAPS result again -
see AGENTS.md - so an arm's level means nothing without the share of games
each loss condition took.

EVERY ARM SHARES ITS SEEDS, so differences are paired. Nothing here places
a cell: take candidates from a sweep, never numbers.
"""
import collections
import math
import random
import sys

import aos
import peg
from dice import COLORS, EV, EV_REROLL, roll

# THE PEG, DERIVED AND NEVER TYPED. peg.py says of its own table "DERIVED,
# NEVER TYPED... there is nothing here for a hand to copy out of step", and
# check_app_sync.py refuses any simulation/*.py but peg.py carrying all four
# of a published ladder's figures on one line. aosrow.py tripped that check
# on 2026-12-22 and the check was right.
PEG = peg.house_tuple()
BAR = 2.1          # the bar all three shipped families were placed against
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")

GAMES = 1500
SEED = 70000


# ---------------------------------------------------------------------------
# THE RULES, as rules/aos.html and the AoSF_* cards print them.
#
# TRANSCRIBED, AND SAYING SO. generator/build_aosfinale.py carries THREATS,
# PAYLOAD, THREAT_FLIP, PROG_REGULATED, PROG_OVERHEATED and MISSION_FAIL_HP
# as its own typed constants, with a comment admitting they are typed
# because no model existed. This file is that model, and the honest move
# while the cards are already printed is to transcribe the same figures and
# CHECK them against the generator - see check() - rather than to declare
# the model their owner and quietly diverge from the box.
ATT_THREATS = 5          # cards in the row, never removed
ATT_PAYLOAD = 3          # the stack; the 4th advance finds none to discard
# 4 SINCE 2026-12-27, AND IT IS A PRINTED NUMBER AND NOT A DIAL. It was 3,
# and at 3 the four weakest dice in the game make 3.33 successes, so treading
# water was affordable at any pool size and the last act never ended: 76.9%
# of a Nobulous finale with 96% of it forced. by_grind() tried five clocks and
# this was the only one that worked. Jon took it the same day; the five
# AoSF_Threats cards and rules/aos.html moved with it, and check() compares
# this constant against build_aosfinale.THREAT_FLIP in both directions.
ATT_FLIP_COST = 4        # successes that turn one Imminent back to Approaching
ATT_PROG_REG = 3         # successes a Regulated Program pays
ATT_PROG_OVER = 2        # ...and an Overheated one, before it leaves the game
ATT_FAIL_HP = 1          # Health a failed mission costs
ATT_HP_FLOOR = 3         # "If your Health is below 3, raise it to 3"
ATT_RATCHET = 1          # fewer Approaching at each reset...
ATT_RATCHET_FLOOR = 1    # ...never fewer than this

# THE RUNG'S TWO NUMBERS. The difficulty sets how many missions the run
# demands and how many threat cards start Approaching, and nothing else:
# the Program mix is aos.LEVELS, unchanged, because construction is.
ATT_MISSIONS = {"Easy": 3, "Standard": 4, "Hard": 5, "Nobulous": 6}
ATT_APPROACH = {"Easy": 4, "Standard": 3, "Hard": 2, "Nobulous": 1}

# (target, clause) - the eight printed missions, in Target order as the
# rulebook's table prints them. The clause names are this file's.
MISSIONS = (
    (5, "deadweight"),      # when revealed, flip the rightmost Approaching
    (6, "nopurple"),        # no purple dice may be committed
    (6, "longhaul"),        # set aside; attempt after all others
    (7, "onestr"),          # only 1 roll, whatever your STR
    (7, "tunnel"),          # on success, flip 1 Imminent to Approaching
    (8, "shoulder"),        # on success, skip Advance this turn
    (8, "openground"),      # on success, recover 3 dice
    (9, "noreturn"),        # on failure, lose 2 HP instead of 1
)

# name -> the printed finale effect. Keyed by the Assembly's own name so the
# table is readable beside the card; aos.ALL_ASSEMBLIES is the order.
#
# AND THE COVERT SENSOR ARRAY'S ENTRY IS WORTH 22 POINTS OF FINALE AT
# NOBULOUS, measured 2026-12-31 by by_tiers(). It DISPLACES the standard
# Sensor Array at Tier III, and "erase" is not the job "earlywarning" was
# doing: Early Warning is row control and the threat row is the Nobulous
# loss condition. Give the Covert card earlywarning and FIN goes 32.8% to
# 55.1% with REACH unmoved at 16.9%. The gradient is the proof - dFIN -1.0
# / -2.0 / -5.7 / -20.7 up the ladder, which is exactly where the row bites.
# The effect is a printed card and a ruling of 2026-12-27, so nothing here
# places anything; see aosatt.txt.
EFFECTS = {
    "Drive Train":        "momentum",    # skip Advance, recover 2
    "Control Array":      "finecontrol",  # +1 STR for the rest
    "Balance Gyro":       "steady",      # +2 HP
    "Sensor Array":       "earlywarning",  # flip 2 Imminent
    "Load Frame":         "reinforce",   # return 1 payload card, flip 2
    "Power Regulator":    "current",     # +1 REC, recover 4 now
    "Articulated Arm":    "extrahands",  # next mission: up to 2 extra Programs
    "Traction Module":    "treads",      # recover 6
    "Covert Sensor Array": "erase",      # return 1 removed Program, Overheated
}


# ---------------------------------------------------------------------------
# THE POLICY DIALS. Everything above is printed; everything here is a choice
# this model makes on the player's behalf, and each one is a thing a sweep
# can move. Keep the two lists apart: a printed number that drifts is a
# component bug, a policy number that drifts is a different player.
ATT_COMMIT_MARGIN = 1.0   # successes of slack a commitment aims for
# THE DEFAULT PLAYER FOLLOWS THE BOOK, and on 2026-12-27 the book moved. It
# advised "two or more is what moves the clock" and the first version of this
# file encoded that, measuring 3.89 mean |off| against 2.81 for a player who
# ignored the advice. That was a finding about the ADVICE, so the SENTENCE
# was corrected rather than the player, and these defaults now encode what
# the corrected book teaches. "soon" with want 2 reproduces the old reading.
#   THIS IS NOT A RE-DEFAULT TO FLATTER A FIGURE. The rule is that the
# default player plays the game as its own rulebook teaches it; the default
# moved because the book moved, the old reading is still an arm in `policy`
# and in `peg`, and it is still named.
ATT_THREAT_WANT = 3       # flips a threat turn buys when it means to GAIN
ATT_SURVIVE_WANT = 1      # ...and when the empty stack means it must SURVIVE
# A CANDIDATE REPAIR FOR THE FORCED GRIND, DEFAULTED OFF AND PRINTED NOWHERE.
# With the stack empty the row filling ends the game, and treading water is
# nearly free, so the finale has NO CLOCK: see by_pace(). This arm makes the
# row filling cost 1 Health instead of ending the game, which hands the
# existing second loss condition the job the payload has finished doing. It
# is a measurement, not a proposal - no card prints it.
ATT_GRIND_HP = 0
ATT_PROGRAM = "cheapest"  # which Program to spend: cheapest / strongest / none
ATT_PROGRAMS = ("cheapest", "strongest", "none")
ATT_EFFECTS = True        # fire the Assembly effects at all
ATT_CLAUSES = True        # apply the mission clauses at all
ATT_POLICY = "read"       # read / always_mission / always_threat
ATT_POLICIES = ("read", "always_mission", "always_threat")
ATT_THREAT_FLOOR = 1      # buy time when this many cards are still Approaching
# WHEN TO SPEND A TURN ON THE ROW. "last" is what rules/aos.html teaches
# since 2026-12-27 - do not hold the row, spend the payload, and defend only
# once the stack is empty, where running in place IS survival. "soon" is the
# sidebar it replaced, which advised buying the row back whenever it was
# about to fill; it is kept as an arm because every figure measured before
# that day was measured through it.
ATT_THREAT_WHEN = "last"
ATT_THREAT_WHENS = ("soon", "last")
ATT_POOL = None           # None = the printed 17; a number overrides it
ATT_REC = None            # None = whatever construction left; a number overrides

# ROOT ACCESS, THE ONE NRJ CARD WHOSE TEXT NAMES THIS FINALE. Tier III's
# sixth Backdoor Routine prints "In the finale, treat one failed element OR
# MISSION as successful" - the second half added 2026-12-27 - and until
# 2027-01-01 it reached nothing. aos.py spends the charge at
# `deck == "Advanced"`, this ending runs no Advanced Program, and nothing
# else touches bkd["root"]: a Routine claimed in construction arrived at the
# boundary held and unspent and sat there for the whole finale. The card was
# printed, the clause was live at the table, and the model played a game in
# which it did not exist. THAT IS NOT A TUNING QUESTION - it is the one place
# the campaign reaches this ending, so every tier III figure recorded before
# today was measured with AoS's only carryover switched off.
#
# A MISSION IS WORTH FAR MORE HERE THAN AN ELEMENT IS THERE. aos.py prices
# the element half at +1.6 against a Tier II trough of 28.2%; a mission
# treated as successful LEAVES THE DEMAND, fires its own clause AND its
# Assembly effect, and does not charge ATT_FAIL_HP from a floor of 3. One
# charge, one mission, and the win condition is every mission - so the same
# card is a Health saver in construction and a whole turn in the finale.
#
#   spend  the first failed mission becomes a completion. aos.py's own
#          idiom for this card, and spend_backdoor()'s default.
#   last   hold it until the Health this failure costs would end the game,
#          which is spend_backdoor()'s "last" arm. A card with only a greedy
#          policy has no interval, and a decision is priced by the gap
#          between playing it well and not looking.
#   none   the clause never reaches. What every figure in aosatt.txt dated
#          before 2027-01-01 was measured through, so it is how one of them
#          is reproduced - not a design option.
ATT_ROOT = "spend"
ATT_ROOTS = ("spend", "last", "none")

# WHAT AN ASSEMBLY BECOMES AT THE FINALE, per card. {name: effect key or
# None} overriding EFFECTS for one game, which is the shape a TIER III
# ASSEMBLY SWAP has: the Build front is untouched - construction is 11 to 17
# points too hard at every rung, so a swap that moved a Build slot would move
# the wrong phase - and only the finale stage the card becomes differs. That
# is generator/aos.py's own description of the Covert Sensor Array, the one
# swap the game already prints.
#
# ONE DIAL FOR BOTH JOBS. None blanks the effect, which is the CEILING of a
# swap and prices the card's whole contribution; a key substitutes another of
# the nine, which is a swap proper. EFFECTS itself is untouched, so the
# distinctness that check() asserts still holds and a swap is free to collide
# at run time - a collision is exactly what the Covert Sensor Array's first
# attrition version was, and what this dial is for measuring.
ATT_EFFECT_SWAP = {}

_DEFAULTS = dict(ATT_COMMIT_MARGIN=1.0, ATT_THREAT_WANT=3,
                 ATT_SURVIVE_WANT=1, ATT_GRIND_HP=0,
                 ATT_PROGRAM="cheapest", ATT_EFFECTS=True, ATT_CLAUSES=True,
                 ATT_POLICY="read", ATT_THREAT_FLOOR=1,
                 ATT_THREAT_WHEN="last", ATT_RATCHET_FLOOR=1,
                 ATT_POOL=None, ATT_ROOT="spend", ATT_EFFECT_SWAP={},
                 ATT_REC=None, ATT_MISSIONS=dict(ATT_MISSIONS),
                 ATT_APPROACH=dict(ATT_APPROACH), ATT_FLIP_COST=4,
                 ATT_PAYLOAD=3, ATT_PROG_REG=3, ATT_PROG_OVER=2,
                 ATT_FAIL_HP=1, ATT_HP_FLOOR=3)


def configure(**kw):
    """Point aos.play() at this file's finale, then apply an arm's dials.

    IDEMPOTENT, AND THAT IS A RULE HERE. AGENTS.md records a whole day lost
    to a configure() that was not: three_element_hard() read a table it then
    rewrote, so a figure depended on how many times setup had run. This one
    only assigns, and check() asserts two calls leave the module equal.

    AND IT RESETS EVERY DIAL IT OWNS. aosrow.py's first version let an arm
    that named no row dial inherit the previous arm's - the tell was a
    baseline line and an arm line agreeing to the decimal - so the defaults
    go on before the kwargs, every time. The BASELINE arm is where that
    lands first, because it is the arm that names nothing.
    """
    mod = sys.modules[__name__]
    for k, v in _DEFAULTS.items():
        setattr(mod, k, dict(v) if isinstance(v, dict) else v)
    # THE HOOK. aos.play() dispatches on this one dial and nothing else in
    # aos.py reads it, so setting it here routes the boundary into Finale
    # and changes no part of construction.
    aos.FINALE_MODE = "missions"
    for k, v in kw.items():
        assert hasattr(mod, k), k
        setattr(mod, k, v)


def _d(name):
    """Read a dial live, so a sweep's setattr is seen inside a game."""
    return getattr(sys.modules[__name__], name)


def turns_before_loss(rung):
    """How many turns the row gives if no card is ever flipped back.

    THE ONE PIECE OF ARITHMETIC THE BOOK PRINTS AND THIS FILE OWNS. Each
    cycle is as long as the Approaching count it reset to, the ratchet
    shortens the next one, and the payload absorbs ATT_PAYLOAD advances
    before the next one loses - so the time the finale gives you is the sum
    of the first ATT_PAYLOAD + 1 cycles.

    IT IS DERIVED BECAUSE THE BOOK GOT IT WRONG. rules/aos.html said "the
    first cycle is seven turns of runway and the last is four" until
    2026-12-27; at Standard the first cycle is THREE turns, the last is one,
    and seven is the TOTAL. check() holds the book to this function, so the
    row of figures in the book cannot survive a change to the ratchet, the
    payload depth or a rung's Approaching count.
    """
    a = _d("ATT_APPROACH")[rung]
    return sum(max(_d("ATT_RATCHET_FLOOR"), a - i * _d("ATT_RATCHET"))
               for i in range(_d("ATT_PAYLOAD") + 1))


# ---------------------------------------------------------------------------

class Finale(object):
    """One attrition finale, played out turn by turn.

    `game` is the aos.Game that just finished construction; `adv` is its
    three built Assemblies, as indices into aos.ALL_ASSEMBLIES.
    """

    def __init__(self, game, adv):
        self.g = game
        self.rng = game.rng
        self.adv = list(adv)
        # ---- what construction hands over
        self.hp = max(game.hp, _d("ATT_HP_FLOOR"))
        self.str_ = game.str_
        self.rec = _d("ATT_REC") if _d("ATT_REC") is not None else game.rec
        # THE POOL IS NOT CARRIED. "Take the pool. All 17 unit dice are
        # available" - the finale starts full however construction ended,
        # which is one of the two refunds at this boundary and is the
        # ladder-compressing shape AGENTS.md has a name for. Nothing has
        # measured it; `dials` has an arm that turns it off.
        n = _d("ATT_POOL")
        self.pool = aos.fresh_dice() if n is None else aos.fresh_dice()[:n]
        self.spent = []
        # ---- the Programs, each on the face construction left it
        #
        # ONE ENTRY PER INSTALLED PROGRAM, tagged with the Assembly it sits
        # in, because the Assembly's EFFECT fires off the Program you spend.
        # game.slots_over is the face: True is Overheated, and AGENTS.md
        # records that the model used to discard this - a Program that
        # failed an element and was installed anyway was never marked, and
        # nothing read an installed card's face until the finale made it
        # load-bearing. It is load-bearing here: an Overheated Program is
        # worth 2 once against a Regulated one's 3 then 2.
        self.fuel = []
        for ix in self.adv:
            for k, pid in enumerate(game.slots[ix]):
                if pid is None:
                    continue
                self.fuel.append({"asm": ix, "pid": pid,
                                  "over": bool(game.slots_over[ix][k])})
        self.removed = []
        swap = _d("ATT_EFFECT_SWAP")
        self.effects = {}
        for ix in self.adv:
            name = aos.ALL_ASSEMBLIES[ix][0]
            self.effects[ix] = (swap[name] if name in swap
                                else EFFECTS.get(name))
        self.used = set()
        self.extra_programs = 0
        # ---- the row: True is Approaching, False is Imminent.
        #
        # LEFT TO RIGHT, AND THE ORDER MATTERS. Advance turns "the rightmost
        # Approaching card" and Dead Weight turns the same one, so the row is
        # a list and not a count - a count would make Dead Weight free
        # whenever an Approaching card existed anywhere.
        rung = game.deck if game.deck in ATT_APPROACH else "Standard"
        self.reset_to = _d("ATT_APPROACH")[rung]
        self.row = [i < self.reset_to for i in range(ATT_THREATS)]
        self.payload = _d("ATT_PAYLOAD")
        # ---- the demand
        deck = list(MISSIONS)
        self.rng.shuffle(deck)
        self.todo = deck[:_d("ATT_MISSIONS")[rung]]
        self.aside = []
        self.skip_advance = False
        # THE ENDGAME AFTER THE STACK EMPTIES, instrumented because a
        # structural claim was made about it and turned out to be WRONG. The
        # claim: once the last payload card is discarded the row stands at
        # ATT_RATCHET_FLOOR, so every turn not spent on the row advances a
        # payload with nothing to discard, and no further mission can ever be
        # attempted. The arithmetic is right and the inference is not - see
        # by_dead() for what the counters actually say.
        self.empty_turn = None
        self.stat = collections.Counter()
        self.stat["dealt"] = len(self.todo)
        # ROOT ACCESS CARRIES OVER, AND IT IS THE ONLY NRJ CARD THAT DOES.
        # claim_backdoor() is gated on tier III, so bkd is empty at every
        # other tier and this reads 0 without a test for the tier here -
        # which is the right shape: the gate belongs to the card, not to the
        # finale. `held` is counted separately from `spent` because a charge
        # that arrives and is never used is a different finding from one
        # that never arrives.
        self.root = 1 if (_d("ATT_ROOT") != "none"
                          and game.bkd.get("root")) else 0
        self.stat["root_held"] += self.root

    # -------------------------------------------------------------- the row

    def approaching(self):
        return sum(1 for c in self.row if c)

    def flip_up(self, n=1):
        """Turn n Imminent cards back to Approaching. Leftovers are lost."""
        done = 0
        for i in range(len(self.row)):
            if done >= n:
                break
            if not self.row[i]:
                self.row[i] = True
                done += 1
        self.stat["flipped"] += done
        return done

    def flip_down(self):
        """Turn the rightmost Approaching card to Imminent, and settle.

        RETURNS False WHEN THAT LOSES THE GAME. Advance and Dead Weight share
        this, which is the rulebook's own wording - "If Dead Weight turns the
        last Approaching card, the payload advances and the row resets
        exactly as it would at Advance" - and sharing it is the only way the
        clause cannot drift from the step it imitates.
        """
        for i in range(len(self.row) - 1, -1, -1):
            if self.row[i]:
                self.row[i] = False
                break
        if any(self.row):
            return True
        # Every card Imminent: the payload takes a hit and the row resets,
        # one fewer Approaching than the last reset, floored.
        self.payload -= 1
        self.stat["advances"] += 1
        if self.payload < 0:
            if _d("ATT_GRIND_HP"):
                # THE ARM, not the printed rule. The advance that finds
                # nothing to discard costs Health instead of ending the game,
                # so the grind runs down a resource that construction set and
                # the finale cannot refill.
                self.payload = 0
                self.hp -= _d("ATT_GRIND_HP")
                self.stat["grind_hp"] += _d("ATT_GRIND_HP")
                if self.hp < 1:
                    self.stat["lost_hp"] = 1
                    return False
                return True
            self.stat["lost_payload"] = 1
            return False
        if self.payload == 0 and self.empty_turn is None:
            self.empty_turn = self.stat["turns"]
            self.stat["empty"] = 1
            if self.todo or self.aside:
                self.stat["empty_work"] = 1
                self.stat["empty_left"] = len(self.todo) + len(self.aside)
        self.reset_to = max(_d("ATT_RATCHET_FLOOR"),
                            self.reset_to - _d("ATT_RATCHET"))
        self.row = [i < self.reset_to for i in range(len(self.row))]
        return True

    # ------------------------------------------------------------- the dice

    def take(self, n, ban=None):
        """Commit n dice from the pool, strongest first, minus a banned colour.

        STRONGEST FIRST is dice.best_first, the ordering every policy in this
        repository uses. It is also the one that makes Sealed Corridor bite:
        purple is the best die, so banning it costs more than a quarter of
        the pool's strength.
        """
        avail = [c for c in self.pool if c != ban]
        avail.sort(key=lambda c: -EV[c])
        got = avail[:max(0, n)]
        for c in got:
            self.pool.remove(c)
        self.spent += got
        self.stat["committed"] += len(got)
        if self.empty_turn is not None:
            self.stat["after_committed"] += len(got)
        return got

    def recover(self, n):
        """Return n exhausted dice to the pool, strongest first."""
        self.spent.sort(key=lambda c: -EV[c])
        back = self.spent[:max(0, n)]
        self.spent = self.spent[len(back):]
        self.pool += back
        self.stat["recovered"] += len(back)
        if self.empty_turn is not None:
            self.stat["after_recovered"] += len(back)
        return len(back)

    def _per_die(self, rolls):
        return EV_REROLL["purple"] if rolls > 1 else EV["purple"]

    def pool_power(self):
        """What the pool could produce if the whole of it were committed.

        THE POOL IS HETEROGENEOUS and the strong dice go first, so a count of
        dice is not a count of successes: 17 dice are worth 13.1 at STR 2 and
        the last four of them a third of that. Every "can I afford this?"
        question here reads this and not len(self.pool).
        """
        key = EV_REROLL if self.str_ > 1 else EV
        return sum(key[c] for c in self.pool)

    def attempt(self, need, rolls, ban=None):
        """20 Strong's own roll: keep the hits, add dice, re-roll the rest.

        THIS IS NOT CONSTRUCTION'S ROLL, and the difference is the whole
        reason the finale needed its own model. AoS construction allocates
        dice to elements before rolling and an extra STR roll re-rolls a
        whole element; here you commit, keep what hit, may ADD from the pool,
        and re-roll only the blanks - the core rule, and the one BAT prints.
        v2 flags it: "The STR roll differs from AoS construction."

        Returns (successes, dice committed). Every committed die is spent
        whether it hit or not; the caller exhausts them.
        """
        if need <= 0:
            return 0, 0
        margin = _d("ATT_COMMIT_MARGIN")
        per = self._per_die(rolls)
        live = self.take(int(math.ceil((need + margin) / per)), ban=ban)
        n = len(live)
        kept = 0
        for r in range(max(1, rolls)):
            res = [roll(c, self.rng) for c in live]
            kept += sum(v for v in res if v >= 1)
            # KEEP EVERY DIE THAT SCORED, which is the plain reading of "set
            # aside the hits you want to keep" and is not always optimal: a
            # purple 1 re-rolls to 1.17 expected and a yellow 1 to 0.50, so a
            # sharper player keeps yellow hits and gambles purple ones. The
            # plain rule is the one a table plays and the one this model
            # prices; a dial for the sharper rule is an open question, not a
            # default.
            live = [c for c, v in zip(live, res) if v == 0]
            if kept >= need or r >= rolls - 1:
                break
            short = need - kept
            want = int(math.ceil(short / per)) - len(live)
            if want > 0:
                add = self.take(want, ban=ban)
                live += add
                n += len(add)
        return kept, n

    # ---------------------------------------------------------- the mission

    def program_for(self, target):
        """Pick the Program to spend, and say what it pays.

        CHEAPEST SPENDS THE PERISHABLE FUEL FIRST. An Overheated Program is
        worth 2 once; a Regulated one is worth 3 and then 2, so spending the
        Overheated card keeps five successes on the table and spending the
        Regulated card keeps two. That is the policy the design implies -
        "a Program is optional", "dice pay about two thirds" - and
        `strongest` is its opposite arm, kept so the choice has a price.
        """
        how = _d("ATT_PROGRAM")
        if how == "none" or not self.fuel:
            return None
        over = [f for f in self.fuel if f["over"]]
        reg = [f for f in self.fuel if not f["over"]]
        if how == "strongest":
            order = reg + over
        else:
            order = over + reg
        # PREFER AN ASSEMBLY WHOSE EFFECT IS STILL UNUSED, among equals. The
        # effect fires off the Program you spend, so which card you draw from
        # is a real choice and a trio with a spent Assembly has fewer of them.
        order.sort(key=lambda f: (f["asm"] in self.used,))
        return order[0]

    def spend(self, f):
        """Spend a Program: Regulated pays and flips, Overheated pays and goes."""
        if f["over"]:
            self.fuel.remove(f)
            self.removed.append(f)
            self.stat["burned"] += 1
            return _d("ATT_PROG_OVER")
        f["over"] = True
        self.stat["overheated"] += 1
        return _d("ATT_PROG_REG")

    def do_mission(self):
        """Attempt the revealed mission. Returns False when the game is lost."""
        target, clause = self.todo[0]
        if not _d("ATT_CLAUSES"):
            clause = None
        rolls = 1 if clause == "onestr" else self.str_
        ban = "purple" if clause == "nopurple" else None
        paid = 0
        spent = []
        f = self.program_for(target)
        if f is not None:
            paid += self.spend(f)
            spent.append(f)
            # Extra Hands: up to 2 more Programs on this mission only.
            while self.extra_programs > 0 and paid < target and self.fuel:
                g = self.program_for(target)
                if g is None:
                    break
                paid += self.spend(g)
                spent.append(g)
                self.extra_programs -= 1
        got, _n = self.attempt(target - paid, rolls, ban=ban)
        self.stat["missions"] += 1
        if got + paid < target:
            # ROOT ACCESS: "treat one failed ... mission as successful." The
            # dice and the Program are spent either way - the charge buys the
            # OUTCOME and not the attempt - so the card leaves the demand and
            # its clause and Assembly effect fire below exactly as a real
            # completion's do. That is what "as successful" says, and it is
            # why one charge is worth a whole mission here rather than the
            # 1 Health the failure would have cost.
            if self.root and self._root_now(clause):
                self.root = 0
                self.stat["root_spent"] += 1
            else:
                self.stat["failed"] += 1
                self.hp -= 2 if clause == "noreturn" else _d("ATT_FAIL_HP")
                if self.hp <= 0:
                    self.stat["lost_health"] = 1
                    return False
                return True
        # Complete. The card leaves the demand; its on-success clause and the
        # Assembly effect both fire now.
        self.todo.pop(0)
        self.stat["completed"] += 1
        if self.empty_turn is not None:
            # A MISSION COMPLETED WITH AN EMPTY STACK. The structural claim
            # says this costs a skip-Advance - Momentum or Hard Shoulder -
            # because any other turn spent on a mission ends the game at
            # Advance. Counted rather than assumed.
            self.stat["after_done"] += 1
        if clause == "tunnel":
            self.flip_up(1)
        elif clause == "shoulder":
            self.skip_advance = True
        elif clause == "openground":
            self.recover(3)
        if _d("ATT_EFFECTS") and spent:
            self.fire(spent[0]["asm"])
        return True

    def _root_now(self, clause):
        """Spend the Root Access charge on THIS failed mission?

        "last" is not obviously the cautious arm. Holding the charge for the
        failure that would end the game saves a life; spending it on the
        first failure saves a MISSION, and the win condition is every
        mission - so the greedy arm buys progress and the patient one buys
        survival, which is the same trade the payload stack is. Measured in
        `carry`.
        """
        how = _d("ATT_ROOT")
        if how == "none":
            return False
        if how == "last":
            cost = 2 if clause == "noreturn" else _d("ATT_FAIL_HP")
            return self.hp - cost <= 0
        return True

    def reveal(self):
        """Reveal the top mission and resolve a `when revealed` clause.

        Returns False when revealing loses the game, which Dead Weight can
        do: it turns the rightmost Approaching card, and if that was the
        last one the payload advances exactly as it would at Advance.
        """
        while self.todo:
            _t, clause = self.todo[0]
            if not _d("ATT_CLAUSES"):
                return True
            if clause == "longhaul" and len(self.todo) > 1:
                # "Set this mission aside and reveal another. Attempt it
                # after all other missions."
                #
                # ONLY WHILE THERE IS ANOTHER TO REVEAL. The first version
                # dropped the condition and the card set itself aside for
                # ever: once The Long Haul was the last mission, every turn
                # revealed it, moved it back to `aside` and ended the turn
                # with an empty demand, so 137 finales of 256 ended in none of
                # the three states - neither won nor lost. "Attempt it after
                # all other missions" is the second half of the clause and it
                # is the half that makes it finite.
                self.aside.append(self.todo.pop(0))
                continue
            if clause == "deadweight" and not self.stat["dw"]:
                self.stat["dw"] = 1
                return self.flip_down()
            return True
        return True

    # ---------------------------------------------------------- the effects

    def fire(self, ix):
        """Use an Assembly's effect, once per finale, if it is worth using.

        WORTH USING IS THE WHOLE OF THE TIMING, and it is a policy. The card
        is spent for good, so a model that fires on sight prices a different
        player from one that holds - aos.py carries the same choice as
        FINALE_EFFECT_TIMING. The test here is cheap and local: fire when the
        effect does something now, otherwise keep the card. Nothing holds an
        effect for a better moment it can see coming, which is a real gap and
        an open question rather than a claim.
        """
        if ix in self.used:
            return
        fx = self.effects.get(ix)
        if fx is None:
            return
        low = len(self.pool) <= 6
        if fx == "momentum" and self.approaching() <= 1:
            self.skip_advance = True
            self.recover(2)
        elif fx == "steady" and self.hp <= 2:
            self.hp += 2
        elif fx == "earlywarning" and self.approaching() <= 2:
            self.flip_up(2)
        elif fx == "reinforce" and self.payload < _d("ATT_PAYLOAD"):
            self.payload += 1
            self.flip_up(2)
        elif fx == "current":
            self.rec += 1
            self.recover(4)
        elif fx == "finecontrol":
            self.str_ += 1
        elif fx == "treads" and low:
            self.recover(6)
        elif fx == "extrahands" and self.todo and self.todo[0][0] >= 8:
            self.extra_programs = 2
        elif fx == "erase" and self.removed:
            back = self.removed.pop(0)
            back["over"] = True
            self.fuel.append(back)
        else:
            return      # held, and still available
        self.used.add(ix)
        self.stat["effects"] += 1

    # ------------------------------------------------------------- the turn

    def threat_want(self):
        """How many flips this threat turn is trying to buy.

        SURVIVAL AND GAIN ARE DIFFERENT NUMBERS, which the first version of
        this file missed: it asked for ATT_THREAT_WANT on every threat turn,
        so on the turn that actually mattered it committed for two flips and
        REFUSED TO DEFEND AT ALL when it could not afford six successes.
        rules/aos.html is explicit that this is wrong - "once the stack is
        empty, running in place becomes the whole game: on that turn one flip
        is a turn you survive" - because a flip plus the Advance leaves the
        row exactly where it was, which is all survival needs. Gaining time is
        the other thing, and it takes three.
        """
        return (_d("ATT_SURVIVE_WANT") if self.payload <= 0
                else _d("ATT_THREAT_WANT"))

    def want_threat(self):
        """Commit to the row this turn, or to the mission?

        THE SHAPE OF THE DECISION, and it is one number: Advance turns a card
        every single turn, so the Approaching count IS the turns left before
        the payload takes a hit. Buying time is worth it when that count has
        run down to the floor; otherwise the row is affordable and the work
        is not, which the rulebook states as the whole of the decision.
        """
        pol = _d("ATT_POLICY")
        if pol == "always_mission":
            return False
        if pol == "always_threat":
            return bool(self.todo)
        if not self.todo:
            return False
        # The last mission wins the game outright, so take it if the pool can
        # pay for it at all - there is no row left to lose to.
        if len(self.todo) == 1 and self.pool_power() >= 2.0:
            return False
        if self.approaching() > _d("ATT_THREAT_FLOOR"):
            return False
        # AND, UNDER "last", ONLY WHEN THE ADVANCE WOULD END THE GAME. The
        # row costs a turn and about eight dice to save ONE payload card,
        # and a stack of three is three cards you are allowed to spend. So
        # defending the row early buys a card you were never going to need;
        # the arithmetic only turns round on the last one, where the card
        # being saved is the game. This is the arm that asks whether the
        # rulebook's own advice - "two or more is what moves the clock" - is
        # advice worth taking.
        if _d("ATT_THREAT_WHEN") == "last" and self.payload > 0:
            return False
        # AND ONLY IF THE TURN BUYS TIME. The rulebook is explicit that one
        # flip treads water - "a threat turn that buys back one card has
        # bought nothing" - because Advance turns a card every turn either
        # way. So a commitment that cannot reach TWO flips is a turn thrown
        # away, and the player who cannot afford one must race the row with
        # missions instead and take the Health.
        #   THIS IS NOT A TUNING CHOICE. Without it the policy grinds: it
        # commits to the row whenever time is short, buys one flip with a
        # thin pool, Advance takes it straight back, time is short again, and
        # the finale runs for ever at no progress. Measured before the fix,
        # 22.7 threat turns a finale at Hard and 41.2 at Nobulous against
        # 3.9 at Standard - the tell being a figure that grows without bound
        # as the rung gets harder, which is a policy that cannot act and not
        # a game that is hard. AGENTS.md calls this shape "triage never
        # runs": a branch the player can never reach is a decision they do
        # not have.
        return self.pool_power() >= _d("ATT_FLIP_COST") * self.threat_want()

    def do_threat(self):
        """Commit to the row: every ATT_FLIP_COST successes turns one card."""
        want = max(1, self.threat_want())
        got, _n = self.attempt(_d("ATT_FLIP_COST") * want, self.str_)
        self.flip_up(got // _d("ATT_FLIP_COST"))
        self.stat["threat_turns"] += 1

    def turn(self):
        """One finale turn. Returns False when the game has ended."""
        if not self.reveal():
            return False
        if not self.todo and self.aside:
            # The Long Haul, attempted after all the others.
            self.todo = self.aside
            self.aside = []
            if not self.reveal():
                return False
        if not self.todo:
            # UNREACHABLE, AND COUNTED ANYWAY. A completed last mission
            # returns below with `won` set and The Long Haul comes back out
            # of `aside` above, so an empty demand here is a policy bug and
            # not an ending. It was reachable for exactly as long as the
            # longhaul clause had no stopping condition, and a bare
            # `return False` is what let 137 finales end as nothing at all.
            # check() asserts this is zero.
            self.stat["stranded"] = 1
            return False
        self.skip_advance = False
        if self.empty_turn is not None:
            self.stat["after_turns"] += 1
            if self.approaching() <= _d("ATT_RATCHET_FLOOR"):
                # NO DECISION ON THIS TURN. The stack is empty and the row is
                # one card from filling, so a mission turn ends the game at
                # Advance: the player must spend the turn on the row or lose.
                # Table time with nothing in it, which is the pacing question.
                self.stat["after_forced"] += 1
        if self.want_threat():
            self.do_threat()
        else:
            if not self.do_mission():
                return False
            if not self.todo and not self.aside:
                self.stat["won"] = 1
                return False        # "wins the game at once"
        # Step 4 exhausts every committed die - attempt() already moved them
        # to self.spent - and step 5 recovers REC of them, the player's pick.
        self.recover(self.rec)
        if self.skip_advance:
            self.stat["skipped"] += 1
            if self.empty_turn is not None:
                self.stat["after_skip"] += 1
            return True
        return self.flip_down()

    def run(self):
        """Play the finale out. Returns True on a win.

        THE GUARD IS NOT A TIE-BREAK. A finale cannot run for ever - Advance
        turns a card every turn that is not explicitly skipped, and the
        payload is three deep - but a policy bug that skips Advance every
        turn would hang, so the loop is bounded and a game that reaches the
        bound is counted as a LOSS and tallied. A silent cap that scored as a
        win would read as the design working.
        """
        for _ in range(200):
            self.stat["turns"] += 1
            if not self.turn():
                break
        else:
            self.stat["ranout"] = 1
        self.g.hp = self.hp
        self.g.finale_failed = self.stat["failed"]
        self.g.advanced_done = len(self.adv)
        if self.stat["won"] and self.empty_turn is not None:
            self.stat["won_after_empty"] = 1
        self.g._att_stat = self.stat
        return bool(self.stat["won"])


class Game(aos.Game):
    """The shipped construction phase, then the attrition finale.

    ONE OVERRIDDEN METHOD, DELIBERATELY. Everything about construction -
    the offer, the colour floor, the trio choice, the deck, the technician,
    Health, REC and STR - is aos.Game's, unchanged, and check() asserts that
    the two classes build the same machine from the same seed.
    """

    def _finale_missions(self, adv):
        return Finale(self, adv).run()


# ---------------------------------------------------------------------------

def run(rung, games=GAMES, seed=SEED, techs=None, tier="none"):
    """One rung, over every technician, as the shipped ladder is measured.

    aosship.py and aostech.py both sweep aos.TECHS and divide, because the
    published AoS figures are a mean over the six - AGENTS.md records that
    the spread between them is nearly a whole difficulty step, so a figure
    at one technician is not this ladder's figure.
    """
    comp = aos.LEVELS[rung]
    wins = n = 0
    stat = collections.Counter()
    fin = 0
    for ti, t in enumerate(techs or aos.TECHS):
        rng = random.Random(seed * 1000 + ti)
        for _ in range(games):
            g = Game(rung, rng, tier, composition=comp, tech=t)
            if g.play():
                wins += 1
            n += 1
            s = getattr(g, "_att_stat", None)
            if s is not None:
                fin += 1
                stat.update(s)
    return wins, n, fin, stat


def ladder(label, games=GAMES, tier="none", **kw):
    """One arm's four rungs, and its mean |off| against the peg."""
    got, shares = [], []
    for rung in RUNGS:
        configure(**kw)
        w, n, fin, s = run(rung, games=games, tier=tier)
        got.append(100.0 * w / n)
        shares.append((100.0 * s["lost_payload"] / max(1, fin),
                       100.0 * s["lost_health"] / max(1, fin),
                       100.0 * fin / n))
    off = list(peg.off(got))
    mean = sum(abs(o) for o in off) / 4.0
    print("%-24s %s  | %s | %5.2f %s   payld %4.1f%%  hp %4.1f%%  fin %4.1f%%"
          % (label,
             " ".join("%5.1f" % g for g in got),
             " ".join("%+5.1f" % o for o in off),
             mean, "PASS" if mean <= BAR else "fail",
             sum(x[0] for x in shares) / 4.0,
             sum(x[1] for x in shares) / 4.0,
             sum(x[2] for x in shares) / 4.0))
    return mean, got


HEAD = ("%-24s %s  | %s | %5s %s"
        % ("arm", "  Easy  Std Hard  Nob", " Easy  Std Hard  Nob", "|off|", ""))


def by_peg(games=GAMES):
    """The finale against the peg, with the two loss shares beside it.

    BOTH READINGS OF THE BOOK, because the book changed on 2026-12-27 and
    every figure measured before that day was measured through the sidebar it
    retired. The second line is history and is labelled as history; it is
    here so the 3.89 that got the sentence corrected stays reproducible.
    """
    print("THE ATTRITION FINALE against the peg %s, bar %.2f."
          % (" / ".join("%.1f" % p for p in PEG), BAR))
    print("Construction is aos.LEVELS, unchanged; %d games a technician a rung."
          % games)
    print(HEAD)
    ladder("the book, corrected", games=games)
    ladder("the retired sidebar", games=games, ATT_THREAT_WHEN="soon",
           ATT_THREAT_WANT=2)


def by_shape(games=GAMES):
    """Where the games go, rung by rung. Read this beside by_peg."""
    print("WHERE A GAME ENDS, by rung. `fin` is the share of games that")
    print("reach the finale at all - the rest lost construction, which this")
    print("change did not touch. The other columns are shares OF FINALES.")
    print("%-10s %6s %6s %6s %6s %6s %6s %6s %6s"
          % ("rung", "win", "fin", "payld", "hp", "miss", "fail", "thr", "fx"))
    for rung in RUNGS:
        configure()
        w, n, fin, s = run(rung, games=games)
        f = max(1, fin)
        print("%-10s %5.1f%% %5.1f%% %5.1f%% %5.1f%% %6.2f %6.2f %6.2f %6.2f"
              % (rung, 100.0 * w / n, 100.0 * fin / n,
                 100.0 * s["lost_payload"] / f, 100.0 * s["lost_health"] / f,
                 float(s["missions"]) / f, float(s["failed"]) / f,
                 float(s["threat_turns"]) / f, float(s["effects"]) / f))


def by_policy(games=500):
    """What reading the board is worth - the aosline.py question.

    A LEVEL FIGURE CANNOT TELL YOU A DECISION IS STILL THERE. "Is it still a
    choice?" is not "is it still as hard?", and what prices a decision is the
    gap between playing it well and not playing it at all. So the printed
    policy runs against the two that refuse to read the row: commit to the
    mission every turn, and commit to the row every turn.
    """
    print("READING THE BOARD, %d games a technician a rung." % games)
    print(HEAD)
    base, got = ladder("the book, corrected", games=games)
    for pol in ("always_mission", "always_threat"):
        m, g = ladder(pol, games=games, ATT_POLICY=pol)
        print("%-24s %s"
              % ("  worth of reading",
                 " ".join("%+5.1f" % (a - b) for a, b in zip(got, g))))
    ladder("the retired sidebar", games=games, ATT_THREAT_WHEN="soon",
           ATT_THREAT_WANT=2)
    ladder("defend early, want 3", games=games, ATT_THREAT_WHEN="soon")
    # SURVIVING IS NOT PROGRESSING, and this is the arm that asks whether the
    # corrected sidebar's last clause is enough. One flip holds the row where
    # it was, so with an empty stack a one-flip player must defend EVERY turn
    # for ever and can never attempt a mission again. Two flips leave the row
    # one card up, which buys a turn to work in.
    for w in (2, 3):
        ladder("survive with %d flips" % w, games=games, ATT_SURVIVE_WANT=w)
    for how in ("strongest", "none"):
        ladder("programs: %s" % how, games=games, ATT_PROGRAM=how)
    ladder("no Assembly effects", games=games, ATT_EFFECTS=False)
    ladder("no mission clauses", games=games, ATT_CLAUSES=False)


def by_dead(games=500):
    """THE EMPTY-STACK ENDGAME. It is NOT a dead end, and that is measured.

    THE CLAIM THAT FAILED: when the last payload card is discarded the row
    stands at ATT_RATCHET_FLOOR - it reaches the floor by the third advance
    whatever the rung laid - so the row is one card from filling on every
    later turn, any turn not spent on the row advances a payload with nothing
    left to discard, and no further mission can ever be attempted. That would
    make the THIRD advance the real deadline and the fourth a formality.

    WHAT FALSIFIES IT IS `done` AGAINST `skip`. A mission completed after the
    stack empties should cost a skip-Advance - Momentum or the Hard Shoulder -
    because any other mission turn ends the game at Advance. Measured, Hard
    completes 1.17 missions after the stack empties against 0.11 skips, and
    72.0% of the finales that reach the state go on to WIN. So the completions
    are not being bought by skips.

    THE STEP THAT WAS WRONG IS "ONE FLIP". A survival turn aims at
    ATT_FLIP_COST successes, commits ceil((need + margin) / EV_REROLL) = 4
    dice at 1.167 each, and KEEPS EVERY HIT - so it expects 4.67 and reaches 6
    often enough to flip TWO cards. Two flips against one Advance leave the
    row one card up, which is a turn to work in. The arithmetic of a single
    flip was right; the inference assumed the policy buys exactly what it aims
    at, and it over-delivers. READ WHAT A POLICY DOES, NOT WHAT IT AIMS AT.

    AND THE SAME MISTAKE MIS-READ A ZERO. How many flips the survival turn
    buys is inert, which was reported as CONFIRMING the dead end. It is inert
    because the policy already overshoots: asking for two flips changes little
    when two flips are what arrives. Same zero, wrong reason.

    WHAT IS LEFT IS A PACING FINDING, and it is real. The state is reached by
    21.8% of Hard finales and 59.2% of Nobulous ones, and those games then
    spend 7.95 and 26.67 TURNS in it - against a whole finale of about six
    mission attempts. The last act is several times the length of the rest.
    """
    print("THE EMPTY-STACK ENDGAME, %d games a technician a rung." % games)
    print("Shares are OF FINALES. `work` reached it with missions left,")
    print("`left` is how many were left, `after` is turns spent there,")
    print("`done` is missions completed there and `skip` the Advances")
    print("skipped there. `won` is wins from that state.")
    print("%-10s %6s %6s %6s %6s %6s %6s %6s"
          % ("rung", "empty", "work", "left", "after", "done", "skip", "won"))
    for rung in RUNGS:
        configure()
        _w, _n, fin, s = run(rung, games=games)
        f = max(1, fin)
        e = max(1, s["empty_work"])
        print("%-10s %5.1f%% %5.1f%% %6.2f %6.2f %6.2f %6.2f %5.1f%%"
              % (rung, 100.0 * s["empty"] / f, 100.0 * s["empty_work"] / f,
                 float(s["empty_left"]) / e, float(s["after_turns"]) / e,
                 float(s["after_done"]) / e, float(s["after_skip"]) / e,
                 100.0 * s["won_after_empty"] / e))


def by_pace(games=500):
    """HOW LONG IS A FINALE, AND HOW MUCH OF IT IS THE LAST ACT?

    THE LENGTH OF THE LAST ACT IS NOT THE ARITHMETIC, which is what this
    command was written to predict and got wrong twice. Once the stack is
    empty the player must spend every turn on the row or lose, and a survival
    turn aiming at ATT_FLIP_COST successes commits
    ceil((cost + margin) / EV_REROLL) dice - 4 at the retired price of 3,
    5 at the printed 4 - while step 5 recovers a flat REC = 3. That predicts
    1 net die a turn and then 2, so a phase of about seventeen turns and then
    nine. THE MEASURED `net` IS 0.20 AND 0.31. take() commits only what the
    pool HOLDS, so a thinning pool thins the commitment while recovery stays
    flat and the two meet at an EQUILIBRIUM; raising the price moves where
    they meet and does not stop them meeting. Read `net` as the correction to
    this paragraph, not as a confirmation of it.

    WHAT THE PRICE DID BUY, measured at 800 games a technician on 2026-12-27:
    the Nobulous last act falls from 15.79 turns to 11.78 and its share of the
    finale from 76.9% to 71.2%. A quarter shorter. `forced` went the other way,
    96.0% to 98.3%, which is the finding and not a defect of the price - see
    by_grind().

    AND `forced` IS THE POINT. It counts last-act turns on which the row was
    at its floor, so a mission turn would have lost outright and the player
    had no decision to make. A long endgame full of decisions is a finale; a
    long endgame of forced turns is table time.
    """
    print("FINALE LENGTH AND THE LAST ACT, %d games a technician a rung."
          % games)
    print("`turns` is turns a finale, `after` turns once the stack is empty,")
    print("`share` the second as a share of the first, `forced` the share of")
    print("last-act turns with no decision, `net` dice lost a last-act turn.")
    print("%-10s %7s %7s %7s %8s %6s" % ("rung", "turns", "after", "share",
                                         "forced", "net"))
    for rung in RUNGS:
        configure()
        _w, _n, fin, s = run(rung, games=games)
        f = max(1, fin)
        a = max(1, s["after_turns"])
        print("%-10s %7.2f %7.2f %6.1f%% %7.1f%% %6.2f"
              % (rung, float(s["turns"]) / f, float(s["after_turns"]) / f,
                 100.0 * s["after_turns"] / max(1, s["turns"]),
                 100.0 * s["after_forced"] / a,
                 float(s["after_committed"] - s["after_recovered"]) / a))


def by_grind(games=400):
    """WHAT ENDS THE FORCED GRIND, and what each candidate costs.

    THE GRIND HAS NO CLOCK, which by_pace() shows and the pool arithmetic
    explains: step 5 recovers a flat REC while a shrinking pool commits fewer
    and fewer dice, so the two meet at an EQUILIBRIUM instead of running out.
    Nobulous loses 0.31 dice a last-act turn at the printed price and 0.20 at
    the retired one, against the 1.09 a full pool loses, so the phase ends on a
    slow random walk across the flip price rather than on exhaustion. RAISING
    THE PRICE MOVED THE WALK AND DID NOT END IT, which is why the grind is
    shorter and not gone.

    THE DESIGN READING: v1 of the attrition design ended a game on an empty
    pool and called REC "enough to cover holding threat and no more" - which
    is exactly what REC does, for ever. V2 removed that loss condition on the
    grounds that no 20 Strong game ends on an empty pool, and NOTHING TOOK ITS
    PLACE: the payload was the clock, it is spent by definition once the grind
    starts, and treading water costs no Health. So the arms below are about
    giving the last act a clock, not about difficulty.

    READ `after` AND `forced` BESIDE THE LADDER. An arm that shortens the
    grind by making the game easier has not fixed the pacing, and one that
    deletes the payload is the ratchet floor over again.

    MEASURED 2026-12-27, 400 games a technician, and FOUR OF THE FIVE ARMS
    FAIL. REC is a whole-finale dial answering a last-act problem: REC 2
    halves the grind and costs 8.5 points at Nobulous and 8.7 at Hard, REC 1
    ends it and takes the game with it (-18.1 at Hard). `full row costs 1 HP`
    barely shortens it at all, 16.42 turns to 14.90, and DELETES THE PAYLOAD -
    0.0% against 7.5% - because a row that costs Health instead of ending the
    game is no longer a loss condition; the ratchet floor for the third time.
      THE ONE THAT SURVIVED WAS THE FLIP PRICE, which is where the
    equilibrium arithmetic points, AND JON TOOK 4 ON 2026-12-27. So the
    "printed" line of this sweep IS flip 4 now and 3 is the retired arm. At
    1500 games a technician the two read 72.6 / 54.5 / 37.7 / 15.8 at |off|
    2.86 against 72.6 / 54.4 / 39.4 / 18.6 at 3.02, which is INSIDE the half a
    point this file can read, so the price did not buy a ladder and was never
    expected to. What it bought is measured: the grind falls from 15.79 turns
    to 11.78 at Nobulous and the payload kills 10.3% of finales against 6.9%,
    while Health holds at 4.1%. At 5 the grind falls to 5.85 at a cost of 3.5
    points at Nobulous. Easy and Standard do not move under any arm, the row
    being inert there.
      AND `forced` DID NOT MOVE, WHICH IS THE PART THE CHANGE DID NOT BUY -
    96.1%, 98.0%, 99.1% as the price rises, and 98.3% at the shipped 4 on a
    larger sample. Every arm here changes how LONG the last act is and none of
    them puts a decision in it, because what makes those turns forced is the
    ratchet floor of 1 and lifting that deletes the payload. Shorter tedium is
    not play, so the Nobulous grind is still 11.8 forced turns and is still
    open; what closed is the question of whether it ends.
      AND THE PRICE IS COUPLED TO THE BOOK, which is why this was a reprint
    and not a dial. THREAT_FLIP is printed on five AoSF_Threats cards, pinned
    both ways in build_aosfinale.py, and rules/aos.html's sidebar derives its
    threshold from it: the sentence reads 12 successes now. The THRESHOLD
    itself did not move - which flip count gains time is arithmetic about the
    ratchet and holds at any price - so only the number in that sentence
    changed, plus a clause saying a pool that cannot raise four is out of road.
    """
    print("ENDING THE FORCED GRIND, %d games a technician a rung." % games)
    print(HEAD)
    ladder("printed (flip 4)", games=games)
    for n in (2, 1):
        ladder("REC %d (whole finale)" % n, games=games, ATT_REC=n)
    ladder("full row costs 1 HP", games=games, ATT_GRIND_HP=1)
    # 3 IS THE RETIRED PRICE AND STAYS AS AN ARM, so the measurement that
    # got it moved reproduces; 5 is the next step up, which costs the game.
    for n in (3, 5):
        ladder("flip costs %d" % n, games=games, ATT_FLIP_COST=n)
    print()
    print("and the last act under each, Nobulous only:")
    print("%-24s %7s %8s %7s" % ("arm", "after", "forced", "win"))
    for label, kw in (("printed (flip 4)", {}), ("REC 2", dict(ATT_REC=2)),
                      ("REC 1", dict(ATT_REC=1)),
                      ("full row costs 1 HP", dict(ATT_GRIND_HP=1)),
                      ("flip costs 3 (retired)", dict(ATT_FLIP_COST=3)),
                      ("flip costs 5", dict(ATT_FLIP_COST=5))):
        configure(**kw)
        w, n, fin, st = run("Nobulous", games=games)
        f = max(1, fin)
        print("%-24s %7.2f %7.1f%% %6.1f%%"
              % (label, float(st["after_turns"]) / f,
                 100.0 * st["after_forced"] / max(1, st["after_turns"]),
                 100.0 * w / max(1, n)))


# THE BOUNDARY, FOR BOTH ENDINGS AT ONCE. aos.play() checks
# `len(self.built()) < BUILD_TARGET: return False` and then assigns
# self._finale_cat = False before it dispatches on FINALE_MODE, so that
# attribute exists for exactly the games that reached a finale - stages and
# missions alike. It is set nowhere else and not in __init__, which is what
# makes it a predicate on a CALL SITE and not on a name.
#
# MY FIRST PROBE WAS WRONG AND ITS OWN ASSERTION CAUGHT IT. I used
# aos.py's `_bench_hook`, which reads like a declared boundary - its comment
# even says "capture what reaches the finale" - and lives in
# _finale_threatened(), a threat-mode variant the plain stages path never
# calls. So it counted nothing under stages, the Easy row came out with more
# wins than finales, and the assert fired on the first rung. THAT ASSERT IS
# WHY THERE IS A FIGURE HERE AT ALL, so it stays in: a REACH probe that
# undercounts reports the finale as harder than it is, which is the
# direction this whole command is arguing about.
# ---------------------------------------------------------------------------
# THE NRJ OVERLAY TIERS. Ported from batrev.py's tiers() on 2026-12-31, the
# same day napm.py got it, and this file had NO TIER AT ALL until then: run()
# passed the literal "none", so every figure aosatt.py has ever printed is a
# no-tier figure and nothing said so.
#
# A TIER MUST NEVER MAKE ITS OWN GAME EASIER. rules/nrj.html's own rule.
#
# AND HERE IT IS CHECKED IN BOTH PHASES, WHICH IS THE WHOLE POINT. batrev.py
# reads one column and napm.py reads reach, because the day is unwinnable;
# AoS can afford all three, and all three are needed. A published rung is the
# PRODUCT of construction and the finale - by_phases() is this file's own
# statement of the rule of 2026-12-17 - so a tier that makes construction
# harder and the ending easier nets out to nothing in the product while
# having broken the rule in one phase. Nothing in this repository has ever
# looked at a tier one phase at a time.
#
# WHAT THE TIERS ACTUALLY REACH, which the table cannot show and is the
# reason to read it sceptically:
#   - Tier I's six Agendas: THREE already cross the boundary untouched, all
#     through the Overheat ring, which is the only thing this finale knows
#     about how construction went. "Begin all Programs Overheated" and
#     "Nobulous Was Here" cost a success per Program spent, because a
#     Program pays 3 Regulated and 2 Overheated; "Legacy Hardware" banishes
#     a die and the pool depletes. The other three are element-allocation
#     rules and die at the boundary.
#   - Tier II's six Corrupted Limitations: ALL SIX are allocation geometry
#     across element positions. The finale runs no Programs element by
#     element, so none of them acts after construction.
#   - Tier III's six Backdoor Routines: every CLAIM CONDITION reads a
#     Program run element by element, so a Routine can only be claimed in
#     construction. Only Root Access's reward names the finale - AND IT
#     REACHES IT SINCE 2027-01-01. For as long as this file existed before
#     that the clause was printed and unimplemented, so the sentence that
#     stood here - "a tier's effect on the FIN column is expected to be nil"
#     - was a claim about a hole in the model dressed up as a claim about
#     the cards. A guard whose premise dies is turned around, not deleted:
#     the expectation now is that tier III and tier III ALONE lifts FIN, by
#     about a point at Easy and Standard and 1.6 at Hard, and that I and II
#     still move it only through the machine the player arrives with.

TIERS = ("none", "I", "II", "III")


def tier_cells(games, seed=SEED):
    """Win, REACH and FIN at every (rung, tier), one stream per technician.

    Every tier of a rung draws the SAME seeds, because a tier is read
    against its own solo cell and two streams would put noise between the
    two figures being compared - shared-seed-correlates-sweeps from the
    other side, where the correlation is wanted rather than a hazard.

    Returns (win%, reach%, fin%, n, n_fin). BOTH COUNTS ARE RETURNED because
    FIN's denominator is not the cell's: only about half of games reach the
    finale at all, and 27% at Nobulous, so FIN is the noisiest column on the
    table and a guard that used one n for all three would be wrong about it.
    """
    out = {}
    for rung in RUNGS:
        comp = aos.LEVELS[rung]
        for tier in TIERS:
            wins = n = fin = 0
            for ti, t in enumerate(aos.TECHS):
                rng = random.Random(seed * 1000 + ti)
                for _ in range(games):
                    g = Game(rung, rng, tier, composition=comp, tech=t)
                    won = g.play()
                    wins += bool(won)
                    fin += reached_finale(g)
                    n += 1
            out[(rung, tier)] = (100.0 * wins / n, 100.0 * fin / n,
                                 100.0 * wins / max(1, fin), n, fin)
    return out


def tier_inversions(cells, sigma=3.0):
    """THE GUARD. No tier may stand above its own solo cell, in EITHER phase.

    The band comes from peg.noise_band and from each column's own n, so the
    finale column - whose denominator is only the games that got there - is
    judged more loosely than the other two, which is correct and not a
    concession.
    """
    bad = []
    for rung in RUNGS:
        base = cells[(rung, "none")]
        for tier in TIERS[1:]:
            cur = cells[(rung, tier)]
            for i, (what, which_n) in enumerate(
                    (("WINS", 3), ("REACHES construction", 3),
                     ("WINS THE FINALE", 4))):
                n = min(base[which_n], cur[which_n])
                slack = peg.noise_band(n, sigma)
                if cur[i] > base[i] + slack:
                    bad.append("%s tier %s %s %.1f%% against %.1f%% at no "
                               "tier (band %.1f on n=%d)"
                               % (rung, tier, what, cur[i], base[i],
                                  slack, n))
    return bad


def prove_tiers():
    """Feed the guard a flat table and bent ones, so its silence in check()
    means something. Both EDGES are proved - inside the band must pass and
    outside it must fail - because a guard proved only on a gross case says
    nothing about where its edge is."""
    n, nf = 1200, 600
    flat = dict(((r, t), (40.0, 50.0, 80.0, n, nf))
                for r in RUNGS for t in TIERS)
    out = []
    if tier_inversions(flat):
        out.append("the aos tier guard complains about a flat table")
    for col, which_n in ((0, n), (1, n), (2, nf)):
        band = peg.noise_band(which_n)
        for mult, want in ((0.5, False), (2.0, True)):
            bent = dict(flat)
            row = list(flat[("Hard", "III")])
            row[col] += band * mult
            bent[("Hard", "III")] = tuple(row)
            if bool(tier_inversions(bent)) is not want:
                out.append("the aos tier guard %s column %d at %.1f x band"
                           % ("misses" if want else "fires on", col, mult))
    return out


def by_tiers(games=200):
    """The NRJ overlay modules against the attrition finale, phase by phase.

    READ REACH AND FIN SEPARATELY. The win column is their product, and a
    tier that moved construction one way and the ending the other would show
    nothing there at all.
    """
    configure()
    cells = tier_cells(games)
    n = cells[(RUNGS[0], "none")][3]
    print("THE NRJ TIERS against the attrition finale. %d games a technician"
          % games)
    print("a cell, %d a cell over the six, seed %d. REACH is the share of"
          % (n, SEED))
    print("games reaching the finale, FIN the share of those that win.")
    print("Bands: %.1f points on win and REACH, wider on FIN - its"
          % peg.noise_band(n))
    print("denominator is only the games that got there.")
    print()
    print("%-10s %-6s %8s %8s %8s   %8s %7s"
          % ("rung", "tier", "win", "REACH", "FIN", "dREACH", "dFIN"))
    for rung in RUNGS:
        base = cells[(rung, "none")]
        for tier in TIERS:
            c = cells[(rung, tier)]
            if tier == "none":
                print("%-10s %-6s %7.1f%% %7.1f%% %7.1f%%"
                      % (rung, tier, c[0], c[1], c[2]))
            else:
                print("%-10s %-6s %7.1f%% %7.1f%% %7.1f%%   %+7.1f %+7.1f"
                      % (rung, tier, c[0], c[1], c[2],
                         c[1] - base[1], c[2] - base[2]))
        print()
        sys.stdout.flush()
    bad = tier_inversions(cells)
    if bad:
        print("INVERTED - a tier is standing above its own solo cell:")
        for b in bad:
            print("  - %s" % b)
    else:
        print("No tier stands above its own solo cell, in either phase.")
    print()
    print("THE FIN COLUMN IS THE ONE TO ARGUE WITH. Tier I and tier II")
    print("still reach nothing after construction, so their FIN is the")
    print("player arriving with a different machine - a real effect and not")
    print("a finale effect. TIER III IS NOW BOTH: Root Access's reward acts")
    print("in the finale since 2027-01-01, worth about a point of FIN at")
    print("Easy and Standard and 1.6 at Hard (`carry` prices it). What is")
    print("left of Nobulous III's deficit is the Covert Sensor Array, which")
    print("trades row control for Program recovery where the row IS the")
    print("clock; see the note at EFFECTS.")
    return cells


def by_carry(games=400):
    """ROOT ACCESS, the one NRJ card that reaches this ending.

    TIER III ONLY, BECAUSE THE CARD ONLY EXISTS THERE. claim_backdoor() is
    gated on the tier, so an arm run at no tier measures nothing and would
    read as the clause being worthless - the zero that means "did not act
    here" and never "cannot act". Every line below is tier III.

    ONE STREAM PER GAME, WHICH THE REST OF THIS FILE DOES NOT DO. run()
    plays a technician's games off one Random, so a finale that consumes a
    different amount of randomness shifts every LATER game's construction -
    and the first version of this arm read REACH 61.7 / 64.3 / 64.7 across
    three settings of a dial that cannot touch construction. A few points of
    divergence against an effect of a few points is not a measurement. Seeded
    per game, REACH is identical down the three arms BY CONSTRUCTION, which
    makes it the control: FIN is then the only column that can move, and the
    dial is a finale dial.

    READ `held` BEFORE `spent`. A charge that never arrives and a charge
    that arrives and is never used are different findings with the same win
    rate, and only the first is a reason to leave the clause alone.
    """
    print("ROOT ACCESS AT TIER III: the only NRJ carryover this ending has.")
    print("`none` is the clause switched off - every aosatt.txt figure")
    print("dated before 2027-01-01 was measured through it.")
    print("ONE STREAM PER GAME, so REACH is identical across the three arms")
    print("and FIN is the only column the dial can move. held/spent are")
    print("PER FINALE; `fail` is failed missions per finale.")
    print()
    print("  %-8s %-7s %7s %7s %7s  %6s %6s %6s  %s"
          % ("rung", "root", "win", "REACH", "FIN", "held", "spent",
             "fail", "dFIN"))
    comp_of = {r: aos.LEVELS[r] for r in RUNGS}
    for rung in RUNGS:
        base = None
        for how in ATT_ROOTS[::-1]:
            configure(ATT_ROOT=how)
            wins = n = fin = 0
            stat = collections.Counter()
            for ti, t in enumerate(aos.TECHS):
                for k in range(games):
                    g = Game(rung, random.Random(SEED * 1000 + ti * 100000 + k),
                             "III", composition=comp_of[rung], tech=t)
                    if g.play():
                        wins += 1
                    n += 1
                    st = getattr(g, "_att_stat", None)
                    if st is not None:
                        fin += 1
                        stat.update(st)
            per = float(max(1, fin))
            f = 100.0 * stat["won"] / per
            tail = "" if base is None else "%+5.1f" % (f - base)
            if base is None:
                base = f
            print("  %-8s %-7s %6.1f%% %6.1f%% %6.1f%%  %6.2f %6.2f %6.2f  %s"
                  % (rung, how, 100.0 * wins / n, 100.0 * fin / n, f,
                     stat["root_held"] / per, stat["root_spent"] / per,
                     stat["failed"] / per, tail))
    configure()
    print()
    print("`none` is the baseline of each block, so dFIN is what the printed")
    print("clause is worth to a finale that reaches it.")


def by_assembly(games=200):
    """WHAT EACH ASSEMBLY EFFECT IS WORTH, one blanked at a time.

    THE PRICE LIST A TIER III ASSEMBLY SWAP NEEDS, and the reason to build it
    before designing a card. "Tier III replaces the Assemblies" is a proposal
    about the only object that sits in BOTH phases since the cards went
    single-sided, and the only measurement anyone had for it was the Covert
    Sensor Array's accidental one: swap row control for Program recovery and
    Nobulous FIN moves 22 points. One data point says the channel is live; it
    does not say what a swap costs, and a design cannot be cut from it.

    BLANKING IS THE CEILING AND NOT THE DESIGN. A replacement Assembly whose
    finale effect is merely WORSE costs less than this; one whose effect is
    dead costs exactly this. So read each row as the budget a swap of that
    card has to spend inside, and ALL NINE as the budget the whole channel
    has.

    BOTH TIERS, BECAUSE THE PALETTE IS NOT THE SAME - AND IT IS A SWAP, SO
    EACH TIER IS MISSING A DIFFERENT CARD. At no tier the Covert Sensor
    Array is not in the game; at tier III the standard Sensor Array is the
    card it displaces, so THAT one is not. Blanking a card nobody holds
    reads +0.0 for a structural reason and not a measured one, and this arm
    printed ONE SUCH ZERO IN EACH BLOCK before it was fixed: the first
    version beside eight real zeros at no tier, and the second beside nine
    at tier III. The same lesson about reading a zero, twice, in one
    harness, in opposite directions - which is what a swap does to a palette
    and is the reason `pool()` below derives the list from aos.py's own
    offer rule rather than naming cards.

    THE `ALL` ROW WAS RIGHT THROUGHOUT, because blanking a card nobody holds
    changes nothing, so only the per-card row was misleading. That is the
    uncomfortable part: a structural zero does not corrupt a total, so
    nothing downstream goes wrong and nothing goes red.

    ONE STREAM PER GAME, so REACH is identical down each block BY
    CONSTRUCTION - these are finale dials and a moving REACH would be stream
    divergence, which is what the first `carry` arm measured by accident.
    """
    print("WHAT EACH ASSEMBLY EFFECT IS WORTH. Each row blanks ONE card's")
    print("finale effect and leaves its Build front alone, which is the")
    print("CEILING of a Tier III swap: a replacement whose effect is merely")
    print("worse costs less. %d games a technician, %d a cell."
          % (games, games * len(aos.TECHS)))
    print("REACH is the control and must not move.")
    print()
    covert = aos.ALL_ASSEMBLIES[len(aos.ASSEMBLIES)][0]

    def pool(tier):
        """The Assemblies this tier can actually offer, from aos.py's rule.

        DERIVED AND NOT NAMED, because the swap moves in both directions: a
        list written out by hand would have to be edited in two places the
        day a second card is displaced, and the failure mode is a printed
        zero that no check can see.
        """
        base = [n for n, _s, _b, _e in aos.ALL_ASSEMBLIES]
        if tier == "III":
            return [n for n in base if n != "Sensor Array"]
        return [n for n in base if n != covert]

    for tier in ("none", "III"):
        here = pool(tier)
        gone = [n for n, _s, _b, _e in aos.ALL_ASSEMBLIES if n not in here]
        print("=== tier %s ===" % tier)
        print("    not in this tier's offer, so not blankable: %s"
              % ", ".join(gone))
        for rung in RUNGS:
            comp = aos.LEVELS[rung]

            def cell(swap):
                configure(ATT_EFFECT_SWAP=swap)
                wins = n = fin = 0
                st = collections.Counter()
                for ti, t in enumerate(aos.TECHS):
                    for k in range(games):
                        g = Game(rung,
                                 random.Random(SEED * 1000 + ti * 100000 + k),
                                 tier, composition=comp, tech=t)
                        if g.play():
                            wins += 1
                        n += 1
                        s_ = getattr(g, "_att_stat", None)
                        if s_ is not None:
                            fin += 1
                            st.update(s_)
                per = float(max(1, fin))
                return (100.0 * wins / n, 100.0 * fin / n,
                        100.0 * st["won"] / per, st["effects"] / per)

            print("  %s" % rung)
            print("    %-22s %7s %7s %7s  %5s  %s"
                  % ("blanked", "win", "REACH", "FIN", "fx", "dFIN"))
            base = cell({})
            print("    %-22s %6.1f%% %6.1f%% %6.1f%%  %5.2f"
                  % (("none",) + base))
            rows = []
            for nm in here:
                got = cell({nm: None})
                rows.append((got[2] - base[2], nm, got))
            for d, nm, got in sorted(rows):
                print("    %-22s %6.1f%% %6.1f%% %6.1f%%  %5.2f  %+5.1f"
                      % ((nm,) + got + (d,)))
            allout = cell(dict((nm, None) for nm in here))
            print("    %-22s %6.1f%% %6.1f%% %6.1f%%  %5.2f  %+5.1f"
                  % (("ALL %d" % len(here),) + allout
                     + (allout[2] - base[2],)))
            print()
            sys.stdout.flush()
    configure()
    print("Rows are sorted dearest first. THE ALL ROW IS THE ANSWER TO THE")
    print("PROPOSAL: it is the most any swap of every card could ever take")
    print("away, and at Easy and Standard it is a point or three.")


def reached_finale(g):
    """True if this game got past construction, under any FINALE_MODE."""
    return hasattr(g, "_finale_cat")


def by_phases(games=800):
    """THE TWO PHASES SEPARATELY, against the rule of 2026-12-17.

    Jon set it for AoS and extended it to all four games: both phases of a
    game should feel about as hard, the earlier one a little above, so for a
    rung of R aim each phase near sqrt(R). A published rung is the PRODUCT of
    the two, so a 95% finale means the rung is really measuring construction
    alone. NOTHING IN THIS REPOSITORY CHECKED THAT until this command - the
    rule was ten days old and unmeasured, and every AoS harness reports the
    product.

    WHAT IT SAYS, 800 games a technician a rung, both endings through the one
    probe above (REACH / FIN / balance = FIN - REACH):

        stages, the ending the peg was placed through
        Easy      want 84.3   REACH 73.4   FIN 89.4   =  65.6   +15.9
        Standard  want 69.4   REACH 57.0   FIN 87.5   =  49.8   +30.5
        Hard      want 60.2   REACH 43.5   FIN 86.2   =  37.5   +42.7
        Nobulous  want 42.1   REACH 29.2   FIN 83.9   =  24.5   +54.8

        attrition at the printed flip 4
        Easy      want 84.3   REACH 73.2   FIN 99.2   =  72.6   +26.0
        Standard  want 69.4   REACH 55.6   FIN 97.4   =  54.1   +41.8
        Hard      want 60.2   REACH 42.8   FIN 87.1   =  37.3   +44.3
        Nobulous  want 42.1   REACH 27.9   FIN 55.6   =  15.5   +27.7

    REACH IS THE SAME UNDER BOTH, within a point and a half at every rung,
    which is the control: construction IS the same phase, so the only thing
    that moved is FIN. That is what makes the rest of this table a comparison
    and not two measurements.

    AND IT IDENTIFIES STANDARD'S +6.4 EXACTLY. The peg was placed through an
    87.5% finale and the attrition finale is 97.4%: 57.0 x 0.875 = 49.9 and
    55.6 x 0.974 = 54.2. Standard's whole miss is the finale getting ten
    points easier AT THAT RUNG, and no Program mix caused it or can undo it -
    see by_stdmix().

    THE STAGES FINALE WAS NOT A LADDER AT ALL: FIN 89.4 / 87.5 / 86.2 / 83.9,
    a spread of 5.5 points over the whole difficulty range. It was a flat tax.
    The attrition finale IS a ladder - 99.2 / 97.4 / 87.1 / 55.6, a spread of
    43.6 - but it only grows teeth at the bottom two rungs, and at the top two
    it is EASIER than the thing it replaced. (AGENTS.md and aos.py:367 both
    say the stages finale was won by "94%" of the games reaching it. The live
    model says 84-89%. Read the model.)

    AND CONSTRUCTION IS 11 TO 17 POINTS TOO HARD AT EVERY RUNG UNDER BOTH
    ENDINGS - REACH 73 / 57 / 43 / 28 against a wanted 84 / 69 / 60 / 42. So
    the rule has never been satisfied anywhere on this ladder, and the fix
    direction is the opposite of the one a peg miss suggests: construction
    should get EASIER and the finale harder. A mix re-cut that chases the peg
    moves the product by moving the phase that is already wrong.
    """
    print("THE TWO PHASES, %d games a technician a rung. REACH is the share"
          % games)
    print("of games that reach the finale, FIN the share of those that then")
    print("win, `want` the sqrt(peg) the rule of 2026-12-17 asks of each.")
    for label, cls, setup in (
            ("the stages finale (the peg was placed through this)",
             aos.Game, lambda: None),
            ("the attrition finale, printed", Game, configure)):
        setup()
        print()
        print(label)
        print("%-10s %7s %8s %8s %8s %8s %9s"
              % ("rung", "peg", "want", "REACH", "FIN", "product", "balance"))
        for i, rung in enumerate(RUNGS):
            comp = aos.LEVELS[rung]
            wins = n = fin = 0
            for ti, t in enumerate(aos.TECHS):
                rng = random.Random(SEED * 1000 + ti)
                for _ in range(games):
                    g = cls(rung, rng, "none", composition=comp, tech=t)
                    won = g.play()
                    wins += bool(won)
                    fin += reached_finale(g)
                    n += 1
                    assert not (won and not reached_finale(g)), \
                        "won without reaching a finale: the probe is wrong"
            reach = 100.0 * fin / n
            cond = 100.0 * wins / max(1, fin)
            print("%-10s %6.1f%% %7.1f%% %7.1f%% %7.1f%% %7.1f%% %+8.1f"
                  % (rung, PEG[i], 100.0 * math.sqrt(PEG[i] / 100.0),
                     reach, cond, 100.0 * wins / n, cond - reach))


# Sum to 10. THE CLASS FLOOR HOLDS: Specialized and Unstable are never 0 at
# any rung (ruled 2026-11-27, pinned by check_app_sync.py, and the two cells
# that landed by breaking it were refused). Routine and Volatile are not
# under it - Routine is 0 at Hard and Nobulous and Volatile 0 at Easy and
# Standard, which is the ladder working as intended, so a Standard cell with
# Volatile in it is a change to THAT and not a floor violation.
STD_CELLS = (
    (1, 4, 5, 0),   # SHIPS, since 2026-11-30
    (2, 3, 5, 0),   # the cell it replaced
    (2, 5, 1, 2),   # the rest of aosshape.py's shape-closing set
    (1, 6, 1, 2),
    (0, 5, 3, 2),
    (1, 3, 4, 2),
    (0, 4, 4, 2),   # == Hard's own mix, as a span probe
    (0, 3, 5, 2),
    (1, 2, 5, 2),
    (0, 4, 3, 3),
    (0, 2, 5, 3),
    (0, 2, 4, 4),
    # ...and the cells that keep Volatile OUT of Standard.
    (0, 5, 5, 0),
    (0, 6, 4, 0),
    (0, 4, 6, 0),
    (1, 3, 6, 0),
    (0, 3, 7, 0),
    (1, 2, 7, 0),
    (0, 2, 8, 0),
    (1, 1, 8, 0),
)


def by_stdmix(games=400):
    """CAN STANDARD'S PROGRAM MIX CLOSE ITS +6.4? Yes, and it should not.

    A SWEEP RANKS AND CANNOT PLACE - see AGENTS.md. At 2400 games a cell the
    standard error is about a point, so read only the big differences, and
    read `balance` beside every one of them.

    MEASURED 2026-12-27. FIN SITS AT 95.5 TO 98.4% ACROSS EVERY CELL, over a
    range of mixes that moves the product by 26 points. THE MIX CANNOT TOUCH
    THE FINALE, which is the whole finding: at Standard the product IS
    construction's figure, so chasing the peg with a mix means making
    construction harder still, and construction is already 14 points harder
    than the balance rule wants.

        R/S/U/V      win    off   REACH   FIN   balance
        1/4/5/0     53.3   +5.2   54.7   97.5    +42.8   SHIPS
        0/5/3/2     45.3   -2.8   46.8   96.8    +50.0   lands
        1/3/4/2     44.8   -3.4   46.2   96.8    +50.6   lands
        0/2/8/0     49.5   +1.4   50.6   97.9    +47.4   lands, no Volatile
        0/3/7/0     50.2   +2.1   51.5   97.6    +46.1   on the bar

    EVERY CELL THAT LANDS MAKES THE BALANCE WORSE, by 3 to 8 points, because
    the only thing a mix moves is the phase that is already too hard. The two
    nearest the peg, 0/5/3/2 and 1/3/4/2, also put Volatile into Standard,
    where the ladder has never dealt it; the ones that do not pay for it in
    deck variety instead - 0/2/8/0 is eight Unstable Programs out of ten.

    AND THE HARDNESS ORDERING IS NOT THE OBVIOUS ONE. Unstable drives it and
    SPECIALIZED SOFTENS, because Specialized is the colour carrier and buys
    fewer re-deals: 0/6/4/0 reads +8.6, EASIER than the shipped 1/4/5/0, on
    two more Specialized. aos.py's note on LEVELS called this out when the
    cell was placed and it is worth re-reading before proposing a mix - "a mix
    that buys difficulty by ADDING Specialized buys fewer re-deals at the
    same time".
    """
    print("STANDARD'S MIX against the attrition finale, %d games a technician"
          % games)
    print("- A RANK, NOT A PLACEMENT. Peg %.1f%%; the balance rule of"
          % PEG[1])
    print("2026-12-17 wants each phase near %.1f%%."
          % (100.0 * math.sqrt(PEG[1] / 100.0)))
    print()
    print("%-12s %7s %8s %8s %8s %9s"
          % ("R/S/U/V", "win", "off", "REACH", "FIN", "balance"))
    shipped = aos.LEVELS["Standard"]
    try:
        for cell in STD_CELLS:
            aos.LEVELS["Standard"] = cell
            configure()
            w, n, fin, _s = run("Standard", games=games)
            win, reach = 100.0 * w / n, 100.0 * fin / n
            cond = 100.0 * w / max(1, fin)
            print("%-12s %6.1f%% %+7.1f %7.1f%% %7.1f%% %+8.1f%s"
                  % ("/".join(str(x) for x in cell), win, win - PEG[1],
                     reach, cond, cond - reach,
                     "  SHIPS" if cell == shipped else ""))
    finally:
        aos.LEVELS["Standard"] = shipped


def by_stdfin(games=400):
    """AND THE OTHER LEVER: make the FINALE bite at Standard.

    THE RUNG HAS EXACTLY TWO FINALE DIALS and both are PRINTED in
    rules/aos.html: the mission count, "three at Easy, six at Nobulous"
    (ATT_MISSIONS 3/4/5/6 against eight printed missions), and how many
    threats start Approaching (ATT_APPROACH 4/3/2/1). Both are ladder-ordered,
    so a value for Standard is not free: it has to stay between Easy's and
    Hard's or the ladder stops being one.

    MEASURED 2026-12-27, and this is where the answer is - the finale lever
    moves the peg AND the balance, where the mix moves only the peg and
    moves the balance the wrong way:

        arm                       win    off   REACH   FIN   balance
        printed: 4 miss, 3 app   53.3   +5.2   54.7   97.5    +42.8
        5 missions               54.0   +5.9   56.2   95.9    +39.7
        6 missions               51.0   +2.9   55.7   91.5    +35.8
        7 missions               48.3   +0.2   57.8   83.6    +25.8
        2 Approaching            55.0   +6.9   57.5   95.7    +38.1
        1 Approaching            48.9   +0.8   55.6   87.9    +32.3
        0 Approaching            47.6   -0.5   55.3   86.1    +30.7
        5 missions, 1 app        43.3   -4.8   56.2   77.1    +20.9

    7 MISSIONS LANDS DEAD ON THE PEG AND HALVES THE PHASE GAP - and it is not
    placeable, because 7 at Standard is more than Hard's 5 and more than
    Nobulous's 6. The same goes for 1 Approaching, which lands at +0.8 with a
    ten-point better balance and sets Standard equal to NOBULOUS on that dial.
    Every cell that fixes Standard inverts the ladder it belongs to.

    SO WITHIN THE PRINTED DIALS THERE IS NO MOVE. The only free values are 5
    missions (+0.7, nothing) and 2 Approaching (which makes it EASIER, +1.7 -
    fewer Approaching means the row fills sooner, but it also hands the player
    a reason to touch the row at all, and at Standard that is worth more than
    the turn it costs).

    AND THE REASON IS STRUCTURAL: AT STANDARD NONE OF THE FINALE'S THREE LOSS
    PRESSURES REACHES THE RUNG. by_shape() reads 0.00 threat turns a finale
    and a payload that kills 0.0% of games at Easy AND Standard, so the row,
    the ratchet, the stack, the three card-turning Assembly effects and two of
    the eight mission clauses are components those rungs never use. What is
    left is the mission count, and it has to pass Nobulous's before it bites.
      THE DIAL IS SET AGAINST THE PHASE'S OWN LENGTH. A Standard finale runs
    4.2 turns and starts with 3 Approaching, so the first advance cannot
    arrive before turn 3 and the stack absorbs three; a game that short can
    never spend the payload. ATT_APPROACH runs 4 at Easy down to 1 at
    Nobulous - MOST runway where the finale is shortest - so the easy rungs
    are the ones guaranteed never to meet the mechanism. That is the thing to
    change, and it is a rulebook line, not a dial.
    """
    print("THE OTHER LEVER: the FINALE at Standard, %d games a technician."
          % games)
    print("Both dials are printed and ladder-ordered: missions 3/4/5/6 of 8,")
    print("Approaching 4/3/2/1. Peg %.1f%%, balance wants %.1f%%."
          % (PEG[1], 100.0 * math.sqrt(PEG[1] / 100.0)))
    print()
    print("%-26s %7s %8s %8s %8s %9s"
          % ("arm", "win", "off", "REACH", "FIN", "balance"))

    def arm(label, **kw):
        configure(**kw)
        w, n, fin, _s = run("Standard", games=games)
        win, reach = 100.0 * w / n, 100.0 * fin / n
        cond = 100.0 * w / max(1, fin)
        print("%-26s %6.1f%% %+7.1f %7.1f%% %7.1f%% %+8.1f"
              % (label, win, win - PEG[1], reach, cond, cond - reach))

    arm("printed: 4 miss, 3 app")
    for m in (5, 6, 7):
        d = dict(ATT_MISSIONS)
        d["Standard"] = m
        arm("%d missions" % m, ATT_MISSIONS=d)
    for a in (2, 1, 0):
        d = dict(ATT_APPROACH)
        d["Standard"] = a
        arm("%d Approaching" % a, ATT_APPROACH=d)
    d, e = dict(ATT_MISSIONS), dict(ATT_APPROACH)
    d["Standard"], e["Standard"] = 5, 1
    arm("5 missions, 1 app", ATT_MISSIONS=d, ATT_APPROACH=e)


def by_floor(games=500):
    """THE CANDIDATE REPAIR: what the row resets to once it has ratcheted.

    rules/aos.html prints "never fewer than 1", and 1 is what makes the empty
    stack a dead end: a one-card row fills on the next Advance, so every turn
    must be a threat turn. A floor of 2 leaves a turn to work in, which is the
    smallest change to the printed rule that reopens the endgame.

    A SWEEP RANKS AND CANNOT PLACE - see AGENTS.md and aosmix.py. Read the
    `dead` columns beside these, because a floor that lifts the win rate by
    switching the payload off is the FINALE_ROW_GAPS result over again.

    AND THAT IS EXACTLY WHAT IT IS. Measured 2026-12-27, 500 games a
    technician a rung: floor 1 (printed) 72.1 / 53.3 / 39.6 / 17.5 at |off|
    2.46 with the payload killing 7.3%; floor 2 72.1 / 53.2 / 41.4 / 23.6 at
    4.34 with the payload killing 0.3%; floor 3 the same shape at 4.01 and
    0.0%. Lifting the floor does not ease the endgame, it DELETES the second
    loss condition - and it only touches Hard and Nobulous, so it widens the
    ladder at the bottom. The printed 1 is right. Do not re-open this without
    a reason that is not the win rate.
    """
    print("THE RATCHET FLOOR, %d games a technician a rung. 1 is printed."
          % games)
    print(HEAD)
    for n in (1, 2, 3):
        ladder("ratchet floor %d" % n, games=games, ATT_RATCHET_FLOOR=n)


def by_dials(games=500):
    """The numbers v2 left open, one at a time. CANDIDATES, never placements."""
    print("THE OPEN NUMBERS, %d games a technician a rung. A sweep ranks;" % games)
    print("it cannot place - see aosmix.py's note and AGENTS.md.")
    print(HEAD)
    ladder("printed", games=games)
    for n in (2, 4):
        ladder("payload %d" % n, games=games, ATT_PAYLOAD=n)
    for c in (2, 4):
        ladder("flip costs %d" % c, games=games, ATT_FLIP_COST=c)
    for v in (1, 2):
        ladder("Overheated pays %d" % v, games=games, ATT_PROG_OVER=v)
    for hp in (2, 4):
        ladder("HP floor %d" % hp, games=games, ATT_HP_FLOOR=hp)
    # THE REFUND, TURNED OFF. The finale starts on a full pool however
    # construction ended, which is the ladder-compressing shape AGENTS.md
    # names: a component sized by how badly you did compresses the ladder.
    # 12 dice is a pool construction could plausibly leave.
    ladder("pool 12, not 17", games=games, ATT_POOL=12)


def check():
    """Assert what this file claims, before any figure of its is quoted."""
    bad = []

    # 1. THE HOOK IS INERT. The whole argument for subclassing rather than
    # copying is that construction is untouched, so prove it: the same seed
    # through aos.Game and through this one must build the same machine.
    for i in range(60):
        configure()
        a = aos.Game("Specialized", random.Random(900 + i), "none",
                     composition=aos.LEVELS["Standard"], tech="architect")
        aos.FINALE_MODE = "stages"
        a.play()
        configure()
        b = Game("Specialized", random.Random(900 + i), "none",
                 composition=aos.LEVELS["Standard"], tech="architect")
        b.play()
        if a.offer != b.offer or a.plan != b.plan:
            bad.append("seed %d: construction diverged (offer/plan)" % i)
            break
        if sorted(a.built()) != sorted(b.built()):
            bad.append("seed %d: a different machine was built" % i)
            break

    # 2. CONFIGURE IS IDEMPOTENT. AGENTS.md's own lesson, and cheap to hold.
    configure(ATT_PAYLOAD=2)
    configure()
    one = {k: getattr(sys.modules[__name__], k) for k in _DEFAULTS}
    configure()
    two = {k: getattr(sys.modules[__name__], k) for k in _DEFAULTS}
    if one != two:
        bad.append("configure() is not idempotent")
    if one["ATT_PAYLOAD"] != 3:
        bad.append("configure() did not reset a dial an arm had set")

    # 3. THE PRINTED NUMBERS ARE THE CARDS'. generator/build_aosfinale.py
    # types the same six, because it shipped before this model existed. Two
    # typed copies that nothing compares is how a component and its model
    # drift, so compare them - AND READ THE GENERATOR AS SOURCE, not by
    # importing it: it renders at import and needs WeasyPrint.
    import os
    import re
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "generator", "build_aosfinale.py")
    try:
        text = open(src, encoding="utf-8").read()
    except IOError:
        text = ""
        bad.append("build_aosfinale.py is not where this check expects it")
    pairs = (("THREATS", ATT_THREATS), ("PAYLOAD", _d("ATT_PAYLOAD")),
             ("THREAT_FLIP", _d("ATT_FLIP_COST")),
             ("PROG_REGULATED", _d("ATT_PROG_REG")),
             ("PROG_OVERHEATED", _d("ATT_PROG_OVER")),
             ("MISSION_FAIL_HP", _d("ATT_FAIL_HP")))
    for name, mine in pairs:
        m = re.search(r"^%s = (\d+)" % name, text, re.M)
        if not m:
            bad.append("build_aosfinale.py no longer types %s" % name)
        elif int(m.group(1)) != mine:
            bad.append("%s: the cards say %s, this model says %s"
                       % (name, m.group(1), mine))
    # The eight missions, by Target, and the nine Assembly effects by name.
    want = sorted(t for t, _c in MISSIONS)
    have = sorted(int(x) for x in re.findall(r"^    \((\d), \"", text, re.M))
    if want != have:
        bad.append("mission Targets: cards %s, model %s" % (have, want))
    for ix, (name, _s, _b, _e) in enumerate(aos.ALL_ASSEMBLIES):
        if name not in EFFECTS:
            bad.append("no finale effect modelled for %s" % name)
    if len(set(EFFECTS.values())) != len(EFFECTS):
        bad.append("two Assemblies share one modelled effect")

    # 4. THE FINALE ENDS. Every game must finish in one of the four states,
    # and none may hit the loop guard - a guard that fires is a policy bug
    # wearing a difficulty figure.
    configure()
    w, n, fin, s = run("Standard", games=120, techs=("architect",))
    if s["ranout"]:
        bad.append("%d finale(s) hit the loop guard" % s["ranout"])
    if s["stranded"]:
        bad.append("%d finale(s) ended with an empty demand and no result"
                   % s["stranded"])
    if fin and s["won"] + s["lost_payload"] + s["lost_health"] != fin:
        bad.append("%d finales, %d accounted for"
                   % (fin, s["won"] + s["lost_payload"] + s["lost_health"]))
    if s["lost_health"] == 0:
        bad.append("Health never killed anyone in %d finales" % fin)

    # 5. THE PAYLOAD LOSS IS REACHABLE, which is a question about this file
    # and not about the design. At the printed numbers it fires in 0.0 to
    # 1.6% of finales by rung - see `shape`, and that near-dead second loss
    # condition is this model's first real finding - so asserting it fires on
    # a printed arm would be asserting a design property with a sample too
    # small to see it. What is checkable here is that the CODE can lose that
    # way at all: a one-card stack must kill people. A check that cannot
    # tell an unreachable branch from a rare one is a check that goes red for
    # the wrong reason and then gets ignored.
    configure(ATT_PAYLOAD=1)
    _w, _n, fin1, s1 = run("Nobulous", games=60, techs=("architect",))
    if fin1 and s1["lost_payload"] == 0:
        bad.append("the payload loss is unreachable: %d finales on a "
                   "one-card stack and none of them lost it" % fin1)
    configure()

    # 6. THE BOOK'S OWN ARITHMETIC. rules/aos.html prints how many turns the
    # row gives at each rung, and that row is derivable from three dials -
    # so derive it and hold the book to it. The book carried "the first
    # cycle is seven turns of runway and the last is four" for a day, which
    # confuses a cycle with the whole row and is wrong about both; nothing
    # could have caught it before this function existed.
    configure()
    book = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        os.pardir, "rules", "aos.html")
    try:
        prose = " ".join(open(book, encoding="utf-8").read().split())
    except IOError:
        prose = ""
        bad.append("rules/aos.html is not where this check expects it")
    want = ", ".join("%d at %s" % (turns_before_loss(r), r) for r in RUNGS)
    if prose and want not in prose:
        bad.append("rules/aos.html does not print the turns the row gives: "
                   "expected %r" % want)
    # AND THE THRESHOLD IT TEACHES. Three flips is the first threat turn
    # that gains time; the sidebar advised two until 2026-12-27 and a player
    # following it measures 6.2 points behind at Hard. A positive phrase
    # check cannot see a leftover, so the retired wording is banned too.
    if prose and "<b>Three</b> is the first threat turn that gains" not in \
            open(book, encoding="utf-8").read():
        bad.append("rules/aos.html no longer teaches the gaining threshold")
    for gone in ("treads water", "Two or more is what moves the clock",
                 "turns of runway"):
        if gone in prose:
            bad.append("rules/aos.html still says %r" % gone)

    # THE TIER GUARD, ported from batrev.py. Two things here; the table is
    # by_tiers'. That the guard rejects a bent table, and that a tier is not
    # INERT in this model - a guard over a dial that cannot act is a guard
    # over nothing, and this file passed "none" as a literal until today.
    # 10. THE SWAP DIAL IS INERT BY DEFAULT AND LIVE WHEN SET. A sweep dial
    # with no assertion is how aosrow.py's baseline silently inherited the
    # previous arm's row size - the tell was a baseline line and an arm line
    # agreeing to the decimal - so the default has to be provably nothing.
    # AND IT MUST BE MEASURED WHERE THE CARD EXISTS: the Covert Sensor Array
    # is offered only at tier III, so a no-tier arm blanking it reads +0.0
    # for a structural reason, which by_assembly's own first version printed
    # in a table beside eight real zeros.
    def _fin(tier, swap, rung="Hard", seeds=120):
        configure(ATT_EFFECT_SWAP=swap)
        won = fin = 0
        for k in range(seeds):
            g = Game(rung, random.Random(8800 + k), tier,
                     composition=aos.LEVELS[rung], tech="architect")
            g.play()
            st = getattr(g, "_att_stat", None)
            if st is not None:
                fin += 1
                won += st["won"]
        return won, fin

    a = _fin("none", {})
    b = _fin("none", dict((n, EFFECTS[n]) for n in EFFECTS))
    configure()
    if a != b:
        bad.append("ATT_EFFECT_SWAP is not inert when it names each card's "
                   "own effect: %r against %r" % (a, b))
    c = _fin("none", {"Sensor Array": None})
    configure()
    if c[1] != a[1]:
        bad.append("ATT_EFFECT_SWAP moved construction: %d finales against %d"
                   % (c[1], a[1]))
    if c[0] >= a[0]:
        bad.append("blanking the dearest effect cost nothing: %d wins "
                   "against %d" % (c[0], a[0]))
    # And the ninth card is reachable ONLY at tier III, which is the claim
    # that makes by_assembly skip its no-tier row rather than print a zero.
    name = aos.ALL_ASSEMBLIES[len(aos.ASSEMBLIES)][0]
    if _fin("none", {name: None}) != a:
        bad.append("%s acts at no tier, so by_assembly should not skip it"
                   % name)
    if _fin("III", {name: None}) == _fin("III", {}):
        bad.append("%s does nothing at tier III either, so its row there is "
                   "not a measurement" % name)
    configure()

    bad += prove_tiers()
    comp = aos.LEVELS["Standard"]
    got = {}
    for tier in ("none", "III"):
        rng = random.Random(4242)
        fin = n = 0
        for _ in range(150):
            g = Game("Standard", rng, tier, composition=comp,
                     tech="architect")
            g.play()
            fin += reached_finale(g)
            n += 1
        got[tier] = 100.0 * fin / n
    if abs(got["none"] - got["III"]) < 0.01:
        bad.append("tier III changes nothing: both reach %.1f%%"
                   % got["none"])

    # 8. ROOT ACCESS REACHES THIS FINALE. Three arms, because the clause was
    # printed on the card for five days while reaching nothing at all and
    # every local invariant held - the model simply never looked at
    # bkd["root"] after construction. A clause is implemented when it CHANGES
    # SOMETHING at the tier that prints it and NOTHING at the tiers that do
    # not, so both halves are asserted, and the card is read as source to
    # make sure the words are still on it.
    nrj = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       os.pardir, "generator", "build_nrj.py")
    try:
        cards = open(nrj, encoding="utf-8").read()
    except IOError:
        cards = ""
        bad.append("build_nrj.py is not where this check expects it")
    if cards and ("treat one failed element or mission as successful"
                  not in cards):
        bad.append("Root Access no longer prints the mission clause this "
                   "finale implements")

    def _root(tier, how, seeds=90):
        """FIN and the charge counters at one tier under one setting.

        ONE STREAM PER GAME, for by_carry's reason: a finale that consumes a
        different amount of randomness would move construction in the later
        games of a shared stream, and this assertion is about a few points.
        """
        configure(ATT_ROOT=how)
        fin = 0
        st = collections.Counter()
        for k in range(seeds):
            g = Game("Hard", random.Random(31337 + k), tier,
                     composition=aos.LEVELS["Hard"], tech="architect")
            g.play()
            s_ = getattr(g, "_att_stat", None)
            if s_ is not None:
                fin += 1
                st.update(s_)
        return fin, st

    f_on, s_on = _root("III", "spend")
    f_off, s_off = _root("III", "none")
    configure()
    if f_on != f_off:
        bad.append("ATT_ROOT moved construction: %d finales against %d"
                   % (f_on, f_off))
    if s_on["root_held"] == 0:
        bad.append("no tier III finale ever arrives holding Root Access, so "
                   "the carryover cannot be measured")
    if s_on["root_spent"] == 0:
        bad.append("Root Access is never spent in %d tier III finales" % f_on)
    if s_on["failed"] >= s_off["failed"]:
        bad.append("Root Access saved no mission: %d failures with the "
                   "clause, %d without" % (s_on["failed"], s_off["failed"]))
    # AND IT IS THE CARD'S TIER AND NOT THE FINALE'S. claim_backdoor() gates
    # on tier III, so at every other tier the charge must never arrive - a
    # carryover that leaked would hand six games' worth of NRJ content to a
    # player who bought none of it.
    for tier in ("none", "I", "II"):
        _f, st = _root(tier, "spend", seeds=40)
        if st["root_held"]:
            bad.append("Root Access arrived at tier %s, which does not print "
                       "it" % tier)
    configure()

    for line in bad:
        print("  FAIL  %s" % line)
    print("%d check(s) failed" % len(bad))
    return len(bad)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    g = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if what == "check":
        sys.exit(check())
    fn = {"peg": by_peg, "shape": by_shape, "policy": by_policy,
          "dials": by_dials, "dead": by_dead, "floor": by_floor,
          "pace": by_pace, "grind": by_grind, "phases": by_phases,
          "stdmix": by_stdmix, "stdfin": by_stdfin,
          "tiers": by_tiers, "carry": by_carry,
          "assembly": by_assembly}[what]
    fn(**({"games": g} if g else {}))
