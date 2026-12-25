"""Automaton of Shale: allocate dice to Elements before rolling.

Rules source: rules/aos.html; Program targets and Element counts are lifted
verbatim from playtest/dist/app.js, which carries the canonical tables.

A Program shows several Elements, each with a printed Target. Dice are
allocated to Elements up front, then each Element is rolled. An Element that
misses its Target fails; two failed Elements in one Program is a Catastrophic
Failure and costs 1 HP.

ASSEMBLIES, 2026-11-24. A clean run - no failed element - also lets you
INSTALL that Program in a Build slot on one of five revealed Assemblies, and
the game is won by building three of them within three rounds and then
running their backs as three stages of one final Program, with at most two
failed elements across the whole of it.

An installed Program is held out of the deck, so success shrinks the pool it
came from. That is the whole shape of the thing, and it is why the spec as
handed over measures 2.7% at Standard where the AoS it replaced measured
52.0%: three rounds had to yield six to nine clean runs out of a deck that
gets shorter and worse every time one lands. It is exactly SIX since
2026-12-09, when the fronts went flat - every Assembly asks two Programs,
so the build load stopped depending on which three you picked. simulation/aosdeadline.py is
the measurement and prices each lever; ROUNDS, BUILD_TARGET, FINALE_ALLOWED,
FINALE_RECOVERY, FINALE_ESCALATION and KEEP_INSTALLED are the dials.

UNIFORM FRONTS, 2026-12-09. Every Assembly asks TWO Programs and the
finale forgives TWO failed elements. The slot count was forecasting the
back and hiding it at the same time - 92% of trios were 2-slot, so the
three-element backs were 4.6% of reveals - and flat fronts take that to
37.6% without moving a single Target. BIG_FRONTS and restore_big_fronts()
put the old shape back; see the comment on them.
"""
import collections
import itertools
import random

from dice import COLORS, EV, FACES, best_first, policy_value, roll

# ASSEMBLIES (2026-11-24), replacing the eight standalone Advanced
# Programs. One card, two faces, two different jobs: the front is the
# design filled during the game - BUILD slots filled by Programs that
# SURVIVED their run, which is INSTALL_REQUIRES "nocat" and not "clean";
# this comment said "cleanly-run" until 2026-12-15, three weeks after the
# rule changed and four days after the printed front was corrected - and
# the back is the finale stage it becomes.
#
# THE BACKS WERE RE-PAIRED 2026-12-15 so that no Assembly's Advanced
# colors line repeats its own Build line. Element counts and Targets did
# not move, and nothing in this model can see which two colours a back
# asks for; generator/aos.py carries the reasoning and the figures.
#
# (name, build slots, Advanced Program name, [(colour, Target), ...])
#
# The Covert Sensor Array is the ninth, offered only at Tier III, where it
# replaces the standard Sensor Array. check_app_sync.py holds this table
# against generator/aos.py, which is where the cards are printed from.
ASSEMBLIES = [
    ("Drive Train",     ["P", "Y"],      "Rapid Approach",         [("B", 3), ("G", 3)]),
    ("Control Array",   ["B", "G"],      "Correct a Heading",      [("P", 2), ("Y", 4)]),
    ("Balance Gyro",    ["P", "G"],      "Recover from a Stumble", [("B", 3), ("Y", 3)]),
    ("Sensor Array",    ["B", "Y"],      "Unobserved Entry",       [("P", 4), ("G", 2)]),
    ("Load Frame",      ["P", "Y"],      "Carry a Moving Load",    [("G", 3), ("G", 2), ("Y", 3)]),
    ("Power Regulator", ["B", "G"],      "Sustain Peak Output",    [("P", 3), ("P", 2), ("B", 2)]),
    ("Articulated Arm", ["G", "Y"],      "Place a Fragile Load",   [("P", 2), ("B", 3), ("B", 2)]),
    ("Traction Module", ["P", "B"],      "Cross Broken Ground",    [("G", 3), ("Y", 3)]),
]
COVERT = ("Covert Sensor Array", ["B", "Y"], "Erase the Audit Trail",
          [("P", 2), ("G", 3), ("G", 2)])
ALL_ASSEMBLIES = ASSEMBLIES + [COVERT]

# UNIFORM FRONTS, 2026-12-09, and the one dial that undoes them. Every
# Assembly asks TWO Programs now; four of them asked three until today.
#
# WHAT THE SLOT COUNT WAS REALLY DOING was forecasting the back, and
# then stopping anybody from ever seeing it. A 2-and-3 mix makes the
# chooser take 2-slot trios 92% of the time - fewest slots is the only
# cost a front shows - and all four 3-element backs sat behind 3-slot
# fronts. Measured at Standard, 9,000 games: Load Frame was 1.9% of all
# reveals and fails 49.8% of the stages it appears in, Power Regulator
# 1.3%, Articulated Arm 1.3%. Three-element backs were 4.6% OF REVEALS.
# The range was printed on the cards and the shapes were hiding it.
#   Flat fronts put it in play: every back lands 11.5-13.3% of reveals,
# three-element backs reach 37.6%, and Load Frame goes 1.9% -> 12.9%. A
# player meets a three-element stage in four games out of five instead
# of one in eight. No back moved to get that - not one Target.
#   AND THE SECOND FORGIVEN FAILURE IS WHAT PAYS FOR IT. Flat fronts at
# FINALE_ALLOWED = 1 read 59.6 / 42.8 / 32.5 / 20.8 against the mix's
# 63.8 / 45.8 / 34.2 / 21.8, because the cruel backs now get flipped;
# at 2 they read 66.3 / 49.3 / 36.8 / 23.9, which is |off| 1.4 on a peg
# the shipped shape misses by 4.0. Raising BUILD_TARGET instead was the
# other candidate and it is a rout: four Assemblies reads 30.8 at
# Standard, two gives only two reveals.
#   Nothing printed on a front compensates a third slot, which is why
# this is the answer and a wild slot was not: a grey any-colour third
# slot recovers 4.5 points of the 23.7 that taking 3-slot Assemblies
# costs, and letting that slot forgive a Catastrophic Failure makes it
# worse, because the greedy install stuffs a wrecked Program into the
# one slot any Program could have filled.
BIG_FRONTS = {"Load Frame": ["P", "P", "Y"],
              "Power Regulator": ["B", "B", "G"],
              "Articulated Arm": ["P", "G", "G"],
              "Traction Module": ["B", "Y", "Y"]}


def restore_big_fronts():
    """Put the 2-and-3 slot mix of 2026-11-24 back.

    Pair it with FINALE_ALLOWED = 1 to reproduce any AoS figure published
    before 2026-12-09 - aosgrid.txt's old rows, aosdeadline.txt,
    aosends.txt. Fronts are read live off ALL_ASSEMBLIES by build_slots(),
    and every derived table in this file comes off the BACKS, so swapping
    the fronts needs nothing else refreshed.
    """
    for i, a in enumerate(ASSEMBLIES):
        if a[0] in BIG_FRONTS:
            ASSEMBLIES[i] = (a[0], BIG_FRONTS[a[0]], a[2], a[3])
    ALL_ASSEMBLIES[:] = ASSEMBLIES + [COVERT]
def three_element_hard(unstable=(2, 3, 4), volatile=(2, 4, 5)):
    """Take Unstable and Volatile from FOUR elements to THREE.

    JON'S CALL, 2026-12-17, against the alternative of loosening the
    install bar on the Overheated face: the hard rungs carry their
    difficulty in TARGETS instead of in element count.

    WHY, measured the same day: a clean install is the bar on both faces
    under the rework, and P(clean run) by class - every element funded to
    the Target+1 cap, best dice first, out of a FULL pool - reads Routine
    59.6%, Specialized 50.1%, Unstable 28.5%, VOLATILE 21.7%. All eight
    Unstable and all eight Volatile cards print four elements, the hard
    rungs ARE those classes, and six installs are needed while two
    failures retire a card. Deck-14 Hard measured 3.0% and Nobulous 0.7%.
    THE CLEAN BAR IS INCOMPATIBLE WITH FOUR-ELEMENT PROGRAMS: cutting an
    element removes a whole multiplicative factor, and raising a Target
    costs less than the factor removed.

    THE MULTISET IS THE UNIT, as PROGRAM_TARGETS' own Volatile note says -
    one multiset permuted, so no card in a class is harder than another.
    Three elements leaves far fewer permutations, and a class of eight
    identical fronts would undo the distinctness work of 2026-12-15, so
    the pick is the SIX-permutation multisets with a spread under a point:

        (2,3,4)  sum  9, 12 dice, 6 perms, P(clean) 41.6-42.4%
        (2,4,5)  sum 11, 14 dice, 6 perms, P(clean) 27.3-28.0%

    which puts the ladder at 59.6 / 50.1 / 42.0 / 27.7 against today's
    59.6 / 50.1 / 28.5 / 21.7. (3,3,3) and (4,4,4) were refused for having
    ONE permutation each; (3,3,4) grades more smoothly at 35.0% but has
    three.

    AND THAT ROW PUT SPECIALIZED IN THE WRONG PLACE. Every P(clean) figure
    quoted above is one card a class, dice only, out of a FULL pool. In
    situ the four classes read ~61-66 / ~19-27 / ~36-54 / ~19-20: Routine
    matches, and SPECIALIZED IS OUT BY 27 POINTS AND BELOW UNSTABLE - this
    call leaves it the only class still mostly printing four elements and
    the only one carrying more than one dot, and takes Unstable's Target
    sum to 9.00, BELOW Specialized's 9.12. Calling this WITHOUT
    three_element_spec() therefore inverts the class order; see that
    function and rules/AoS_REWORK.md.

    NOT PRINTED. This mutates the model's tables only - generator/aos.py
    still prints four elements, and check_app_sync.py holds the two
    against each other, so calling this does NOT make the model agree with
    the cards. It is here to measure the proposal, not to ship it.
    """
    for deck, ms in (("Unstable", unstable), ("Volatile", volatile)):
        perms = sorted(set(itertools.permutations(ms)))
        n = len(PROGRAM_TARGETS[deck]["front"])
        fronts = [list(perms[i % len(perms)]) for i in range(n)]
        PROGRAM_TARGETS[deck]["front"] = fronts
        # CAP THE DOTS FIRST, for the reason three_element_spec() spells out
        # two functions down: the back raises the RINGED element, the ring is
        # the first dotted slot, and a four-element card can carry its dot in
        # the fourth slot - which three slots do not have. Read the backs off
        # the PRINTED dots and `next(..., 0)` finds no dot in the first three
        # slots, silently rings element 0 instead, and the card raises an
        # element it does not require.
        #   IT WAS THE OTHER WAY ROUND UNTIL 2026-12-22, which made this
        # function NOT IDEMPOTENT: the first call read the printed four-slot
        # dots and ringed element 0 on the two cards whose dot sat in slot 4
        # (Unstable 6 and Volatile 4), and a SECOND call read the three-slot
        # dots this loop had just written and ringed the right one. So a
        # harness that configured once measured one game and the reference
        # check in AGENTS.md, which configures per game, measured another -
        # 272 against 279 on the same 600-game cell. See aosninth.txt.
        reqs = []
        for dots in PROGRAM_REQS[deck]:
            col = next((c for c in dots if c), None)
            k = next((j for j, c in enumerate(dots) if c), 0)
            row = [None, None, None]
            row[min(k, 2)] = col
            reqs.append(row)
        PROGRAM_REQS[deck] = reqs
        # Backs raise the RINGED element by 1, as every AoS deck does; the
        # ring is the dotted element, so read it off the CAPPED PROGRAM_REQS
        # written just above, never off the printed four-slot row.
        backs = []
        for i, f in enumerate(fronts):
            dots = PROGRAM_REQS[deck][i]
            k = next((j for j, c in enumerate(dots[:3]) if c), 0)
            b = list(f)
            b[k] += 1
            backs.append(b)
        PROGRAM_TARGETS[deck]["back"] = backs


def three_element_spec(spec=(2, 3, 3), dots=1):
    """Take SPECIALIZED from four elements to three, and cap its dots.

    THE CLASS ORDER IS INVERTED WITHOUT THIS, measured 2026-12-17 and
    written up in rules/AoS_REWORK.md. After three_element_hard() the
    in-situ clean rate by class reads, at Hard, Specialized 18.9% against
    VOLATILE's 20.2%, and at Nobulous 18.3% against 18.7%: the class meant
    to be second EASIEST is the hardest in the set. Two causes, both left
    standing by three_element_hard():

      * Specialized is the ONLY class still mostly printing four elements
        (5 of 8), and the clean-install bar multiplies over elements.
      * It is the ONLY class carrying more than one colour dot - 2.25 a
        card, with Carry a Moving Load carrying all four.

    And its Target sum, 9.12, ended up ABOVE Unstable's 9.00 when that
    class went to {2,3,4}. So it is above Unstable on every axis.

    THE DEFAULT PUTS IT BACK BETWEEN ROUTINE AND UNSTABLE. Routine sums
    7.38 and Unstable 9.00, so Specialized wants 8: {2,3,3}, three
    permutations. Six-permutation multisets need three distinct values and
    {2,3,4} is Unstable's own, so the distinctness that three_element_hard
    bought with perms is bought here with the dots instead - which differ
    card by card and are what the fronts of this class have always been
    told apart by.

    `dots` caps the required colours a card carries: 1 matches the other
    three classes, None keeps the printed dots truncated into three slots.
    The dots are about two fifths of the inversion on their own - cutting
    Specialized to one dot lifts every Hard mix 6-7 points but closes only
    1.9 of the 4.9 - so BOTH halves are needed and `dots=None` is for
    measuring the split, not for proposing.

    NOT PRINTED, exactly as three_element_hard() is not: generator/aos.py
    still prints four elements and the printed dots, and
    check_app_sync.py holds the two against each other. This is here to
    measure the proposal.
    """
    deck = "Specialized"
    perms = sorted(set(itertools.permutations(spec)))
    n = len(PROGRAM_TARGETS[deck]["front"])
    fronts = [list(perms[i % len(perms)]) for i in range(n)]
    PROGRAM_TARGETS[deck]["front"] = fronts
    # Cap the dots FIRST: the back raises the ringed element, and the ring
    # is the first dotted slot, so the backs have to be read off the capped
    # dots or a card can ring a slot it no longer requires.
    reqs = []
    for printed in PROGRAM_REQS[deck]:
        # KEEP THE PRINTED POSITION, clamped into three slots, and do not
        # repack the dots to the front: slot 0 of {2,3,3} is the Target-2
        # element, so packing every dot there would quietly make every
        # required colour the CHEAPEST element on its card.
        kept = [(min(j, 2), c) for j, c in enumerate(printed) if c]
        if dots is not None:
            kept = kept[:dots]
        slots = [None, None, None]
        for j, col in kept:
            while slots[j] is not None and j < 2:
                j += 1
            slots[j] = col
        reqs.append(slots)
    PROGRAM_REQS[deck] = reqs
    backs = []
    for i, f in enumerate(fronts):
        k = next((j for j, c in enumerate(PROGRAM_REQS[deck][i][:3]) if c), 0)
        b = list(f)
        b[k] += 1
        backs.append(b)
    PROGRAM_TARGETS[deck]["back"] = backs


_LONGC = {"P": "purple", "B": "blue", "G": "green", "Y": "yellow"}

# FIVE OFFERED AND A COLOUR FLOOR ON THE DECK, both measured in
# simulation/aosbuild.py - and the six this shipped with from 2026-11-24
# to 2026-12-15 was bought with a figure that the flat fronts of
# 2026-12-09 had already paid off. The gate it was answering is real: at
# the handed-over five with no floor, 15.4% of Standard setups could not
# build three Assemblies AT ALL before a die was rolled, and six took that
# to 4.7%. But every Assembly asks TWO Programs now where four asked
# three, so the same sweep re-run at the shipped fronts reads 6.06% for
# five with no floor, and the colour floor alone takes five to 0.25%.
# Six's own 0.10% buys 0.15 of a percentage point and an offer a player
# reads as "most of the deck".
#
#   offer / floor         Easy  Standard    Hard  Nobulous   buildable trios
#     4 / >=0           16.16%    16.07%  14.51%    10.64%              2.48
#     4 / >=2            5.29%     5.50%   4.92%     3.77%              3.04
#     5 / >=0            6.04%     6.06%   4.75%     3.08%              6.18
#     5 / >=2 (ships)    0.28%     0.25%   0.14%     0.00%              7.63
#     6 / >=2            0.06%     0.10%   0.03%     0.00%             15.29
#
# FOUR IS STILL INSIDE THE LADDER'S BAR and was refused on this gate
# alone: 5.50% dead at Standard is one setup in eighteen thrown away
# before a die is rolled, which is the failure this pair of dials exists
# to close.
#
# WHAT FIVE BUYS BESIDES THE 0.15 - AND THE ARGUMENT CHANGED SHAPE ON
# 2026-12-15, when the Build side went from four printed pairings to all
# six. It used to be that all FOUR pairings were on the table in 32 deals
# of 56 at five against 24 of 28 at six, 57% against 86%, so a missing
# pairing became something a player meets. SIX pairings cannot all be on
# a table of five at all, so the measure is now how many DISTINCT
# pairings an offer shows: 3.57 of a possible 4 before, 4.29 of 6 now,
# and the offers in which two cards ask the same two colours fall from 56
# of 56 to 36 of 56. Exact, not sampled, both times - a count of subsets.
# Tier III differs, because the Covert Sensor Array is guaranteed a place
# and carries BY. Three Assemblies are built from the offer either way,
# and the trio count says five still leaves seven buildable trios to
# choose between.
#
# Set OFFER_SIZE to 6 to reproduce any AoS figure published between
# 2026-11-24 and 2026-12-15 - the flat-fronts row of aosgrid.txt and
# everything above that file's 2026-12-15 divider. The ladder itself is
# not typed here: peg.LADDERS owns it and check_app_sync.py fails any
# simulation file that copies it onto a line. Set OFFER_SIZE to 5 with
# COLOR_FLOOR 0 for the spec as handed over.
OFFER_SIZE = 5
COLOR_FLOOR = 2

# Which Assembly the next clean Program goes into. "greedy" finishes the
# nearest-to-done first, which is what a player does and what the deadline
# rewards; "scarce" fills the slot fewest remaining Programs can answer.
# "none" installs nothing, which is the old game and loses every time.
INSTALL_POLICY = "greedy"

# THE FOUR DIALS THE ASSEMBLY RULES TURN ON, each shipping at what the
# handed-over spec says and each able to restore a different reading of
# it. simulation/aosdeadline.py prices them one at a time; they exist
# because the spec as written measures 2.7% at Standard and the question
# of which lever to pull is a design question, not a modelling one.
#
#   ROUNDS          how many passes through the deck before the deadline.
#   BUILD_TARGET    Assemblies needed, and so stages in the finale.
#   FINALE_ALLOWED  failed elements the finale forgives, across all of
#                   it. TWO since 2026-12-09, where it was one from the
#                   handover: it is what pays for the uniform fronts,
#                   which put the three-element backs into circulation.
#                   Set it to 1 with restore_big_fronts() to reproduce
#                   anything published before that.
#   KEEP_INSTALLED  False holds an installed Program out of the deck, as
#                   printed. True leaves it in, which is the single
#                   biggest lever: it stops the deck shrinking every time
#                   a clean run lands and keeps rounds 2 and 3 from being
#                   made entirely of the Programs that failed.
# WHAT "COMPLETE A PROGRAM" HAS TO MEAN BEFORE IT CAN BE INSTALLED. The
# handoff says "after a clean run", and "clean" is the word AoS already
# uses for the Program Reward: NO failed element at all. But the Reward is
# a bonus and a slot is the whole game, so the same bar in both places is
# worth pricing rather than assuming.
#
#   "clean"   no failed element - the handoff as written, and the Reward's
#             own condition.
#   "nocat"   at most one failed element: the Program did not suffer a
#             Catastrophic Failure. One failure already costs the Reward
#             and flips the card to Overheated, so this is not free.
#   "any"     finishing the Program at all, however it went.
#
# ADOPTED "nocat" ON 2026-11-25. "clean" is what the handoff wrote and it
# measured 2.7% at Standard against the 52.0% of the AoS it replaced - the
# finale was never the problem (94% of the games reaching it win it),
# three rounds simply cannot yield six to nine clean runs out of a pool
# that shrinks every time one lands. No deck size rescues it: 8 through 14
# cards never pass 22.7%. Charging the same failed element twice, once for
# the Reward and once for the slot, was the whole of it.
INSTALL_REQUIRES = "nocat"

ROUNDS = 3
BUILD_TARGET = 3
FINALE_ALLOWED = 2

# Whether the finale's second failed element charges its 1 Health. It is
# the Catastrophic Failure of the one Program the three stages are, so it
# does - but it charged nothing before 2026-12-09, when FINALE_ALLOWED
# was 1 and the game ended on that element first. Set it False with
# FINALE_ALLOWED = 1 and restore_big_fronts() to reproduce an older
# figure; on its own it would price a rule nothing ever played.
FINALE_CAT_COSTS_HP = True

# WHAT RECOVERY LANDS BETWEEN THE FINALE'S STAGES. Three readings:
#
#   "rec"       the flat REC refill, as it ships and as every published
#               AoS figure was measured
#   "none"      no Recovery at all between stages
#   "elements"  one die per ELEMENT of the stage just run, so 2 or 3,
#               and NOT capped by REC - which is the sharp end of it,
#               because it nullifies the +1 REC Program Reward inside
#               the finale and makes a 2-element stage refill less than
#               a 3-element one
#
# Jon asked for "none" and then for "elements" on 2026-12-15; both are
# measured in simulation/aosfinale.txt. Leave it at "rec" to reproduce a
# published row.
#
# rules/aos.html: "Recover after the last construction run, and again
# between stages." That second clause is what resets the pool twice
# inside the finale, and it is the whole reason a finale of 18 to 22
# successes is reachable at all - the entire 17-die pool rolled ONCE is
# worth 13.17 expected successes, so one allocation across all nine
# elements could not reach even the easiest trio.
#
# SET IT False AND THE THREE STAGES SHARE ONE DEPLETING POOL. Exhausted
# dice already persist across Programs - self.exhausted is cleared only
# in __init__ - so suppressing the refill is the whole of the change: a
# die burnt in stage 1 is still gone in stage 3. That is "one monster
# Program" in substance without touching a single printed Target, which
# is what Jon asked to have measured on 2026-12-15.
#
# IT SUPPRESSES THE FLAT REC AND NOTHING ELSE. Optimal Implementation's
# "recover 2 exhausted dice" is a printed ELEMENT result inside a stage,
# not a Recovery between Programs, and the Debugger's dbg_rec / dbg_clean
# are printed abilities; all three still pay. Only the rulebook's own
# between-Program refill is withheld, which is the sentence under test.
#
# The recovery after the LAST CONSTRUCTION RUN is untouched: run_program
# applies the refill at its own end, so that one lands on the last
# construction Program and never reaches this branch.
FINALE_RECOVERY = "rec"
FINALE_RECOVERY_MODES = ("rec", "none", "elements")

# THE FINALE ESCALATES WITH THE DAMAGE YOU BUILT IT OUT OF. Jon's idea,
# 2026-12-15: every OVERHEATED Program installed in an Assembly raises a
# Target on the Advanced Program its back becomes.
#
# WHY IT IS THE RIGHT SHAPE WHERE THE RECOVERY DIALS ARE NOT. Measured the
# same day: a finale stage is entered with ~16 dice available against a
# Target+1 cap that lets only ~9 be placed, so the CAP binds and the pool
# does not. Taking dice away (FINALE_RECOVERY) moves ~2 against a ~7-dice
# surplus and barely registers; lowering Targets lowers the cap and makes
# the surplus WORSE. Raising a Target raises the cap, which is the only
# move that lets the idle dice be spent and so is the only one that can
# make "2 or 3 dice on a Target of 3" a question again.
#
# THE FUEL IS THERE: Overheated cards among the six installed run 2.40 at
# Easy, 3.21 at Standard, 3.53 at Hard and 4.14 at Nobulous, and almost
# every game has between 2 and 5 - see simulation/aosfinale.txt. Note what
# that gradient does: the penalty is heaviest where the game is already
# hardest, so this STEEPENS the ladder rather than translating it.
#
#   "off"         as it ships; no published figure moves
#   "first"       Jon's literal version - the whole count onto the FIRST
#                 element of every stage. At Standard that is +3.21 on one
#                 element, taking it from Target ~2.6 to ~5.8 with a cap of
#                 ~7 dice, which needs 6 successes from 7 dice three times
#                 over against a finale that forgives two. Expect it to be
#                 lethal; it is measured because it is the stated idea.
#   "spread"      the same count, round-robin across the stage's elements
#   "own"         only the Overheated cards in THAT Assembly's own slots,
#                 onto its first element. Self-limiting at +2, because an
#                 Assembly has two Build slots, and it ties the consequence
#                 to the card that caused it.
#   "own_spread"  per-Assembly, spread across its elements
#
# FINALE_ESCALATION_PER is a DIVISOR - 2 prices the move at "+1 per two
# Overheated installs". FINALE_ESCALATION_CAP caps the total rise on one
# stage, or None for no cap.
# WHETHER A REQUIRED-COLOUR SHORTFALL FAILS THE WHOLE STAGE, which is what
# rules/aos.html prints for the finale: "Every element carries a required
# color ... If you cannot supply one, lose 1 Health as usual and EVERY
# ELEMENT IN THAT STAGE COUNTS AS FAILED."
#
# THE MODEL CHARGED ONE FAILURE, NOT THE STAGE, until 2026-12-15 - the
# shortfall branch returns a flat 1 whatever deck it is in, which is right
# for an ordinary Program ("treat the Program as failed for Regulated/
# Overheated progression") and wrong for a finale stage. It fires on 3.57%
# of finale stages as the game ships, charging 251 failures where the rules
# charge 637 at Standard, so EVERY PUBLISHED AoS FIGURE BEFORE THAT DATE IS
# OPTIMISTIC. Set it False to reproduce one.
#
# It matters most to anything that starves the pool of a COLOUR: the
# shortfall rate trebles to 10.8% under FINALE_RECOVERY "none", which is
# most of why that arm measured -7.4 at Standard.
FINALE_REQ_FAILS_STAGE = True

# THE FINALE AS ONE ALLOCATION - Jon's first reading of it, 2026-12-15:
# "I thought the three assemblies were all flipped at once to create one
# 'monster' program to be completed." Both owners say staged today, and
# rules/aos.html prints "reveal and resolve one stage at a time", so this
# is a DESIGN PROPOSAL and not a reading of the printed game.
#
# WHY IT IS THE ONLY STRUCTURE THAT REACHES THE PROBLEM. Measured
# 2026-12-15: a staged finale is entered with ~16 dice against a Target+1
# cap that admits ~9, so no allocation decision exists. Nothing closes a
# seven-die gap - removing the between-stage Recovery moves ~2, and the
# escalation arms lift the cap to 11.9 at best while reading 32.5% at
# Standard. Merging the stages multiplies the ELEMENT COUNT instead: nine
# elements at Target 1 cap out at 18 against ~16 available, so the pool
# binds everywhere and every element is a live "one die or two".
#
# AND IT INVERTS THE ARGUMENT AGAINST LOW TARGETS. Jon's objection - that
# a Target of 1 or 2 is a dead decision next to committing 2 or 3 dice to
# a Target of 3 - holds for a 2-element stage, where you can always cap
# out and the Target value is the only tension there is. It does not carry
# to nine elements, where the scarcity comes from the COUNT and a Target
# of 1 is a real question because you cannot afford two dice everywhere.
#
# WHAT IT COSTS ELSEWHERE, and neither is modelled as a choice: three
# Limitations become one, which is a straight gift, and one Strategy pool
# covers nine elements instead of three covering two or three, which is
# the reverse. Weigh the measured figure knowing both moved.
FINALE_MODE = "stages"
FINALE_MODES = ("stages", "monster", "missions")

# ---------------------------------------------------------------------
# THE REWORKED FINALE - reverse tower defense, FINALE_MODE "missions".
#
# Modelled 2026-12-17 on Jon's call. rules/AoS_REWORK.md specifies it from
# item 6 to item 10; what follows implements exactly that, and every
# number here is READ OFF THE PRINTED BACKS rather than invented:
#
#   * The three built Assembly BACKS are the board. Each back element is a
#     SLOT: its number is how many dice FIT, not a total to beat, and its
#     colour dot still demands one die of that colour IN THAT SLOT. Red
#     satisfies no dot. Trio capacity is 18-22 against a 17-die pool, so
#     the allocation binds - which is the whole point of the rework.
#   * MISSIONS equal the element count across the three backs, 6 to 9.
#     Five backs carry two elements and four carry three.
#   * Scoring is binary and the rung sets a FAILURE ALLOWANCE.
#   * Overheat cards raise the NEXT mission's Target, +1 each to a cap of
#     +2. The pile is whatever construction accrued, which is the link the
#     standalone prototype behind AoS_REWORK.md's table could not have.
#
# WHAT IS NOT SPECIFIED, and is therefore a dial here rather than a guess
# written into the code: the turn loop and the threats. AoS_REWORK.md's
# own "Open" list says the turn loop, whether dice return, the payload
# ratchet and the Assembly effect costs all still need deciding. THERE
# ARE NO THREATS IN THIS MODEL, so every figure it produces is an UPPER
# BOUND on the finale - a tower defense with no towers to manage.
FINALE_MISSION_TARGET = 5      # "At base 5", AoS_REWORK.md
FINALE_MISSION_RAISE_CAP = 2   # "+1 per Overheat card, to a maximum of +2"
# WHAT HAPPENS ON THE NINTH MISSION. The printed deck holds EIGHT cards and
# a trio of three three-element backs asks NINE, which the draft's own open
# list raises and nothing in the design answers. This code has always
# answered it, silently and in the most generous way available: when the
# deck runs out `tgts.pop() if tgts else FINALE_MISSION_TARGET` falls back
# to the BARE base Target with NO CLAUSE, which on the printed deck is a
# tied-easiest card carrying no text at all. Every rework figure published
# before 2026-12-22 was measured through that rule.
#   "target"     the fallback as it stands - base Target, no clause
#   "reshuffle"  the discard comes back and the ninth is a real card again,
#                which is the ordinary board-game answer and needs no new
#                component
#   "cap"        the deck IS the demand: a trio that asks for more than the
#                deck holds simply faces the deck
# Measured 2026-12-22 in aosninth.txt: the case arises in about 1.9% of
# finales - the player picks AWAY from three-element backs, so it is well
# under the 4.8% a uniform trio would give.
#   ADOPTED "reshuffle", 2026-12-22, and NOT on the numbers: all three are
# worth about a tenth of a point of whole-game win and the two that keep the
# mission cannot be told apart at all (68.73/69.51 against 69.81/71.70
# conditional on a ninth arising, SE near 2.4). The argument is structural
# and the model cannot see it, because the player's trio choice does not
# re-optimise against this dial: EACH RULE CHANGES THE RATE AT WHICH ITS OWN
# CASE ARISES. "cap" lets a nine-element trio face EIGHT missions while
# holding 7-8 dice a back instead of 6, so it rewards the long backs and a
# real player would take them more often; "target" tilts the same way, more
# mildly, since the ninth is then the easiest card in the deck. "reshuffle"
# is the only neutral one - the ninth comes from the same distribution as
# the first eight - and it needs nothing printed.
#   "target" is the dial that restores every figure published before this
# date. Note that neither AGENTS.md reference cell can see this: both read
# 279 and 275 under either mode.
FINALE_NINTH = "reshuffle"
FINALE_NINTHS = ("target", "reshuffle", "cap")
FINALE_ALLOWANCE = 2           # missions the rung forgives; the second axis
# WHO FUNDS A MISSION, the one open question the table above turns on:
#   "one"  a single Assembly funds each mission - 7 missions, 7 turns, and
#          the binding constraint is that Assembly's own 6-8 capacity.
#   "all"  all three Assemblies may pour into the mission in front of them,
#          so the constraint is the 18-22 trio capacity against 17 dice.
# AoS_REWORK.md's table says "one Assembly a mission" and its scale note
# says "a seven-turn finale", which agree only under "one". Both are
# measured; see the validation against that table in aosfin.txt.
FINALE_MISSION_FUND = "one"
FINALE_MISSION_FUNDS = ("one", "all")
# "Whether dice return at end of turn" is open. True is the tower-defense
# shape AoS already prints ("allocating dice is not spending them"), where
# the pool erodes from threats rather than from use - and with no threats
# modelled that makes the pool effectively infinite, which is the
# optimistic end of the open question.
FINALE_DICE_RETURN = True

# ---------------------------------------------------------------------
# THE THREATS, designed 2026-12-17 on Jon's call.
#
# WHY THEY ARE THE MISSING HALF, and not decoration: with no threats, ONE
# Assembly funds the mission and the other two produce successes with
# NOWHERE TO GO. That is the whole reason the modelled finale came out
# slack - not a Target that is too low, but two thirds of the output being
# free. AoS_REWORK.md's own loop is "threat arrives, standing threats
# advance, allocate, roll, spend successes on progress OR ON THREATS,
# recover", and its "progress, or hold the line" is exactly that dual
# sink. Threats are what the cold Assemblies pay for.
#
# EVERYTHING HERE IS BUILT FROM PIECES THE DESIGN ALREADY NAMES:
#   * The pool erodes from "threats that get through rather than from
#     use" - so an activation EXHAUSTS DICE, which is the tower-defense
#     shape AoS_REWORK.md asks for, and recovery is what stops the player
#     facing an empty pool.
#   * Three of the nine Assembly effects already reference threats -
#     Unobserved Entry stops one arriving, Recover from a Stumble absorbs
#     an activation, Rapid Approach spends before they advance - so the
#     effects were written against a threat system that had never been
#     specified. These numbers are what they were waiting for.
#   * Dice exhaustion "cannot carry in AoS" from CONSTRUCTION, measured at
#     length. This is not that: it is erosion inside the phase where dice
#     ARE the decision, which that same note calls "the finale's own dial".
#
# WHAT IS INVENTED HERE, and is therefore a dial: the rate, the fuse, the
# clearing cost and the bite. Nothing printed sets them, so they are swept
# rather than asserted - see simulation/aosthreat.txt.
FINALE_THREATS = False         # False reproduces every pre-threat figure
FINALE_THREAT_RATE = 1         # threats arriving a turn
FINALE_THREAT_FUSE = 2         # turns standing before one activates
FINALE_THREAT_CLEAR = 3        # successes to remove one
FINALE_THREAT_BITE = 2         # dice exhausted when one activates
FINALE_THREAT_HP = 0           # Health an activation also costs
# Dice recovered at end of turn. -1 returns the whole pool, which is the
# no-erosion arm; otherwise the Technician's REC, 3, is the natural figure.
# NOT named FINALE_RECOVERY: that dial already exists and means something
# else - recovery between the staged finale's stages - and shadowing it
# tripped its own assert the moment the shipped game was re-run.
FINALE_THREAT_RECOVERY = -1
# WHOSE TURN IT IS TO BE FUNDED, and the one dial that says whether this
# design added a DECISION or only arithmetic. "mission" always feeds the
# mission from the best dice and leaves the cold Assemblies to hold the
# line; "triage" hands the best Assembly to the THREATS instead on a turn
# where one is about to activate and the pool has already eroded, writing
# the mission off against the allowance on purpose. If the two policies
# score the same, "progress, or hold the line" is not a choice.
# ---------------------------------------------------------------------
# THE THREAT ROW - FINALE_THREAT_MODE "row". Jon's proposal, 2026-12-24.
#
# The queue above is a drip: one threat a turn, a two-state fuse, cleared
# or it goes off. Nothing in it escalates - measured that day, four
# identical cards, flat rate, flat fuse, flat bite - and 53% of turns have
# no threat standing at all, so on half the turns "hold the line" has
# nothing to hold against.
#
# THE ROW IS THE OTHER SHAPE. Every threat is laid out at setup, left to
# right. The line resolves them IN ORDER, FINALE_THREAT_CLEAR each. At the
# end of a turn the rightmost unflipped card flips; when every card still
# in the row is flipped, the payload advances, one card is added, and they
# all flip back. You are never attacked - the threats cost you nothing
# directly - but a row you cannot finish advances the payload on a cycle,
# and the payload is the loss condition that was already printed.
#
# WHAT IS DIFFERENT, and it is not the escalation. The row escalates
# (+FINALE_ROW_ADD a cycle) but so does the queue, weakly. The real change
# is that the line ALWAYS HAS A TARGET: there is no turn where holding is
# vacuous, so the commit decision is continuous instead of being switched
# on by whether a threat happens to be standing.
#
# THE ONE THING TO WATCH, and it was the first objection: a cleared card
# leaves the row, and the row's unflipped count is also the clock, so
# clearing a card costs a turn of clock as well as the successes. It looks
# like a mechanic that punishes trying. It is not - measured on the line
# output this finale really produces, clearing greedily beats waiting for
# a sweep by 21 to 30 points at every row size, because the line is lumpy
# (26% of turns it makes nothing, and the tail runs to 23) and a sweep
# cannot be planned. FINALE_ROW_GAPS is the repair for anyone who wants
# it: a marker walks the ORIGINAL row and steps over the gaps, so a cycle
# is always as long as the row was laid out. It is worth a uniform +13 to
# +15 points, which makes it a difficulty dial and not a bug fix.
#
# WHAT IS INERT HERE. Every FINALE_EFFECT that acts on the fuse or the
# arrival - rapid, setback, stumble, unobserved - has nothing to act on in
# this mode, and the "noadvance", "nothreat" and "absorb" clauses with
# them. Nothing is asserted about them; they simply do not fire, which is
# a zero that means "had no job", not "was priced at nothing". See the
# dial note at the head of this file.
FINALE_THREAT_MODE = "queue"
FINALE_THREAT_MODES = ("queue", "row")
# The row as laid out. Measured 2026-12-24 in a standalone harness: with a
# seven-turn finale and a four-step payload, a greedy player clears the
# row in 62 / 53 / 42 / 33% of finales at 3 / 4 / 5 / 6 cards - monotone
# and about ten points a card, which is better behaved than most dials in
# this game.
FINALE_ROW_N = 4
FINALE_ROW_ADD = 1             # cards added when a cycle completes
# False is the proposal as written. True walks a marker over the gaps, so
# the cycle does not shorten when the line does well.
FINALE_ROW_GAPS = False
# WHAT AN EMPTY ROW MEANS. "done" is the proposal's own reading - clear
# them all and the threat half of the finale is over, which is the reward
# for spending the missions it cost. "refill" lays a fresh row and makes
# the threats a tax that never ends.
FINALE_ROW_EMPTY = "done"
FINALE_ROW_EMPTIES = ("done", "refill")

FINALE_THREAT_POLICY = "mission"
FINALE_THREAT_POLICIES = ("mission", "triage")
# Pool size at or below which "triage" starts protecting the dice.
FINALE_TRIAGE_FLOOR = 13
# DOES DAMAGE TO A THREAT PERSIST? Measured 2026-12-17, this is the dial
# that decides whether holding the line is a real option. With a flat
# threshold, successes diverted to the line are LUMPY - you remove a whole
# threat or you waste them - so triage both starved its mission AND cleared
# LESS than mission-first (54.8% down to 47.8%), which is why it lost in
# every arm. Chip damage makes any amount of diverted output count.
FINALE_THREAT_CHIP = False
# HOW MANY ASSEMBLIES THIS MISSION IS WORTH - the dial that tests whether
# the finale holds a decision at all.
#
# Under FINALE_MISSION_FUND "one" the mission takes one Assembly and the
# line takes the other two, so they draw on DIFFERENT DICE and the
# allocation has one legal answer. Measured across ~40 arms, holding the
# line then never beat funding the mission by more than noise. Under "all"
# the player commits 1, 2 or 3 Assemblies to the mission and the rest hold
# the line, so the SAME dice serve either purpose and committing a second
# Assembly is a real sacrifice.
#
# FINALE_COMMIT_MARGIN is the expected successes ABOVE the mission's Target
# that the player wants before stopping. LOW commits fewer Assemblies and
# keeps the line strong - bolder on the mission; HIGH over-commits to the
# mission and lets threats through. Shaped after batrev.COMMIT_MARGIN, and
# read the same way round: the sign says what the policy LACKS, not what it
# spends.
#
# THE TEST IS WHETHER THIS DIAL HAS AN INTERIOR OPTIMUM. A best value in
# the middle means the trade is real and mis-setting it costs something. A
# monotone curve means one extreme dominates and there is still no choice.
FINALE_COMMIT_MARGIN = 1.0

# FINALE_COMMIT_BRACE - DOES THE PLAYER SEE THE CARD THAT DOUBLES THE COST OF
# FAILING? Added 2026-12-19. The commitment above reads the revealed Target
# and nothing else, so it funds Point of No Return - where a failure costs
# TWO of the allowance, not one - exactly as it funds any other mission at
# that Target. A real player would press harder, which is why the card's
# measured -4.46 at Easy is the MOST it can cost and not its price.
#
# This is the mirror of the cap1 caveat. There a RESTRICTION was inflated by
# the policy's own error - forbidding a mistake is worth whatever the mistake
# cost. Here a PENALTY is inflated by the policy's blindness: not seeing the
# bill coming is itself the error being priced.
#
# Expected successes added to `want`, on FINALE_COMMIT_MARGIN's scale.
# 0.0 is off, and off is the default: every figure published before this day
# was measured through a policy that could not see the clause, and a dial
# that changes the baseline silently is worse than one nobody sets.
FINALE_COMMIT_BRACE = 0.0

# Which clauses the brace answers. A clause belongs here when failing the
# mission costs MORE THAN ONE of the allowance, because that is the quantity
# the policy's margin cannot see; a clause that merely makes the mission
# harder is already priced, since `need` carries it.
FINALE_DEAR_CLAUSES = ("costs2",)

# ---------------------------------------------------------------------
# THE PAYLOAD TRACK - the threats' OWN loss condition, designed 2026-12-17.
#
# WHY: measured across ~60 arms, holding the line never paid, because the
# finale had ONE loss condition - too many failed missions - which threats
# reached only indirectly through dice. Every threat dial was an adjustment
# to a second-order term. A failed mission costs 1 of 3 permitted failures;
# an activation cost about 1 net die. For the line to compete, letting a
# threat through has to cost something of a mission's own order.
#
# AoS_REWORK.md's own note on the allowance says what went missing: "an
# allowance is not a climb... thinner than the reverse-tower-defense
# sketch's 'ten mission progress'". The sketch's payload and progress track
# WERE a second loss condition, and threats fed it directly. The allowance
# replaced the track, and the line lost the thing it was protecting.
#
# SO: each activation advances the payload one step, and the payload
# reaching FINALE_TRACK loses the game outright. Two budgets - failures
# against the allowance, steps against the track - and the player trades
# between them. That is the decision.
#
# AND THE LENGTH IS DELIBERATELY NOT SCALED BY MISSION COUNT. A 9-mission
# trio runs 9 turns and takes half again as many threat arrivals as a
# 6-mission one, so a FIXED track presses harder on three-element backs -
# which is the axis that might undo the element-count inversion the
# allowance caused. Scaling the track by missions would reintroduce exactly
# the bug item 9 describes in the points total it replaced.
FINALE_TRACK = 0               # 0 is off, and reproduces every earlier arm

# ---------------------------------------------------------------------
# THE NINE ASSEMBLY EFFECTS, priced 2026-12-17. AoS_REWORK.md drafted them
# with "costs in successes deliberately absent - they wait on a mission's
# base Target, which is still open". The track settled that Target at 6, so
# they can be priced now.
#
# HOW, and it is price-net-not-gross in two steps rather than one: each
# effect is measured FREE, once a turn, and its gain in win rate is then
# divided by what a success a turn is worth on the same arm
# (FINALE_BONUS). Pricing each effect through a bespoke spend-or-fund
# policy would measure the POLICY as much as the effect, and nine such
# policies would not be comparable with one another.
#
# FINALE_EFFECT names the one under test; None is off and reproduces every
# earlier figure. Each is modelled once a turn, except "erase", which takes
# a card out of the deck and so happens once.
FINALE_EFFECT = None
FINALE_EFFECTS = (None, "rapid", "heading", "stumble", "unobserved",
                  "ground", "erase", "sustain", "fragile", "setback",
                  # THE REWORKS, 2026-12-18. Four effects measured
                  # nothing because each was keyed to a resource the
                  # finale does not have in quantity - see
                  # simulation/aosrework.txt for the census. Each of
                  # these re-keys one of them onto something the
                  # finale demonstrably HAS.
                  "resustain", "reroll", "repair", "footing",
                  "purge", "nearmiss", "strike")
# "setback" IS NOT A PRINTED EFFECT. It is Recover from a Stumble rewritten
# from REMOVAL to DELAY - "a threat you choose loses a turn of progress"
# instead of "absorb one threat activation" - and it exists to test a
# generalization rather than to propose card text. Measured 2026-12-18: of
# the four capped effects only Rapid Approach gained from being timed, and
# it is the only one that delays rather than removes. If delay is what makes
# a frequency cap into a decision, this reword should show a timing gap
# where the removal version shows none. See simulation/aoscap.txt.
# Carry a Moving Load is NOT in that tuple: it hauls the payload for the
# ratchet, and the ratchet has no trigger implemented, so there is nothing
# for it to be worth. Priced as unmeasurable rather than as zero.
FINALE_BONUS = 0               # flat successes a turn - the exchange rate

# HOW MUCH, not whether. Jon's call of 2026-12-18 is that the two Assemblies
# with no priceable job get a SECOND COPY of a job already done, at a
# different number - so the question becomes whether a different number
# buys a different price, and the continuous/binary finding predicts where.
# On a CONTINUOUS resource it should; on a BINARY counter the trigger's
# narrowness measured the same at every grain, and magnitude is the only
# grain left to test. None means "no limit" and reproduces every earlier
# figure.
# WHERE THE FINALE'S MISSIONS COME FROM. Jon's call of 2026-12-18 is that
# they come FROM A DECK and not off the three Assembly backs, which leaves
# which deck. The cheapest candidate is the Programs construction did not
# install - already in hand, already carrying values and colours - and it is
# MARGINALLY TOO SMALL: 6.34 to 6.84 survivors against a need of 6.87 to
# 6.89, covering it in 56.5 to 68.0% of finales (simulation/aosprereq.txt).
#   So the question is what happens when it runs short. FINALE_DECK_LEFTOVERS
# caps the mission count at the survivors, which is the honest reading of
# "deal from the Programs you did not install", and the ladder says whether
# that is affordable. None is off and reproduces every earlier figure.
FINALE_DECK_LEFTOVERS = False

# AND IF THE DECK IS NEW, THE CARDS SHOULD DIFFER - Jon, 2026-12-18, on the
# grounds that eight cards all reading Target 6 are a counter and not a
# deck. FINALE_MISSION_TARGETS is the per-card Target, dealt in place of the
# flat FINALE_MISSION_TARGET. HOLD THE MEAN AND VARY THE SPREAD: the mean is
# what the ladder was placed on, so a spread that moves it is measuring two
# things at once - bat-experiment-spread learned this the same way, where
# 2/8/8/2 keeps the mean at 3.5 and only the tails are tunable.
#   A VARYING TARGET IS ALSO THE FIRST THING THE COMMIT DECISION COULD READ.
# The card is revealed before dice are committed, so "how many Assemblies is
# this mission worth" finally has an input, where at a flat Target the margin
# sweep was monotone at every arm that stayed in band (aostrack.txt).
#   None is off and reproduces every earlier figure. Note that the "ground"
# effect still writes FINALE_MISSION_TARGET and would need rewriting against
# a varying Target; it is not in any arm measured here.
FINALE_MISSION_DECK = None
# THE EIGHT MISSION CARDS, as (Target, clause) pairs - the printed deck as
# data, in one place, because that is also how it would go to the printer.
# Dealt alongside FINALE_MISSION_TARGETS and popped in lockstep with it.
# A clause fires AT MOST ONCE A FINALE, which is what lets each one price
# flat against a binary counter; see MISSION_DECK_BRIEF.md's resource table.
#   cap1      only one Assembly may fund this mission
#   floor2    at least two Assemblies must fund it
#   blind     commit before the Target is revealed
#   nopurple  no purple die may be placed on a funding Assembly
#   payload   advance the payload one step on reveal
#   nothreat  no threat arrives this turn
#   noadvance standing threats do not advance this turn. The MIRROR of
#             nothreat, and NOT its twin: nothreat removes one activation
#             two turns out, while this one guarantees none THIS turn and
#             pushes every standing fuse back - so it can prevent several
#             at once, or push one past the end of the finale.
#   reroute   on failure, the payload may take the hit instead
#   absorb    reroute INVERTED: a failure may be recorded in place of a
#             payload step. Written after reroute measured 0.001 firings a
#             finale: the exchange only pays toward the LESS pressed budget,
#             and at these dials that is the allowance, not the track.
#   delay     set aside on reveal; resolved after the last mission
#   repair    move the payload BACK one step. The direct inverse of
#             payload, and the deck's only generous clause: the two dead
#             cards were free, so filling both slots with costly ones
#             moves the whole ladder, and a pair that nets near zero is
#             how the deck keeps the Targets it was calibrated on. Needs
#             track > 0, so it is board-conditional like noadvance.
#   nochip    spare successes do not clear threats this turn. The same
#             mechanic FINALE_TWIST "nohold" already models, printed on a
#             card instead. It needs SPARE to bite, so it belongs on a
#             middling Target, not on the one the player empties the trio
#             for - which is the trap that made Forced Entry free.
#   costs2    a failed mission here costs TWO of the allowance. The only
#             clause in the deck that prices the allowance, which the
#             figures show is the slack budget (fails ~1.0 of 2 while the
#             payload runs 2.0 of 4). Acts only on a failure, so it wants
#             the HIGHEST Target, where failing is likeliest.
#   either    the player chooses: advance the payload one step, or exhaust
#             two dice. The only clause that asks WHICH budget pays rather
#             than taking from one. FINALE_EITHER_KEEP is the pool depth
#             at or below which the player pays with the payload instead;
#             sweeping it says whether the choice is live or whether one
#             branch always wins, in which case the card is a flat tax in
#             a dilemma's clothing.
FINALE_MISSION_CLAUSES = (None, "cap1", "floor2", "blind", "nopurple",
                          "payload", "nothreat", "noadvance", "reroute",
                          "absorb", "delay", "nochip", "costs2", "either",
                          "repair")
# See the "either" clause. 99 means "always pay with the payload unless the
# step would lose"; 0 means "always pay with the dice".
FINALE_EITHER_KEEP = 0
# THE FIRST CUT, mean 6, MEASURED AND REJECTED: it reads +9.4/+7.8/+6.8/+2.4
# against the peg. A spread around mean 6 is NOT the difficulty of a flat 6 -
# a policy that reads the Target banks the cheap missions - so the mean has
# to rise with the spread. Kept for provenance.
MISSION_DECK_V1 = ((6, "cap1"), (8, "floor2"), (6, "blind"),
                   (5, "nopurple"), (4, "payload"), (7, "nothreat"),
                   (7, "reroute"), (5, "delay"))
# THE SAME EIGHT, EVERY TARGET RAISED BY ONE. Targets 5,6,6,7,7,8,8,9 land
# at |off| 0.46 with the finale at 78.8-84.0%, inside the band - measured
# 2026-12-19, workings in simulation/aosprereq.txt. The CLAUSES are worth
# about -1.3 net on top of that and no single one is worth 0.5, so they are
# chosen for how the cards READ, not to tune the ladder.
MISSION_DECK_V2 = tuple((t + 1, c) for t, c in MISSION_DECK_V1)
# THE PRINTED DECK: V2 with Emergency Reroute (reroute, Target 8) replaced
# by Hard Shoulder (noadvance) at the same Target. Reroute was cut because
# it fired 0.001 times a finale - a conditional clause on a DEALT card has
# no moment to wait for - and this is the unconditional card that took its
# slot. Only the clause changed, so every Target figure measured through
# V2 stands.
MISSION_DECK_V3 = tuple((t, ("noadvance" if c == "reroute" else c))
                        for t, c in MISSION_DECK_V2)
# V3's two DEAD cards replaced. blind and floor2 both measured exactly zero
# on every rung and every counter, and the probes showed why: Blind Drop's
# Target is 7 and the deck's mean Target is exactly 7.0, so the blind and
# the informed commitment are the same number, and a floor of two at Target
# 9 restates a Target one Assembly cannot pay. Both were free where they
# sat, and both would have woken up if any other Target moved - a coupling,
# not a cheap card. The Targets are unchanged: only the two clauses are.
# V4 FILLED BOTH SLOTS WITH COSTLY CARDS AND IS OUT OF BAND: 64.48/44.19/
# 34.31/16.00, |off| 3.50 against a 2.1 bar, finale 72.1-75.7%. The two
# dead cards were FREE, so the deck was calibrated with two free slots in
# it; nochip (-1.33 at Easy) and costs2 (-4.27) add rather than cancel and
# the Easy rung was only 0.98 light to begin with. Kept for provenance.
_V4_SUB = {"blind": "nochip", "floor2": "costs2"}
MISSION_DECK_V4 = tuple((t, _V4_SUB.get(c, c)) for t, c in MISSION_DECK_V3)
# V5: ONE CARD GIVES AND ONE TAKES, so the pair nets near zero and the
# eight calibrated Targets survive. costs2 must sit on the deck's hardest
# Target - it acts only on a failure, and at Target 9 it fires 0.129 a
# finale against 0.028 at Target 7 - and repair is Target-insensitive, so
# it takes the other slot. nochip measured the same at both Targets and is
# a live card; it lost the slot to arithmetic, not to quality.
_V5_SUB = {"blind": "repair", "floor2": "costs2"}
MISSION_DECK_V5 = tuple((t, _V5_SUB.get(c, c)) for t, c in MISSION_DECK_V3)
FINALE_MISSION_TARGETS = None

# A TWIST PER CARD - Jon, 2026-12-18, after the Target axis was measured and
# found to REPLACE a decision with an instruction: any number the player
# reads before responding gets adapted to. A twist has to survive being
# read, so each of these denies the adaptation a different way.
#
#   blind   the Target is revealed AFTER dice are committed, so the
#           commitment is sized against the deck's mean and not the card.
#           Only meaningful with FINALE_MISSION_TARGETS: against a flat
#           Target there is nothing to hide.
#   nohold  the line cannot be held this turn - spare successes buy
#           nothing. The mission-or-defense trade becomes forced rather
#           than priced, which is the one trade the finale was built around
#           and has never actually made (aostrack.txt).
#   surge   standing threats advance an EXTRA step this turn, so the
#           binary counter moves whatever the player does.
#
# FINALE_TWIST_SHARE is how many of the eight cards carry it; the twists are
# dealt with the deck exactly as the Targets are.
#   AND FINALE_TWIST_AWARE IS THE WHOLE POINT. It shifts the commit margin on
# a twisted mission only. IF A TWIST-AWARE POLICY BEATS THE BEST FIXED ONE,
# THE DECISION IS REAL - that is the test the Target spread failed, where
# both spreads peaked at the same margin and only the penalty changed.
FINALE_TWIST = None
FINALE_TWISTS = (None, "blind", "nohold", "surge",
                 "signal", "lockdown")
FINALE_TWIST_SHARE = 3
FINALE_TWIST_AWARE = 0.0

# COUPLED PRODUCTION - proposed from outside, 2026-12-18, on the argument
# that a mission card should change the PRODUCTION FUNCTION of allocated
# dice rather than the amount of output demanded, which is all the Target
# spread did. Both of these couple the two loss conditions through the one
# resource that is genuinely granular:
#   signal    Signal Interception. If the LINE rolls fewer than
#             FINALE_SIGNAL_BAR successes, the mission loses
#             FINALE_SIGNAL_BITE. Defensive allocation now feeds BOTH loss
#             conditions, so defence stops being purely the mission's
#             opportunity cost.
#   lockdown  Security Lockdown. A FAILED mission halves the line's output.
#             The mirror image: mission reliability now feeds both.
# The proposal's own risk note is the one to watch - a threshold the player
# clears as a matter of routine stops being a decision, which is what every
# binary gate in this finale has done so far.
FINALE_SIGNAL_BAR = 3
FINALE_SIGNAL_BITE = 2

# AND POLICY A, WHICH HAS NEVER BEEN MEASURED. want = need + margin, so the
# modelled player's commitment SCALES WITH THE REVEALED TARGET and is
# card-conditioned by construction - policy B in the outside taxonomy, never
# policy A. That is the mechanical reason the Target spread was neutralised,
# and it means the spread's real question was never asked: does a player who
# CANNOT read the Target do worse? Set this to a number and the commitment
# ignores need entirely.
FINALE_COMMIT_ABSOLUTE = None

# MAKING THE LINE WORTH HOLDING ON ITS OWN TERMS - 2026-12-18. Both proposed
# coupled-production cards tried to make defence matter by PUNISHING a thin
# one, and both were out-earned by caring about it less: the mission is worth
# more than the line, so a penalty on the line is answered by abandoning it.
# These three instead let defensive output BUY something, each in a different
# currency, which is the question the measurements leave open.
#   relay    surplus line output - what is left after the threats are paid -
#            carries to the NEXT mission, capped. Defence becomes
#            production. Note this is the REVERSE of the proposed 2:1
#            surplus rule: mission-to-line makes over-commitment cheap,
#            line-to-mission gives the line a reason to exist.
#   foresee  clearing a threat reveals the NEXT mission's Target. Defence
#            buys INFORMATION, which the mission cannot buy, and whose value
#            is measured rather than assumed: reading the Target is worth
#            +17.11 at Standard on a varied deck. Only meaningful against a
#            blind baseline (FINALE_COMMIT_ABSOLUTE) and a varied deck.
#   forgive  every FINALE_FORGIVE_N threats cleared forgives one failed
#            mission. THE CONTROL: the allowance is binary, so the resource
#            table predicts this prices as the whole counter whatever N is.
FINALE_LINE_MODE = None
FINALE_LINE_MODES = (None, "relay", "foresee", "forgive")
FINALE_RELAY_CAP = 2
FINALE_FORGIVE_N = 3

# AND SIGHT AT ONE CLEARED THREAT IS WORTH +13 AGAINST A BAND ABOUT 3 POINTS
# WIDE, so the question stopped being whether the line can buy something and
# became HOW LITTLE IT CAN BE ALLOWED TO BUY. Three axes, each cheapening a
# different part of the transaction:
#   FINALE_SIGHT_COST   cleared threats per look. The bar.
#   FINALE_SIGHT_GRAIN  "full" is the Target; "half" is only which side of
#                       the deck's median it falls on, reported as that
#                       side's mean - the card says hot or cold and not how
#                       hot. Partial information, which is the cheapest
#                       thing a card can sell that is not nothing.
#   FINALE_SIGHT_SHARE  how many of the eight mission cards offer the look
#                       at all. This is the axis that matters for a DECK:
#                       sight is a property of a card, not a global rule.
FINALE_SIGHT_COST = 1
FINALE_SIGHT_GRAIN = "full"
FINALE_SIGHT_GRAINS = ("full", "half")
FINALE_SIGHT_SHARE = 8

# INTENTIONAL TRIAGE - the allowance as an EXPENDABLE RESOURCE and not a
# buffer. Outside review, 2026-12-18, and it is right that this matters more
# than any card: the rules permit two failed missions, the model has never
# spent one on purpose, and those are different games. See also the triage
# branch further down, which has never run because it sits behind the
# FINALE_MISSION_FUND == "all" return.
#   cost    abandon any mission needing more than FINALE_TRIAGE_BAR expected
#           successes. A pure Target threshold - the INSTRUCTION version,
#           included precisely because it is the thing to beat.
#   state   the same bar, but only when the failure is affordable (a reserve
#           is kept while missions remain) AND the defence is worth having
#           this turn (a threat about to activate, or an advanced track).
#           If this beats "cost", the decision is contextual.
#   card    "state", plus THE CARD'S OWN COST OF FAILING. Added 2026-12-21,
#           because the first two modes bar on the TARGET and the dearest
#           card in the deck carries the HIGHEST one: Point of No Return is
#           Target 9 and spends TWO of the allowance, so a Target bar
#           abandons the single worst mission in the deck FIRST, by
#           construction. The bar is a proxy for "this one is expensive to
#           attempt" and it was reading as "this one is expensive to lose".
FINALE_TRIAGE_MODE = "card"
FINALE_TRIAGE_MODES = (None, "cost", "state", "card")
FINALE_TRIAGE_BAR = 7.0
FINALE_TRIAGE_RESERVE = 1
FINALE_TRIAGE_LATE = 2

FINALE_BANK_CAP = None          # Place a Fragile Load: successes carried
FINALE_FOOT_SLOTS = 1           # Cross Broken Ground: colours ignored
FINALE_REPAIR_STEPS = 1         # Carry a Moving Load: payload steps undone

# THE CURRENCY JON CHOSE, 2026-12-18. Five of the eight measurable effects
# are worth a FRACTION of a success a turn, and the cost has to be an
# integer, so they cannot be priced in successes at all: at 1 they are never
# taken, at 0 they are free. The answer picked over a track step is a
# FREQUENCY CAP - free, but once a game.
#
# AND A CAP IS ONLY WORTH PRINTING IF TIMING IT WELL BEATS TIMING IT BADLY.
# A once-a-game use that any player spends at the first opportunity is a
# small free bonus with a decision painted on it. So the use is modelled
# twice: "first" spends it the first turn it would do anything at all,
# "smart" holds it for the turn where it saves the game. THE GAP BETWEEN
# THE TWO IS THE DECISION THE CAP BUYS.
#
# None keeps the once-a-TURN behaviour every price in aosprice.txt was
# measured through, so those figures still reproduce.
FINALE_EFFECT_USES = None
FINALE_EFFECT_TIMING = "smart"
FINALE_EFFECT_TIMINGS = ("first", "smart")

# HOW A MONSTER'S TARGETS COME OFF THE PRINTED BACKS. "printed" sums to
# 18-22 against a pool worth 13.17 expected successes, so it is scored for
# reference and not as a candidate.
# IT APPLIES TO A STAGED FINALE TOO, which is what Jon's two decisions of
# 2026-12-15 and 2026-12-16 need together: "go with minus 1" and "split it
# into three parts with no recovery". Three parts at no Recovery read 38.1%
# at Standard against a band floor of 47.0, so the structure cannot stand
# at the printed Targets and a shift is the compensator.
FINALE_TARGETS = "printed"
FINALE_TARGET_MODES = ("printed", "minus1", "minus2", "half", "flat1",
                       "flat2")

# RED MAY FUND A REQUIRED-COLOUR DOT, in the finale only. NOT a printed
# rule - rules/aos.html says red "can never satisfy a dot" - and it is
# here because merging the stages makes the dots unfundable outright.
# THREE OF THE 84 TRIOS DEMAND FIVE GREEN DICE AND THE POOL HOLDS FOUR:
# Load Frame + Covert Sensor Array carry two green dots each, and any
# third Assembly with a green dot - Traction Module, Sensor Array or
# Drive Train - makes five. Those trios cannot be allocated at all, at any
# Target, so a monster finale loses outright on 3.6% of trios by
# construction and no Target change touches it. Nineteen more trios
# demand exactly four of one colour, which is fundable only by spending
# every die of it. choose_trio() reads the BUILD colours and not these
# dots, so it does not steer away from them.
#   This dial is the cheapest of the fixes to measure. The others are
# real design changes: fewer dots on the three-element backs, or a
# re-colouring of the nine so no trio can exceed four.
FINALE_RED_FUNDS_DOT = False

# EVERY DIE COMES BACK BEFORE THE FINALE. Not a printed rule either -
# rules/aos.html gives the finale the ordinary "Recover after the last
# construction run" and nothing more.
#
# WHY A MERGED FINALE NEEDS IT AND A STAGED ONE DOES NOT. Staged, a stage
# funds 2 or 3 dots and recovers before the next, so the colour demand is
# never more than a stage wide. Merged, all ~7 dots are funded at once out
# of a pool that construction has thinned, and the shortfall branch fires
# on 28.9% of finales - "cannot supply a required colour", which is not a
# hard allocation but a finale that never gets allocated at all. Red
# funding a dot halves it to 12.5% and is still a printed-rule change.
# This is the alternative that leaves the colour rules alone: come to the
# climax with the whole pool.
FINALE_FULL_REFRESH = False

# THE WHOLE MONSTER IS FACE UP, SO A PLAYER RESERVES COLOURS FOR IT. Jon's
# design, 2026-12-16: turn all three Assembly backs over at once but resolve
# them one part at a time, with no Recovery between - which keeps at most 3
# elements on the table, so the 5 printed mats already cover it.
#
# WITHOUT THIS THE MODEL CANNOT PRICE THAT DESIGN AT ALL, and the gap sits
# exactly where the damage is. Measured 2026-12-16, no Recovery between
# parts: dice are NOT what runs out - 14.6 available against a cap-out of
# 8.9, so every element still fills to its cap and the allocation still does
# not bind. COLOURS run out. The pool cannot fund the dots on 5.7% of parts
# against 1.5% with Recovery, and the shortfall branch fires on 10.8%
# against 3.4%. The entire -10.3 at Standard is parts that are never played,
# not parts that are hard.
#   And colour starvation is precisely what seeing the later parts prevents:
# a player who can read two green dots on part 3 does not spend their last
# green on part 1. allocate() funds this part's dots and then fills
# greedily, so it makes exactly the mistake the reveal exists to stop.
#
# WHAT IT DOES: holds back the colours the REMAINING parts' dots demand
# before this part is allocated, then returns them once the plan is fixed -
# the same mechanism `locked` already uses, and for the same reason. It is
# foresight about COLOUR only. It is not lookahead about Targets, and a real
# player has that too, so even with this on the figure is a floor.
FINALE_FORESIGHT = False

# THE SACRIFICE KNOWS THE FINALE'S FAILURE BUDGET. sacrifice_allocate took
# no deck and read neither FINALE_ALLOWED nor finale_failed, so in the
# finale it wrote off an element without knowing a failure there was one
# of only two allowed and the third loses outright. It fires on 7.1% of
# finale stages as the game ships and 16.5% with the between-stage
# Recovery removed, so the blindness was cheap but real - and a monster
# finale, where one allocation covers every element, is exactly where it
# stops being cheap.
#   IT DEFAULTS **OFF**, WHICH IS NOT AN ENDORSEMENT OF THE BLIND VERSION.
# True is worth +2.0 at Standard, because declining a sacrifice the budget
# cannot afford is simply better play and ALLOC_MODE is set to the best
# line on purpose - so the published ladder UNDERSTATES skilled play by
# about two points. It is off only so that turning it on stays a decision
# with its own grid run, rather than riding in on an experiment that was
# measuring something else. Turning it on is a republish.
FINALE_SACRIFICE_AWARE = False

FINALE_ESCALATION = "off"
FINALE_ESCALATION_MODES = ("off", "first", "spread", "own", "own_spread")
FINALE_ESCALATION_PER = 1
FINALE_ESCALATION_CAP = None

KEEP_INSTALLED = False

ELEMENT_COUNTS = {
    "Routine": [3, 3, 3, 3, 3, 4, 3, 4],
    "Specialized": [3, 4, 3, 4, 3, 4, 4, 4],
    "Unstable": [4, 4, 4, 4, 4, 4, 4, 4],
    "Volatile": [4, 4, 4, 4, 4, 4, 4, 4],
}

PROGRAM_TARGETS = {
    "Routine": {
        "front": [[2,3,2],[3,2,2],[2,2,3],[2,3,2],[3,2,2],[2,2,2,2],[2,3,2],[2,2,2,3]],
        "back":  [[3,3,2],[3,3,2],[3,2,3],[2,4,2],[3,2,3],[2,3,2,2],[2,3,3],[2,2,3,3]],
    },
    "Specialized": {
        "front": [[3,2,3],[2,3,2,2],[3,3,2],[2,3,2,3],[3,2,3],[3,2,3,2],[2,3,3,2],[3,2,2,3]],
        "back":  [[3,3,3],[3,3,2,2],[3,4,2],[2,3,2,4],[4,2,3],[3,2,4,2],[2,4,3,2],[3,2,3,3]],
    },
    "Unstable": {
        "front": [[3,2,3,2],[2,3,2,3],[3,2,3,2],[2,3,3,2],[3,2,2,3],[2,3,2,3],[3,3,2,3],[3,2,3,2]],
        "back":  [[4,2,3,2],[2,3,2,4],[3,2,4,2],[2,4,3,2],[4,2,2,3],[2,3,2,4],[3,4,2,3],[3,3,3,2]],
    },
    # Three 3s where Unstable prints two, the multiset {3,3,3,2} permuted so
    # no Volatile card is harder than another. Backs raise the ringed
    # element by 1, as every AoS deck does.
    "Volatile": {
        "front": [[3,3,3,2],[3,3,2,3],[3,2,3,3],[2,3,3,3],[3,3,2,3],[3,2,3,3],[3,3,3,2],[2,3,3,3]],
        "back":  [[4,3,3,2],[3,3,3,3],[3,3,3,3],[2,3,3,4],[4,3,2,3],[3,2,3,4],[3,4,3,2],[2,3,4,3]],
    },
}

# Reward earned for completing a Program with no failed Element.
# Required-colour dots, element by element, GENERATED from
# generator/aos.py's REQ_MAP - the authoritative card data. One entry
# per element, a colour name or None, and the same dots on both faces
# of a card. check_app_sync.py holds this against the generator.
#
# Dot counts are NOT uniform per deck, whatever rules/aos.html says:
# Routine and Unstable carry 1 each, Specialized carry 2 except Carry
# a Moving Load which carries 4, and Advanced carry 2 except Rapid
# Approach and Unobserved Entry which carry 3.
PROGRAM_REQS = {
    "Routine": [
        ["green", None, None],                       # Maintain Balance
        ["purple", None, None],                      # Lift a Heavy Object
        [None, None, "yellow"],                      # Climb an Incline
        [None, "blue", None],                        # Move at Speed
        ["green", None, None],                       # Navigate a Passage
        [None, None, "purple", None],                # Cross Uneven Ground
        ["yellow", None, None],                      # Manipulate an Object
        [None, None, "blue", None],                  # Detect an Obstacle
    ],
    "Specialized": [
        ["purple", None, "yellow"],                  # Traverse Difficult Terrain
        ["green", None, "blue", None],               # Move Without Detection
        [None, "yellow", "purple"],                  # Track a Moving Subject
        ["blue", None, None, "green"],               # Climb a Vertical Surface
        ["purple", "yellow", None],                  # Clear an Obstacle
        [None, "green", None, "blue"],               # Operate in Low Light
        ["yellow", None, "purple", None],            # Maintain a Pursuit
        ["yellow", "purple", "blue", "green"],       # Carry a Moving Load
    ],
    "Unstable": [
        ["purple", None, None, None],                # Navigate Without Guidance
        [None, None, "yellow", None],                # Evade Observation
        [None, "blue", None, None],                  # Overcome a Barrier
        [None, None, "green", None],                 # Intercept a Moving Subject
        ["yellow", None, None, None],                # Maintain Control of a Load
        [None, None, None, "purple"],                # Adapt to Changing Terrain
        [None, "green", None, None],                 # Execute a Complex Route
        [None, None, "blue", None],                  # Operate Autonomously
    ],
    "Volatile": [
        ["purple", None, None, None],                # Operate Past Tolerance
        [None, "blue", None, None],                  # Arrest a Fall
        [None, None, "green", None],                 # Work Without Calibration
        [None, None, None, "yellow"],                # Brace a Collapsing Frame
        [None, None, "purple", None],                # Continue Through Damage
        ["blue", None, None, None],                  # Act on Incomplete Data
        [None, "green", None, None],                 # Run at Full Extension
        [None, None, "yellow", None],                # Stop Without Warning
    ],
}

# THE FINALE'S TABLES, DERIVED from the Assemblies and attached after the
# literals above rather than written into them. Two reasons, one answer:
# check_app_sync.py reads those literals with ast.literal_eval and a
# comprehension inside one makes the whole table unreadable - the check
# then stops covering it and says nothing - and a finale stage is not a
# deck this file transcribes. It is an Assembly's back, and the only
# honest way to hold it is to read it off the Assembly.
#
# Indexed by position in ALL_ASSEMBLIES, so the Covert Sensor Array is 8.
# ONE SET OF TARGETS on both faces: an Assembly back has no Overheated
# side, so nothing escalates inside the finale.
ELEMENT_COUNTS["Advanced"] = [len(e) for _, _, _, e in ALL_ASSEMBLIES]
PROGRAM_TARGETS["Advanced"] = {
    "front": [[t for _, t in e] for _, _, _, e in ALL_ASSEMBLIES],
    "back":  [[t for _, t in e] for _, _, _, e in ALL_ASSEMBLIES],
}
# EVERY element of a back carries a required colour - exactly what the
# front's Advanced colors line has been promising all game.
PROGRAM_REQS["Advanced"] = [[_LONGC[c] for c, _ in e]
                            for _, _, _, e in ALL_ASSEMBLIES]

# Every element must receive at least this many dice, so an element cannot
# be given up for nothing. 0 is the printed rule, under which a bare element
# "simply fails" and exhausts no dice - which is what makes deliberate
# single-element sacrifice worth 10 to 27 points. 1 prices that triage in
# dice without touching the negate rule, the escalation rule or any Target.
#
# PRINTED 2026-11-03, so 1 is now the rule: rules/aos.html, "Allocation floor
# and cap". It cuts the sacrifice edge from +26.9 to +8.0, makes
# indiscriminate sacrifice actively bad at Easy and Standard, RAISES honest
# play 4.4 to 6.2 - the naive policy had been leaving late elements bare when
# dice ran dry, and spreading is simply better - and keeps 28.7 points of
# ladder spread against 13.9 under the exploit. The playtest lab had always
# enforced it (rollElement: "Allocate at least one die first"), so the
# rulebook was the odd one out. 0 is the old printed rule.
MIN_DICE_PER_ELEMENT = 1

# Required-colour dots are now modelled. False reproduces every AoS figure
# published before 2026-11-03, all of which were taken without them.
REQUIRED_COLORS = True
# Programs begun, and Programs that could not be executed because a required
# colour was not available. The second over the first is how often the new
# "lose 1 Health and move on" branch actually fires.
REQ_TRIED = [0]
REQ_SHORT = [0]

# ONE OF THESE SIX NAMES DID NOTHING UNTIL 2026-11-06. "banish" is printed
# "Banish 1 Limitation from the game" on one Program of each deck, and
# reward() had no branch for it, so three of the 24 Programs paid out
# silently nothing. It is the Unexpected Resilience fault again - a printed
# reward with no implementation and no error - and coverage.py waved the
# three Program decks through at 8 of 8 because its predicate counted the
# NAMES in this table rather than the branches that act on them. That is the
# exact lesson `fires` was written for, applied everywhere except here.
PROGRAM_REWARDS = {
    "Routine": ["hp", "recover", "rec", "unheat", "str", "banish", "recover", "unheat"],
    "Specialized": ["hp", "str", "recover", "rec", "unheat", "banish", "recover", "unheat"],
    "Unstable": ["hp", "rec", "unheat", "str", "recover", "banish", "recover", "unheat"],
    "Volatile": ["hp", "rec", "unheat", "str", "recover", "banish", "recover", "unheat"],
}
# Every reward name must have a branch in Game.reward. check_rewards()
# asserts it, and coverage.py calls that rather than counting names.
REWARD_KINDS = ("hp", "rec", "str", "recover", "unheat", "banish")

DECKS = ["Routine", "Specialized", "Unstable", "Volatile"]

# Difficulty is the MIX of the four decks, not a choice of one: (Routine,
# Specialized, Unstable, Volatile), summing to the 10 Programs you cycle.
# Both numbers in this sentence were wrong until 2026-11-25 - it still said
# three decks and eight Programs, a fortnight after the deck grew and the
# fourth class was added. It is a stray copy of the real note on LEVELS
# below, which is where the ladder lives.
# ---- dice-economy levers, all defaulting to the printed rules ----------
# AoS's pool never runs short: a Program costs 0.45 dice net. These exist to
# measure what would change that. See dicetension.py.
OVERKILL_SCALE = False   # True: burn 1 die per point above Target+1
RECOVERY_DELTA = 0       # added to the REC recovered each Program
OPTIMAL_BONUS = 2        # dice back for landing exactly on Target
RECOVERY_ON_CLEAN = False  # base REC only recovers on a Program with no
                           # failed element, so a bad Program compounds
ELEMENT_COST = 0         # dice exhausted per resolved element, win or lose:
                         # makes allocating dice into SPENDING them, which
                         # the printed rules explicitly say it is not


# (Routine, Specialized, Unstable, Volatile), summing to the 10 Programs you
# cycle. THE SINGLE-SUBSTITUTION LADDER IS HISTORY as of 2026-11-25 - see the
# note above LEVELS - and the three paragraphs that follow are the record of
# how the rungs were pitched while it held, kept because the ALLOC_MODE
# argument in them is still the reason the band covers the strong line.
# Retuned 2026-11-03 one rung harder, and AGAIN on 2026-11-05 for the reason
# under ALLOC_MODE below. Specialized stayed at 3 and each rung traded one
# Routine Program for one Unstable, which is what rules/aos.html printed, so
# the ladder was a single substitution repeated and 0/3/5 just its last
# rung - the re-pitch needed no new rules sentence, only a new table row.
#
# TWO LADDERS, because the pitch depends on how the dice are allocated and
# the two lines sit about 8 points apart:
#   honest          5/3/0 72.7  4/3/1 63.1  3/3/2 52.5  2/3/3 44.0  1/3/4 35.6  0/3/5 28.1
#   sacrifice_short             4/3/1 69.1  3/3/2 60.6  2/3/3 52.0  1/3/4 43.6  0/3/5 35.6
#
# The 2026-11-03 pitch was made against honest play, which put Standard
# 3/3/2 at 52.5%, centre of the band. But honest play is not the best line
# the printed rules allow - sacrifice_short beats it in all sixteen cells -
# so the band was describing a game nobody who notices the move would play.
# The ladder is now pitched to the strong line: every name moved one rung
# down and 0/3/5 is the new bottom.
#
# Standard therefore reads 52.0% to a player who triages and 44.0% to one who
# funds everything. That is the intended shape: the band covers good play, and
# funding every element when the pool cannot fill them is a mistake worth
# about 8 points rather than the baseline the ladder is built on.
# TEN CARDS AND A FOURTH CLASS, 2026-11-25. Eight cards could not supply the
# Assembly rules: a third of eight-card decks leave some colour on fewer than
# two Programs, and a colour nothing prints kills every Assembly asking for
# it - 15.4% of Standard deals had no buildable trio. Ten fixes that at the
# cause (0.53% without the colour floor, 0.00% with) and puts Standard back
# in band; eight under these rules reads 40.8%, six points under it.
#
# The fourth entry is Volatile, and it deals at NOBULOUS ONLY. Ten cards are
# enough cards that even an all-Unstable deck wins 41.4%, so the bottom rung
# was unreachable by composition - see simulation/aosdeck.py for the deck
# size and simulation/aosclass.py for the class.
#
# SPECIALIZED IS NO LONGER PINNED AT 3, and Volatile reaches two rungs.
# 2026-11-25, same day. Jon read the ladder off and asked the right
# question: everything above is tuned around Specialized 3, so Volatile
# existed at one rung because that was the only rung with room for it, not
# because the class is a Nobulous idea. With S pinned and R already 0 by
# Hard, the only cards Nobulous had left to spend were Unstable ones, and
# Unstable is capped at the 8 printed. simulation/aosvol.py sweeps 101 mixes
# with the pin off; aosvol.txt is the grid and aosvol_finals.txt confirms the
# shortlist at 20,000 games a cell.
#
# AND SPECIALIZED IS NOT SIMPLY THE EASIER CARD, which aosclass.txt says and
# which is true only in its own neighbourhood (0/4/6 43.4 against 0/3/7
# 41.4, so about +1 a card). Across the full range difficulty bottoms out
# around S 1-2 and comes back UP at 0:
#   0/2/6/2 34.8   0/1/7/2 35.0   0/0/8/2 35.6
#   0/1/6/3 30.6   0/0/7/3 31.5
#   5/2/3/0 65.9   5/1/4/0 67.4   5/0/5/0 69.9
# PROGRAM_REQS above is why: Specialized carries TWO required-colour dots,
# and Carry a Moving Load four, while Routine, Unstable and Volatile carry
# one. So Specialized is the harder card on colour supply and the easier one
# on Targets, and the two cross over. The pin was holding a colour-pressure
# dial still, not a difficulty dial.
#
# WHICH IS WHY THE DEAL-AGAIN RATE CHOSE NOBULOUS, not the win rate. The
# COLOR_FLOOR above re-deals a setup that leaves a colour on fewer than two
# Programs, and fewer Specialized means fewer dots to satisfy it:
#   0/3/3/4 16.8%   0/2/4/4 27.3%   0/1/5/4 38.7%
# against 4.5-16.8% on every rung that ever shipped. 0/2/4/4 reads 27.9% and
# 0/3/3/4 29.1%, so cutting the third Specialized buys 1.2 points of
# difficulty for 10.5 points of re-deal - one setup in four, and the worst
# setup in the game by a wide margin. It was refused on that.
#   THAT REFUSAL WAS REVERSED ON 2026-11-27, and the paragraph is kept
# because the reasoning is still correct - it is the PRICE that was
# re-decided, not the arithmetic. Both ends now sit at one setup in four,
# deliberately, to keep every class on every rung. See the bottom of this
# note.
#
# THE BOTTOM RUNG STILL DOES NOT REACH THE PEG, AND BY MORE THAN THIS
# PARAGRAPH SAID. It read "rules/bat.html prints 63.7 / 52.8 / 37.8 / 25.8
# and NAP was re-pegged to it the same day; Hard lands on it at +0.4 and
# Nobulous is +3.3". The book prints no percentage, that composite was never
# one measurement, and it was BAT's OVERALL column where BAT is judged on
# its GREAT THIRD - all three found on 2026-11-26. simulation/peg.py owns
# the target now - peg.HOUSE, re-measured from BAT - and this file does
# not retype it. peg.provenance() asserts those four figures are findable
# in the output file peg.LADDERS names for them, so a copy here would be a
# second owner with no check behind it, stale the day BAT is re-measured.
# Run `python peg.py` for the live row.
#
# THE LADDER THAT SHIPPED UNTIL 2026-11-27 read -8.1 / +1.9 / -0.3 / +7.9
# against the real target. Hard landed at -0.3 where it had read +0.4, and
# Standard read +1.9 in band, but BOTH ENDS WERE OUT BY EIGHT POINTS in
# opposite directions - and Easy was the rung nobody was looking at, because
# the old composite put it at 63.7 and called it level.
#
# BOTH ENDS ARE REACHABLE BY COMPOSITION, which corrected this note's own
# first version. It said on 2026-11-26 that "the argument that composition
# cannot close Nobulous is now much stronger", citing a floor of 27.5% over
# every four-Volatile mix and 30.6% over every three. THAT FLOOR WAS OVER
# THE MIXES THAT HAD BEEN SWEPT, not over the printed room: aosvol.py's
# candidate groups stop at four Volatile, so SIX, SEVEN AND EIGHT HAD NEVER
# BEEN MEASURED. simulation/aosends.py measured them and the claim did not
# survive:
#
#   rung      was              cell ON the target            deal-again
#   Easy      4/3/3/0 62.4%    4/6/0/0  70.5%  (+0.0)        0.0% vs 16.6%
#   Nobulous  0/3/3/4 28.6%    0/3/0/7  21.8%  (+0.6)        4.5% vs 16.8%
#
# BOTH OF THOSE LAND AND BOTH RE-DEAL LESS than the rungs they would have
# replaced, because the colour floor is satisfied by whatever carries the
# colours and at Easy that is SPECIALIZED rather than Routine. Specialized
# is the non-monotonic class - two required-colour dots a card, so each card
# is harder and each SETUP easier - and the Specialized arm beat the Routine
# arm on both axes. 4/6/0/0 never re-deals at all.
#
# AND NEITHER SHIPPED. 4/6/0/0 is Routine and Specialized only and 0/3/0/7
# is Specialized and Volatile only, so neither deals a single Unstable
# Program, and Jon ruled on 2026-11-27 that SPECIALIZED AND UNSTABLE MUST
# APPEAR AT ALL FOUR RUNGS. check_app_sync.py pins that floor, so the pair
# cannot be rediscovered and shipped by somebody who does not know they
# were already refused - which is the only record of the decision that a
# future sweep will actually run into.
#
# SO THE ENDS BELOW ARE THE NEAREST CELLS THAT CARRY EVERY CLASS, and they
# are further from the target than the cells that do not. Measured whole at
# 20,000 games a Technician - 120,000 a cell - by simulation/aosgrid.py:
#
#   rung      was              now              off      deal-again
#   Easy      4/3/3/0 62.4%    5/2/3/0 66.4%    -4.1     25.7% vs 16.6%
#   Nobulous  0/3/3/4 29.1%    0/2/3/5 24.6%    +3.4     25.6% vs 16.8%
#
# EACH END CLOSED ABOUT HALF ITS GAP - Easy by 4.0 points and Nobulous by
# 4.5 - AND NEITHER LANDS. What the class floor costs is the deal-again
# column: holding Unstable at three leaves Specialized as the only card
# either end has left to spend, and Specialized is the colour carrier, so
# both ends now throw away ABOUT ONE SETUP IN FOUR. That is the price, it
# was paid knowingly, and it reverses the 2026-11-25 refusal recorded
# twenty lines above.
#
# MIND THE SIZING SAMPLE IF YOU COME BACK TO THIS. aosends.py measured
# these same two mixes at 1500 games a Technician and read 65.5 and 23.5
# where the published run reads 66.4 and 24.6 - about a point each, in
# OPPOSITE directions, which is larger than most of the gaps anyone is
# tuning here. The sizing is for choosing a cell; it is not the figure.
#
# AND THE STEPS CAME OUT EVEN, which nobody asked for: 14.1 / 14.1 / 13.6
# where the old ladder stepped 10.1 / 14.1 / 9.1. The target does not -
# BAT's great third steps 20.1 / 11.9 / 17.3, because its rungs are the
# round limit 12/10/9/8 and a round is not worth the same at every rung. So
# AoS is now a more regular ladder than the thing it is pegged to.
#
# THAT QUESTION WAS PUT ON 2026-11-30 AND ANSWERED ON 2026-12-01 - the
# answer is the note at LEVELS above, Standard 2/3/5/0 -> 1/4/5/0, and this
# paragraph is what it was asked from. THE LADDER NOW SITS ON THE 7.5 FLOOR
# derived below, with peg.over_budget() empty.
# simulation/aosshape.py and aosshape.txt; nap.LEVELS took the same
# question's answer the day it was put. The arithmetic is smaller than it
# looks:
# the three steps sum to the SPAN, so a ladder shorter than the target is
# short of its steps in total however they are arranged, and
#
#   NO AoS LADDER WITH THESE TWO ENDS CAN SCORE BETTER THAN 7.5.
#
# AoS sits at 11.9, so 4.4 points are available - AND THE WHOLE 4.4 IS THE
# MIDDLE STEP, 14.1 where the target allows 11.9. Step one is 14.1 against
# 20.1 and step three 13.6 against 17.3, both under. So the only shape
# question AoS has is whether STANDARD AND HARD COME 2.2 POINTS CLOSER
# TOGETHER, and the ends - pinned by the class floor above - are not part
# of it.
#
# FOUR CELLS CLOSE IT COMPLETELY, every one landing on 7.5 exactly, so
# shape cannot choose between them and level has to. Placed at 24,000 games
# a cell with the four shipped rungs as a control that came back on peg.py
# to 0.3:
#
#   R/S/U/V      solo    deal-again   Standard off   Hard off
#   2/3/5/0     52.3%        14.0%           +1.9       -0.3   was
#   1/4/5/0     49.6%         6.0%           -0.8       -0.3   SHIPS
#   2/5/1/2     50.1%         2.9%           -0.3       -0.3
#   1/6/1/2     48.5%         0.0%           -1.9       -0.3
#   0/5/3/2     40.5%         2.6%           +1.9       +2.0   at HARD
#
# THOSE ARE THE SURFACE'S FIGURES, 24,000 games a cell. Placed at the
# published 120,000 the shipped cell reads 49.7% and -0.7 and the rival
# 50.3% and -0.1 - the rival 0.2 ABOVE the window it had to stay inside,
# which cost it the floor. The surface ranks; it does not place.
#
# EVERY STANDARD CELL ALSO CUTS THE DEAL-AGAIN RATE, which the shape
# arithmetic had no way to predict: a mix that buys difficulty by ADDING
# Specialized buys fewer re-deals at the same time, because Specialized is
# the colour carrier. The shipped Standard throws away one setup in seven.
#   WHAT IS NOT SETTLED is that every candidate makes STANDARD HARDER, and
# Standard is the rung the community band pins and the one a first-time
# player meets. The arithmetic says a harder Standard is both better shaped
# and better pegged; it does not say the game is better. The Hard route
# costs the opposite thing - it leaves Standard alone and pushes the one
# landing rung to +2.0. RAISED, NOT TOUCHED.
LEVELS = {
    # EASY AND NOBULOUS STEPPED 2026-11-27, holding Unstable at three on
    # every rung - see the note above for what that costs. Standard and
    # Hard are untouched: they land on the target at +1.9 and -0.3.
    "Easy": (5, 2, 3, 0),
    # STANDARD STEPPED 2/3/5/0 -> 1/4/5/0 ON 2026-11-30, for SHAPE, and
    # it is the shape question closing for the second family that day.
    # One card: a Routine out, a Specialized in. Easy, Hard and Nobulous
    # are untouched. simulation/aosshape.py and aosshape.txt have the
    # argument; the short form is that the three ladder steps sum to the
    # SPAN, so a ladder shorter than the target is short of its steps in
    # total however they are arranged - no AoS ladder with these two ends
    # can score better than 7.5 - and AoS sat at 11.9 with THE WHOLE 4.4
    # IN THE MIDDLE STEP, 14.1 where the target allows 11.9. Four cells
    # closed it completely and every one landed on 7.5 exactly, so shape
    # could not choose between them and LEVEL did.
    #   WHY THIS ONE. It is one card off the shipped mix, keeps Unstable
    # at 5 and Volatile at 0 so the rung keeps its character and the
    # ladder's Volatile run stays 0/0/2/5, and sits 0.5 inside the window
    # with room for the placement tolerance. The rival 2/5/1/2 landed
    # dead on target at -0.3 and matched the shipped campaign shape to a
    # point, but changes four cards, drops Unstable to 1 and puts as much
    # Volatile at Standard as at Hard, and stands ON the window's top
    # edge - the worst place to stand when the placement tolerance is 0.3.
    #   AND IT CUTS THE DEAL-AGAIN RATE, 14.0% to 6.0%, which the shape
    # arithmetic had no way to predict. COLOR_FLOOR throws away any setup
    # leaving a colour on fewer than two of the ten Programs, and
    # Specialized carries TWO required-colour dots where the others carry
    # one - so a mix that buys difficulty by ADDING Specialized buys fewer
    # re-deals at the same time. The shipped Standard threw away one setup
    # in seven. Both ends still sit at one in four; that was the price of
    # the class floor and this does not add to it.
    #   WHAT IT COSTS ON LEVEL: Standard goes +1.9 -> -0.8 against its own
    # target, so it moves TOWARD the target, and stays inside the 47-57%
    # band that is the only part of the target external to this
    # repository. Hard is untouched and still lands at -0.3.
    "Standard": (1, 4, 5, 0),
    "Hard": (0, 4, 4, 2),
    "Nobulous": (0, 2, 3, 5),
}
LEVEL_NAMES = ["Easy", "Standard", "Hard", "Nobulous"]

# ---------------------------------------------------------------------------
# NRJ overlay tiers. Each tier includes the ones before it.
#   I   - draw 1 of 6 Nobulous Interference cards at setup
#   II  - 6 Corrupted Limitations shuffled into the Limitation deck
#   III - 6 Backdoor Routines, at most 2 claimed per game
# Card text from the INTF / CORRUPT / BACKDOOR tables in generator/build_nrj.py.
# ---------------------------------------------------------------------------
INTERFERENCE = [
    "all_overheated",   # I Don't Have Time for This
    "banish_one",       # Legacy Hardware: banish 1 non-Red die at setup
    "flip_two",         # Nobulous Was Here: 2 Programs start Overheated
    "cap_first",        # Undocumented Dependencies: element 1 gets 1..Target
    "crit_shift",       # Works on My Machine
    "memory_leak",      # over-allocation costs 1 extra exhausted die
]

# "I DON'T HAVE TIME FOR THIS" AND ITS RECYCLE CAP. The card printed "WHEN an
# already-Overheated Program fails, cycle it to the bottom of its deck
# instead of setting it aside", with no limit, and that measured 1.2% at Tier
# I against a 51.8% solo column - a loss rather than a difficulty setting, in
# 1 of 6 setup draws. The -50 is entirely THIS clause and not the "begin all
# Programs Overheated" one: with the recycle off the card reads 52.1%, ABOVE
# the solo column. The mechanism is the interaction and it is invisible on the
# card. Normal escalation is regulated -> overheated -> aside; clause one starts
# every Program at the SECOND step, so clause two replaces the THIRD and
# nothing can ever leave the deck. A Program you cannot beat comes back until
# it kills you, and the clause that reads as mercy is the trap.
#   RECYCLE_LIMIT  how many times a Program may be cycled back instead of
#                  set aside. -1 is the unlimited card every figure before
#                  2026-11-06 was measured on, and 0 deletes the clause.
#   RECYCLE_SCOPE  "program" counts the cap per Program, "game" counts it
#                  once for the whole game. The printed wording has to say
#                  which, so these two are not interchangeable.
RECYCLE_LIMIT = 1
RECYCLE_SCOPE = "program"

# HOW THE NEXT PROGRAM IS CHOSEN, and whether the last one is played.
# Both of these are about INFORMATION, not difficulty: a deck in front
# of you leaks its top card, and its last card is known by elimination.
#
#   DRAW_RANDOM   True: shuffle and take a Program at random each turn,
#                 as the proposed wording reads. False: the printed
#                 rule - shuffle once per cycle and run them in the
#                 order they come up.
#
#                 THESE TWO CANNOT DIFFER, and the point of the dial is
#                 to measure that rather than argue it. Consuming a
#                 uniformly random permutation in order IS repeatedly
#                 drawing a uniform card from what is left; the player
#                 in this model never reads the queue, so there is no
#                 lookahead for the change to take away either.
#
#   KEEP_LAST     True: a cycle ends when one Program is left rather
#                 than running it, and that Program goes back into the
#                 deck for the next cycle.
#
#                 MEASURED AND NOT TAKEN, 2026-11-10. It is worth
#                 +2.3 to +2.8 at almost every rung and +3.6 / +3.8 at
#                 Hard and Nobulous with no tier - about a third of a
#                 difficulty level, which is 8 points a step - and the
#                 deck mix cannot pay that back, because the printed
#                 ladder is already at its top rung at Nobulous and
#                 one step of it is worth 8. Jon's call was that what
#                 the rule buys is the last card of a cycle, which is
#                 one card's worth of planning, and that is not worth
#                 a third of a level. simulation/aosrules.txt is the
#                 grid; the dial stays so the figures in it can be
#                 reproduced.
DRAW_RANDOM = False
KEEP_LAST = False

# Forces the Interference card rather than drawing one of the six, so each
# can be priced on its own: the Tier I table in RESULTS.txt is this knob
# swept over INTERFERENCE. None draws at random, as the card says. The draw
# is made and discarded when it is set, so every cell of that table runs the
# same random stream as the games the published grid averages.
INTF_PICK = None

# ALL SIX BASE LIMITATIONS ARE MODELED, distinctly, in withhold_for - this
# comment said they were not until 2026-11-06, and audit.py has been
# measuring all six being drawn for longer than that.
#
# What is NOT modeled is the Corrupted Limitations' own text. Tier II is
# modeled as the CHANCE of facing a corruption at all - 6 corrupted cards
# added to a 6-card deck, so half the Programs face one - and the corruption
# itself as "withhold 2 dice of a randomly selected colour the Program does
# not require". Each of the six prints a distinct ALLOCATION corruption
# instead (the first element must take more dice than the last, no two
# adjacent elements may match, and so on) and not one of them is modeled.
# There is no per-card index here at all, so audit.py cannot measure the
# deck and coverage.py reports it as the only deck in the set with no card
# identity whatever. Six cards, one generic effect, six names.
# The 6 Limitations, in deck order. 0-3 are colour shortages, 4 is the
# Diversity Protocol and 5 is the Red Quarantine.
LIMITATIONS = ["yellow", "green", "blue", "purple", "diversity", "red"]

# The six Experimental Technicians. One ability each, once per Program unless
# the card says otherwise.
#   architect  move up to 2 allocated dice between unresolved elements
#   debugger   swap 1 allocated die for one from the pool before an
#              element rolls - see the Debug note below for what this
#              card used to do and why the effect had to change
#   optimizer  once per CYCLE and once in Advanced Programming, Target + 1
#              may count as Optimal Implementation - see the cadence note
#   engineer   the safe threshold is Target + 2 on up to 2 elements
#   operator   a colour shortage may withhold 1 die as another non-Red colour
#   compiler   an extra STR roll rerolls only the dice that missed
TECHS = ["architect", "debugger", "optimizer", "engineer", "operator", "compiler"]

# The Compiler's printed ability - an extra STR roll rerolls only the misses -
# is the exception to REROLL_MODE "element", where everyone else throws the
# whole element and takes the new result. Under REROLL_MODE "select" it
# restates the base Strategy phase and does nothing, which is what these
# candidates were drafted for:
#   compile      the printed card, kept for comparison
#   optimize     one element's Target is 1 lower
#   link         carry 1 surplus success from a cleared element to a later one
#   cache        the first element resolved exhausts no dice
#   analyse      reroll one whole element and keep the better total
COMPILER_ABILITY = "compile"

# THE OPTIMIZER'S CADENCE. Until 2026-11-05 the card read "Once per Program,
# Target +1 successes may count as Optimal Implementation", which measured
# 67.8% at Standard against a six-Technician mean of 51.4% - and 66.4%
# against 53.3% under the honest policy before the re-pitch, so it was the
# roster's high outlier throughout rather than because of it. Optimal
# Implementation hands back OPTIMAL_BONUS dice and dice are the binding
# resource, so how often it fires is the strongest dial a Technician has.
# The cadences measured, 10000 games a cell at Standard:
#   opt_program  once per PROGRAM, the old printed card      67.8%
#   opt_one      per Program but recovering 1 die not 2      60.0%
#   optimizer    once per CYCLE, the card as it now prints   53.3%
#   opt_game     once per GAME                               48.9%
# Once per cycle is the shipped card: about three uses a game, so it stays a
# decision, and it lands mid-pack where per-Program was 6 points clear of the
# top and per-game 7 below the bottom.
#
# WHY THE CARD DOES NOT JUST SAY "once per cycle". The rulebook defines a
# cycle as one pass through the Program deck, and Advanced Programming comes
# after the last one - so a bare "once per cycle" gives the Optimizer nothing
# across the three Advanced Programs, which is exactly where the game is won
# or lost. The card therefore prints "Once per cycle and once in Advanced
# Programming", which is what `optimizer` models. opt_cycle_strict is the
# bare reading, kept so the cost of the ambiguity can be seen.
# NOTE ON WORDING: first drafted as "once per Scenario", which is NRJ
# vocabulary - rules/aos.html does not contain the word. AoS nests
# element < Program < cycle < Advanced Programming < game.
OPTIMIZE_TECHS = ("optimizer", "opt_program", "opt_one", "opt_game",
                  "opt_cycle_strict")
# Limited to one use per longer stretch rather than one per Program.
OPT_LONG_TECHS = ("optimizer", "opt_game", "opt_cycle_strict")
# ...and of those, the ones whose use comes back at a cycle boundary.
OPT_CYCLE_TECHS = ("optimizer", "opt_cycle_strict")

# DEBUG. "Once per Program, before rolling an element, swap 1 of its dice
# for a die from your pool."  One clause, and it needs no cadence beyond
# "once per Program", which is why it replaced the card below.
#
# WHAT THE CARD USED TO BE, and why the wording kept growing. It read
# "Once per Program, after failing by exactly 1 success, reroll 1 allocated
# die. If it still fails, exhaust that die." - three clauses, and the last
# of them a no-op, since a failed element already exhausts every die on it.
# Played properly that is not a Technician, it is a difficulty switch: 88.4%
# at Standard, and - the part that mattered - 10.2 points of slope from Easy
# to Nobulous where the other five lose 23-26.
#
# THE TRIGGER IS WHAT BREAKS IT, NOT THE FREQUENCY. A reroll only pays when
# you are short by exactly 1, harder rungs produce more near misses, so the
# value climbs with the difficulty it is supposed to be graded by and
# cancels it. Metering the card is then the only lever left, which is where
# the extra clauses came from - and metering it to once per cycle and once
# in Advanced Programming does work (62.7%, slope 25.5) but costs a second
# cadence clause and still leaves the card 8.4 clear of the roster. `link`
# is the same disease from another angle: a banked success is worth most
# when you are short, and it reads slope 16.5.
#
# An ability whose payout does NOT depend on having missed needs no
# metering at all. Measured, 10000 games a cell - Standard, then the slope:
#   dbg_reroll        once per PROGRAM, the old card     88.4%    10.2
#   link              carry 1 surplus success onward     77.4%    16.5
#   optimize          1 element Target -1 each Program   75.5%    22.6
#   dbg_rec           recover 1 additional die           72.9%    21.4
#   dbg_reroll_cycle  the reroll, per cycle + Advanced   62.7%    25.5
#   cache             1st element resolved burns none    57.3%    24.6
#   dbg_trace         each Optimal recovers 1 more       56.6%    22.2
#   debugger          THE SWAP, as the card now prints   54.6%    24.0
#   dbg_clean         a clean Program recovers 2 more    50.9%    26.9
#   plain             no ability at all                  47.2%    24.9
# The swap is a colour upgrade worth about half a success, every Program,
# whatever the rung - so it inherits the floor's slope. It lands 0.3 above
# the Architect and leaves the roster spread at 7.5 against 7.2 for the
# five without a Debugger at all: a sixth card that widens nothing.
#
# The reroll variants are kept so the comparison stays in the file:
#   dbg_reroll        the old printed card, once per Program
#   dbg_reroll_cycle  per cycle and once in Advanced Programming
#   dbg_cycle_strict  the bare "once per cycle" reading, no Advanced use
#   dbg_cost          per Program, the rerolled die burns even on a rescue
#   debug_late        the old forced-STR-roll model ordering
# dbg_cost (85.6%, slope 14.9) is why the penalty clause was never the
# answer: the cost is one die and the ability buys Health, which is the
# only thing that can lose the game.
DEBUG_TECHS = ("dbg_reroll", "dbg_reroll_cycle", "dbg_cycle_strict",
               "dbg_cost")
# ...of those, limited to one use per cycle rather than one per Program.
DBG_LONG_TECHS = ("dbg_reroll_cycle", "dbg_cycle_strict")
# The shipped card. dbg_swap is kept as an alias so older scripts still run.
SWAP_TECHS = ("debugger", "dbg_swap")

# An extra STR roll rerolls the dice you pick and keeps the rest. With this
# False the model throws the whole element again, which is how it behaved
# before the base Strategy phase was modelled properly.
PUSH_REROLL = True
# Dice held back from each element. Target + 1 is a RULES cap and cannot be
# exceeded, so this only ever fills less: 0 is the calibrated policy.
FILL_MARGIN = 0

# THE SAME MARGIN, SPLIT BY FACE: (regulated, overheated). None keeps the
# single FILL_MARGIN above for both, which is the shipped behaviour.
#
# JON, 2026-12-17: "players will push their luck more on the regulated side
# (try to complete a program with fewer dice) and be more conservative with
# an overheated program."
#
# THIS IS THE CROSS-PROGRAM BANKING the model otherwise cannot do. A player
# does not plan two Programs ahead; they hold back on the cheap face as a
# STANDING POLICY, and the dice that survive are there when the hard face
# comes back. (-1, 0) is that policy: one die short of the cap on every
# Regulated element, full to the cap on every Overheated one.
#
# MEASURED AND IT IS AN ARTEFACT, 2026-12-17. (-1,0) reads REACH 1.0% at
# deck 14 against 19.1%, and (-2,0) reads 0.0%. THE +1 DIE IS NOT SLACK, IT
# IS LOAD-BEARING: at exactly Target dice an element needs every die to
# succeed, so dropping one does not model pushing your luck, it models an
# allocation that cannot pass. (1,1) reads 11.1% and is ILLEGAL - it fills
# past the rules cap and starves later elements. Both ends of this dial are
# outside the game.
#
# AND players.py SAYS WHY, and said it first: "AoS has the least room of the
# three by construction - Target + 1 is a RULES cap, so an AoS player can
# fill less but never more, and three of these profiles leave its column
# untouched." Its `strategic` profile - "as many dice as the Target needs
# and no more, with a sense of the odds... what Jon calls the aggressive
# player" - is ALREADY the policy these models run. The aggressive player
# is the baseline, not an alternative to it.
#
# SO AoS'S RISK DIAL CANNOT LIVE IN DICE ALLOCATION. Use this dial to show
# that, not to tune with.
#
# IT WOULD HAVE BEEN A GAMBLE AND NOT FREE. Under the rework a Regulated failure flips
# the card and sends it back, so pushing luck there BUYS MORE OVERHEATED
# RUNS - and an Overheated failure is what generates an Overheat card and
# risks the retire. Whether the deeper pool pays for the extra trips is the
# measurement, not a thing to reason out.
FILL_MARGINS = None

# ---------------------------------------------------------------------------
# Exact success distributions - what the Architect decides on
# ---------------------------------------------------------------------------
# Reconfigure is the one Technician ability whose whole value is in WHEN it is
# used. The card says "before rolling AN element", elements roll one at a
# time, so the player sees how many have already failed before committing -
# and a second failure is the one that costs Health. A rule of thumb cannot
# judge that card, because every rule of thumb is either too eager or a
# no-op, and both read as a card problem. So the model weighs the move
# instead, which needs real numbers.
#
# A die is not worth 1 success: purple is 1.0, blue 0.83, green 0.67, yellow
# 0.5, red 1.17, and the pool is 4/4/4/4/1, so the average die is 0.77. An
# element on Target+1 dice is therefore nowhere near certain, which is
# exactly why guessing at this does not work.
_DIST_CACHE = {}


def succ_dist(colors, crit=2):
    """P(total successes == k) for a bag of dice, as a list indexed by k.

    `crit` is what a Crit face is worth - 3 on the second element when Works
    on My Machine is the Interference. Cached on the colour multiset, and a
    Program only ever shows a handful of those, so this costs nothing after
    the first few Programs of a run.
    """
    key = (tuple(sorted(colors)), crit)
    hit = _DIST_CACHE.get(key)
    if hit is not None:
        return hit
    dist = [1.0]
    for c in colors:
        face = {}
        for f in FACES[c]:
            v = crit if f == 2 else f
            face[v] = face.get(v, 0.0) + 1 / 6.0
        nxt = [0.0] * (len(dist) + max(face))
        for k, p in enumerate(dist):
            if p:
                for v, q in face.items():
                    nxt[k + v] += p * q
        dist = nxt
    _DIST_CACHE[key] = dist
    return dist


# What one point of Health is worth in dice when the Architect weighs a move.
# Health is the only way to lose and the pool is 17 dice, so it has to
# dominate; 12 is deliberately blunt. It is also the only free parameter the
# Architect's decision has, so it was swept: at 4, 8, 12, 20 and 40 - a
# tenfold range - Standard reads 54.5 / 54.4 / 54.3 / 55.2 / 54.9%. That
# 0.9-point spread is inside the +-1.1 sampling noise of an 8000-game cell,
# so the card's reading is not an artifact of this number.
ARCH_HP_WEIGHT = 12.0

# ---------------------------------------------------------------------------
# PLAYER MODEL. simulation/players.py sets these to approximate kinds of
# human player. The defaults are the calibrated policy every other tool in
# this package runs on, so leaving them alone changes nothing.
#   DICE_ORDER    "strongest" take the best die first - the tuned policy
#                 "weakest"   save the good dice for later, a common error
#                 "random"    no ordering at all
#   COMMIT_MARGIN how many expected successes to throw past the requirement
# ---------------------------------------------------------------------------
DICE_ORDER = "strongest"


def monster_target(t):
    """One printed Advanced Target as a merged finale would print it.

    See FINALE_TARGETS. The floor is 1 everywhere: an element with
    a Target of 0 would be met by the die the allocation floor already
    forces onto it, which is not a decision.
    """
    m = FINALE_TARGETS
    if m == "printed":
        return t
    if m == "minus1":
        return max(1, t - 1)
    if m == "minus2":
        return max(1, t - 2)
    if m == "half":
        return max(1, (t + 1) // 2)
    if m == "flat1":
        return 1
    if m == "flat2":
        return 2
    raise AssertionError(m)


def pick_order(seq, rng=None):
    """The order a player takes dice in, per DICE_ORDER."""
    if DICE_ORDER == "random" and rng is not None:
        out = list(seq)
        rng.shuffle(out)
        return out
    return sorted(seq, key=lambda c: EV[c], reverse=DICE_ORDER != "weakest")

# How an extra Strategy roll works. "element" is the AoS rule, printed in
# rules/aos.html under "Rolling and the exhaustion gradient" and
# implemented in playtest/dist/app.js: the whole
# element is thrown again and the new result replaces the old one, better or
# worse. Allocation therefore has to be right the first time, which is the
# point of it. "select" is the base 20 Strong procedure - choose which dice
# go back in the cup - and is kept only so the difference can be measured.
REROLL_MODE = "element"
# Counts how often each resolution branch fires, for working out which rules
# earn their place in the rulebook. Off unless a caller clears it.
FIRINGS = None

TARGET_DELTA = 0   # flat rise on every printed element Target

CORRUPT_CHANCE = 0.5
CORRUPT_WITHHOLD = 2

# THE SIX CORRUPTED LIMITATIONS, as the allocation constraints they print.
# Until 2026-11-06 this was the only deck in the SET the model never drew:
# CORRUPT_CHANCE stood in for drawing a card at all and CORRUPT_WITHHOLD = 2
# for whatever the drawn card would have said, so six cards shared one
# generic effect, there was no index for audit.py to count, and the whole
# Tier II column was measured through a stand-in.
#
# All six constrain the ALLOCATION, which this model builds explicitly as
# `plan` - the dice on each element - so they are applied to the plan, after
# allocation and before the roll. A player arranges to satisfy them, so each
# is applied as the cheapest legal rearrangement: a die that has to come off
# an element goes back to the pool UNCOMMITTED rather than being spent,
# because none of these cards spends a die. Stack Overflow is the one
# exception and says so.
#
#   Uneven Architecture   the first element must receive more dice than the
#                         last
#   Memory Collision      no two adjacent elements may receive the same
#                         number of dice
#   Circular Reference    the first and final elements must receive
#                         different numbers of dice
#   Hard-Coded Constant   one element, selected at random, must receive
#                         exactly its Target in dice
#   Deprecated Function   one colour, selected at random, scores its Crits
#                         as basic successes for this Program
#   Stack Overflow        an element holding 5 or more dice exhausts one of
#                         them before rolling
#
# A REQUIRED-COLOUR DIE IS NEVER MOVED. It is locked on its element by the
# rules, so it is the floor every rearrangement below respects - the same
# constraint sacrifice_allocate was missing when it measured +10 to +30.
CORRUPTED = ("Uneven Architecture", "Memory Collision", "Circular Reference",
             "Hard-Coded Constant", "Deprecated Function", "Stack Overflow")
# "cards"    the six are shuffled INTO the Limitation deck, so a Program
#            draws one card from twelve and it is either a native
#            Limitation or a Corrupted one. A Corrupted one withholds 2
#            dice of a non-required colour AND applies its printed
#            corruption, which is what rules/nrj.html prints.
# "generic"  the pre-2026-11-06 stand-in: a native Limitation every
#            Program plus a corrupted overlay at CORRUPT_CHANCE, with no
#            per-card text. Every Tier II and Tier III figure published
#            before that date was measured through it.
CORRUPT_MODE = "cards"
# A Corrupted Limitation draws its withheld colour from the ones this
# Program does NOT require. False is the printed rule - "withhold 2 dice of
# a randomly selected color" - under which the withheld colour may be one a
# dot needs, and the Program then cannot be executed at all: 1 Health, no
# roll, no decision. That compounding is what dropped Tier II and III by 20
# points when required colours were implemented.
# PRINTED 2026-11-03, so True is now the rule: a Corrupted Limitation draws
# its colour from the ones the Program does not require. It lifts Tier II
# and III about 8 points and, more to the point, restores their shape - the
# drop from the pre-required-colour figures becomes near-uniform across the
# three tiers instead of twice as deep at II and III.
CORRUPT_AVOID_REQUIRED = False

# Backdoor Routines: at most 2 claimed per game.
BACKDOOR_CLAIMS = 2

# EACH CLAIMED ROUTINE DOES WHAT IT PRINTS. Until 2026-11-06 this model gave
# Tier III 2 fungible charges and spent every one of them on a single reward -
# Root Access, "treat one failed element as successful" - in any cycle. That
# was wrong twice over, and in opposite directions:
#
#   * Root Access prints "DURING ADVANCED PROGRAMMING, treat one failed
#     element as successful". Spending it in cycle 1 is not something the card
#     allows, so the module was being measured too GENEROUSLY on its one
#     modeled card.
#   * the other five rewards did nothing at all, so the module was being
#     measured at one sixth of its size.
#
# This is the defect RESULTS.txt already records against BAT's Tier III -
# "six separate once-per-game cards modelled as one fungible token spent on
# two of them" - and the net of the two errors was large: Standard reads 39.9%
# against the 29.0% the pooled model gave, so the published 29.7% was never a
# measurement of this module. It was a measurement of part of one card.
#
# Priced one at a time at Standard, 6000 games a cell, against a Tier II
# trough of 28.2%:
#
#   fork      Resource Fork        recover 2 exhausted dice           +6.2
#   garbage   Garbage Collection   recover 1 die of each of 2 colours +5.8
#   root      Root Access          1 failed element succeeds, in       +1.6
#                                  Advanced Programming only
#   diag      Diagnostic Port      reroll one entire Strategy roll     +1.4
#   escalate  Privilege Escalation ignore one Limitation               +1.0
#   sniff     Packet Sniffer       look at the next Limitation         +0.0
#
# THE SPREAD IS THE DESIGN QUESTION THIS RAISES, and it is not settled here.
# The two recovery Routines are worth four times the other four, so "claim the
# best two" is solved rather than chosen: Tier III reads 77.0% of the solo
# column on fork+garbage and 65.5% on root+diag. Raised, not fixed.
#
# THE FIGURES ABOVE WERE MEASURED WITH CLAIMING FREE, which it is not - see
# BACKDOOR_COSTS_REWARD. Each is the card's value against a floor, not its
# value net of the Program Reward it costs. They are kept as the cards'
# gross worth, which is what the spread question is about.
#
# AND NET OF THE PRICE THE ORDER INVERTS, measured 2026-11-30 at Standard,
# Tier III, 3000 games a Technician and six of them - 18,000 a cell, so one
# standard error is 0.35. The floor is claiming nothing, 34.0%.
#
#   A PROGRAM REWARD COSTS 2.0 POINTS. Claim everything and claiming is
#   free reads 40.0%; charge it and the same policy reads 35.9%. Two
#   Rewards, 4.1 points. That is the bar, and it is a third of what the
#   gross table makes the top two cards look worth.
#
#   card                   net    gross   claimed before 2026-11-30?
#   Root Access           +1.9     +1.6   NO
#   Garbage Collection    +0.7     +5.8   yes
#   Privilege Escalation  -0.3     +1.0   NO
#   Resource Fork         -0.5     +6.2   YES
#   Diagnostic Port       -0.7     +1.4   NO
#   Packet Sniffer        -2.2     +0.0   NO
#
# RESOURCE FORK IS SOLD AT ITS OWN WORST PRICE, which is why +6.2 becomes
# NEGATIVE. Its condition is completing a Program efficiently, so it is met
# on exactly the Programs whose Reward you were about to collect; the card
# and its bill arrive together. Root Access's condition and payoff sit where
# the forfeited Reward was worth least, so it keeps all of its gross.
#
# PACKET SNIFFER'S -2.2 IS THE PRICE TAG, not a measurement of the card.
# Its reward is the one effect in the deck this module does not implement
# (see coverage.py), so the run pays 2.0 for nothing and reads it back.
#
# SINGLES DO NOT ADD UP TO PAIRS and the gap is not small: root alone is
# +1.9 and garbage alone +0.7, and the two together are +4.5. A single-card
# run claims once and forfeits one Reward; a pair uses the cap of two. The
# figures are reported as measured rather than reconciled.
#
# SO BACKDOOR_WORTH WAS CHOOSING THE WRONG TWO CARDS. Every pair, 2500 games
# a Technician, against the same 34.2% floor:
#
#   garbage + root  +4.5      garbage + diag  +1.6      fork + diag      -0.2
#   fork + root     +3.1      garbage+escal.  +1.4      diag + escalate  -0.2
#   root + escalate +2.9      garbage + sniff +0.7      fork + sniff     -0.6
#   root + diag     +2.8      fork + escalate -0.1      escal. + sniff   -0.6
#   root + sniff    +1.9      fork + garbage  +1.9 <-   diag + sniff     -0.9
#
# EVERY PAIR CONTAINING ROOT ACCESS IS AT OR ABOVE THE OLD ONE, and the gap
# from the old pair to the new is 2.6 points, about seven standard errors.
# Both conditions are common - Root Access is met in 69% of games and
# Garbage Collection in 63% - so this is a pair a player is offered and
# would find, which is the standard this project sets for a policy.
#
# THE CONTROL IS THAT THE OLD PAIR REPRODUCES THE PUBLISHED FIGURE. fork +
# garbage reads 36.1% and aosgrid.txt publishes 36.1% at Standard, so the
# other fourteen rows are read against a harness that lands on the figure of
# record.
#
# AND THE FIRST RUN OF THIS WAS WRONG, which is worth more than the result.
# It called aos.run("Specialized"), and in that function ONLY A NAME FROM
# LEVELS SELECTS A MIX - anything else runs that whole deck. So the first
# pass priced every card on a pure eight-card Specialized deck rather than
# on Standard's 2/3/5/0, and read a floor of 36.2% that sat on top of the
# published 36.1% by coincidence. The conclusion survived; Resource Fork
# went from +0.3 to -0.5 and the gap from 1.5 to 2.6. CHECK THE FLOOR
# AGAINST aosgrid.txt BEFORE TRUSTING ANY FIGURE FROM aosprice.py.
#
# SWITCHED 2026-11-30, Jon's call: BACKDOOR_WORTH is garbage + root. The
# published Tier III column was re-measured on it - the old pair is
# reproduced by setting BACKDOOR_WORTH = ("fork", "garbage"). See
# CARD_AUDIT.md section 4.
#
# Packet Sniffer's 0.0 is BY CONSTRUCTION, not by measurement, and the reason
# survived a second look on 2026-11-06. The reward is information - "Later,
# look at the next Limitation before selecting a Program" - and it is worth
# nothing here for two separate reasons, either of which alone would do it.
# play() takes Programs off a shuffled queue because the rules deal them in
# order, so there is no selection for the information to inform. And the dice
# a Limitation withholds already leave the pool before this model allocates
# anything, so the one thing an early look could change - how you fund the
# elements - it can already see. Left unmodeled rather than guessed at, and
# it is the only one of the six in that position.
BACKDOOR_REWARDS = True

# The order a player prefers, best first, which is the order measured above.
# Set BACKDOOR_PICK to name the claims instead, which is how the table above
# was measured.
BACKDOOR_ORDER = ("fork", "garbage", "root", "diag", "escalate", "sniff")
BACKDOOR_PICK = None

# HOW A ROUTINE IS CLAIMED, and this is the correction of 2026-11-06.
#
#   "earned"  a Routine becomes yours the first time ITS OWN printed
#             condition is met by a completed Program, up to BACKDOOR_CLAIMS
#             a game, and it is usable from then on. Where one Program meets
#             several conditions the best of them is taken, by
#             BACKDOOR_ORDER - a player chooses, but only among the cards
#             the table actually offered.
#   "setup"   grant the first BACKDOOR_CLAIMS of BACKDOOR_ORDER at setup.
#
# "setup" IS WHAT THIS MODEL DID UNTIL 2026-11-06, and because BACKDOOR_ORDER
# is sorted best first it handed out Resource Fork and Garbage Collection in
# every single game - the only two of the six worth anything - so FOUR OF THE
# SIX CARDS NEVER REACHED THE TABLE AT ALL. Three of those four were
# implemented and firing; they were simply never held. The excuse recorded
# here was that five of the six claim conditions fire in 76-100% of games, so
# claiming was not the binding decision. That was an argument about WHETHER
# you claim. It said nothing about WHICH, which is the only question the six
# cards are asking.
BACKDOOR_CLAIM = "earned"

# AND CLAIMING IS NOT FREE, which was the other half of it. Every one of the
# six prints "Claiming gives up the next Program Reward you would claim", and
# until 2026-11-06 nothing charged it: the model granted both Routines at
# setup and kept every Program Reward. The Program Rewards are the only way
# Health is ever regained here, and two of them are a permanent +1 REC and
# +1 STR, so this is the real price of the Tier III column.
BACKDOOR_COSTS_REWARD = True

# AND SO THERE IS NOW A DECISION ABOUT WHETHER TO CLAIM, which this model did
# not have while claiming was free. MEASURED 2026-11-06 at Standard, against
# a Tier II of 31.7%:
#
#   never   decline everything                   31.7%   +0.0
#   always  claim whatever is offered, to the    31.2%   -0.5
#           cap of 2
#   value   claim only what beats the Reward     35.4%   +3.7
#
# CLAIMING EVERYTHING COSTS SLIGHTLY MORE THAN IT PAYS. The two recovery
# Routines are worth +6 to +7 each and the other four about nothing, so a cap
# of 2 claims spends two Program Rewards and buys rather less than two useful
# cards.
#
# WHICH MAKES AoS TIER III NOT A RECOVERY TIER ANY MORE. It read 46.6%
# against a Tier II of 33.6% - a +13.0 rebound, and the shape the tier
# structure intends - because the model granted two cards free. Charged what
# the cards print it reads +3.7. The six Routines are a CAMPAIGN mechanic:
# the finale retains 2 AoS cards and each takes 2 off an Exhibit's Target, a
# value this module does not score. Whether a standalone AoS game should get
# almost nothing from Tier III is a design call. RAISED, not fixed.
#
#   "value"  claim only the Routines worth more than a Program Reward.
#            Priced one at a time, that is Resource Fork and Garbage
#            Collection and nothing else. This IS hindsight and says so: it
#            is the line a player finds after a few plays, and this
#            project's rule is to pitch against the policy a player would
#            find rather than against a weaker one.
#   "always" every condition met, best card first, to the cap.
#   "never"  decline everything.
BACKDOOR_WHEN = "value"
BACKDOOR_WORTH = ("garbage", "root")
# Program Rewards no Routine is worth giving up. Both are permanent AND
# retire the Program, so each is worth more than one use of anything in the
# Backdoor deck. Under "value" the policy keeps these and claims nothing.
BACKDOOR_TOO_DEAR = ("rec", "str")

# Condition name (as BACKDOOR_NAMES prints it) -> the key the reward code
# uses. One table, so a card cannot be claimed under one name and spent
# under another.
BACKDOOR_KEY = {"Diagnostic Port": "diag", "Privilege Escalation": "escalate",
                "Resource Fork": "fork", "Packet Sniffer": "sniff",
                "Garbage Collection": "garbage", "Root Access": "root"}

# When to cash a recovery Routine: the pool is this far short of the dice the
# Program in front of you wants. Swept 0 to 6 at Standard and flat across all
# of it, 37.2% to 40.7%, which is inside the noise of a 6000-game cell - so
# this is not a tuned number and nothing rests on its value.
BACKDOOR_REFILL_AT = 3

# THE SIX CLAIM CONDITIONS. Each Backdoor Routine prints a condition as well
# as a later one-shot use, and the NRJ campaign retains the Routines you
# claimed - so what the finale inherits from AoS is how many conditions you
# met, capped at the 2 claims a game allows. The conditions below are the
# printed ones from the BACKDOOR table in generator/build_nrj.py, read
# against rules/aos.html: the allocation cap is Target + 1, an element FAILS
# when it misses its Target, and OPTIMAL IMPLEMENTATION is landing exactly
# on it.
#
#   Diagnostic Port       at least 2 elements held to their Target in dice
#                         or fewer - see DIAG_RESTRAINT
#   Privilege Escalation  an Overheated Program completed with no element
#                         failed
#   Resource Fork         total dice committed no more than the summed
#                         Targets plus 1
#   Packet Sniffer        Crits on at least two different elements
#   Garbage Collection    completed while at least 4 dice were exhausted
#   Root Access           Optimal Implementation on at least two elements
#
# THESE ARE NO LONGER OBSERVATION ONLY. Under BACKDOOR_CLAIM = "earned" they
# are what decides which Routines you hold, which is what the cards were
# always for; `met` still records every condition a game met, claimed or not.
BACKDOOR_NAMES = ("Diagnostic Port", "Privilege Escalation", "Resource Fork",
                  "Packet Sniffer", "Garbage Collection", "Root Access")

# HOW MANY ELEMENTS DIAGNOSTIC PORT ASKS YOU TO HOLD BACK ON. 2 is the card
# as of 2026-11-07. None is "every element", which is what it printed until
# then and what made it unclaimable: see the block below.
DIAG_RESTRAINT = 2

# WHEN TO SPEND ONE, under the POOLED model only - BACKDOOR_REWARDS off. The
# NRJ campaign retains a claimed Routine either way, but a Routine still HELD
# at the end is worth more to the finale than one cashed in - the campaign's
# challenge is to win each game using as few of these buffs as it can. So
# spending is a policy, not a reflex:
#
#   greedy   negate every Catastrophic Failure you can. The default, and what
#            the figures published before 2026-11-06 were measured on.
#   last     negate only when the Health it costs would end the game.
#   hoard    never negate; carry both Routines into the finale.
BACKDOOR_POLICY = "greedy"

# CLAIMING BY WORKING IT, the proposed replacement for the printed claim
# conditions. The 2026-10-29 reading of the conditions was "five of the six
# fire in 76-100% of games, so claiming costs nothing"; RE-MEASURED
# 2026-11-06, after the required-colour dots and the Target+1 cap went in,
# it is nothing like that:
#
#   Root Access           68.2%     Privilege Escalation  41.9%
#   Packet Sniffer        65.7%     Resource Fork         18.8%
#   Garbage Collection    61.5%     Diagnostic Port        0.1%
#
# DIAGNOSTIC PORT COULD NOT PRACTICALLY BE CLAIMED, and the reason was
# structural rather than unlucky. Its condition was "no element
# over-allocated", and allocate() fills every element to Target + 1 because
# the free die is worth having - so the condition was false by construction
# on almost every Program. It was ALSO A STRICT SUBSET OF RESOURCE FORK:
# every element at or under its Target forces the total under the summed
# Targets, so there was no game in which this card was the one on offer.
#
# FIXED 2026-11-07, on the card. It now asks for TWO elements held to their
# Target in dice or fewer, which is the same virtue - allocation restraint,
# and this was always the condition meant to bite - at a bar the game can
# clear. Re-measured over 18,000 games a level, six Technicians, Tier III:
# 19.9 / 17.4 / 15.7 / 13.9% up the ladder, so it sits beside Resource Fork
# at 19.6% and gets harder as the deck does. It is no longer a subset of
# anything: Resource Fork co-fired on 77.7% of the Programs that met it,
# which leaves a fifth of them where only this card was earned.
#
# NO WIN RATE MOVED WHEN THAT WAS WRITTEN, because BACKDOOR_WHEN = "value"
# claimed only BACKDOOR_WORTH and Diagnostic Port was not in it. It still is
# not: priced net of the Program Reward it costs, Diagnostic Port reads +0.3
# against Root Access's +2.2 and Garbage Collection's +1.0 - so the card is
# reachable, offered, and declined, which is a design question and not a
# defect. What HAS changed since is the pair: the sentence above used to say
# "the two recovery Routines are worth four times the other four", which was
# true of the GROSS figures and false of the net ones. Root Access replaced
# Resource Fork on 2026-11-30. DIAG_RESTRAINT = None restores the printed
# condition.
#
# NAP does not have that problem, because a Devious
# Opportunity has to be WORKED like an Assignment before it is yours.
#
# The same idiom here: a Backdoor Routine prints a claim Target, and during a
# Program you may put dice on the ROUTINE instead of on an element. Dice spent
# claiming are dice not spent on the Program, which is the trade the printed
# conditions never asked for.
#
# PRICED IN DICE IT DOES NOT WORK. Diverting dice to the Routine costs 8
# points of AoS win rate for ONE die and 21 for three, because exhaustion is
# the whole game here - the dice economy cannot spare them. Measured
# 2026-10-29: Target 1 / 1 die / 2 tries reads 40.4% against a baseline of
# 48.6%, and Target 3 / 3 dice / 3 tries reads 19.8%.
#
# SO THE CLAIM FORKS THE REWARD INSTEAD. A Program completed with no failed
# element claims its printed Program Reward; you may claim a Backdoor Routine
# INSTEAD. That is NAP's shape exactly - a Devious Opportunity is worked in
# place of a Credit Task, giving up the game's own progress to bank a card -
# and it needs no new cost, because two of the Program Rewards are the
# permanent +1 REC and +1 STR.
#
# CLAIM_INSTEAD is how many rewards the policy will trade away. 0 is off, so
# the calibrated win rates do not move.
CLAIM_INSTEAD = 0


# "On a Catastrophic Failure you may exhaust 2 misses on failed Elements to
# negate the Health loss." Agreed with Jon 2026-10-28, after Cloudspire,
# where misses loaded on a spire absorb damage. Note the dice on a failed
# Element were exhausting anyway, so this costs nothing beyond the misses
# being there - which is why it fires on 68% of Catastrophic Failures. Set
# to 0 to recover the rule as printed before 2026-10-28.
MISSES_TO_NEGATE = 2
# How many Catastrophic Failures ONE CYCLE of the Program deck may negate,
# with Advanced Programming getting its own allowance. 0 is unlimited - the
# shipped rule. Jon's 2026-11-03 proposal is 1, and the reason is the line
# above: negating is free in dice, so nothing stops a player from failing
# on purpose, over and over, to burn the deck down to Advanced Programming
# (which an empty deck reaches, and which is won by surviving rather than
# by succeeding). A cap is the cheapest thing that makes deliberate failure
# cost Health again without touching a single printed Target.
#
# MEASURED 2026-11-03 AND NOT ADOPTED. A cap of 1 per cycle costs honest
# play 13.7 / 16.6 / 17.2 / 18.3 points across the four difficulties, which
# is a re-pitch of the whole ladder, not a patch: honest play wants the
# saving throw about 3.2 times a game and a cap of 1 denies 39% of them. A
# cap of 2 costs 3.2 / 5.3 / 5.8 / 6.7. And it buys nothing, because
# deliberate failure is not a winning line to begin with - see ALLOC_MODE.
NEGATES_PER_CYCLE = 0
# DELIBERATE FAILURE. "dump" abandons every element but one, which fails the
# Program on purpose: two failures is one Catastrophic Failure costing 1
# Health, and the negate rule above may wipe even that. The point of failing
# is that it SHORTENS THE DECK - a Regulated Program flips to Overheated and an
# Overheated one is set aside - and an empty deck goes straight to Advanced
# Programming, which is won by surviving three Programs rather than by
# completing them. DUMP_DICE is how many dice are left on the one element
# that is still played, which is the only place the misses needed to negate
# can come from. "honest" is the shipped policy.
#   honest     fund every element, even when the pool cannot fill them all
#              to their caps. Shipped until 2026-11-05; it is not the best
#              line available, which is why it no longer sets the pitch.
#   dump       abandon every element but one, every Program
#   dump_hard  dump only Programs from the DUMP_DECKS list, play the rest
#              honestly - the mixed line, which keeps the Program Rewards
#              (the only way Health is ever regained) while still burning
#              the costly Programs out of the deck
#   sacrifice  write off the single most expensive element and fund the rest
#              properly. One failed element costs NO Health, and an element
#              with no dice on it exhausts none, so the only price is the
#              Program Reward. This is deliberate triage, not dumping.
#   sacrifice_short  THE SHIPPED POLICY. The same, but only when the pool
#              cannot fill every element anyway - triage when short,
#              reward-seeking when rich
#
# RE-MEASURED 2026-11-04, 12000 games a cell, on this model as it now stands
# - required colours on, the allocation floor at 1, the corruption exclusion
# on, and the retuned mix. Deliberate failure LOSES, monotonically in how much
# of it you do, and the conclusion is STRONGER than it was: at 3/3/2 (which
# was Standard at that date and is Easy since the 2026-11-05 re-pitch),
# 52.7% honest, 34.8% dumping Unstable (-18.0), 6.7% dumping Specialized too
# (-46.0), 0.1% dumping everything (-52.7). The premise never comes off.
#
# The figures this block used to carry - 70.8 / 64.1 / 18.9 / 0.2 - were taken
# earlier the same day, BEFORE required colours, the floor and the exclusion
# went in and before the retune, so 70.8% honest is a number this model cannot
# produce any more. The conclusion survived the re-measurement; the numbers did
# not, which is why they are dated.
#
# THE BRAKE IS NOT THE NEGATE RULE, it is that Health is only ever regained
# through a Program Reward and a Reward needs ZERO failed elements. Failing
# on purpose forfeits the only healing in the game, from a start of 2 HP,
# with roughly 16 failures needed to burn the deck down and negation only a
# ~68% saving throw. So the route the rules appear to leave open is already
# shut by the economy, and no cap is needed to shut it.
#
# What IS wrong is the wording: "Complete all three with Health remaining"
# and "face three Advanced Programs" never say the Advanced Programs must
# be completed, so the route reads as open on paper. That is a rulebook
# fix, not a mechanical one.
# THE SHIPPED POLICY IS sacrifice_short, changed from "honest" 2026-11-05.
#
# Honest play is not the best line the printed rules allow, and the gap is not
# small. Measured over the full grid, 12000 games a cell, sacrifice_short
# beats honest in ALL SIXTEEN cells by +2.7 to +8.0, and at Standard by +7.8.
# A ladder pitched to honest play therefore put the band on a game that
# nobody who notices the move would play, so the ladder moved to the strong
# line instead - see LEVELS above.
#
# It cannot be forbidden, because two printed rules provide for it: the
# allocation floor ("Every element must receive at least one die") and the
# short pool ("place what you have and the elements left bare fail"). The
# rulebook even prices the move, at "one die, your worst, gone", so it is a
# contemplated line with a stated cost; the measurement only says the cost is
# about 8 points too low. Raising it is a rules change and re-pitching is
# not, which is what decided this.
#
# Note what this does NOT license: DUMPING. sacrifice_short gives up exactly
# ONE element and funds the rest properly. Dumping abandons everything but
# one, and it still loses monotonically in how much of it you do - the
# re-measurement above is unaffected, because the brake on dumping is that
# Health is only ever regained through a Program Reward.
ALLOC_MODE = "sacrifice_short"
DUMP_DICE = 3
DUMP_DECKS = ("Unstable",)
# A Catastrophic Failure sets the Program ASIDE at once, instead of a Regulated
# card flipping to Overheated and only the second failure retiring it. This
# halves the cost of burning the deck down - 8 failures rather than 16 - so
# it is the lever that decides whether deliberate failure can be a real
# option instead of a trap. It is not dumping-only: an honest player's
# Catastrophic Failures retire their Programs too, and with them the Program
# Rewards those Programs would have paid.
#
# MEASURED 2026-11-03 AND NOT ADOPTED. It does not mainly discount dumping,
# it DELETES THE ESCALATION PENALTY: today a bad failure makes a Program
# harder next time, and under this it makes the Program go away. So honest
# play gains (+3.4 / +2.9 / +4.4 / +7.5) and gains most at Nobulous, where
# the Unstable cards that escalate are thickest - the ladder flattens,
# which is the wrong direction for a difficulty dial. It also makes dumping
# the BEST line at Standard, 74.9% against 73.7% honest: the one thing it
# was meant to prevent.
CF_SETS_ASIDE = False

# ======================================================================
# JON'S CONSTRUCTION REWRITE, 2026-12-17. Three dials that are one
# design: no rounds, a per-face install bar, and a failure on the
# Overheated face paid in DICE. Every one defaults to the shipped game.
#
#   DECK_CLOCK    False: three rounds, as printed. True: NO ROUNDS -
#       one continuous deck, a Program that flips goes back into it at
#       once, and construction ends when the deck is empty. THE DECK
#       WAS ALWAYS THE CLOCK: aosdeadline.txt measures four rounds at
#       2.8% against three at 2.7% and five at 2.5%, so the round count
#       was inert and what bound was the deck shrinking on every
#       install. This deletes the inert rule and keeps the real one.
#       The phase still terminates without ROUNDS because every card
#       gets at most two appearances and then installs or leaves.
#         `cycle` GOES ON COUNTING A PASS THROUGH THE DECK, so the
#       per-cycle Technician abilities keep the cadence they were
#       priced on. Without that this dial would silently re-price six
#       Technicians: the Optimizer's cadence is the strongest of them,
#       67.8% once per Program against 53.3% per cycle and 48.9% per
#       game, so collapsing cycles into one game would cost it about
#       4.4 points and the measurement would be of that, not of a deck
#       rule.
#
#   INSTALL_BARS  None: INSTALL_REQUIRES applies to both faces, as it
#       always has. A 2-tuple sets the bar per face - ("clean",
#       "nocat") is the rewrite: a Regulated Program must run clean to
#       install, and an Overheated one needs only to stay off a
#       Catastrophic Failure.
#         THE ASYMMETRY IS THE POINT. A Regulated failure is DEFERRED -
#       the card flips and comes back - and an Overheated one has to be
#       PAID, because there is no third face to escalate onto. Lowering
#       the bar on the face that is already harder is what keeps the
#       Overheated run an allocation DECISION: when a single failure
#       kills the card there is no triage to do and the only play is to
#       fill every element to the Target+1 cap, which makes the
#       highest-stakes Program in the game the one with no question in
#       it. ("clean", "clean") is the all-or-nothing version, kept so
#       the cost of that cliff can be measured rather than asserted.
#
#   OVERHEAT_BURN  "off": the printed gradient, where a failed element
#       exhausts its own dice and nothing else. "all": a failure on the
#       OVERHEATED face exhausts the WHOLE allocation. Jon's call,
#       2026-12-17, and taken in dice rather than Health for two
#       reasons that are both already written down here - ABANDON_MODE's
#       note says dice are what AoS is actually short of, and charging
#       the card AND the Health for one failed element is the double
#       charge that made INSTALL_REQUIRES "clean" read 2.7%.
#         IT IS THE SECOND SIDE OF THE DECISION. The gradient already
#       punishes under-funding; this punishes over-funding, so "put
#       everything on it" stops being free and the Overheated
#       allocation becomes two-sided.
#         "half" burns half the allocation, rounded up, because the
#       magnitude is a measurement and "all" may be too steep: a
#       Program allocates about nine dice against a REC of 3, so one
#       bad Overheated run can cost three Programs of recovery and
#       compound into a spiral. The SHAPE is Jon's decision; the SIZE
#       is this dial's job.
#         IT CANNOT REACH THE FINALE. Every stage is run on its "front"
#       face - see the two run_program("Advanced", ...) calls - so the
#       face gate below is also a finale gate.
# ======================================================================
DECK_CLOCK = False
INSTALL_BARS = None
OVERHEAT_BURN = "off"
OVERHEAT_BURN_MODES = ("off", "all", "half")

# AN OVERHEATED PROGRAM THAT FAILS ONE ELEMENT IS NOT LOST - it goes back
# into the Program deck and must be run again, and the consequence is a
# physical OVERHEAT CARD added to the finale deck. Jon's design,
# 2026-12-17, and it is the version that resolves the starvation measured
# in aosrewrite.txt rather than working around it.
#
#   WHY IT INVERTS THAT FINDING. FINALE_ESCALATION keys on how many
# INSTALLED parts carry the Overheated stamp, and a strict install bar
# SELECTS THOSE AWAY - 3.24 of six shipped, 1.41 under the ladder at deck
# 14, 0.62 at deck 20 - so the stricter the build, the less fuel the
# deferred consequence has. This keys on the FAILED RUN instead. A card
# that fails its Overheated face three times and then installs clean has
# added three Overheat cards and arrives as a clean part, so the fuel
# measures HOW HARD THE BUILD WAS and not what survived it. The install
# rewrite now FEEDS the consequence: every one-failure Regulated run
# creates another card that can generate one.
#
#   THE THREE TIERS EACH PAY IN A DIFFERENT CURRENCY, which is what makes
# this an escalation rather than three sizes of the same fine:
#     Regulated, one failure   the CARD gets harder, and you must come
#                              back to it - paid in difficulty
#     Overheated, one failure  the FINALE gets harder - paid in the future
#     two failures, either     the card dies and 1 Health - paid now
#
#   TERMINATION IS NO LONGER FREE. Jon's earlier ruleset gave every card
# at most two appearances, which is what let DECK_CLOCK end a phase with
# no round count. A card can now cycle indefinitely: one failed element
# costs it nothing it cannot pay. What bounds it is the Overheat cards
# themselves - every turn of the loop makes the finale worse - plus the
# chance of a Catastrophic Failure ending the card. OVERHEAT_RETRY_LIMIT
# caps the loop per CARD for anyone who wants the guarantee back; -1 is
# unlimited, and play()'s own guard still stops a runaway.
#
#   WHAT AN OVERHEAT CARD DOES IS NOT MODELLED HERE, because the finale
# it goes into is not designed yet. OVERHEAT_CARDS counts them so the
# generation rate can be read off before anything is built on it. NOTE
# THAT THE PRINTED FINALE HAS NO DECK TO SHUFFLE THEM INTO: the three
# backs are revealed and resolved, nothing is drawn. The one deck the
# finale does draw from is the LIMITATIONS - rules/aos.html, "Each stage
# counts as one Program for Limitation, Strategy and Recovery. Reveal 1
# Limitation per stage" - so that is where they would land without a new
# structure.
#   JON CHOSE RETRY ON 2026-12-18, and THE DEFAULT BELOW STAYS False ON
# PURPOSE. aos.run() reads these module defaults and models the SHIPPED
# game, whose reference figure is 0.5273333333333333 at Standard; the
# rework is reached only by a harness that sets some twenty dials, and
# EVERY REWORK HARNESS MUST SET THIS ONE True. The two values describe
# different games and the disagreement is deliberate - it is recorded here
# because leaving it silent is what let the whole rework be measured on the
# unchosen branch for two days (simulation/aosprereq.txt).
#   AND THE REGISTER'S CASE FOR THE OTHER BRANCH DOES NOT HOLD. It
# recommended "install it damaged" on the grounds that Overheat cards are
# "generated on the flip and no longer depend on this branch for fuel" -
# but OVERHEAT_ON_FLIP is False in every configuration measured, so the
# retry loop is the ONLY source, and the damaged branch generates 0.00
# Overheat cards at every rung. Choosing retry is what keeps the mechanic,
# and with it the finale deck's Overheat component and the two Assembly
# effects keyed to the pile.
OVERHEAT_RETRY = False
OVERHEAT_RETRY_LIMIT = -1

# A CATASTROPHIC FAILURE CHARGES TWICE under CF_SETS_ASIDE: the card AND
# the Health. That is affordable when a card is run once or twice, and it
# is not when OVERHEAT_RETRY lengthens a game from 10 Programs to 18,
# because every extra Program is another Catastrophic roll and each one
# takes a card out of a deck that has six slots to fill AND a point off a
# pool of two. Set this False to charge the card only.
#   CHARGING ONE FAILED ELEMENT TWICE IS THE PATTERN THAT PRODUCED THE
# 2.7%, where the Reward and the slot came off the same failure, so it is
# worth a dial rather than an assumption.
CF_COSTS_HP = True

# WHERE THE OVERHEAT CARDS COME FROM, and what happens when they run out.
# Jon settled both on 2026-12-17.
#
# OVERHEAT_ON_FLIP: a Regulated run that fails ONE element flips the card
# AND puts an Overheat card in the finale deck. The flip IS the overheat
# event - the card is physically turning to the side named for it - and it
# is also where the fuel is. A one-failure Regulated run lands on roughly
# 40-45% of first appearances, so a 10-card deck yields about 4 cards a
# game; generating only on the Overheated face yields under 1 unless
# OVERHEAT_RETRY stays, and that loop reads 6.7-25.2%.
#
# AN OVERHEAT CARD COSTS NOTHING HERE - no dice, no Health, no card. The
# whole cost lands in the finale, so this dial is anticipatory pressure
# and on its own it cannot move a construction figure.
#
# OVERHEAT_SUPPLY: how many Overheat cards exist, 4 or 5 in the design.
# NEEDING ONE WHEN NONE REMAIN LOSES THE GAME, which is what terminates a
# phase where a flipped card goes back into the deck. -1 for an unlimited
# supply, which is the shipped behaviour and measures nothing.
#
# THESE TWO TOGETHER ARE A LOSS CONDITION THAT NO FIGURE IN
# aosrewrite.txt INCLUDES. Every construction number measured before
# 2026-12-17 ran with an unlimited supply.
OVERHEAT_ON_FLIP = False
OVERHEAT_SUPPLY = -1

# STARTING HEALTH, 2 on the printed mat and capped at 6 by an `hp` Reward.
# A lever for the rework and nothing else: the rework makes a Catastrophic
# Failure commoner - a flipped card goes back in the deck and is run
# again - and at 2 Health two of them end the game before any Reward has
# landed. Raising it is a change to the Technician mat, so it is the
# costliest lever here and should be the last one tried.
START_HP = 2

# HOW MANY FAILED ELEMENTS MAKE A CATASTROPHIC FAILURE, 2 in the design.
# A lever for the rework: most Programs print three or four elements, so
# at 2 a card is retired for failing two of three, and the retry loop puts
# a card in front of the player often enough that the chance of hitting it
# somewhere is high - Health deaths run 51-58% of all games. Raising it to
# 3 retires only a card that failed three, which cannot happen at all on a
# three-element Program.
#
# IT GOVERNS ALL THREE CONSTRUCTION SITES - the retire, the Health charge
# and the Backdoor buy-off - because a threshold that retired on 3 while
# charging Health on 2 would be two rules wearing one name. The STAGED
# finale's own catastrophic still reads a literal 2; the rework replaces
# that phase, and REACH is measured before it.
CF_THRESHOLD = 2

# HOW A SHORT POOL IS SPREAD ACROSS A PROGRAM'S ELEMENTS.
#
# "greedy", the shipped policy: fill element 0 to its cap, then element 1,
# and let the last element starve when the pool runs dry. It maximises the
# chance the early elements pass and CONCENTRATES ALL THE RISK IN ONE
# PLACE, which manufactures exactly-one-failure runs.
#
# "spread": give every element its own Target before padding any of them to
# Target+1. That is what a player maximising the chance of a CLEAN run
# does, and under the rework a clean run is the only thing that installs.
#
# JON RAISED THIS, 2026-12-17: facing a limited Overheat supply a player
# would pour dice into an Overheated Program rather than lose to the supply
# or to a Catastrophic. He is right that the policy is myopic, though not
# that more dice are available - Target+1 is a RULES cap and allocate()
# already fills to it. What the policy cannot do is choose WHERE a short
# pool goes, and the greedy fill chooses the worst place for a ruleset that
# punishes one failure. THE POLICY WAS CALIBRATED WHEN ONE FAILURE STILL
# INSTALLED; under clean/clean it is silently wrong, which is the same trap
# as pricing a card gross when its cost is charged net.
#
# STILL BEYOND IT, and worth knowing before trusting any figure here:
# allocate() sees only the pool as it stands. There is no cross-Program
# planning, so the model can NEVER bank dice on a Regulated card to have
# them in hand for the Overheated one coming back, and it never reads the
# Overheat pile.
FILL_ORDER = "greedy"
FILL_ORDERS = ("greedy", "spread")
# A DECLARED abandon: take the Program out of the deck for a fixed price in
# Health, before anything is rolled. Never available on an Advanced Program.
#   none   no such action - the shipped rules
#   broke  abandon only a Program the pool cannot fund (the release valve)
#   hard   abandon the costly decks, per ABANDON_DECKS
#   all    abandon every Program in the deck (the degenerate line)
#
# MEASURED 2026-11-03 AND NOT ADOPTED - a DEAD BUTTON. Every policy at every
# price is strictly worse than not having it: broke -6.1/-8.3/-8.9/-8.3 at
# 1 HP, hard down to -14.2, all down to -34.4. The reason is the negate rule
# above: abandoning pays 1 Health CERTAINLY, where attempting the Program
# and failing pays 1 Health with a ~68% saving throw and leaves the chance
# the dice come good. A Health price can never compete with that, so no
# rational player presses this. Pricing an abandon in DICE rather than
# Health is the untested variant - dice are what AoS is actually short of.
ABANDON_MODE = "none"
ABANDON_COST = 1               # Health per abandon
ABANDON_DECKS = ("Unstable",)

# AND THE DEAD BUTTON WAS MEASURED UNDER RULES THAT NO LONGER HOLD.
# 2026-11-03 priced it when ONE FAILURE STILL INSTALLED, so attempting was
# cheap. Under the rework's clean/clean bar a failure flips the card into
# the retry loop, and that loop is the main killer - `ran` 18.2 against a
# 14-card deck, Health deaths 57.5%. The saving throw that beat abandoning
# protects against the CATASTROPHIC; the flip has none.
#
# AND JON'S ABANDON IS NOT THE MODELLED ONE, 2026-12-17: "a skilled player
# will determine when it is more advantageous to abandon a program (perhaps
# it doesn't have the right colors or the cost is too high) and allow it to
# be removed OR GO BACK INTO THE DECK." The model only ever retires it.
#
# ABANDON_RETURNS: the declined card goes back into the deck instead of
# being retired, so declining buys TEMPO - see it again when the pool is
# better - rather than spending the card. That is the whole difference
# between a release valve and a slower way of losing.
#
# ABANDON_MODE "colors": decline a Program whose required colour dots the
# pool cannot cover. Jon names this case first, and it is the one where
# attempting is provably bad rather than merely unlucky.
ABANDON_RETURNS = False

# PUNTING: spend as little as possible on a Program you do not want.
#
# JON, 2026-12-17, and it is NOT the ABANDON_MODE mechanic: "someone might
# allocate the minimum number of dice and allow a catastrophic failure. For
# another program, the player might optimize for only a single failure
# (minimal dice loss)... the goal is to punt on the program with a
# calculated loss to either dice or HP."
#
# So a punt is not a declared abandon at a fixed price. It is CHOOSING
# WHICH PRICE TO PAY by how you allocate, and the choice is made per
# Program, not as a policy over all of them. FILL_MARGINS was measured as a
# GLOBAL margin and read 1.0%, which says nothing about this: it punted on
# every card, and installs fell 3.55 to 1.78. Selective punting is a
# different mechanic and this is it.
#
# THE MODEL OTHERWISE SPENDS DICE ON CARDS IT CANNOT USE. install() matches
# the Program's printed dots against the open slots of self.plan and
# returns False when nothing takes it - but that happens AFTER run_program
# has allocated, rolled and resolved. A Program fitting no open slot is
# funded to the cap, run clean, and thrown away. Across ~18 runs that is
# the largest unforced cost in the phase.
#
#   "cheap"  minimum dice everywhere: the Catastrophic is expected, so the
#            card is retired for 1 Health and almost no dice
#   "flip"   fund every element but the cheapest: one failure expected, so
#            the card flips back and costs dice but no Health
PUNT_MODE = "off"
PUNT_MODES = ("off", "cheap", "flip")

# HOW OFTEN A PUNT-WORTHY PROGRAM IS ACTUALLY PUNTED, 1.0 being every
# time. This is the OPTIMIZATION axis of playertypes.py: recognising that
# a card cannot take an open slot is a judgement, and a player who makes
# it most of the time is not the same player as one who makes it always.
# PUNT_MODE says WHICH punt; this says whether it is seen at all.
PUNT_CHANCE = 1.0
# A failed Program is played again immediately, on its new Overheated face,
# with dumping and abandoning both forbidden on that retry. Failing the
# retry sets the card aside exactly as now, so the card still costs two
# failures - they just happen back to back, and the second one has to be a
# real attempt. This is the lever that takes away what dumping BUYS.
#
# MEASURED 2026-11-03 AND NOT ADOPTED, though it is the best behaved of the
# three: dumping stays strictly dominated at every difficulty (at Standard,
# honest 63.6% against 61.2% / 30.0% / 2.9%), the ladder keeps its shape - a
# flat -6 to -8 rather than a flattening - and it adds almost no table time,
# honest runs going 20.57 to 20.70 Programs at Standard.
#
# It is still not worth printing, and the numbers say why in a way worth
# keeping: IT IMPROVES THE DUMPING LINES. Dump Specialized+Unstable gains
# +8 to +11 and dump-everything +2 to +3, because forcing a real retry drags
# a dumper back toward playing properly, which is better for them. The rule
# does not punish the bad strategy, it CONFISCATES THE CHOICE - and the only
# player who actually pays for it is the honest one, at about 7 points.
RETRY_IMMEDIATE = False
SAVES = None          # set to a list to record saves per game
# How often the saving throw was WANTED versus taken: with a cap in place
# the gap between them is exactly what the cap costs an honest player.
NEG_WANTED = [0]
NEG_USED = [0]
# Instrumentation, like FIRINGS below: set to a Counter to record how many
# misses were sitting on the failed Elements each time a Program reaches
# Catastrophic Failure. That distribution is what decides whether the
# negate rule fires often enough to be worth printing.
NEGATE_STATS = None


def program_colors(deck, pid):
    """What a Program may be installed as: its printed dots, deduped."""
    return sorted({c for c in PROGRAM_REQS[deck][pid] if c})


def build_slots(ix):
    """An Assembly's Build slots as COLOUR NAMES.

    ASSEMBLIES stores them as the single letters the card art uses and
    PROGRAM_REQS stores colour names, so the two cannot be compared
    directly - and comparing them anyway finds no match ever, which reads
    as "no trio is buildable" rather than as a bug.
    """
    return [_LONGC[c] for c in ALL_ASSEMBLIES[ix][1]]


def _match(slots, programs):
    """Is there a perfect matching of these slots to distinct Programs?

    The same question simulation/aosbuild.py asks of a setup, asked here
    of a candidate trio: one Program per slot, an edge wherever it prints
    that slot's colour.
    """
    pairing = {}

    def augment(si, seen):
        for pi, cs in enumerate(programs):
            if slots[si] in cs and pi not in seen:
                seen.add(pi)
                if pi not in pairing or augment(pairing[pi], seen):
                    pairing[pi] = si
                    return True
        return False

    return all(augment(si, set()) for si in range(len(slots)))


def choose_trio(offer, programs, rng):
    """Which three of the offer to go for.

    FEWEST SLOTS FIRST, among the trios that can actually be built: every
    slot is a Program that has to SURVIVE its run - INSTALL_REQUIRES has
    been "nocat" and not "clean" since 2026-11-25, and this docstring
    said "run clean" until 2026-12-15 - and three rounds is not many.
    Ties broken at random so the model does not always build the same
    machine.
        THE HEADLINE RULE HAS BEEN INERT SINCE 2026-12-09. Every front
    is two slots now, so every trio is six and they all tie: the
    tiebreak decides, and this policy is uniform-random over the
    buildable trios. That is the flat fronts working - a player cannot
    see which backs are short, so the model must not prefer them - and
    restore_big_fronts() gives the rule something to sort again.
        None when no trio is buildable, which the colour floor and the
    offer of FIVE make rare - 0.25% of Standard setups, the "5 / >=2
    (ships)" row of the gate table above. It said "the offer of six"
    and 0.6% until 2026-12-15: both were measured through the 2-and-3
    slot fronts, and the offer had moved.
    """
    cols = [set(program_colors(p["deck"], p["pid"])) for p in programs]
    best = []
    for trio in itertools.combinations(offer, BUILD_TARGET):
        slots = [x for ix in trio for x in build_slots(ix)]
        if len(slots) > len(programs):
            continue
        if not _match(slots, cols):
            continue
        best.append((len(slots), trio))
    if not best:
        return None
    fewest = min(n for n, _ in best)
    return list(rng.choice([t for n, t in best if n == fewest]))


def fresh_dice():
    return [c for c in COLORS for _ in range(4)] + ["red"]


class Game(object):
    def __init__(self, deck="Specialized", rng=None, tier="none",
                 composition=None, tech=None):
        """`deck` runs all 8 Programs from one deck, the published setup.

        `composition` is (routine, specialized, unstable) summing to 8 and
        builds a mixed Program set instead - the variant being explored, where
        difficulty is tuned by how many cards come from each deck rather than
        by picking one deck outright.
        """
        self.rng = rng or random.Random()
        if tech == "compiler" and COMPILER_ABILITY != "compile":
            tech = COMPILER_ABILITY
        self.tech = tech
        self.deck = deck
        self.tier = tier
        self.hp = START_HP
        self.str_ = 2
        self.rec = 3
        self.cycle = 1
        self.available = fresh_dice()
        self.exhausted = []
        if composition is None:
            picks = [(deck, i) for i in range(8)]
        else:
            picks = []
            for name, n in zip(DECKS, composition):
                picks += [(name, i) for i in
                          self.rng.sample(range(8), min(n, 8))]
            self.rng.shuffle(picks)
        self.composition = composition
        self.programs = [{"id": i, "deck": d, "pid": p, "status": "regulated"}
                         for i, (d, p) in enumerate(picks)]
        # THE COLOUR FLOOR IS A SETUP RULE, not a convenience: without it
        # about one setup in seven cannot build three Assemblies at all,
        # and nothing at the table would say so. Redealt until it holds,
        # bounded so a mix that could never satisfy it cannot hang.
        if COLOR_FLOOR and composition is not None:
            for _ in range(200):
                have = {c: 0 for c in ("purple", "blue", "green", "yellow")}
                for pr in self.programs:
                    for c in program_colors(pr["deck"], pr["pid"]):
                        have[c] += 1
                if min(have.values()) >= COLOR_FLOOR:
                    break
                picks = []
                for name, n in zip(DECKS, composition):
                    picks += [(name, i) for i in
                              self.rng.sample(range(8), min(n, 8))]
                self.rng.shuffle(picks)
                self.programs = [{"id": i, "deck": d, "pid": p, "status": "regulated"}
                                 for i, (d, p) in enumerate(picks)]
        # THE ASSEMBLY OFFER. OFFER_SIZE of the eight design side up for
        # the whole game - five since 2026-12-15, six before it; Tier III
        # swaps the Covert Sensor Array in for the standard Sensor Array
        # and guarantees it a place.
        base = list(range(len(ASSEMBLIES)))
        if tier == "III":
            rest = [i for i in base if ALL_ASSEMBLIES[i][0] != "Sensor Array"]
            self.offer = [len(ASSEMBLIES)] + self.rng.sample(rest, OFFER_SIZE - 1)
        else:
            self.offer = self.rng.sample(base, OFFER_SIZE)
        self.rng.shuffle(self.offer)
        # slot -> the Program id installed in it, or None.
        self.slots = {ix: [None] * len(ALL_ASSEMBLIES[ix][1])
                      for ix in self.offer}
        # WHETHER THE CARD IN THAT SLOT IS ON ITS OVERHEATED FACE. The model
        # used to discard this: install() is called straight off the run and
        # prog["status"] = "overheated" only happens in the branch where the
        # install did NOT happen, so a Program that failed an element and was
        # installed was never marked at all. rules/aos.html is explicit that
        # it should be - "one failed element costs you the Reward and flips
        # the card to Overheated, and it may still be installed" - and
        # nothing read an installed card's face, so the loss was invisible
        # until FINALE_ESCALATION made it load-bearing.
        self.slots_over = {ix: [False] * len(ALL_ASSEMBLIES[ix][1])
                           for ix in self.offer}
        # THE MONSTER'S OWN TARGETS AND DOTS, or None for a staged finale.
        # run_program looks an Advanced stage up by pid; a monster is three
        # backs at once and belongs to no pid, so it is handed in rather
        # than written into the module tables, which are shared across
        # every game in a run.
        self._adv_override = None
        # Colours held back for the finale's later parts - see
        # FINALE_FORESIGHT. A Counter, or None outside the finale.
        self._finale_reserve = None
        self.plan = choose_trio(self.offer, self.programs, self.rng)
        self.returning = []
        self.finale_failed = 0
        self.installed = 0
        self.queue = [p["id"] for p in self.programs]
        self.rng.shuffle(self.queue)
        # A PASS THROUGH THE DECK, for DECK_CLOCK: with no rounds there is
        # no queue rebuild to count, so a cycle is this many draws.
        self._deck_n = max(1, len(self.queue))
        self._pass_end = self._deck_n
        # Overheat cards this game has put into the finale deck, and the
        # retries each Program has spent - see OVERHEAT_RETRY.
        self.overheat_cards = 0
        self._oh_retries = {}
        # Set when the Overheat supply ran out - see OVERHEAT_SUPPLY. It is
        # a loss of its own, so it is counted apart from Health.
        self.oh_exhausted = False
        # The face the current Program is being run on; see FILL_MARGINS.
        self._face = "front"
        self._punt = False
        # HOW MANY DICE WERE EXHAUSTED WHEN THE FINALE BEGAN. The pool is
        # never refreshed - fresh_dice() is called here and nowhere else,
        # and self.exhausted is cleared only here - so the finale inherits
        # exactly what construction left. Jon, 2026-12-17: a conservative
        # player installs cleanly and then has more exhausted dice to
        # contend with, which is why pushing your luck is not optional.
        # Nothing measured before today reported this number.
        self.exh_at_finale = None
        self.advanced_done = 0
        self.completed = 0
        # Programs actually put in front of the player, which KEEP_LAST
        # changes directly and is the first place to look at its effect.
        self.ran = 0
        # -1 is unlimited; see NEGATES_PER_CYCLE.
        self.negates_left = NEGATES_PER_CYCLE or -1
        # The Limitations still in the game. A Program Reward may banish
        # one, and the deck is reshuffled out of what is LEFT.
        #
        # LEFT EMPTY ON PURPOSE: the first Program fills it, by which time
        # the tier is known and the 6 Corrupted Limitations can be shuffled
        # in with the natives. Building it here would deal six native cards
        # before a Corrupted one could appear, because `corrupt` is set
        # further down this method.
        self.lim_pool = list(LIMITATIONS)
        self.lim_queue = []
        self.corrupt_card = None     # the one drawn for the Program in hand
        self.corrupt_color = None    # Deprecated Function, this Program

        # --- NRJ overlay ---
        self.intf = None
        self.recycled = 0      # RECYCLE_SCOPE "game" counts here
        self.corrupt = False
        self.backdoors = 0     # pooled charges, BACKDOOR_REWARDS off
        self.bkd = {}          # the named Routines held, and their one use
        self.met = set()       # every claim condition this game met
        self.claimed = []      # the Routines actually claimed, in order
        self.owed = 0          # Program Rewards a claim has given up
        self.worked = 0        # ...and how many were claimed
        if tier in ("I", "II", "III"):
            # The draw happens either way, so a forced pick runs on the same
            # random stream a real game that drew that card would - without
            # it the six priced cells are not comparable with each other.
            drawn = self.rng.choice(INTERFERENCE)
            self.intf = INTF_PICK or drawn
            if self.intf == "banish_one":
                self.available.remove(self.rng.choice(COLORS))
            elif self.intf == "flip_two":
                for p in self.rng.sample(self.programs, 2):
                    p["status"] = "overheated"
            elif self.intf == "all_overheated":
                for p in self.programs:
                    p["status"] = "overheated"
        if tier in ("II", "III"):
            self.corrupt = True
        if tier == "III":
            if not BACKDOOR_REWARDS:
                self.backdoors = BACKDOOR_CLAIMS
            elif BACKDOOR_CLAIM == "setup" or BACKDOOR_PICK:
                # The pre-2026-11-06 model, and the only way to price one
                # card on its own: name it and hold it from the start.
                picks = BACKDOOR_PICK or BACKDOOR_ORDER
                self.bkd = {k: 1 for k in picks[:BACKDOOR_CLAIMS]}

    def targets_for(self, deck, pid, face):
        return PROGRAM_TARGETS[deck][face][pid]

    def withhold_for(self, lim):
        """Dice the revealed Limitation takes out of play for this Program."""
        held = []
        if lim == "diversity":
            # "Withhold 2 non-Red dice of different colours."
            seen = set()
            order = sorted(set(self.available),
                           key=lambda c: (-self.available.count(c), EV[c]))
            for c in order:
                if c == "red" or c in seen or len(held) >= 2:
                    continue
                seen.add(c)
                self.available.remove(c)
                held.append(c)
            return held
        if lim == "red":
            if "red" in self.available:
                self.available.remove("red")
                held.append("red")
            return held
        # A colour shortage: 2 of that colour, or as many as are in play.
        need = min(2, self.available.count(lim))
        swapped = False
        for _ in range(need):
            if lim in self.available:
                self.available.remove(lim)
                held.append(lim)
        # Workaround: one of those dice may be withheld as another non-Red
        # colour instead, which keeps a scarce colour on the table.
        if self.tech == "operator" and len(held) == 2 and not swapped:
            spare = [c for c in self.available if c != "red" and c != lim]
            if spare:
    # Keep the better dice: withhold the weakest colour instead.
                best = min(set(spare), key=lambda c: EV[c])
                self.available.remove(best)
                self.available.append(held.pop())
                held.append(best)
        return held

    def withhold_would_bite(self, lim):
        """Would this Limitation actually take a die? Does not mutate."""
        if lim == "diversity":
            return any(c != "red" for c in self.available)
        if lim == "red":
            return "red" in self.available
        return lim in self.available

    def spend_refill(self, targets):
        """Resource Fork and Garbage Collection: put dice back in the pool.

        Both are "Later, recover ..." rewards with no printed trigger, so the
        model cashes one when the pool is short of the Program in front of it.
        BACKDOOR_REFILL_AT says how short, and nothing rests on the value.
        """
        want = sum(targets) + len(targets)
        if len(self.available) >= want - BACKDOOR_REFILL_AT:
            return
        if self.bkd.get("fork") and self.exhausted:
            # "Later, recover 2 exhausted dice." A player takes the best 2.
            self.bkd["fork"] = 0
            for _ in range(min(2, len(self.exhausted))):
                best = max(self.exhausted, key=lambda c: EV[c])
                self.exhausted.remove(best)
                self.available.append(best)
        elif self.bkd.get("garbage") and self.exhausted:
            # "Later, recover one die of each of two different colors", so
            # unlike Resource Fork this one cannot take 2 of the same colour.
            self.bkd["garbage"] = 0
            for c in sorted(set(self.exhausted), key=lambda c: -EV[c])[:2]:
                self.exhausted.remove(c)
                self.available.append(c)

    def seed_minimum(self, plan, targets, pool):
        """Put the minimum on every element before anything is filled.

        Takes from the WEAKEST end of the pool, because a player forced to
        put a die somewhere they expect to lose spends their worst one. The
        cap still binds, and if the pool runs out the remaining elements go
        without - "place what you have".
        """
        if not MIN_DICE_PER_ELEMENT:
            return
        for i, t in enumerate(targets):
            cap = t if (i == 0 and self.intf == "cap_first") else t + 1
            want = min(MIN_DICE_PER_ELEMENT, cap)
            while pool and len(plan[i]) < want:
                plan[i].append(pool.pop())

    def allocate(self, targets, locked=None):
        """Fill each element to its cap.

        Target + 1 is a hard cap in the rules, raised to Target + 2 on up to
        two elements by the Engineer. It used to be a soft threshold you
        could exceed by paying exhausted dice; that penalty fired zero times
        in 266,000 element resolutions across all six Technicians, because
        going past it is never worth the dice, so it became a limit.
        """
        pool = pick_order(self.available, self.rng)
        # Required-colour dice are already on their elements and count
        # toward both the Target and the Target + 1 cap.
        plan = [list(x) for x in locked] if locked else [[] for _ in targets]
        self.seed_minimum(plan, targets, pool)
        # Redundancy: the two biggest Targets get the wider threshold.
        self.wide = set()
        if self.tech == "engineer":
            spare = len(self.available) - (sum(targets) + len(targets))
            # Redundancy is worth a die only on an element big enough to miss
            # at the normal threshold, and only when the pool can spare it.
            hard = [i for i, t in enumerate(targets) if t >= 3]
            if spare >= 2 and hard:
                order = sorted(hard, key=lambda i: -targets[i])
                self.wide = set(order[:min(2, spare // 2)])
        # The cap is Target + 1, and the loops below cannot exceed it.
        caps = []
        for i, t in enumerate(targets):
            # Undocumented Dependencies caps the first element at its Target,
            # taking away the free Target + 1 die there.
            cap = t if (i == 0 and self.intf == "cap_first") else t + 1
            if i in getattr(self, "wide", set()):
                cap = t + 2
            _m = FILL_MARGIN
            if FILL_MARGINS is not None:
                # See FILL_MARGINS: the two faces are played differently.
                _m = FILL_MARGINS[1 if self._face == "back" else 0]
            caps.append(max(1, cap + policy_value(_m, self)))
        if getattr(self, "_punt", False):
            assert PUNT_MODE in PUNT_MODES, PUNT_MODE
            if PUNT_MODE == "cheap":
                # Minimum everywhere; the Catastrophic is the intended
                # outcome and the dice are what is being saved.
                caps = [min(c, max(1, MIN_DICE_PER_ELEMENT)) for c in caps]
            else:
                # "flip": fund the n-1 CHEAPEST elements and sacrifice the
                # DEAREST, so exactly one failure is the intended outcome at
                # the least dice. Jon caught this the other way round on
                # 2026-12-17: starving the cheapest pays for both expensive
                # elements AND still fails, and the die not spent is the one
                # that was buying the most rather than the least.
                drop = max(range(len(targets)), key=lambda i: targets[i])
                caps = list(caps)
                caps[drop] = min(caps[drop], max(1, MIN_DICE_PER_ELEMENT))
        if FILL_ORDER == "spread":
            # See FILL_ORDER: every element to its own Target first, and the
            # Target+1 padding only once none is short.
            for pad in (False, True):
                for i, t in enumerate(targets):
                    want = caps[i] if pad else min(caps[i], t)
                    while pool and len(plan[i]) < want:
                        plan[i].append(pool.pop(0))
        else:
            for i in range(len(targets)):
                while pool and len(plan[i]) < caps[i]:
                    plan[i].append(pool.pop(0))
        return plan

    def corrupt_plan(self, plan, targets, locked):
        """Make an allocation legal under the drawn Corrupted Limitation.

        Edits `plan` in place. A die taken off an element goes back into the
        pool uncommitted - none of these six cards spends a die - except
        under Stack Overflow, which prints that it does. The dice locked on
        an element by a required-colour dot are the floor and never move.
        """
        name = self.corrupt_card
        n = len(plan)
        floor = [len(x) for x in (locked or [[]] * n)]
        used = collections.Counter()
        for e in plan:
            used.update(e)
        spare = pick_order(
            list((collections.Counter(self.available) - used).elements()),
            self.rng)

        def cap(j):
            return targets[j] + 1

        def shed(i, allow):
            """One die off element i, MOVED somewhere legal if anywhere will
            take it and left uncommitted if not.

            A rearrangement before a loss, because none of these six cards
            spends a die and a player allocating under the constraint in the
            first place would not either. Applying the constraint to a plan
            built WITHOUT it and simply deleting the surplus measured several
            points harsher at Tier II, and that difference is a model
            artefact rather than anything the card prints.
            """
            if len(plan[i]) <= floor[i]:
                return False
            die = plan[i].pop()
            for j in range(n):
                if j != i and allow(j) and len(plan[j]) < cap(j):
                    plan[j].append(die)
                    return True
            spare.append(die)          # uncommitted, back in the pool
            return True

        def add(i):
            if not spare or len(plan[i]) >= cap(i):
                return False
            plan[i].append(spare.pop(0))
            return True

        if name == "Uneven Architecture" and n >= 2:
            # Fund the first element if the pool can; otherwise take from the
            # last, which is the element the allocator cares least about.
            for _ in range(24):
                if len(plan[0]) > len(plan[n - 1]):
                    break
                if not add(0) and not shed(n - 1, lambda j: True):
                    break
        elif name == "Memory Collision":
            # Left to right, and a shed die may only move RIGHT: moving it
            # left could break a pair this loop has already separated.
            for i in range(1, n):
                for _ in range(8):
                    if len(plan[i]) != len(plan[i - 1]):
                        break
                    if not add(i) and not shed(i, lambda j, i=i: j > i):
                        break
        elif name == "Circular Reference" and n >= 2:
            for _ in range(24):
                if len(plan[0]) != len(plan[n - 1]):
                    break
                if not add(0) and not shed(n - 1, lambda j: True):
                    break
        elif name == "Hard-Coded Constant":
            i = self.rng.randrange(n)
            for _ in range(24):
                if len(plan[i]) == targets[i]:
                    break
                if len(plan[i]) > targets[i]:
                    if not shed(i, lambda j: True):
                        break
                elif not add(i):
                    break
        elif name == "Stack Overflow":
            # "exhaust one die committed to that element before rolling" -
            # the one card of the six that really does cost a die.
            for i in range(n):
                if len(plan[i]) >= 5 and len(plan[i]) > floor[i]:
                    c = plan[i].pop()
                    if c in self.available:
                        self.available.remove(c)
                        self.exhausted.append(c)
        # Deprecated Function is a scoring corruption, not an allocation one;
        # element_values applies it.

    def want_abandon(self, deck, targets, pid=None):
        """Would this player declare the Program abandoned?

        Never on an Advanced Program: those must be faced. Never at 1 Health
        either, since paying the price would simply end the game - abandoning
        is meant to buy tempo, not to be a way of losing.
        """
        if ABANDON_MODE == "none" or deck == "Advanced":
            return False
        if self.hp <= ABANDON_COST:
            return False
        if ABANDON_MODE == "all":
            return True
        if ABANDON_MODE == "hard":
            return deck in ABANDON_DECKS
        if ABANDON_MODE == "colors":
            # The required dots cannot be covered, so an element is short a
            # colour before a die is rolled. See ABANDON_MODE "colors".
            # PROGRAM_REQS stores one colour name per element, "" for none.
            if pid is None:
                return False
            need = collections.Counter(
                c for c in PROGRAM_REQS[deck][pid] if c)
            have = collections.Counter(self.available)
            return any(have[c] < n for c, n in need.items())
        if ABANDON_MODE == "broke":
            # Fewer dice than the Program needs successes: most elements are
            # going to fail however they are arranged, so the Program is
            # already lost and the only question is what it costs.
            return len(self.available) < sum(targets)
        return False

    def escalation(self, pid, n):
        """Target rise on this finale stage, from the Overheated installs.

        Returns one increment per element. See FINALE_ESCALATION for the
        readings and for why raising a Target is the only move that reaches
        the finale's actual constraint, which is the Target+1 cap and not
        the size of the pool.
        """
        if FINALE_ESCALATION == "off":
            return [0] * n
        assert FINALE_ESCALATION in FINALE_ESCALATION_MODES, FINALE_ESCALATION
        if FINALE_ESCALATION in ("own", "own_spread"):
            k = sum(1 for v in self.slots_over.get(pid, ()) if v)
        else:
            # Every Assembly that was BUILT - an unbuilt one has no card in
            # any slot, so its row is all False and adds nothing.
            k = sum(1 for cells in self.slots_over.values()
                    for v in cells if v)
        k //= max(1, FINALE_ESCALATION_PER)
        if FINALE_ESCALATION_CAP is not None:
            k = min(k, FINALE_ESCALATION_CAP)
        out = [0] * n
        if FINALE_ESCALATION in ("first", "own"):
            out[0] = k
        else:
            for i in range(k):
                out[i % n] += 1
        return out

    def sacrifice_allocate(self, targets, locked=None, deck=None):
        """Give up one element deliberately and spend its dice elsewhere.

        The victim is the highest Target: the element that costs most to
        reach and is likeliest to fail anyway. It gets NO dice, so it
        exhausts none when it fails, and failing exactly one element costs
        no Health. Everything saved goes into the elements that are left,
        which is the point - the same pool, concentrated.

        Forfeits the Program Reward, since that needs every element to land.
        """
        if len(targets) <= 1:
            return self.allocate(targets, locked)
        pool = pick_order(self.available, self.rng)
        # Filling every element to its cap costs this much.
        need = sum(t + 1 for t in targets)
        if ALLOC_MODE == "sacrifice_short" and len(pool) >= need:
            return self.allocate(targets, locked)
        if (FINALE_SACRIFICE_AWARE and deck == "Advanced"
                and FINALE_ALLOWED is not None
                and FINALE_ALLOWED - self.finale_failed < 2):
            # A DELIBERATE FAILURE HERE SPENDS THE LAST ONE THE FINALE
            # FORGIVES, and the next costs the game outright. Give up an
            # element only while one is still left in hand afterwards;
            # otherwise play it honestly and let the dice decide.
            return self.allocate(targets, locked)
        self.wide = set()           # allocate() owns the Engineer's widening
        plan = [list(x) for x in locked] if locked else [[] for _ in targets]
        # A REQUIRED-COLOUR DOT CANNOT BE ABANDONED: its die is already on
        # that element, so the cheapest element to give up is the dearest one
        # carrying NO dot. If every element carries one, nothing can be left
        # bare and the sacrifice is only partial - the victim keeps its
        # required die and gets nothing more. This is the constraint the
        # model was missing when the sacrifice measured +10 to +30.
        free = [i for i in range(len(targets)) if not plan[i]]
        victim = max(free or list(range(len(targets))),
                     key=lambda i: targets[i])
        # The minimum lands on the victim too - that is the whole point of
        # it. The victim is still given up, it just is not given up free.
        self.seed_minimum(plan, targets, pool)
        for i, t in enumerate(targets):
            if i == victim:
                continue
            cap = t if (i == 0 and self.intf == "cap_first") else t + 1
            while pool and len(plan[i]) < cap:
                plan[i].append(pool.pop(0))
        return plan

    def dump_allocate(self, targets, locked=None):
        """Fail the Program on purpose, as cheaply as possible.

        Every element but one is left bare, so it fails for nothing. The one
        exception carries DUMP_DICE of the WEAKEST dice available: weakest
        because those dice are going to be exhausted whatever happens, and
        because misses are the currency the negate rule spends. It goes on
        the hardest element, which is the one least likely to spoil the plan
        by succeeding.
        """
        if not targets:
            return []
        # The required dice are already committed and cannot be taken back.
        plan = [list(x) for x in locked] if locked else [[] for _ in targets]
        pool = sorted(self.available, key=lambda c: EV[c])
        pool.reverse()          # seed_minimum pops the weakest off the end
        self.seed_minimum(plan, targets, pool)
        pool.reverse()
        i = max(range(len(targets)), key=lambda k: targets[k])
        plan[i] = plan[i] + pool[:DUMP_DICE]
        return plan

    def arch_score(self, plan, targets, ahead, failed):
        """How good the elements still to roll look: Health first, then dice.

        `ahead` is the indices not yet resolved. The chance of reaching two
        failed elements - a Catastrophic Failure, the only thing in AoS that
        costs Health - carries ARCH_HP_WEIGHT. Dice are then counted at face
        value, plus the OPTIMAL_BONUS an element hands back when it lands
        exactly on its Target, which is what makes precision worth anything.
        """
        fail = []
        dice_term = 0.0
        for k in ahead:
            t = targets[k]
            crit = 3 if (self.intf == "crit_shift" and k == 1) else 2
            d = succ_dist(plan[k], crit)
            p_pass = sum(d[t:]) if t < len(d) else 0.0
            p_exact = d[t] if t < len(d) else 0.0
            fail.append(1.0 - p_pass)
            dice_term += p_pass * len(plan[k]) + p_exact * OPTIMAL_BONUS
        need = 2 - failed
        if need <= 0:
            p_cat = 1.0                 # already Catastrophic, nothing to save
        else:
            dist = [1.0]
            for q in fail:
                nxt = [0.0] * (len(dist) + 1)
                for n, p in enumerate(dist):
                    nxt[n] += p * (1.0 - q)
                    nxt[n + 1] += p * q
                dist = nxt
            p_cat = sum(dist[need:]) if need < len(dist) else 0.0
        return dice_term - ARCH_HP_WEIGHT * p_cat

    def arch_moves(self, plan, ahead, cap):
        """Every redistribution of up to 2 dice worth considering.

        Not the whole move space. One die either way; both dice from one
        element onto one other, which is the only way to actually rescue an
        element the allocator gave up on; and one die each from two elements
        onto a third. Giving the weakest die and giving the strongest are
        both offered, because which one helps depends on whether the giver
        or the receiver is the element in trouble. Yields {index: dice}.
        """
        rank = dict((k, sorted(plan[k], key=lambda c: EV[c])) for k in ahead)

        def arrangement(gives, take):
            out = dict((k, list(plan[k])) for k in ahead)
            moved = []
            for give, n, end in gives:
                if len(plan[give]) - n < 1:
                    return None         # no element may be left with nothing
                pick = rank[give][:n] if end == "weak" else rank[give][-n:]
                for c in pick:
                    out[give].remove(c)
                moved += list(pick)
            out[take] = out[take] + moved
            if len(out[take]) > cap[take]:
                return None             # Target + 1 is a rules cap
            return out

        for take in ahead:
            for give in ahead:
                if give == take:
                    continue
                for end in ("weak", "strong"):
                    for n in (1, 2):
                        a = arrangement([(give, n, end)], take)
                        if a:
                            yield a
            for g1 in ahead:
                for g2 in ahead:
                    if g1 >= g2 or take == g1 or take == g2:
                        continue
                    a = arrangement([(g1, 1, "weak"), (g2, 1, "weak")], take)
                    if a:
                        yield a

    def reconfigure(self, plan, targets, ahead, failed):
        """Reconfigure, played as a may. True if dice actually moved.

        The card prints "move UP TO 2 allocated dice", and up to 2 includes
        zero, so the only arrangement taken is one that scores better than
        leaving the allocation alone.
        """
        if len(ahead) < 2:
            return False
        cap = dict((k, targets[k] + (2 if k in getattr(self, "wide", set())
                                     else 1)) for k in ahead)
        keep = dict((k, plan[k]) for k in ahead)
        best = self.arch_score(plan, targets, ahead, failed)
        chosen = None
        # Materialized before the loop on purpose: arch_moves reads `plan`
        # every time it is resumed, and the loop below writes to `plan` to
        # score each trial. Leaving it lazy works only because the restore
        # happens before the generator is resumed, which is the kind of
        # thing that stops being true the next time someone edits this.
        for trial in list(self.arch_moves(plan, ahead, cap)):
            for k in ahead:
                plan[k] = trial[k]
            s = self.arch_score(plan, targets, ahead, failed)
            for k in ahead:
                plan[k] = keep[k]
            if s > best + 1e-9:
                best, chosen = s, trial
        if chosen is None:
            return False
        for k in ahead:
            plan[k] = chosen[k]
        return True

    def element_values(self, index, dice):
        """Roll one element, honoring Works on My Machine if it is in play."""
        values = [roll(c, self.rng) for c in dice]
        if self.corrupt_color:
            # Deprecated Function: "Crits rolled by that color count as
            # basic successes for this Program."
            values = [1 if (c == self.corrupt_color and v == 2) else v
                      for c, v in zip(dice, values)]
        if self.intf == "crit_shift":
            # A Crit on the second element counts as 3 successes; Crits on
            # every other element count as basic successes.
            values = [(3 if index == 1 else 1) if v == 2 else v for v in values]
        return values

    def element_total(self, index, dice):
        return sum(self.element_values(index, dice))

    def run_program(self, deck, pid, face, slot=None, allow_dump=True):
        # DID THIS CALL ALREADY CHARGE THE CATASTROPHIC FAILURE'S HEALTH?
        # The finale loop used to infer it from "failed < 2", which held
        # only while the early returns below could never report two. The
        # required-colour shortfall now can, so the answer is recorded
        # rather than deduced - an inference that is true by coincidence is
        # the same trap as a check a rename can satisfy.
        self._cat_charged = False
        # allocate() needs the face - see FILL_MARGINS - and it is reached
        # through four call sites, so it is recorded rather than threaded.
        self._face = face
        # See PUNT_MODE: decided before allocation, which is the point.
        self._punt = (PUNT_MODE != "off" and deck != "Advanced"
                      and not self.fits_plan(deck, pid)
                      and (PUNT_CHANCE >= 1.0
                           or self.rng.random() < PUNT_CHANCE))
        if deck == "Advanced" and self.exh_at_finale is None:
            # The handoff: captured on the first Advanced run, before this
            # one allocates. See exh_at_finale in __init__.
            self.exh_at_finale = len(self.exhausted)
        targets = [t + TARGET_DELTA for t in self.targets_for(deck, pid, face)]
        if deck == "Advanced" and self._adv_override is not None:
            targets = list(self._adv_override[0])
        if deck == "Advanced" and FINALE_TARGETS != "printed":
            targets = [monster_target(t) for t in targets]
        if deck == "Advanced" and FINALE_ESCALATION != "off":
            # pid IS the Assembly index in the finale - built() returns the
            # offer's indices and the finale loop walks them - so escalation
            # can read that Assembly's own slots.
            targets = [t + b for t, b
                       in zip(targets, self.escalation(pid, len(targets)))]

        if allow_dump and self.want_abandon(deck, targets, pid):
            # Declared before the roll: pay in Health, and the card is gone.
            # -1 tells play() to retire it rather than flip it Overheated.
            self.hp -= ABANDON_COST
            self.completed += 1
            return -1

        # A Corrupted Limitation withholds 2 dice of a randomly selected
        # color before allocation; they come back once the Program resolves.
        withheld = []
        # THE CORRUPTED LIMITATIONS ARE IN THIS DECK, not beside it.
        # rules/nrj.html, Tier II: "Shuffle the 6 Corrupted Limitations INTO
        # the Limitation deck", and "Reveal exactly 1 Limitation per Program"
        # (rules/aos.html) - so a Program draws ONE card from twelve, and it
        # is either a native Limitation or a Corrupted one, never both.
        #
        # This model drew a native Limitation every Program and laid a
        # corruption on top of it, which is a different and harsher card:
        # CORRUPT_CHANCE = 0.50 was standing in for the 6-in-12 draw. The
        # 2026-11-06 pass that gave the six cards their printed text kept
        # that shape and dropped the withhold, which was wrong twice over -
        # a corruption on EVERY Program, and none of them taking the dice
        # the card says it takes. Both corrected here.
        self.corrupt_card = None
        self.corrupt_color = None
        if not self.lim_queue:
            self.lim_queue = list(self.lim_pool)
            if self.corrupt and CORRUPT_MODE == "cards":
                self.lim_queue += ["*" + c for c in CORRUPTED]
            self.rng.shuffle(self.lim_queue)
        lim = self.lim_queue.pop()
        if lim.startswith("*"):
            self.corrupt_card, lim = lim[1:], None
        if lim is None:
            pass                       # a Corrupted Limitation: no native
            #                            shortage, only the two below
        elif self.bkd.get("escalate") and self.withhold_would_bite(lim):
            # Privilege Escalation: "Later, ignore one Limitation." Cashed the
            # first time the revealed Limitation would really take a die off
            # the table. CONSERVATIVE: this ignores the base Limitation only.
            # Under Tier II a Corrupted Limitation is stacked on top and is
            # the one a player would rather be rid of, so the +1.0 this card
            # measures is a floor on it.
            self.bkd["escalate"] = 0
        else:
            withheld += self.withhold_for(lim)
        if self.corrupt_card:
            # A CORRUPTED LIMITATION WITHHOLDS DICE TOO, and it does so "ON
            # TOP OF their printed corruption - a color the Program does not
            # require" (rules/nrj.html). Both halves, every time it is drawn.
            choices = COLORS
            if CORRUPT_AVOID_REQUIRED and REQUIRED_COLORS:
                need = set(c for c in PROGRAM_REQS[deck][pid] if c)
                # "If the Program requires every color, select any."
                choices = [c for c in COLORS if c not in need] or COLORS
            color = self.rng.choice(list(choices))
            for _ in range(CORRUPT_WITHHOLD):
                if color in self.available:
                    self.available.remove(color)
                    withheld.append(color)
            if self.corrupt_card == "Deprecated Function":
                self.corrupt_color = self.rng.choice(COLORS)
        elif self.corrupt and CORRUPT_MODE == "generic" \
                and self.rng.random() < CORRUPT_CHANCE:
            # The pre-2026-11-06 stand-in: a base Limitation every Program
            # with a corrupted overlay half the time, and no per-card text.
            choices = COLORS
            if CORRUPT_AVOID_REQUIRED and REQUIRED_COLORS:
                need = set(c for c in PROGRAM_REQS[deck][pid] if c)
                choices = [c for c in COLORS if c not in need] or COLORS
            color = self.rng.choice(list(choices))
            for _ in range(CORRUPT_WITHHOLD):
                if color in self.available:
                    self.available.remove(color)
                    withheld.append(color)

        # "Commit required-color dice. Every colored dot beside an element
        # requires one available die of that color to be placed on that
        # element now. These dice are locked there." Red can never satisfy a
        # dot, and nor can a withheld die - it is not available, which is
        # exactly what "not even for a required color" means.
        locked = [[] for _ in targets]
        if REQUIRED_COLORS:
            REQ_TRIED[0] += 1
            dots = PROGRAM_REQS[deck][pid]
            if deck == "Advanced" and self._adv_override is not None:
                dots = self._adv_override[1]
            missing = False
            for i, color in enumerate(dots[:len(targets)]):
                if not color:
                    continue
                if color in self.available:
                    self.available.remove(color)
                    locked[i].append(color)
                elif (FINALE_RED_FUNDS_DOT and deck == "Advanced"
                      and "red" in self.available):
                    # NOT the printed rule - see FINALE_RED_FUNDS_DOT. The
                    # red die stands in for the missing colour, which is
                    # the cheapest way to make a merged finale's dots
                    # fundable at all.
                    self.available.remove("red")
                    locked[i].append("red")
                else:
                    missing = True
                    break
            if missing:
                # "Do not execute the Program. Lose 1 Health. Return any
                # withheld dice, discard the Limitation, and treat the
                # Program as failed for Regulated/Overheated progression."
                for held in locked:
                    self.available += held
                self.available += withheld
                self.hp -= 1
                self.completed += 1
                REQ_SHORT[0] += 1
                if deck == "Advanced" and FINALE_REQ_FAILS_STAGE:
                    # "every element in that stage counts as failed". No
                    # dice were rolled, so the exhaust-2-misses save cannot
                    # reach it either - the rulebook asks for "misses still
                    # showing" and there are none.
                    return len(targets)
                return 1        # one failure: flips Regulated, no Catastrophic

        if self.tech == "optimize" and targets:
            worst = max(range(len(targets)), key=lambda i: targets[i])
            if targets[worst] > 1:
                targets = list(targets)
                targets[worst] -= 1
        if self.bkd:
            self.spend_refill(targets)
        _reserved = []
        if self._finale_reserve and deck == "Advanced":
            # Out of `available` so no allocator can spend them, exactly as
            # the dot dice above are. Put back once the plan is fixed.
            for _c, _n in self._finale_reserve.items():
                for _ in range(_n):
                    if _c in self.available:
                        self.available.remove(_c)
                        _reserved.append(_c)
        dumping = allow_dump and (
            ALLOC_MODE == "dump"
            or (ALLOC_MODE == "dump_hard" and deck in DUMP_DECKS))
        if dumping:
            plan = self.dump_allocate(targets, locked)
        elif ALLOC_MODE in ("sacrifice", "sacrifice_short"):
            # Triage is a legal way to play a Program, not a way of ducking
            # it, so it is NOT gated on allow_dump.
            plan = self.sacrifice_allocate(targets, locked, deck)
        else:
            plan = self.allocate(targets, locked)
        if self.corrupt_card:
            self.corrupt_plan(plan, targets, locked)
        self.available += _reserved      # see FINALE_FORESIGHT
        # The required dice were taken out of `available` so no allocator
        # could spend them twice. Put them back now the plan is fixed: the
        # resolution loop below removes every die in the plan from
        # `available`, and these are in the plan, so leaving them out here
        # would charge for each of them twice over.
        for held in locked:
            self.available += held
        rerolls = max(0, self.str_ - 1)
        failed = 0
        misses_on_failed = 0   # misses available to negate a Catastrophic
        leaked = 0
        # EVERY DIE THIS ALLOCATION GAVE BACK, for OVERHEAT_BURN. Dice are
        # fungible colour tokens, so one entry here is one die returned and
        # the burn below removes one instance per entry; it cannot be read
        # off `plan` alone, because a die on a failed element never came
        # back and must not be charged twice.
        returned = []
        recovery = max(0, self.rec + RECOVERY_DELTA)   # plus the Optimal bonus
        if deck == "Advanced" and FINALE_RECOVERY != "rec":
            # See FINALE_RECOVERY. Set HERE rather than adjusted at the end,
            # so the bonuses added below are the only other thing that can
            # refill a die inside the finale and the flat REC never enters
            # the sum at all. len(targets) is this stage's element count -
            # targets carries one entry per element - so "elements" refills
            # 2 on a two-element back and 3 on a three-element one.
            assert FINALE_RECOVERY in FINALE_RECOVERY_MODES, FINALE_RECOVERY
            recovery = len(targets) if FINALE_RECOVERY == "elements" else 0
        used_debug = used_optimize = False
        carry = 0              # link: a surplus success held for a later element
        link_spent = cache_spent = analyse_spent = save2_spent = False
        swap_spent = False
        # RECONFIGURE, THE BLIND VERSIONS. Both are kept only so the cost of
        # misplaying the card can be measured instead of asserted; the
        # playable version is adaptive and lives in the element loop below.
        #
        #   architect_forced  the pre-2026-11-05 rule: move dice whenever one
        #       element sits above its Target and another below. Under
        #       ALLOC_MODE = sacrifice_short that is a self-inflicted wound,
        #       because triage leaves the survivors on Target+1 (so "rich")
        #       and the abandoned element on its one floor die (so "short"),
        #       so it stripped the buffer off elements that were going to
        #       pass to load the element it had deliberately given up, which
        #       still failed. Twice a Program.
        #   architect_blind   the giver must keep its buffer, which makes the
        #       move illegal once allocation is capped at Target+1 - so this
        #       always declines and is a no-op by construction. That is the
        #       point: pre-roll there is no move worth making, and a model
        #       that can only act pre-roll cannot judge this card at all.
        if self.tech in ("architect_forced", "architect_blind"):
            moved = 0
            while moved < 2:
                if self.tech == "architect_forced":
                    short = [i for i, t in enumerate(targets)
                             if len(plan[i]) < t]
                    rich = [i for i, t in enumerate(targets)
                            if len(plan[i]) > t]
                else:
                    short = [i for i, t in enumerate(targets)
                             if len(plan[i]) < t
                             and t - len(plan[i]) <= 2 - moved]
                    rich = [i for i, t in enumerate(targets)
                            if len(plan[i]) > t + 1]
                if not short or not rich:
                    break
                give = max(rich, key=lambda i: len(plan[i]) - targets[i])
                take = min(short, key=lambda i: len(plan[i]) - targets[i])
                plan[take].append(plan[give].pop())
                moved += 1
        arch_used = False
        seen = []              # per element: (dice, Target, total, crit, miss)
        for i, t in enumerate(targets):
            # RECONFIGURE. "Once per Program, before rolling an element, move
            # up to 2 allocated dice between unresolved elements." Elements
            # roll one at a time, so this is an option held open across the
            # whole Program, and the model has to choose WHEN to spend it.
            #
            # It spends it at the first boundary where a move scores better
            # than leaving the allocation alone. The obvious alternative -
            # hold it until a failure has actually happened, since a second
            # failure is the one that costs Health - measures WORSE, 50.7%
            # against 54.3% at Standard, and the reason is plain once seen:
            # waiting shrinks the set of unresolved elements faster than the
            # information is worth, and two dice you may no longer move
            # anywhere buy nothing. architect_hold keeps that rule so the
            # comparison stays in the file.
            if self.tech in ("architect", "architect_hold") and not arch_used:
                ahead = list(range(i, len(targets)))
                if (self.tech == "architect" or failed
                        or i >= len(targets) - 2):
                    if self.reconfigure(plan, targets, ahead, failed):
                        arch_used = True
            # dbg_swap: "Once per Program, before rolling an element, swap
            # 1 of its dice for a die from your pool." A colour upgrade,
            # not a change of count - the payout is about half a success
            # and does not depend on having missed anything. A die locked
            # there by a coloured dot cannot be the one swapped out.
            if self.tech in SWAP_TECHS and not swap_spent:
                free_ix = list(range(len(locked[i]), len(plan[i])))
                left = list(self.available)
                for j in range(i, len(targets)):
                    for c in plan[j]:
                        if c in left:
                            left.remove(c)
                if free_ix and left:
                    k = min(free_ix, key=lambda k: EV[plan[i][k]])
                    best = max(left, key=lambda c: EV[c])
                    if EV[best] > EV[plan[i][k]]:
                        swap_spent = True
                        plan[i][k] = best
            dice = plan[i]
            for c in dice:
                if c in self.available:
                    self.available.remove(c)
            values = self.element_values(i, dice)
            total = sum(values)
            # link: spend a success banked from an element that overshot.
            if self.tech in ("link","link2") and carry and total < t:
                total += carry
                carry = 0
            # analyse: throw the whole element again and keep the better run.
            if ((self.tech == "analyse" or (self.tech == "analyse_last" and i == len(targets)-1)) and not analyse_spent and total < t):
                analyse_spent = True
                again = self.element_values(i, dice)
                if sum(again) > total:
                    values, total = again, sum(again)
            # DEBUG, BEFORE ANY EXTRA STR ROLL. "Once per Program, after
            # failing by exactly 1 success, reroll 1 allocated die. If it
            # still fails, exhaust that die." The penalty clause is a no-op
            # under the printed exhaust rules - a failed element exhausts all
            # of its dice anyway - so there is nothing to model there.
            #
            # The ordering is the thing. Debug is free and risks nothing; an
            # extra STR roll throws the whole element again and the new result
            # stands even if it is worse. So a player Debugs first and only
            # pays for the STR roll if Debug missed too. Until 2026-11-05 the
            # model had this after the STR roll, where Debug could only fire
            # on the post-reroll total - it threw away every chance to finish
            # the element for nothing. debug_late keeps that for measurement.
            dbg_burn = False
            if (self.tech in DEBUG_TECHS and not used_debug and total == t - 1
                    and not (self.tech in DBG_LONG_TECHS
                             and getattr(self, "_dbg_long", False))):
                miss_ix = [k for k, v in enumerate(values) if v == 0]
                if miss_ix:
                    used_debug = True
                    if self.tech in DBG_LONG_TECHS:
                        self._dbg_long = True
                    dbg_burn = self.tech == "dbg_cost"
                    # A player rerolls the best die that missed, not the
                    # first one in the list.
                    k = max(miss_ix, key=lambda k: EV[dice[k]])
                    values = list(values)
                    values[k] = self.element_values(i, [dice[k]])[0]
                    total = sum(values)
            if total < t and rerolls == 0 and self.bkd.get("diag"):
                # Diagnostic Port: "Later, reroll one entire Strategy roll."
                # A Strategy roll IS one element's roll, so the reward buys
                # one more of the extra rolls this game already has and the
                # machinery below throws the element under the printed rule.
                self.bkd["diag"] = 0
                rerolls += 1
            used_reroll = False
            if total < t and rerolls > 0:  # spend an extra STR roll
                rerolls -= 1
                used_reroll = True
                if REROLL_MODE == "element" and self.tech != "compiler":
                    # The printed AoS rule: pick the element up and throw all
                    # of it. The new result stands even if it is worse. The
                    # Compiler is the exception and keeps what landed.
                    values = self.element_values(i, dice)
                    total = sum(values)
                elif PUSH_REROLL or self.tech == "compiler":
                    # One roll: the dice are chosen before any is thrown.
                    again = [k for k, v in enumerate(values) if v == 0]
                    hits = [k for k, v in enumerate(values) if v == 1]
                    # A thrown die comes back as at most a Crit, so each one
                    # in the cup raises the ceiling by 2 less what it scored.
                    ceiling = total + sum(2 - values[k] for k in again)
                    if ceiling < t:
                        # The misses alone cannot reach the Target. Trading a
                        # basic hit is the only way left to find a Crit, but
                        # only if trading enough of them actually gets there.
                        for k in hits:
                            again.append(k)
                            ceiling += 1
                            if ceiling >= t:
                                break
                        else:
                            again = [k for k in again if values[k] == 0]
                    fresh = self.element_values(i, [dice[k] for k in again])
                    values = list(values)
                    for pos, k in enumerate(again):
                        values[k] = fresh[pos]
                    total = sum(values)
                else:
                    total = self.element_total(i, dice)
            # debug_late: Debug only after the extra STR roll, which is where
            # the model had it until 2026-11-05. Kept for measurement - the
            # playable ordering is above, before the STR roll.
            if (self.tech == "debug_late" and not used_debug and total == t - 1):
                miss_ix = [k for k, v in enumerate(values) if v == 0]
                if miss_ix:
                    used_debug = True
                    k = max(miss_ix, key=lambda k: EV[dice[k]])
                    values = list(values)
                    values[k] = self.element_values(i, [dice[k]])[0]
                    total = sum(values)
            miss = total < t
            seen.append((len(dice), t, total,
                         any(v >= 2 for v in values), miss))
            if FIRINGS is not None:
                safe_n = t + (2 if i in getattr(self, "wide", set()) else 1)
                FIRINGS["elements"] += 1
                if miss:
                    FIRINGS["fail (burn all)"] += 1
                else:
                    if used_reroll:
                        FIRINGS["used an extra roll"] += 1
                        if total == t:
                            FIRINGS["extra roll AND exactly on Target"] += 1
                    if total == t:
                        FIRINGS["exactly on Target (Optimal, +2)"] += 1
                    elif total == t + 1:
                        FIRINGS["beat by exactly 1 (no penalty)"] += 1
                    else:
                        FIRINGS["beat by 2+ (burn 1)"] += 1
                    if len(dice) > safe_n:
                        FIRINGS["allocated past Target+1"] += 1
                        if total >= t + 2:
                            FIRINGS["  both over-rules at once"] += 1
            if miss:
                failed += 1
                misses_on_failed += values.count(0)
            if used_reroll or miss:
                if self.tech == "arch_save2" and not save2_spent and len(dice) >= 2:
                    # Keep 2 dice off a failing element. They must go BACK to
                    # available: dice were removed from the pool at allocation,
                    # so anything neither exhausted nor returned is destroyed -
                    # the first cut of this read 0.1% for exactly that reason.
                    # A player keeps their BEST two, so exhaust the worst.
                    save2_spent = True
                    order2 = sorted(dice, key=lambda c: EV[c])
                    self.exhausted += order2[:-2]
                    self.available += order2[-2:]
                    returned += order2[-2:]
                else:
                    self.exhausted += dice      # the whole Element exhausts
            else:
                # Allocation is capped, so there is never an excess to burn;
                # only overshooting the Target itself costs a die.
                excess = 0
                over = max(0, total - (t + 1))     # points past the safe band
                overkill = over if OVERKILL_SCALE else (1 if over else 0)
                if excess or overkill:
                    leaked += 1                 # this element over-allocated
                # dbg_cost: the rerolled die exhausts even though the element
                # held, which is the only version of Debug that costs
                # anything on a success.
                burn = min(len(dice), excess + overkill + ELEMENT_COST
                           + (1 if dbg_burn else 0))
                # allocate() hands these out strongest-first, so dice[:burn]
                # used to burn the BEST dice on the element. A player gives up
                # the worst.
                order = sorted(dice, key=lambda c: EV[c])
                if self.tech == "arch_save2" and not save2_spent and burn >= 2:
                    save2_spent = True
                    burn = max(0, burn - 2)
                self.exhausted += order[:burn]
                self.available += order[burn:]  # the rest come straight back
                returned += order[burn:]
                # link: bank one success from an element that cleared with room.
                if self.tech in ("link","link2") and not link_spent and total >= t + (2 if self.tech=="link2" else 1):
                    link_spent = True
                    carry = 1
                # cache: the first element to resolve gives its dice straight
                # back instead of exhausting any of them.
                if self.tech == "cache" and not cache_spent:
                    cache_spent = True
                    self.available += self.exhausted[-burn:] if burn else []
                    if burn:
                        returned += self.exhausted[-burn:]
                        del self.exhausted[-burn:]
                if total == t:                  # Optimal Implementation
                    recovery += OPTIMAL_BONUS
                    if self.tech == "dbg_trace":
                        recovery += 1
                elif (self.tech in OPTIMIZE_TECHS and total == t + 1
                      and not used_optimize
                      and not (self.tech in OPT_LONG_TECHS
                               and getattr(self, "_opt_long", False))):
                    used_optimize = True        # Optimize: Target + 1 counts
                    if self.tech in OPT_LONG_TECHS:
                        self._opt_long = True   # once per cycle / per game
                    recovery += 1 if self.tech == "opt_one" else OPTIMAL_BONUS

        # Which Backdoor Routines THIS Program was claimable off. Every one
        # of the six prints "Claim after COMPLETING a Program with ...", so a
        # Program that failed an element offers none of them. Measured before
        # Root Access negates anything, so a completion is a real one.
        here = set()
        if seen and not failed:
            held = sum(1 for n, t2, _tot, _c, _m in seen if n <= t2)
            if held >= (len(seen) if DIAG_RESTRAINT is None
                        else DIAG_RESTRAINT):
                here.add("Diagnostic Port")
            if face == "back":
                here.add("Privilege Escalation")
            if sum(n for n, _t, _tot, _c, _m in seen) <= sum(targets) + 1:
                here.add("Resource Fork")
            if sum(1 for _n, _t, _tot, c, _m in seen if c) >= 2:
                here.add("Packet Sniffer")
            if len(self.exhausted) >= 4:
                here.add("Garbage Collection")
            if sum(1 for _n, t2, tot, _c, _m in seen if tot == t2) >= 2:
                here.add("Root Access")
            self.met |= here
            self.claim_backdoor(here, PROGRAM_REWARDS.get(deck), pid)

        # Root Access: treat one failed element as successful. Under the pooled
        # model this is every charge, spent in any cycle to save a Program from
        # Catastrophic Failure - the only thing that costs Health.
        if (failed >= CF_THRESHOLD and self.backdoors > 0
                and self.spend_backdoor()):
            self.backdoors -= 1
            failed -= 1
        elif failed and deck == "Advanced" and self.bkd.get("root"):
            # The card as printed: "DURING ADVANCED PROGRAMMING, treat one
            # failed element as successful." Not gated on a Catastrophic
            # Failure, because turning one failure of two into a success is
            # exactly what keeps a Program off one.
            self.bkd["root"] = 0
            failed -= 1

        self.available += withheld
        if self.intf == "memory_leak":
            for _ in range(min(leaked, len(self.available))):
                # The weakest die, not the last in the list - which was Red.
                worst = min(self.available, key=lambda c: EV[c])
                self.available.remove(worst)
                self.exhausted.append(worst)
        if OVERHEAT_BURN != "off" and face == "back" and failed:
            # THE WHOLE ALLOCATION, not just the failed element's dice.
            # Ordered worst-first so "half" gives up the weakest dice, which
            # is what a player would choose and what every other partial
            # burn in this module already does.
            assert OVERHEAT_BURN in OVERHEAT_BURN_MODES, OVERHEAT_BURN
            take = sorted(returned, key=lambda c: EV[c])
            if OVERHEAT_BURN == "half":
                take = take[:(len(take) + 1) // 2]
            for c in take:
                if c in self.available:
                    self.available.remove(c)
                    self.exhausted.append(c)
        if RECOVERY_ON_CLEAN and failed:
            # The flat REC refill is what keeps the pool in equilibrium; gate
            # it on a clean Program and a bad one leaves you short for the
            # next, which is how scarcity compounds instead of just biting.
            recovery = max(0, recovery - self.rec)
        # Debugger candidates whose payout does NOT depend on having
        # missed: dbg_rec is flat, dbg_clean pays only when nothing broke.
        if self.tech == "dbg_rec":
            recovery += 1
        elif self.tech == "dbg_clean" and not failed:
            recovery += 2
        for _ in range(min(recovery, len(self.exhausted))):
            self.available.append(self.exhausted.pop())
        if failed >= CF_THRESHOLD:
            # Charged or negated, the Catastrophic is RESOLVED here; the
            # negate rule buys off the Health and the finale must not then
            # charge it again.
            self._cat_charged = True
            if NEGATE_STATS is not None:
                NEGATE_STATS[min(misses_on_failed, 9)] += 1
            if (MISSES_TO_NEGATE
                    and misses_on_failed >= MISSES_TO_NEGATE):
                NEG_WANTED[0] += 1
            if (MISSES_TO_NEGATE
                    and misses_on_failed >= MISSES_TO_NEGATE
                    and self.negates_left != 0):
                misses_on_failed -= MISSES_TO_NEGATE
                if self.negates_left > 0:
                    self.negates_left -= 1
                NEG_USED[0] += 1
                if SAVES is not None:
                    SAVES[-1] += 1
            elif CF_COSTS_HP:
                self.hp -= 1
        elif failed == 0 and deck in PROGRAM_REWARDS:
            # The fork: bank a Backdoor Routine instead of taking the reward.
            if (self.worked < CLAIM_INSTEAD
                    and self.worked < BACKDOOR_CLAIMS):
                self.worked += 1
            elif self.owed:
                # "Claiming gives up the next Program Reward you would
                # claim." The debt a claim ran up, paid here.
                self.owed -= 1
            else:
                self.reward(PROGRAM_REWARDS[deck][pid], slot)
        self.completed += 1
        return failed

    def claim_backdoor(self, here, rewards=None, pid=None):
        """Claim a Routine off a Program that just met its printed condition.

        The best card the table offered, by BACKDOOR_ORDER - a player chooses,
        but only among the conditions this Program actually met. Until
        2026-11-06 nothing chose at all: both Routines were granted at setup
        from the front of BACKDOOR_ORDER, so Resource Fork and Garbage
        Collection were held in every game and the other four were never held
        in any.
        """
        # Tier III is the Backdoor Routine tier. Claiming used to happen at
        # setup, which was gated on the tier there; claiming off a completed
        # Program is not, so the gate has to be here.
        if self.tier != "III":
            return
        if not (BACKDOOR_REWARDS and BACKDOOR_CLAIM == "earned"):
            return
        if BACKDOOR_WHEN == "never":
            return
        if BACKDOOR_PICK or len(self.bkd) >= BACKDOOR_CLAIMS:
            return
        offered = [BACKDOOR_KEY[n] for n in here]
        if BACKDOOR_WHEN == "value":
            offered = [k for k in offered if k in BACKDOOR_WORTH]
            # The Reward this claim gives up is THIS Program's, and it is
            # face up - so a player can see what the card costs. Two of the
            # six Program Rewards are permanent and also retire the Program,
            # which shortens every later cycle: no Routine is worth either
            # of those, and declining is free.
            if rewards and pid is not None:
                if rewards[pid % len(rewards)] in BACKDOOR_TOO_DEAR:
                    return
        for key in BACKDOOR_ORDER:
            if key in offered and key not in self.bkd:
                self.bkd[key] = 1
                self.claimed.append(key)
                if BACKDOOR_COSTS_REWARD:
                    self.owed += 1
                return

    def spend_backdoor(self):
        """Root Access is about to save 1 Health. Is it worth a Routine?"""
        if BACKDOOR_POLICY == "hoard":
            return False
        if BACKDOOR_POLICY == "last":
            return self.hp <= 1        # the Health loss would end the game
        return True

    def may_recycle(self, prog):
        """"I Don't Have Time for This": may this Program come back again?

        Spends one of the cap's uses when it says yes, so the caller must
        only ask when it is about to cycle the card.
        """
        if RECYCLE_LIMIT < 0:
            return True
        if RECYCLE_SCOPE == "game":
            if self.recycled >= RECYCLE_LIMIT:
                return False
            self.recycled += 1
            return True
        if prog.get("recycled", 0) >= RECYCLE_LIMIT:
            return False
        prog["recycled"] = prog.get("recycled", 0) + 1
        return True

    def retire(self, pid):
        """The card leaves the deck for good, shortening later cycles."""
        if pid is None:
            return
        self.programs[pid]["status"] = "removed"
        self.queue = [q for q in self.queue if q != pid]

    def reward(self, kind, pid=None):
        if kind == "hp":
            self.hp = min(6, self.hp + 1)
        elif kind == "rec":
            # "+1 REC; remove this Program - the bonus is permanent and the
            # card leaves the deck", which also shortens every later cycle.
            self.rec += 1
            self.retire(pid)
        elif kind == "str":
            self.str_ += 1
            self.retire(pid)
        elif kind == "recover":
            for _ in range(min(3, len(self.exhausted))):
                self.available.append(self.exhausted.pop())
        elif kind == "unheat":
            for p in self.programs:
                if p["status"] == "overheated":
                    p["status"] = "regulated"
                    break
        elif kind == "banish":
            # "Banish 1 Limitation from the game." The Limitation deck is
            # six cards reshuffled whenever it empties, so losing one makes
            # every later Program draw from five - which is why this is
            # worth taking even though it pays nothing today. The card to
            # banish is the one that costs this pool most: the Diversity
            # Protocol, which takes two different colours and so cannot be
            # paid in a colour you have spare, then the shortage of whatever
            # colour you hold most of.
            if len(self.lim_pool) > 1:
                def pain(c):
                    if c == "diversity":
                        return 3
                    if c == "red":
                        return 0        # one die, and the weakest loss
                    return 1 + min(2, self.available.count(c)) / 10.0
                worst = max(self.lim_pool, key=pain)
                self.lim_pool.remove(worst)
                while worst in self.lim_queue:
                    self.lim_queue.remove(worst)

    def install(self, prog, over=False):
        """Put a cleanly-run Program into a Build slot, if one takes it.

        ONE SLOT AND ONE COLOUR, chosen now from the Program's printed
        dots: two Assemblies both wanting Purple need two separate
        Programs, and the choice cannot be revisited. Returns True if it
        went somewhere.

        Since 2026-12-09 every design asks two DIFFERENT colours, so the
        doubled-colour case this used to name cannot arise; the matching
        below still handles it, because nothing here should depend on
        that and restore_big_fronts() brings it back.
        """
        if INSTALL_POLICY == "none" or not self.plan:
            return False
        colors = program_colors(prog["deck"], prog["pid"])
        if not colors:
            return False
        best = None
        for ix in self.plan:
            cells = self.slots[ix]
            if all(cells):
                continue
            want = build_slots(ix)
            for k, need in enumerate(want):
                if cells[k] is not None or need not in colors:
                    continue
                if INSTALL_POLICY == "scarce":
                    # How many Programs still in play could answer this
                    # slot: the fewest, the sooner it has to be taken.
                    rank = sum(1 for q in self.programs
                               if q["status"] in ("regulated", "overheated")
                               and need in program_colors(q["deck"], q["pid"]))
                else:
                    # "greedy": finish the nearest-to-done Assembly first,
                    # because three rounds is the whole game and a part-built
                    # Assembly is worth nothing at the end of it.
                    rank = sum(1 for c in cells if c is None)
                if best is None or rank < best[0]:
                    best = (rank, ix, k)
        if best is None:
            return False
        _, ix, k = best
        self.slots[ix][k] = prog["id"]
        self.slots_over[ix][k] = bool(over)
        if not KEEP_INSTALLED:
            prog["status"] = "installed"
        self.installed += 1
        return True

    def fits_plan(self, deck, pid):
        """Could a clean run of this Program take an open slot?

        The same match install() makes, asked BEFORE the dice are spent.
        See PUNT_MODE. True when there is no plan to judge against, so a
        missing plan never looks like a card worth punting.
        """
        if not self.plan:
            return True
        colors = program_colors(deck, pid)
        if not colors:
            return False
        for ix in self.plan:
            cells = self.slots[ix]
            if all(cells):
                continue
            for k, need in enumerate(build_slots(ix)):
                if cells[k] is None and need in colors:
                    return True
        return False

    def replan(self):
        """Re-aim at a trio the remaining Programs can still finish.

        A plan made at setup stops being a plan the moment the cards it
        needed are set aside, and a player would switch rather than keep
        running at a slot nothing left can fill. Assemblies already
        STARTED are kept where they can still be finished - the Programs
        in them are spent either way, and clearing one costs a Health.
        """
        if not self.plan:
            return
        live = [p for p in self.programs
                if p["status"] in ("regulated", "overheated", "returning")]
        cols = [set(program_colors(p["deck"], p["pid"])) for p in live]

        def finishable(ix):
            need = [c for c, cell in zip(build_slots(ix), self.slots[ix])
                    if cell is None]
            return _match(need, cols) if need else True

        if all(finishable(ix) for ix in self.plan):
            return
        started = [ix for ix in self.plan if any(self.slots[ix])]
        spare = [ix for ix in self.offer if ix not in started]
        best = None
        for a in range(len(spare)):
            for b in range(a + 1, len(spare) + 1):
                pick = started + spare[a:a + (3 - len(started))]
                if len(pick) != 3:
                    continue
                need = [c for ix in pick
                        for c, cell in zip(build_slots(ix), self.slots[ix])
                        if cell is None]
                if len(need) > len(live) or not _match(need, cols):
                    continue
                if best is None or len(need) < best[0]:
                    best = (len(need), list(pick))
                break
        if best:
            self.plan = best[1]

    def built(self):
        return [ix for ix in self.offer
                if self.slots[ix] and all(c is not None for c in self.slots[ix])]

    def _add_overheat(self):
        """One Overheat card into the finale deck; none left loses the game.

        See OVERHEAT_ON_FLIP and OVERHEAT_SUPPLY. The pile is visible on the
        table, so this is the one loss a player can see coming.
        """
        self.overheat_cards += 1
        if 0 <= OVERHEAT_SUPPLY < self.overheat_cards:
            self.oh_exhausted = True
            self.hp = 0

    def _finale_slots(self, pid):
        """One Assembly back as (capacity, required colour) slots."""
        caps = PROGRAM_TARGETS["Advanced"]["back"][pid]
        dots = PROGRAM_REQS["Advanced"][pid][:len(caps)]
        return list(zip(caps, dots))

    def _finale_allocate(self, pids, pool):
        """Place dice from `pool` into those Assemblies' slots, best first.

        Returns the colours placed. A dotted slot needs one die of its own
        colour before anything else may go in it; a colour the pool cannot
        cover leaves that slot UNFILLABLE, which AoS_REWORK.md asks for
        explicitly - "a disadvantage, not a dead game" - and which is what
        retires the required-colour shortfall that fails a whole stage in
        the shipped finale.
        """
        free = list(pool)
        placed = []
        _footed = 0
        slots = [sl for pid in pids for sl in self._finale_slots(pid)]
        room = []
        for cap, dot in slots:
            if dot:
                if getattr(self, "_fin_stat", None) is not None:
                    self._fin_stat["dots_asked"] += 1
                if dot in free:
                    free.remove(dot)
                    placed.append(dot)
                    room.append(cap - 1)
                elif (FINALE_EFFECT == "footing"
                      and _footed < FINALE_FOOT_SLOTS):
                    # Cross Broken Ground, reworked: ignore ONE required
                    # colour the pool cannot cover. 7% of dotted slots go
                    # unfillable and no card in the set answers that, which
                    # _finale_allocate's own docstring all but asks for.
                    _footed += 1
                    room.append(cap)
                    if getattr(self, "_fin_stat", None) is not None:
                        self._fin_stat["eff_used"] = 1
                        self._fin_stat["fired"] += 1
                else:
                    room.append(0)       # cannot cover the dot, cannot fill
                    if getattr(self, "_fin_stat", None) is not None:
                        self._fin_stat["dots_dead"] += 1
            else:
                room.append(cap)
        # Capacity binds, dice are not spent, so fill every remaining space
        # with the strongest dice left. Red counts here: it satisfies no dot
        # but it is the best die in the bag.
        spaces = sum(room)
        if spaces > 0 and free:
            placed += best_first(free)[:spaces]
        return placed

    def _finale_threatened(self, adv):
        """The reworked finale WITH threats. See FINALE_THREATS above.

        The turn order is AoS_REWORK.md's own, exactly: standing threats
        advance (and any that reach the fuse activate), a threat arrives,
        dice are allocated, rolled, and the successes are spent on the
        mission or on holding the line, then dice recover. Rapid Approach's
        "spends before threats advance" is written against this order and
        is why spending comes after the advance and not before it.

        WHO GETS THE DICE is FINALE_MISSION_FUND. Under "one" the mission
        takes one Assembly and the line takes the other two - different
        dice, so the allocation has one legal answer. Under "all" the
        player commits as many Assemblies as the mission is worth and the
        rest hold the line, so the same dice serve either purpose; that is
        the arm that tests whether the finale holds a decision.
        """
        missions = sum(len(PROGRAM_TARGETS["Advanced"]["back"][p]) for p in adv)
        if getattr(self, "_bench_hook", False):
            # Capture what reaches the finale, for the external
            # continuation-value benchmark. Inert: nothing sets
            # _bench_hook in this module or in any check.
            self._bench_entry = {
                "slots": [list(self._finale_slots(p)) for p in adv],
                "pool": list(self.available),
                "oh": self.overheat_cards,
                "missions": missions}
        if FINALE_DECK_LEFTOVERS:
            # See FINALE_DECK_LEFTOVERS: the deck is what construction did
            # not install, so the finale cannot be longer than that pile.
            spare = sum(1 for pr in self.programs
                        if pr["status"] not in ("installed", "removed",
                                                "aside"))
            missions = min(missions, spare)
        assert FINALE_NINTH in FINALE_NINTHS, FINALE_NINTH
        if (FINALE_NINTH == "cap" and FINALE_MISSION_DECK
                and missions > len(FINALE_MISSION_DECK)):
            # See FINALE_NINTH: the deck is the demand, so a trio that asks
            # for more than it holds faces the deck and no more. Applied
            # HERE and not at the pop, because the mission count decides the
            # length of the deck list and therefore of the finale itself.
            missions = min(missions, len(FINALE_MISSION_DECK))
        oh = self.overheat_cards
        if FINALE_EFFECT == "erase":
            oh = max(0, oh - 1)
        if FINALE_EFFECT == "purge":
            oh = 0                 # Erase the Audit Trail, reworked
        deck = [True] * missions + [False] * oh
        self.rng.shuffle(deck)
        # See FINALE_MISSION_TARGETS. Built AFTER the deck shuffle and only
        # when the dial is on, so the default path draws exactly the random
        # numbers it drew before.
        # See FINALE_TWIST: which of the dealt missions carry one.
        twist = None
        if FINALE_TWIST:
            twist = ([True] * FINALE_TWIST_SHARE
                     + [False] * (8 - FINALE_TWIST_SHARE))
            self.rng.shuffle(twist)
            twist = twist[:missions]
        # See FINALE_LINE_MODE and FINALE_SIGHT_SHARE.
        offers = None
        if FINALE_LINE_MODE == "foresee" and FINALE_SIGHT_SHARE < 8:
            offers = ([True] * FINALE_SIGHT_SHARE
                      + [False] * (8 - FINALE_SIGHT_SHARE))
            self.rng.shuffle(offers)
            offers = offers[:missions]
        sight = False
        relay = 0
        forgiven = 0
        tgts = None
        claus = None
        if FINALE_MISSION_DECK:
            # The deck proper: Target and clause travel together, so the
            # shuffle that decides the order decides both.
            pairs = list(FINALE_MISSION_DECK)
            for _t, _c in pairs:
                assert _c in FINALE_MISSION_CLAUSES, _c
            self.rng.shuffle(pairs)
            pairs = pairs[:missions]
            tgts = [t for t, _c in pairs]
            claus = [c for _t, c in pairs]
        elif FINALE_MISSION_TARGETS:
            tgts = list(FINALE_MISSION_TARGETS)
            self.rng.shuffle(tgts)
            tgts = tgts[:missions]
        pool = list(self.available)
        spent = []
        threats = []
        # See FINALE_THREAT_MODE "row": every threat is on the table from
        # the start. `span` is the marker FINALE_ROW_GAPS walks; it is
        # ignored in the proposal's own reading, where the tick is read off
        # the cards themselves.
        span = 0
        if FINALE_THREAT_MODE == "row":
            threats = [[0, 0] for _ in range(FINALE_ROW_N)]
            span = FINALE_ROW_N
        failed = 0
        raises = 0
        track = 0
        bank = 0
        self._eff_left = FINALE_EFFECT_USES or 0
        # "short" is the one that says whether the threats BIND: turns that
        # ended with a threat still standing which more successes would have
        # cleared. An earlier metric counted turns where clearing was
        # POSSIBLE, which measures opportunity and not constraint, and read
        # 89% on an arm where 0.23 threats a game got through.
        self._fin_stat = {"turns": 0, "acts": 0, "short": 0, "cleared": 0,
                          "dice_end": 0, "threats_end": 0, "arrived": 0,
                          "triaged": 0, "committed": 0, "track": 0,
                          "lost_track": 0, "eff_used": 0, "eff_turn": 0,
                          "bumped": 0, "starved": 0, "poolmin": 99,
                          "slots": 0, "oh": oh,
                          "missions": missions, "target_sum": 0,
                          "twisted": 0, "coupled": 0,
                          "sighted": 0, "relayed": 0,
                          "forgave": 0, "abandoned": 0,
                          "aband_t": 0, "aband_need": 0,
                          "fail_want": 0, "fail_luck": 0,
                          "spare_allow": 0,
                          "braced": 0, "brace_fund": 0, "dear_n": 0,
                          "ticks": 0, "refills": 0, "row_end": 0,
                          "fails": 0, "dots_dead": 0,
                          "dots_asked": 0, "fired": 0,
                          "c_cap1": 0, "c_floor2": 0, "c_blind": 0,
                          "c_nopurple": 0, "c_payload": 0, "c_nothreat": 0,
                          "standing": 0,
                          "c_noadvance": 0, "c_nochip": 0,
                          "c_costs2": 0, "c_either": 0, "c_either_t": 0,
                          "c_repair": 0,
                          "c_reroute": 0, "c_absorb": 0, "c_delay": 0}
        left_n = sum(1 for c in deck if c)
        for card in deck:
            if not card:
                raises += 1
                continue
            bump = min(raises, FINALE_MISSION_RAISE_CAP)
            if not tgts and FINALE_NINTH == "reshuffle" and FINALE_MISSION_DECK:
                # See FINALE_NINTH: the discard is shuffled back, so the
                # ninth mission is a real card again - a REPEAT, which is
                # what every deck that can run out does and the only answer
                # that needs nothing printed.
                more = list(FINALE_MISSION_DECK)
                self.rng.shuffle(more)
                tgts = [t for t, _c in more]
                claus = [c for _t, c in more]
            base = tgts.pop() if tgts else FINALE_MISSION_TARGET
            clause = claus.pop() if claus else None
            if clause == "delay":
                # "Set aside on reveal; resolved after the last mission."
                # It goes to the FRONT of the list, which is the far end of
                # pop(), and this turn faces whatever was next instead - so
                # the mission count is unchanged and the card really is the
                # last one standing. Its clause does not come back with it.
                if tgts:
                    tgts.insert(0, base)
                    claus.insert(0, None)
                    base = tgts.pop()
                    clause = claus.pop()
                    self._fin_stat["c_delay"] += 1
                else:
                    clause = None      # nothing left to swap with
            need = base + bump
            if clause == "repair" and FINALE_TRACK and track > 0:
                # "Move the payload back one step." Counted only when
                # there was a step to take back.
                track -= 1
                self._fin_stat["track"] = track
                self._fin_stat["c_repair"] += 1
            if clause == "either":
                # "Advance the payload one step, or exhaust two dice."
                # Pay with the dice unless the pool is thin; pay with the
                # track only when that will not end the game outright.
                self._fin_stat["c_either"] += 1
                step_fatal = FINALE_TRACK and track + 1 >= FINALE_TRACK
                if step_fatal or len(pool) > FINALE_EITHER_KEEP:
                    for _d in range(2):
                        if pool:
                            spent.append(pool.pop())
                elif FINALE_TRACK:
                    self._fin_stat["c_either_t"] += 1
                    track += 1
                    self._fin_stat["track"] = track
                    if track >= FINALE_TRACK:
                        self._fin_stat["lost_track"] = 1
                        return False
            if clause == "payload" and FINALE_TRACK:
                # Pays in the OTHER budget on the way in: the step lands
                # whatever the mission then does.
                track += 1
                self._fin_stat["c_payload"] += 1
                self._fin_stat["track"] = track
                if track >= FINALE_TRACK:
                    self._fin_stat["lost_track"] = 1
                    return False
            self._fin_stat["target_sum"] += base
            # Cross Broken Ground: a raise has to BE there for this to do
            # anything, so "first" and "smart" coincide - which is itself
            # worth reading, since it means the card has no timing to get
            # right even when it is capped.
            if self._eff_use("ground", any=bump > 0, worth=bump > 0):
                need = FINALE_MISSION_TARGET
            if bump:
                self._fin_stat["bumped"] += 1
            raises = 0
            # See _triage: the policy reads how much finale is left and how
            # far the payload has gone.
            self._fin_left = left_n
            self._fin_track = track
            tw = bool(twist.pop()) if twist else False
            if tw:
                self._fin_stat["twisted"] += 1
            left_n -= 1
            self._fin_stat["turns"] += 1
            # Carry a Moving Load, reworked: REPAIR the payload track.
            # Every other card PREVENTS; this one undoes progress already
            # made, so it can act on a turn when no threat is activating
            # and its value concentrates in the games that are actually
            # lost to the payload.
            if track > 0 and self._eff_use("repair", any=True,
                                           worth=track >= FINALE_TRACK - 1):
                track = max(0, track - FINALE_REPAIR_STEPS)
                self._fin_stat["track"] = track
            # STEPS 1 AND 2 ARE THE QUEUE'S. In FINALE_THREAT_MODE "row"
            # nothing advances and nothing arrives: the row is dealt at
            # setup and changes only when the line clears a card or a cycle
            # completes, so this whole block has no work to do.
            if FINALE_THREAT_MODE == "row":
                if threats:
                    self._fin_stat["standing"] += 1
            else:
                # 1. STANDING threats advance; the arrival below does not.
                # "standing" is the denominator Hard Shoulder is really drawn
                # against: a clause that holds standing threats can only act on
                # a turn that HAS one, and at these dials chipping clears them
                # often enough that many turns do not.
                if threats:
                    self._fin_stat["standing"] += 1
                if clause == "noadvance" and threats:
                    # "Hard Shoulder": standing threats do not advance this
                    # turn. Counted only when a threat was standing to hold,
                    # so the firing rate reads as "did something" and not as
                    # "was drawn" - the two differ here, which is the whole
                    # reason reroute was cut. A surge is advancement too, so
                    # it is held with the rest.
                    self._fin_stat["c_noadvance"] += 1
                else:
                    for t in threats:
                        t[0] += 1
                    if tw and FINALE_TWIST == "surge":
                        for t in threats:
                            t[0] += 1
                # Rapid Approach spends BEFORE threats advance, which against
                # this turn order is worth exactly one more turn on the fuse:
                # the output lands while the warning is still a warning.
                would = [t for t in threats if t[0] >= FINALE_THREAT_FUSE]
                lastlife = (not FINALE_TRACK) or track >= FINALE_TRACK - 1
                fuse = FINALE_THREAT_FUSE + (
                    1 if self._eff_use("rapid", any=bool(would),
                                       worth=bool(would) and lastlife) else 0)
                # The DELAY rewrite of the absorber: knock the most advanced
                # threat back a turn instead of eating its activation.
                if threats and self._eff_use("setback", any=bool(would),
                                             worth=bool(would) and lastlife):
                    k = threats.index(max(threats, key=lambda t: t[0]))
                    threats[k][0] = max(0, threats[k][0] - 1)
                    would = [t for t in threats if t[0] >= FINALE_THREAT_FUSE]
                acts = [t for t in threats if t[0] >= fuse]
                threats = [t for t in threats if t[0] < fuse]
                if acts and self._eff_use("stumble", any=True, worth=lastlife):
                    acts = acts[1:]          # absorbed on the second step
                for _ in acts:
                    self._fin_stat["acts"] += 1
                    for _d in range(FINALE_THREAT_BITE):
                        if pool:
                            spent.append(pool.pop())
                    if FINALE_THREAT_HP:
                        self.hp -= FINALE_THREAT_HP
                        if self.hp <= 0:
                            return False
                    if FINALE_TRACK:
                        if (clause == "absorb"
                                and failed < FINALE_ALLOWANCE):
                            # "Record a failure in place of a payload step."
                            failed += 1
                            self._fin_stat["fails"] += 1
                            self._fin_stat["c_absorb"] += 1
                            continue
                        track += 1
                        self._fin_stat["track"] = track
                        if track >= FINALE_TRACK:
                            self._fin_stat["lost_track"] = 1
                            return False
                # 2. A threat arrives.
                rate = FINALE_THREAT_RATE
                if clause == "nothreat":
                    rate = 0
                    self._fin_stat["c_nothreat"] += 1
                if self._eff_use("unobserved", any=rate > 0,
                                 worth=(len(threats) >= 2
                                        or (FINALE_TRACK
                                            and track >= FINALE_TRACK - 2))):
                    rate = max(0, rate - 1)
                threats += [[0, 0] for _ in range(rate)]
                self._fin_stat["arrived"] += rate
            # 3. Allocate.
            # Does the POOL bind, or does CAPACITY? Sustain Peak Output
            # recovers dice, so it can only be worth something on a turn
            # where the trio has more room than there are dice to fill it.
            cap_all = sum(c for p in adv for c, _d in self._finale_slots(p))
            self._fin_stat["slots"] += cap_all
            if len(pool) < cap_all:
                self._fin_stat["starved"] += 1
            if len(pool) < self._fin_stat["poolmin"]:
                self._fin_stat["poolmin"] = len(pool)
            # blind: the commitment is sized against what the player can
            # know, which on a face-down Target is the deck's mean.
            seen = need
            if clause == "blind" and tgts is not None:
                # Commit before the Target is revealed: the commitment can
                # only be sized against the deck's own mean.
                seen = (float(sum(t for t, _c in FINALE_MISSION_DECK))
                        / len(FINALE_MISSION_DECK)) + bump
                self._fin_stat["c_blind"] += 1
            fpool = pool
            if clause == "nopurple":
                # The strongest die in the pool, and the one four of the
                # nine backs want for a dot.
                fpool = [c for c in pool if c != "purple"]
                self._fin_stat["c_nopurple"] += 1
            if tw and FINALE_TWIST == "blind" and FINALE_MISSION_TARGETS:
                seen = (float(sum(FINALE_MISSION_TARGETS))
                        / len(FINALE_MISSION_TARGETS)) + bump
            blindmark = FINALE_COMMIT_ABSOLUTE
            if sight and FINALE_LINE_MODE == "foresee":
                # The line bought a look at this card. See
                # FINALE_SIGHT_GRAIN for how much of it the card sells.
                self._fin_stat["sighted"] += 1
                if FINALE_SIGHT_GRAIN == "full" or not FINALE_MISSION_TARGETS:
                    globals()["FINALE_COMMIT_ABSOLUTE"] = None
                else:
                    # "Hot or cold": the side of the deck's median, priced
                    # at that side's own mean.
                    _d = sorted(FINALE_MISSION_TARGETS)
                    _med = _d[len(_d) // 2]
                    _side = [x for x in _d if (x >= _med) == (base >= _med)]
                    globals()["FINALE_COMMIT_ABSOLUTE"] = (
                        float(sum(_side)) / len(_side) + bump
                        + policy_value(FINALE_COMMIT_MARGIN, self))
            mark = FINALE_COMMIT_MARGIN
            if tw and FINALE_TWIST_AWARE:
                globals()["FINALE_COMMIT_MARGIN"] = mark + FINALE_TWIST_AWARE
            funders, holders = self._finale_commit(adv, fpool, seen, threats,
                                                   failed, clause)
            if clause in ("cap1", "floor2"):
                self._fin_stat["c_" + clause] += 1
            globals()["FINALE_COMMIT_MARGIN"] = mark
            globals()["FINALE_COMMIT_ABSOLUTE"] = blindmark
            sight = False
            dice = self._finale_allocate(funders, fpool)
            rest = list(pool)
            for c in dice:
                if c in rest:
                    rest.remove(c)
            spare_dice = self._finale_allocate(holders, rest)
            # 4. Roll, and pay the mission.
            res = [roll(c, self.rng) for c in dice]
            got = sum(res) + FINALE_BONUS
            spare = sum(roll(c, self.rng) for c in spare_dice)
            if (tw and FINALE_TWIST == "signal"
                    and spare < FINALE_SIGNAL_BAR):
                # See FINALE_SIGNAL_BAR: the line underperformed, so the
                # mission loses output it would otherwise have had.
                got -= FINALE_SIGNAL_BITE
                self._fin_stat["coupled"] += 1
            if relay:
                # See FINALE_LINE_MODE "relay": the line's leftover output.
                got += relay
                self._fin_stat["relayed"] += relay
                relay = 0
            if FINALE_EFFECT == "fragile":
                got += bank               # banked between turns
                bank = 0
            if FINALE_EFFECT == "heading" and got < need:
                # Move successes between Assemblies AFTER the roll, and only
                # as many as the shortfall: the rest are worth more on the
                # line. Moving the whole surplus would measure a greedy
                # policy rather than the effect.
                move = min(spare, need - got)
                got += move
                spare -= move
            # Sustain Peak Output, reworked. There is nothing to recover
            # - the pool never loses more than one die of seventeen - so
            # it re-keys onto the one thing a finale turn reliably has:
            # a mission that just failed. "resustain" throws the whole
            # mission again and takes the new total; "reroll" keeps the
            # successes and throws only the dice that showed none, which
            # is what a card saying "re-roll any number" really grants.
            # The WEAKEST version of the failure lever: a mission short
            # by exactly one succeeds. Re-throwing the mission measured
            # +8.5, past the one-success yardstick, so the lever itself is
            # a difficulty dial; this asks whether its finest grain is a
            # card.
            if got == need - 1 and self._eff_use("nearmiss", any=True,
                                                 worth=True):
                got = need
            if got < need and self._eff_use("resustain", any=True,
                                            worth=True):
                res = [roll(c, self.rng) for c in dice]
                got = sum(res) + FINALE_BONUS
            elif got < need and self._eff_use("reroll", any=True,
                                              worth=True):
                res = [roll(c, self.rng) if v == 0 else v
                       for c, v in zip(dice, res)]
                got = sum(res) + FINALE_BONUS
            # And the STRONGEST: strike the failure from the record,
            # which is what "the ledger agrees with itself again" literally
            # describes. Smart holds it for the failure that would end the
            # game.
            if got < need and self._eff_use("strike", any=True,
                                            worth=failed >= FINALE_ALLOWANCE):
                got = need
            if got < need and FINALE_LINE_MODE == "forgive" and forgiven:
                # See FINALE_LINE_MODE "forgive": the line already paid for
                # this one.
                forgiven -= 1
                self._fin_stat["forgave"] += 1
                got = need
            if (got < need and clause == "reroute" and FINALE_TRACK
                    and track + 1 < FINALE_TRACK
                    and failed >= FINALE_ALLOWANCE):
                # "On failure, the payload may take the hit instead." The
                # finale's own fork, printed on a card: take the step only
                # when the failure would END the game and the step will not,
                # which is the whole point of holding two budgets.
                track += 1
                self._fin_stat["track"] = track
                self._fin_stat["c_reroute"] += 1
                got = need
            if got < need:
                failed += 1
                self._fin_stat["fails"] += 1
                if clause == "costs2":
                    # "A failure here costs two of your allowance." Only
                    # acts on a failure, which is why it sits on the
                    # deck's hardest Target: see the clause note above.
                    failed += 1
                    self._fin_stat["c_costs2"] += 1
                if not funders:
                    self._fin_stat["fail_want"] += 1
                else:
                    self._fin_stat["fail_luck"] += 1
                if tw and FINALE_TWIST == "lockdown":
                    # See FINALE_TWIST: the failure costs the line too.
                    spare = spare // 2
                    self._fin_stat["coupled"] += 1
                if failed > FINALE_ALLOWANCE:
                    return False
            elif FINALE_EFFECT == "fragile":
                bank = got - need
                if FINALE_BANK_CAP is not None:
                    bank = min(bank, FINALE_BANK_CAP)
            # 5-6. Hold the line, then recover.
            cleared_was = self._fin_stat["cleared"]
            if clause == "nochip" and spare > 0:
                # Counted only when there WAS spare to lose, so the rate
                # reads as did-something: a clause that eats the surplus
                # is worth nothing on a turn that had none, which is the
                # whole reason it is not on the Target-9 card.
                self._fin_stat["c_nochip"] += 1
            threats, spent, pool = self._finale_hold(
                threats,
                0 if ((tw and FINALE_TWIST == "nohold")
                      or clause == "nochip") else spare,
                spent, pool)
            if FINALE_THREAT_MODE == "row":
                threats, span, track, _lost = self._finale_row_end(
                    threats, span, track)
                if _lost:
                    return False
            got_clear = self._fin_stat["cleared"] - cleared_was
            if FINALE_LINE_MODE == "relay":
                relay = min(self._fin_spare_left, FINALE_RELAY_CAP)
            elif FINALE_LINE_MODE == "foresee" and got_clear:
                # See FINALE_SIGHT_COST: clears bank toward the next look,
                # and only a card that offers one pays out.
                self._fin_sight = getattr(self, "_fin_sight", 0) + got_clear
                if (self._fin_sight >= FINALE_SIGHT_COST
                        and (offers is None or (offers and offers.pop()))):
                    self._fin_sight -= FINALE_SIGHT_COST
                    sight = True
            elif FINALE_LINE_MODE == "forgive" and got_clear:
                self._fin_clears = getattr(self, "_fin_clears", 0) + got_clear
                while self._fin_clears >= FINALE_FORGIVE_N:
                    self._fin_clears -= FINALE_FORGIVE_N
                    forgiven += 1
            if FINALE_EFFECT == "sustain":
                for _r in range(2):
                    if spent:
                        pool.append(spent.pop())
        self._fin_stat["dice_end"] = len(pool)
        self._fin_stat["threats_end"] = len(threats)
        self.finale_failed = failed
        self.advanced_done = len(adv)
        return self.hp > 0 and failed <= FINALE_ALLOWANCE

    def _finale_row_end(self, threats, span, track):
        """End of a turn in FINALE_THREAT_MODE "row": flip, and maybe tick.

        Returns (threats, span, track, lost).

        THE FLIP HAPPENS IN BOTH READINGS and only the TICK differs. A
        flipped card is what _triage reads as urgency - t[0] >= FUSE - 1 is
        1, which is exactly "this card is flipped" - so the policy sees the
        row warming up either way, and FINALE_ROW_GAPS changes when the
        cycle ends and nothing else.
        """
        if not threats:
            # The row is clear. Under "done" that is the end of the threat
            # half, and the reward for the missions it cost.
            self._fin_stat["row_end"] = 1
            if FINALE_ROW_EMPTY == "refill":
                threats = [[0, 0] for _ in range(FINALE_ROW_N)]
                span = FINALE_ROW_N
                self._fin_stat["arrived"] += FINALE_ROW_N
                self._fin_stat["refills"] += 1
            return threats, span, track, False
        unflipped = [t for t in threats if not t[0]]
        if unflipped:
            unflipped[-1][0] = 1          # the RIGHTMOST one
        span -= 1
        if FINALE_ROW_GAPS:
            ticked = span <= 0
        else:
            # The proposal as written: every card still in the row is
            # flipped. A card the line removed is a turn of clock removed
            # with it, which is the whole of the objection to this reading.
            ticked = all(t[0] for t in threats)
        if not ticked:
            return threats, span, track, False
        self._fin_stat["ticks"] += 1
        for t in threats:
            t[0] = 0
        threats = threats + [[0, 0] for _ in range(FINALE_ROW_ADD)]
        self._fin_stat["arrived"] += FINALE_ROW_ADD
        span = len(threats)
        if FINALE_TRACK:
            track += 1
            self._fin_stat["track"] = track
            if track >= FINALE_TRACK:
                self._fin_stat["lost_track"] = 1
                return threats, span, track, True
        return threats, span, track, False

    def _eff_use(self, kind, any=False, worth=False):
        """Should FINALE_EFFECT fire now? See FINALE_EFFECT_USES above.

        `any` is whether the effect would do anything at all this turn;
        `worth` is whether this is the turn it saves the game. Under the
        once-a-turn basis both are ignored and it simply fires, which is
        what the prices in aosprice.txt were measured through.
        """
        if FINALE_EFFECT != kind:
            return False
        if FINALE_EFFECT_USES is None:
            self._fin_stat["fired"] += 1
            return True
        if self._eff_left <= 0 or not any:
            return False
        if FINALE_EFFECT_TIMING == "smart" and not worth:
            return False
        self._eff_left -= 1
        self._fin_stat["fired"] += 1
        self._fin_stat["eff_used"] = 1
        self._fin_stat["eff_turn"] = self._fin_stat["turns"]
        return True

    def _finale_commit(self, adv, pool, need, threats, failed, clause=None):
        """Split the three Assemblies into mission funders and line holders."""
        order = sorted(adv, key=lambda p: -len(self._finale_allocate([p], pool)))
        best = order[0]
        if FINALE_MISSION_FUND == "all":
            # THE SAME DICE SERVE EITHER PURPOSE. Commit the FEWEST
            # Assemblies whose expected successes clear the Target by
            # FINALE_COMMIT_MARGIN; whatever is left holds the line, so a
            # second Assembly on the mission is paid for out of the defense
            # and not out of nothing.
            # See FINALE_COMMIT_ABSOLUTE: policy A ignores the Target.
            want = (FINALE_COMMIT_ABSOLUTE if FINALE_COMMIT_ABSOLUTE
                    is not None else
                    need + policy_value(FINALE_COMMIT_MARGIN, self))
            if FINALE_COMMIT_BRACE and clause in FINALE_DEAR_CLAUSES:
                # See FINALE_COMMIT_BRACE. Applied to `want` however it was
                # reached, the blind policy A included: not reading the
                # TARGET and not reading the TEXT are different blindnesses,
                # and only the first is what FINALE_COMMIT_ABSOLUTE models.
                want += FINALE_COMMIT_BRACE
                self._fin_stat["braced"] += 1
            self._fin_clause = clause
            if FINALE_TRIAGE_MODE and self._triage(need, threats, failed):
                # See FINALE_TRIAGE_MODE: write this one off and put every
                # Assembly on the line. The mission fails by arithmetic -
                # nothing funds it - which is what spending the allowance
                # on purpose looks like.
                self._fin_stat["abandoned"] += 1
                self._fin_stat["aband_t"] += self._fin_stat["turns"]
                self._fin_stat["aband_need"] += need
                return [], list(adv)
            # A MISSION CARD MAY CLAMP THE COMMITMENT. This is the one
            # mechanic in the deck the resource table cannot price, because
            # it does not touch a resource - it forces a deviation from the
            # policy's own interior optimum, which at Target 6 commits
            # about 1.2 Assemblies. "cap1" pushes below it and hands two
            # Assemblies to the line; "floor2" pushes above it and strips
            # the line bare.
            lo, hi = 1, len(order)
            if clause == "cap1":
                hi = 1
            elif clause == "floor2":
                lo = min(2, len(order))
            funders = list(order[:hi])
            for k in range(lo, hi + 1):
                cand = order[:k]
                if sum(EV[c] for c in self._finale_allocate(cand, pool)) >= want:
                    funders = cand
                    break
            self._fin_stat["committed"] += len(funders)
            if clause in FINALE_DEAR_CLAUSES:
                # Counted whether or not the brace is on, so the two
                # commitments are comparable on the same arm.
                self._fin_stat["brace_fund"] += len(funders)
                self._fin_stat["dear_n"] += 1
            return funders, [p for p in adv if p not in funders]
        # TRIAGE: a threat at fuse-1 activates next turn whatever this
        # mission does, and an eroded pool makes every LATER mission worse.
        # So give the strong Assembly to the line and let this mission take
        # the dregs - a write-off spent on purpose, which is what the
        # allowance is a budget for. The trigger has to name every currency
        # an activation spends, or the policy cannot fire where it matters:
        # keyed on the pool alone it fired 0.1 times a game on the arms
        # where the bite is HEALTH, because nothing erodes there.
        urgent = any(t[0] >= FINALE_THREAT_FUSE - 1 for t in threats)
        lethal = FINALE_THREAT_HP and self.hp <= FINALE_THREAT_HP
        if (FINALE_THREAT_POLICY == "triage" and urgent
                and (lethal or len(pool) <= FINALE_TRIAGE_FLOOR)
                and failed < FINALE_ALLOWANCE):
            self._fin_stat["triaged"] += 1
            return [p for p in adv if p != best], [best]
        return [best], [p for p in adv if p != best]

    _fin_clause = None

    def _triage(self, need, threats, failed):
        """Is this mission worth attempting at all? See FINALE_TRIAGE_MODE."""
        if need <= FINALE_TRIAGE_BAR:
            return False
        if failed >= FINALE_ALLOWANCE:
            return False          # the next failure ends the game
        if FINALE_TRIAGE_MODE == "cost":
            return True
        if FINALE_TRIAGE_MODE == "card" and self._fin_clause in FINALE_DEAR_CLAUSES:
            # A write-off buys the line one mission's worth of dice and pays
            # for it out of the allowance. On a dear card it pays twice, so
            # the same purchase costs double - and the allowance is 2, so
            # abandoning here is very nearly abandoning the game.
            return False
        # "state": the failure has to be affordable AND the defence has to
        # be worth having THIS turn, or the write-off buys nothing.
        left = getattr(self, "_fin_left", 0)
        reserve = FINALE_TRIAGE_RESERVE if left > FINALE_TRIAGE_LATE else 0
        if FINALE_ALLOWANCE - (failed + 1) < reserve:
            return False
        urgent = any(t[0] >= FINALE_THREAT_FUSE - 1 for t in threats)
        pressed = getattr(self, "_fin_track", 0) >= FINALE_TRACK - 2
        return bool(urgent or pressed)

    def _finale_hold(self, threats, spare, spent, pool):
        """Spend the line's successes on threats, then recover dice."""
        if FINALE_THREAT_MODE == "row":
            # STRICTLY LEFT TO RIGHT, which is the rule that makes ONE
            # damage chit enough for the whole row: only the leftmost card
            # can ever be holding part of a clear. It also means the line
            # cannot pick its target - the card about to complete the cycle
            # is at the far end, and the output has to chew its way there.
            while threats and spare > 0:
                pay = min(spare, FINALE_THREAT_CLEAR - threats[0][1])
                threats[0][1] += pay
                spare -= pay
                if threats[0][1] >= FINALE_THREAT_CLEAR:
                    threats.pop(0)
                    self._fin_stat["cleared"] += 1
        elif FINALE_THREAT_CHIP:
            # Spend on the most advanced threat first and LEAVE THE DAMAGE
            # ON IT. Nothing is wasted, so any diverted output is worth
            # something - without this, a cold Assembly making 4 against a
            # threat costing 3 threw the fourth success away.
            while threats and spare > 0:
                k = threats.index(max(threats, key=lambda t: (t[0], t[1])))
                pay = min(spare, FINALE_THREAT_CLEAR - threats[k][1])
                threats[k][1] += pay
                spare -= pay
                if threats[k][1] >= FINALE_THREAT_CLEAR:
                    threats.pop(k)
                    self._fin_stat["cleared"] += 1
        else:
            while threats and spare >= FINALE_THREAT_CLEAR:
                spare -= FINALE_THREAT_CLEAR
                threats.remove(max(threats, key=lambda t: t[0]))
                self._fin_stat["cleared"] += 1
        # See FINALE_LINE_MODE: what the line rolled and could not spend.
        self._fin_spare_left = spare
        if threats:
            self._fin_stat["short"] += 1
        if FINALE_THREAT_RECOVERY < 0:
            pool = pool + spent
            spent = []
        else:
            for _r in range(FINALE_THREAT_RECOVERY):
                if spent:
                    pool.append(spent.pop())
        return threats, spent, pool

    def _finale_missions(self, adv):
        """THE REWORKED FINALE. See FINALE_MODE "missions" above.

        Returns True if the trio completed all but FINALE_ALLOWANCE of its
        missions with Health left.
        """
        assert FINALE_MISSION_FUND in FINALE_MISSION_FUNDS, FINALE_MISSION_FUND
        if FINALE_THREATS:
            return self._finale_threatened(adv)
        # The mission deck: one mission per ELEMENT across the three backs,
        # and the Overheat cards construction accrued shuffled through it.
        missions = sum(len(PROGRAM_TARGETS["Advanced"]["back"][p]) for p in adv)
        deck = [True] * missions + [False] * self.overheat_cards
        self.rng.shuffle(deck)
        pool = list(self.available)
        failed = 0
        raises = 0
        for card in deck:
            if not card:
                # "keep revealing until a mission appears"; the rise waits
                # on that mission and is capped when it arrives.
                raises += 1
                continue
            need = FINALE_MISSION_TARGET + min(raises, FINALE_MISSION_RAISE_CAP)
            raises = 0
            if FINALE_MISSION_FUND == "all":
                fund = list(adv)
            else:
                # One Assembly a mission, and the player picks the one that
                # can actually pay: capacity it can fill, dots included.
                fund = [max(adv, key=lambda p: len(
                    self._finale_allocate([p], pool)))]
            dice = self._finale_allocate(fund, pool)
            got = sum(roll(c, self.rng) for c in dice)
            if got < need:
                failed += 1
                if failed > FINALE_ALLOWANCE:
                    return False
            if not FINALE_DICE_RETURN:
                for c in dice:
                    if c in pool:
                        pool.remove(c)
        self.finale_failed = failed
        self.advanced_done = len(adv)
        return self.hp > 0 and failed <= FINALE_ALLOWANCE

    def play(self):
        guard = 0
        while self.hp > 0 and guard < 200:
            guard += 1
            # DO NOT RUN THE LAST PROGRAM IN THE DECK. One card left is
            # a card you have identified by elimination, so the cycle
            # ends there and it goes back in for the next one.
            if KEEP_LAST and not DECK_CLOCK and len(self.queue) == 1:
                self.queue = []
            if not self.queue:
                # A ROUND BOUNDARY IS WHERE AN ABANDONED ASSEMBLY'S
                # PROGRAMS COME BACK - that delay is the whole cost of
                # abandoning, and in round three it is total.
                for rid in self.returning:
                    if self.programs[rid]["status"] == "returning":
                        self.programs[rid]["status"] = "overheated"
                        if DECK_CLOCK:
                            # No boundary to wait for: the card is back in
                            # the deck the moment the deck asks for it.
                            self.queue.append(rid)
                self.returning = []
                self.replan()
                if DECK_CLOCK:
                    # THE DECK IS THE CLOCK. Nothing is rebuilt - a flipped
                    # Program was appended where it failed - so an empty
                    # queue is the deadline.
                    #   IT DOES NOT MEAN EVERY CARD HAS INSTALLED OR GONE,
                    # whatever this comment said until 2026-12-18. The queue
                    # empties after ONE PASS, and 6.3 to 6.8 Programs of the
                    # fourteen are still sitting there unresolved - measured
                    # in simulation/aosprereq.txt. That leftover pile is the
                    # whole reason "the Programs you did not install" is a
                    # candidate for the finale's deck.
                    if not self.queue:
                        break  # into Advanced Programming
                else:
                    active = [p for p in self.programs
                              if p["status"] not in ("aside", "removed",
                                                     "installed", "returning")]
                    if self.cycle < ROUNDS and active:
                        self.cycle += 1
                        self.negates_left = NEGATES_PER_CYCLE or -1
                        if self.tech in OPT_CYCLE_TECHS:
                            self._opt_long = False   # a new cycle, a new use
                        if self.tech in DBG_LONG_TECHS:
                            self._dbg_long = False
                        self.queue = [p["id"] for p in active]
                        self.rng.shuffle(self.queue)
                    else:
                        break  # into Advanced Programming
            pid = (self.queue.pop(self.rng.randrange(len(self.queue)))
                   if DRAW_RANDOM else self.queue.pop(0))
            prog = self.programs[pid]
            self.ran += 1
            if DECK_CLOCK and self.ran > self._pass_end:
                # See DECK_CLOCK: a pass through the deck is still a cycle
                # for everything that is priced per cycle.
                self._pass_end += self._deck_n
                self.cycle += 1
                self.negates_left = NEGATES_PER_CYCLE or -1
                if self.tech in OPT_CYCLE_TECHS:
                    self._opt_long = False
                if self.tech in DBG_LONG_TECHS:
                    self._dbg_long = False
            face = "back" if prog["status"] == "overheated" else "front"
            failed = self.run_program(prog["deck"], prog["pid"], face,
                                      slot=pid)
            # A CLEAN RUN IS ALSO AN INSTALL, and the install is how the
            # game is won: the Reward and the slot come off the same run.
            _bar = INSTALL_REQUIRES
            if INSTALL_BARS is not None:
                # See INSTALL_BARS: the Regulated face and the Overheated
                # face can ask for different things, and the whole design
                # is that the harder face asks for less.
                _bar = INSTALL_BARS[1] if face == "back" else INSTALL_BARS[0]
            _ok = (failed == 0 if _bar == "clean"
                   else failed <= 1 if _bar == "nocat"
                   else failed >= 0)
            # ON ITS OVERHEATED FACE if it RAN on that face, or if this run
            # failed an element and so flipped it - see slots_over.
            _over = face == "back" or failed >= 1
            if _ok and self.install(prog, _over):
                if len(self.built()) >= BUILD_TARGET:
                    break           # the last Assembly ends the rounds at once
                continue
            retry = False
            if failed < 0:
                # A declared abandon. Under RETRY_IMMEDIATE it buys nothing
                # either: the card heats up and comes back at once.
                if RETRY_IMMEDIATE:
                    prog["status"] = "overheated"
                    retry = True
                elif ABANDON_RETURNS and DECK_CLOCK:
                    # See ABANDON_RETURNS: declining buys tempo, so the card
                    # stays in the game and comes round again.
                    self.queue.append(pid)
                else:
                    prog["status"] = "aside"
            elif failed > 0:
                if failed >= CF_THRESHOLD and CF_SETS_ASIDE:
                    # Catastrophic: retired on the spot, Regulated or not.
                    prog["status"] = "aside"
                elif prog["status"] == "regulated":
                    prog["status"] = "overheated"
                    if OVERHEAT_ON_FLIP:
                        # See OVERHEAT_ON_FLIP: the flip is the overheat.
                        self._add_overheat()
                    if DECK_CLOCK:
                        # "place it back in the program deck" - at the
                        # bottom, so the rest of the deck is seen first.
                        self.queue.append(pid)
                    else:
                        retry = RETRY_IMMEDIATE
                elif (OVERHEAT_RETRY
                      and (OVERHEAT_RETRY_LIMIT < 0
                           or self._oh_retries.get(pid, 0)
                           < OVERHEAT_RETRY_LIMIT)):
                    # See OVERHEAT_RETRY. One failed element on the
                    # Overheated face costs an OVERHEAT CARD in the finale
                    # deck, and the Program goes back into the deck to be
                    # faced again. failed >= 2 never reaches here: it is
                    # the Catastrophic branch above, which retires the card
                    # and whose Health run_program has already charged.
                    self._add_overheat()
                    self._oh_retries[pid] = self._oh_retries.get(pid, 0) + 1
                    self.queue.append(pid)
                elif self.intf == "all_overheated" and self.may_recycle(prog):
                    # "cycle it to the bottom of its deck instead of setting
                    # it aside" - the Program comes back, RECYCLE_LIMIT times.
                    self.queue.append(pid)
                else:
                    prog["status"] = "aside"
            if retry and self.hp > 0:
                # Straight back at you, on the harder face, and this time it
                # has to be played. Fail it again and it is set aside, as a
                # second failure always has.
                again = self.run_program(prog["deck"], prog["pid"], "back",
                                         slot=pid, allow_dump=False)
                if again > 0:
                    prog["status"] = "aside"
        if self.hp <= 0:
            return False
        # THE DEADLINE. Three rounds to build three Assemblies, and
        # reaching the end of round three without them loses the game -
        # there is no finale to reach.
        done = self.built()
        if len(done) < BUILD_TARGET:
            return False
        # The three stages, in an order the player does not know and has
        # never seen the Targets of.
        adv = list(done[:BUILD_TARGET])
        self.rng.shuffle(adv)
        self._finale_cat = False
        # Advanced Programming is its own stretch, so it gets its own
        # allowance rather than inheriting whatever the third cycle left.
        self.negates_left = NEGATES_PER_CYCLE or -1
        if self.tech == "optimizer":
            # "...and once in Advanced Programming", which the card prints
            # precisely because the rulebook defines a cycle as a pass
            # through the Program deck and this is after the last one.
            # opt_cycle_strict is the bare "once per cycle" reading and gets
            # nothing here.
            self._opt_long = False
        if self.tech == "dbg_reroll_cycle":
            # The reroll variant that prints the Optimizer's cadence.
            # dbg_cycle_strict is the bare reading and gets nothing here.
            self._dbg_long = False
        # ONE PROGRAM IN THREE STAGES. Failed elements are counted across
        # all three together and nothing carries from one to the next:
        # there is no Overheated side to carry onto, so every stage is run
        # on its only face. The second failed element is a Catastrophic
        # Failure on that one Program and ends the game there - which also
        # retires the exhaust-2-misses save, since what it buys off is
        # Health and the second failure no longer costs Health.
        if FINALE_FULL_REFRESH:
            # Every exhausted die comes back before the Assemblies turn.
            self.available += self.exhausted
            self.exhausted = []
        if FINALE_MODE == "missions":
            return self._finale_missions(adv)
        if FINALE_MODE == "monster":
            assert FINALE_MODE in FINALE_MODES, FINALE_MODE
            assert FINALE_TARGETS in FINALE_TARGET_MODES, FINALE_TARGETS
            # ALL THREE BACKS AS ONE PROGRAM: one Limitation, one Strategy
            # pool, one allocation over every element. Order still comes
            # from the shuffle above, so the elements appear in the order
            # the stages would have.
            mt, md = [], []
            for pid in adv:
                base = PROGRAM_TARGETS["Advanced"]["front"][pid]
                mt += list(base)      # run_program applies the shift
                md += list(PROGRAM_REQS["Advanced"][pid][:len(base)])
            self._adv_override = (mt, md)
            failed = self.run_program("Advanced", adv[0], "front")
            if failed < 0:
                failed = len(mt)
            self._adv_override = None
            self.finale_failed += failed
            self.advanced_done += 1
            if (FINALE_CAT_COSTS_HP and not self._finale_cat
                    and self.finale_failed >= 2):
                self._finale_cat = True
                if not self._cat_charged:
                    self.hp -= 1
            if self.hp <= 0 or (FINALE_ALLOWED is not None
                                and self.finale_failed > FINALE_ALLOWED):
                return False
            return True
        for _k, pid in enumerate(adv):
            if self.hp <= 0:
                return False
            if FINALE_FORESIGHT:
                # Every part is face up, so the colours the LATER parts
                # demand are not available to this one.
                import collections as _c
                self._finale_reserve = _c.Counter(
                    col for _p in adv[_k + 1:]
                    for col in PROGRAM_REQS["Advanced"][_p][
                        :len(PROGRAM_TARGETS["Advanced"]["front"][_p])]
                    if col)
            failed = self.run_program("Advanced", pid, "front")
            if failed < 0:
                failed = len(PROGRAM_TARGETS["Advanced"]["front"][pid])
            self._finale_reserve = None
            self.finale_failed += failed
            self.advanced_done += 1
            # THE THREE STAGES ARE ONE PROGRAM, so the second failed
            # element ANYWHERE in the finale is that Program's
            # Catastrophic Failure and costs 1 Health - once, and not
            # once a stage. It cost nothing until 2026-12-09 because
            # FINALE_ALLOWED was 1 and the game ended on that element
            # before any Health could be charged; with two forgiven, a
            # free second failure would be the whole of what the second
            # forgiveness bought, and the rulebook has always said the
            # three stages are one Program.
            #   run_program() has ALREADY charged it when both failures
            # landed in the same stage (`if failed >= 2`), and that is
            # also the only case the exhaust-2-misses save can reach:
            # between stages the dice go back, so there are no misses
            # left showing on the earlier stage's failed element.
            if (FINALE_CAT_COSTS_HP and not self._finale_cat
                    and self.finale_failed >= 2):
                self._finale_cat = True
                if not self._cat_charged:
                    self.hp -= 1
                    if self.hp <= 0:
                        return False
            if self.finale_failed > FINALE_ALLOWED:
                return False
        return self.hp > 0 and self.finale_failed <= FINALE_ALLOWED


def run(deck="Standard", games=20000, seed=20, tier="none", tech=None):
    """`deck` names a difficulty level, or one of the three decks to run whole."""
    rng = random.Random(seed)
    composition = LEVELS.get(deck)
    source = deck if composition is None else "Specialized"
    wins = 0
    for _ in range(games):
        if Game(source, rng, tier, composition=composition, tech=tech).play():
            wins += 1
    return wins / float(games)


if __name__ == "__main__":
    print("%-14s %8s %8s %8s %8s" % ("deck", "none", "I", "II", "III"))
    for d in DECKS:
        row = ["%7.1f%%" % (100 * run(d, 4000, tier=t))
               for t in ("none", "I", "II", "III")]
        print("%-14s %s" % (d, " ".join(row)))
