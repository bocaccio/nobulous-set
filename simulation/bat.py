"""RETIRED: the PRINTED Build-a-Tyrant - Splice Phase, then the Tyrant
Battle. Kept, not current.

BAT'S MODEL OF RECORD IS simulation/batrev.py as of 2026-11-20, when
rules/bat.html adopted the scavenged-Tyrant design: the Rats strip an
abandoned Tyrant for parts, every Experiment grafts one and lets the old
Tyrant reclaim the other, the Experiment deck is the clock, and the
battle is bounded by the difficulty's rounds. None of that is modelled
here, and NO FIGURE IN THIS FILE DESCRIBES THE GAME ANY MORE. The
printed ladder it was calibrated to - 60/52/39/27 - is the old game's.

It stays in the tree for two reasons, both load-bearing:
  * ITS CARD TABLES ARE THE TRANSCRIPTION. batrev.py imports
    EXPERIMENT_TARGETS, UPGRADE_VALUES, SPECIMEN_NAMES and the rest from
    here, and check_app_sync.py holds those tables against
    generator/build_bat.py. Moving them would buy nothing and risk the
    one thing in this file that is still true.
  * A DOZEN PRICING SCRIPTS EXERCISE IT - price_borrow, price_buff,
    price_red, price_split_values and the rest - and they are the record
    of how the printed game was tuned. They are history, not guidance.

So: read it for card data, cite it for the printed game's history, and
do not quote its win rates as BAT's. check_app_sync.py binds
rules/bat.html to batrev.py now, and holds this retirement as an
invariant so it cannot quietly become the model of record again.

Rules source for the printed game it models: the pre-2026-11-20
rules/bat.html, plus the card data in generator/build_bat.py.

Verified against rules/bat.html and the core 20-Strong_Rulebook.pdf.

Only 17 dice exist in the physical box and the Rats own 16 of them, so the
Tyrant's six - 2 Purple, 2 Blue, 1 Green, 1 Yellow - MUST be taken out of
the Rats' own supply. There is no separate Tyrant pool and there cannot be
one; a Tyrant bringing its own six would need 23 dice to exist. The dice tax
this imposes on the Rats is not a design option, it is the component count,
and rules/bat.html states it directly in the setup step.

Modeled as printed:
  * Value is printed and never weakens - damage marked on a Splice does not
    reduce the dice the Tyrant draws
  * the Tyrant draws dice equal to the highest Value among Splices it still
    holds, minimum 2, maximum 6
  * the track is Buff HP, then the five Splices in RANDOM order, then the
    Health dial; damage chews left to right, and the leftmost surviving
    Splice supplies its effect until it is destroyed and the next takes over
  * the damage asymmetry, which is what makes the battle work: the RATS'
    damage carries over freely along the Tyrant's track (Buff HP, then the
    five Splices left to right, then Health), while a TYRANT attack destroys
    at most ONE of a Rat's Upgrades and carries over nothing - if it cannot
    meet any held Upgrade's Value the Rat keeps it, and either way nothing
    reaches Health unless the Rat holds no Upgrades at all.
    rules/bat.html HAS SAID THIS CORRECTLY since well before 2026-11-06 -
    "At most one Upgrade is lost and nothing carries over. Only a Rat with
    no untapped Upgrade takes the damage to its Health" - and this note
    claimed otherwise for as long as it took someone to read the two side by
    side. The rulebook was corrected and the comment was not.
  * a Rat may tap ONE Upgrade per attack instead of committing Red - it is
    never obliged to - and by default a tapped Upgrade cannot soak the
    Tyrant's reply; it untaps at the start of the next round
  * commit up to 6, reroll each miss once (STR 2), recover REC + 2
  * Lab Rat abilities are silent during the battle
  * Red belongs to one Rat at a time. Only the active Rat may commit it, and
    only if it is holding it; after use it is set aside and placed on a
    NON-active Rat next turn, so it is available every other turn at best
  * borrowing: one non-Red die from another Rat, the colors allowed
    narrowing as the borrower's Upgrade count rises, then rolled by itself
    afterwards - a miss banishes it from the game permanently, which
    permanently shrinks the shared battle pool
  * Splicing Machine Malfunction tops the Tyrant up from unused Upgrades;
    running out of Upgrades reshuffles the discard instead

The printed tap effects ARE implemented, but behind `card_effects=True`, which
is OFF by default while every caller in this package passes True. That switch
turns on the leftmost Splice firing free on every Tyrant attack, and the Rats
tapping one Upgrade per attack. At Standard with no tier module, 20,000 games,
after the policy retune: effects off 50.8%, on 53.2%, on with tapped_defends
61.5%.

These used to read 71.4% / 40.1% / 58.9%, a 31-point spread with off above a
published ~63% and on far below it. That spread came from a model charging
the adopted +1 on every Experiment Target twice and leaking Upgrade cards out
of a deck the rules make inexhaustible. With both fixed the three settings sit
within 13 points and all three undershoot ~63%, so the question is no longer
which switch is right; see README.md.

Design variants, all switchable, for testing rule changes:
  dice_rule        "six" (current) or "highest_upgrade" - the attacking Rat
                   commits dice up to its best Upgrade's Value, minimum 2
  tapped_defends   whether a tapped Upgrade still soaks the Tyrant's reply
  tap_bonus        "none", "mobility_senses", "all", or "free" - ways to make
                   the weak tap effects worth using
  attacker_policy  "healthiest" or "best_roller" - who leads the attack

The 7 Tyrant Attack cards ARE implemented, behind `attack_cards=True`. Two
carry deliberate changes agreed in testing, so they no longer match the text
in generator/build_bat.py:
  * Terrifying Roar exhausts 1 die, not 2 - at 2 it ended 86% of games by
    itself against a pool that starts at only 8.6 dice
  * Adaptive Strike now hits the next Lab Rat clockwise (wrapping) instead of
    bypassing an Upgrade, which was killing its target 87% of the time
Crushing Blow is left as printed: it is meant to be the worst card.

Nineteen of the 20 Experiment effects ARE implemented - see
EXPERIMENT_EFFECT below, and UNMODELLED_EXP for the one that is not. This
line said "the 20 Experiment effects are not implemented" until 2026-11-06,
by which time the table under it had been filled in for weeks. coverage.py
now derives that count from the live module on every run, which is the only
way a claim like this stays true.
"""
import random

from dice import COLORS, EV, EV_REROLL, policy_value, roll

RAT_HP = [1, 1, 2, 2]
RAT_REC = [2, 2, 1, 1]
STR_PHASES = 2

# Upgrade Values and categories in deck order, from build_bat.py UPGRADES.
UPGRADE_VALUES = [2, 3, 3, 3, 2, 3, 3, 3, 3, 3, 3, 4, 3, 3, 3, 4]
UPGRADE_CATS = ["Power", "Power", "Power", "Power",
                "Mobility", "Mobility", "Mobility", "Mobility",
                "Defense", "Defense", "Defense", "Defense",
                "Senses", "Senses", "Senses", "Senses"]
UPGRADE_NAMES = ["Serrated Claws", "Reinforced Jaw", "Capacitor Muscles",
                 "Piercing Horn", "Spring-Loaded Legs", "Prehensile Tail",
                 "Tripwire Tendons", "Evasive Reflexes", "Thickened Hide",
                 "Layered Carapace", "Chromatic Plating", "Reactive Shell",
                 "Acute Hearing", "Predatory Focus", "Rapid Metabolism",
                 "Neural Overclock"]
SPECIMEN_NAMES = ["Titanium-Toothed Mole", "Voltaic Mantis", "Blink Hare",
                  "Ghost Gecko", "Ironback Beetle", "Prismatic Tortoise",
                  "Echo Bat", "Regenerator Newt"]
MOD_NAMES = ["Extra Limbs", "Secondary Brain", "Adrenal Gland",
             "Bone Plating", "Redundant Organs", "Hypermetabolism"]

SPECIMEN_VALUE = 4
SPECIMEN_CATS = ["Power", "Power", "Mobility", "Mobility",
                 "Defense", "Defense", "Senses", "Senses"]

# Printed Targets of the 20 Experiments.
# The printed effect on each Experiment, by deck index. Thirteen of the
# nineteen of the twenty are mechanical and modelled; the one that is not is
# listed in UNMODELLED_EXP so the omission is visible in the code.
#
# DIAGNOSTIC TRIAL IS INFORMATION, and re-checked on 2026-11-06 it is still
# not modellable here. "If you commit a Blue die to this Experiment, you may
# look at the next Experiment and RETURN IT TO THE TOP of the deck" - so it
# cannot reorder anything, and the only thing knowing the next Target could
# change is how much to hold back now. This policy already commits the
# MINIMUM expected to reach the Target, adding Red and then a borrow only
# when short, so there is nothing to hold back and nothing for the
# information to buy. It is the same class as AoS's Packet Sniffer: a
# printed reward that pays in knowledge, in a model with no decision that
# knowledge would change.
EXPERIMENT_EFFECT = {
    0: "flip_side",        # Baseline Calibration
    1: "need_yellow",      # Fine Motor Trial: else +1 Target
    2: "extra_upgrade",    # Structural Stress Trial
    3: "rereveal",         # Contaminated Tissue
    4: "burn_two",         # Performance Trial
    5: "need_purple",      # Load-Bearing Trial: else discard and redraw
    7: "need_green",       # Rapid Response Trial: else lose the better Upgrade
    8: "three_colors",     # Full-Spectrum Trial
    9: "max_two",          # Workspace Efficiency Study
    10: "no_red",          # Restricted Materials Trial
    11: "no_borrow",       # Independent Performance Trial
    12: "no_phase_two",    # Resource Depletion Study
    13: "reroll_pb",       # Reliability Trial
    14: "exclude_die",     # Reagent Exclusion Trial
    15: "containment",     # Containment Failure, optional
    16: "str_one",         # Endurance Trial
    17: "retrofit",        # Field Retrofit Trial, optional, on success
    18: "methodology",     # Methodological Optimization, optional
    19: "tyrant_minus_2",  # Degraded Tissue Study, on success
}
UNMODELLED_EXP = {
    6: "Diagnostic Trial - committing Blue buys a look at the next "
       "Experiment, and the policy has no lookahead to spend it on",
}

# Read straight off the cards in generator/build_bat.py, which is the
# authoritative text. The model used to keep a base table of its own and add
# TARGET_DELTA = 1 to it; when that rise was adopted and printed onto the
# cards, seven Experiments ended up charged for it twice.
# FLATTENED 2026-12-14 and widened back a step the same day (R54):
# two 2s, eight 3s, eight 4s, two 5s, in card order. Mean 3.5 either way.
# build_bat.py carries why; R53 in batrev.py carries the figures.
# Written out rather than [3] * 10 + [4] * 10 so check_app_sync's
# py_tables can read it: its _ev handles Add and not Mult, and a
# table it cannot parse is a table it silently stops comparing.
EXPERIMENT_TARGETS = [2, 2, 3, 3, 3, 3, 3, 3, 3, 3,
                      4, 4, 4, 4, 4, 4, 4, 4, 5, 5]

# difficulty -> (Specimens shuffled into the Upgrade deck, Buff HP)
# (Specimens shuffled into the Upgrade deck, the Tyrant's starting Buff HP).
# Re-tuned once the eight Rat side abilities were modelled, which moved the
# whole ladder up by roughly 13 points. The dial is exhausted at Nobulous:
# there are only 8 Specimen cards; the Buff HP track was extended to 15
# spaces so the bottom two rungs could separate.
# (Specimens shuffled into the Upgrade deck, the Tyrant's CORE Health, its
# BUFF HP).
#
# THE TYRANT IS A WALL, FIVE SPLICES AND A CORE - three things, and the
# third number is the first of them. Jon's framing, 2026-11-12: the two
# health quantities are independent stats rather than one total that gets
# divided, and damage has to get past the Buff HP AND every Splice before
# the core can be touched at all. The card and rules/bat.html say the same.
#
# SOMEONE PICKED THE NUMBERS, 2026-11-18. The line above used to say the
# layer was 0 at every rung "until someone picks the numbers", which was
# honest about the mechanism and left the rulebook printing a column of
# four zeros - a table that reads as one nobody filled in, and a card that
# did nothing in any game anyone played. Jon's call.
#
# THE CORE CAME DOWN TO PAY FOR IT, because a point of Buff HP is worth two
# to three of core: the five Splices keep their full Values, and the dice
# those Values draw, for the whole time the wall stands. The pairs were
# chosen off a core x Buff HP grid and then confirmed at 20,000 games a
# rung - simulation/price_buff_ladder.py, which prints both - and the
# ladder's win rates did not move:
#
#   Easy      9/0  60.7%  ->   8/1  59.8%
#   Standard 10/0  52.0%  ->   9/1  51.6%   inside the 49-54% band
#   Hard     12/0  38.6%  ->   9/2  39.2%
#   Nobulous 14/0  26.0%  ->  11/2  27.5%
#
# WHY NOT A STEEPER COLUMN. 1/2/3/4 was asked for and cannot be paid for:
# holding the rates at Buff HP 3 wants a Hard core near 7 and a Nobulous
# core near 9, so the core column stops laddering - Easy would print a
# HIGHER core than Standard. Buff HP is simply too expensive per point for
# the core to absorb more than two of it. A steeper column means a harder
# set, which is a re-pitch and not a tuning.
DIFFICULTY = {
    "Easy": (5, 8, 1),
    "Standard": (6, 9, 1),
    "Hard": (7, 9, 2),
    "Nobulous": (8, 11, 2),
}

# What a point of outer layer costs the Rats, measured on 2026-11-12 at 3000
# games a cell with every other dial at its shipping value. Run
# simulation/price_buff.py to reproduce it; quoted here because the four
# numbers above cannot be chosen responsibly without it.
#
# A point of LAYER is worth much more than a point of CORE, which is the
# whole reason the layer exists: while it stands, the five Splices shelter
# behind it at full strength, so the Tyrant keeps its largest Splice Value
# and the dice that Value draws for the entire time you spend stripping it.
BUFF_PRICE = {}

# Set False to reproduce a figure measured before the layer existed even with
# a non-zero layer in DIFFICULTY above.
BUFF_LAYER = True

# RED COSTS A REC SLOT. Jon's proposal, 2026-11-18, aimed at a Splice Phase
# that applies no pressure: "exhausting the red die - if you use REC to get
# it back, you have to apply it to a rat during the next turn (not the
# active rat). In other words, it uses up one REC slot."
#
# The second half is already the printed rule - rules/bat.html, "After Red
# is used it is set aside rather than exhausted", and it goes to a
# non-active Rat on the next turn - so the dial is the FIRST half: the
# active Rat recovers one die fewer on a turn it commits Red.
#
# THREE READINGS, because the first one implemented was a penalty with no
# choice in it: it charged the slot and handed Red back anyway. Jon's words
# are "if they choose to do so", so the slot has to BUY something that does
# not otherwise come.
#
#   False      the printed game: Red is set aside and returns free
#   "always"   Red returns every turn, at the cost of one REC slot
#   "afford"   Red is EXHAUSTED when used and stays down until a Rat with a
#              slot to spare - recovery of 2 or more - spends one on it. A
#              REC 1 Rat may still pay, and then recovers nothing of its own.
#
# OFF IS THE PRINTED GAME, so every published figure stands with this here.
# Red is committed in 49% of Experiments and is free today, which is what
# makes it the phase's most reliable crutch - simulation/price_red.py has
# what charging for it costs.
RED_COSTS_REC = False
# WHO MAY PAY, AND WHAT IT COSTS, under "afford". These two decide the SIGN
# of the whole rule - simulation/price_red.py has the measurement. Jon's words
# are "a rat with REC 1 could only recover red, if they choose to do so", so
# FLOOR 1 is the faithful reading: every Rat may pay. A floor of 3 is
# unreachable - RAT_REC is [2, 2, 1, 1] - and is how "Red never comes back
# at all" gets measured.
RED_AFFORD_FLOOR = 1
RED_AFFORD_COST = 1

# THROW IN THE TOWEL. Jon, 2026-11-18, on how the Splice Phase is actually
# played: "later in the splice phase this creates some tension because you
# can't really borrow dice, but at that point you just throw in the towel
# and grant splices to the tyrants because you already have upgrades for
# the rats."
#
# THE MODEL HAS NO CONCEDE POLICY - splice_turn always commits and always
# resolves - so no figure in this package describes that player. This dial
# is the OTHER extreme, conceding every Experiment from the first, which
# brackets the real line between it and the shipping policy. If conceding
# everything wins MORE than playing, the phase is negative-sum for the Rats
# and no amount of in-phase pressure can fix it: see simulation/price_red.py
# for the measurement that raised the question.
#
# OFF IS THE PRINTED GAME.
PHASE_CONCEDE = False

TYRANT_NEED = [("purple", 2), ("blue", 2), ("green", 1), ("yellow", 1)]

# Borrowing: "The active Rat may borrow one available non-Red die from another
# Rat. The more Upgrades the borrower already holds, the worse the die it is
# allowed to take." After the Experiment resolves the borrowed die is rolled by
# itself; on a miss it is BANISHED - removed from the game permanently - and on
# a hit it returns to its owner exhausted. The printed banish risks (17/33/50/
# 67%) are exactly the miss chances of the best die each row allows.
# The 7 Tyrant Attack cards, revealed one per Tyrant attack and discarded;
# reshuffle the discard when the deck runs out. Text from build_bat.py ATTACKS.
OVERWHELMING_MASS = 0   # +3 damage
ADAPTIVE_STRIKE = 1     # hits the next Lab Rat clockwise, wrapping
PREDATORY_INSTINCT = 2  # hits the Rat with the greatest total Upgrade Value
SPLICED_REFLEXES = 3    # +1 damage per Splice the Tyrant still holds
TERRIFYING_ROAR = 4     # no damage; exhausts dice from the shared pool
TERRIFYING_ROAR_DICE = 1  # printed 2; see the note in resolve_attack
CRUSHING_BLOW = 5       # 1 damage straight to Health, unabsorbable
UNSTABLE_GROWTH = 6     # if the target survives, attack again with 2 dice
ATTACK_COUNT = 7
# Proposed color dot on each Attack card, in the order above. The most
# recently revealed card sets the color for Buff HP and the Tyrant's Health,
# which have none of their own. No Red: Red is never wild.
ATTACK_COLORS = ["green", "blue", "yellow", "green", "yellow", "green", "yellow"]
# NOTHING IS FLIPPED AT SETUP, so the Rats' FIRST attack has no commit color
# at all - there is no card on the Attack discard to read one off. Jon,
# 2026-11-17: a face-up card at setup shows the table one of the seven bad
# things waiting for it, and the price of hiding it is that the first attack
# goes unrestricted.
#
# THE DECK WAS NEVER SHORT HERE. This model has always rebuilt attack_deck as
# all 7, so the flip it described never removed a card - which means this dial
# changes the first round's color restriction and nothing else, and the
# measured difference is the whole cost of the change.
#
# WHAT IT COSTS, 20000 games a cell, tier none, price_first_attack.py:
# Easy 62.7 -> 60.7, Standard 52.7 -> 52.0, Hard 38.5 -> 38.6, Nobulous
# 26.2 -> 26.0. Only Easy moves further than the noise, and it moves the way
# a relaxed restriction should not: the color rule was buying the Rats an
# extra die on the opening blow through its own "two dice of one other color"
# fallback, and that was worth more than the constraint cost them. Standard
# stays inside the 49-54% band CARD_MANIFEST rev 28 pegged it into, which is
# what made the change affordable.
#
# False restores the behaviour every figure published before 2026-11-17 was
# measured through: a random color in force from the first attack onward.
#
# AND THAT IS THE PRINTED RULE AGAIN SINCE 2026-12-16. Jon's revision of
# rules/bat.html has setup REVEAL an Attack card - "but do not apply the
# effect (the card is there for the Commit Color)" - so the discard no
# longer starts empty and the first attack honours a colour like every
# other. The three clauses this dial was paired with are gone from the
# book with it.
#   SO THE DEFAULT FLIPPED AND THE MEASUREMENT ABOVE IS THE PRICE, read
# right to left: restricting the first attack is worth +2.0 / +0.7 / -0.1
# / +0.2, and only Easy clears the noise. It is a small BUFF rather than
# the nerf it reads as, for the reason given above - the colour rule's own
# "two dice of one other color" fallback hands the Rats an extra die on
# the opening blow, and that is worth more than the constraint costs.
#   THE LIVE MODEL NEVER NEEDED THE DIAL. batrev.py seeds attack_color
# from the top Attack card in startBattle and has no free-first-attack
# path at all, so every batrev figure in this repository - the whole
# shipped ladder - was ALREADY measured through the revised rule. This
# module is retired; the flip keeps it honest about what the book says
# rather than changing anything that is published.
FIRST_ATTACK_FREE = False

# Mass, Reflexes and Crushing Blow are Green; Predatory Instinct, Roar and
# Unstable Growth are Yellow; Adaptive Strike is the lone Blue.

# KEYED BY ROW, NOT BY GRAFT COUNT. batrev.borrow_row() banded two grafts
# to a row on 2026-11-26, so row 0 is 0-1 grafts, row 1 is 2-3, row 2 is 4-5
# and row 3 is 6 or more.
#
# CUT TO TWO STEPS ON 2026-12-14, from one colour lost per row. The rows
# were a fixed schedule and not a restriction: the Prototyrant takes a graft
# on a FAILED Experiment as well as a successful one, so the count rises by
# exactly 1 each turn - measured 0.00, 1.00 ... 7.00 with no variance over
# 3000 games - and "Grafts held" was therefore only ever the Experiment
# number. From Experiment 5 the old rows allowed Green or Yellow alone, and
# those are exactly the colours nobody has available, because recovery takes
# the strong ones back first: a lendable die of an allowed colour existed 6
# to 17 per cent of the time there. Borrowing was dead for the back half of
# every lab, which is where the Rats most want it.
#
# The duplication is deliberate: the row is the lookup, and the book prints
# the same thing as two bands, 0-3 and 4 or more. See R53 in batrev.py.
# THREE TIERS SINCE 2026-12-16, which is what rules/bat.html prints: 0-3
# grafts any colour, 4 or 5 no Purple, 6 OR MORE Green or Yellow. Rows 0
# and 1 are the first band, row 2 the second, row 3 the third - the
# lookup already bands 6+ into row 3, so the third tier is colours in a
# row the model was reading anyway. batrev.BORROW_TIERS = "two" restores
# row 3 to Blue, Green or Yellow, which every BAT figure published before
# that date was measured through; it is worth about 1.3 points.
BORROWABLE = {
    0: ["purple", "blue", "green", "yellow"],
    1: ["purple", "blue", "green", "yellow"],
    2: ["blue", "green", "yellow"],
    3: ["green", "yellow"],
}


# WHICH NUMBER PICKS THE ROW. The printed rule reads off the borrower's own
# Upgrade count, so success makes borrowing worse and being behind makes it
# better - a rubber band that cancels pressure applied anywhere else in the
# phase. simulation/price_borrow.py measures what each reading is worth.
#
#   "upgrades"  THE PRINTED GAME: len(borrower's Upgrades), capped at row 3
#   "flat"      row 0 always - the table switched off, no feedback at all
#   "worst"     row 3 always - Yellow or nothing, constant, no feedback
#   "borrows"   how many dice this Rat has already borrowed this phase, so
#               the cost accumulates with USE rather than with success
#   "splices"   len(self.splices) - a phase clock that tightens on every Rat
#               at once as the Tyrant fills up, 0..4 over a phase
#
# OFF IS THE PRINTED GAME, so every published figure stands with "upgrades".
BORROW_RULE = "upgrades"

# HOW THE MODEL BORROWS, which is a POLICY and not a rule - the printed rules
# say what you MAY borrow, never what you SHOULD. Every "restricting borrowing
# makes the Rats stronger" result rests on this policy being a good one, so it
# has to be swappable or the result cannot be read.
#
#   "short_best"      what the model has always done: borrow whenever the
#                     hand falls short of the Target, and take the BEST die
#                     the row allows
#   "short_cheapest"  borrow just as often, but take the WORST allowed die -
#                     same help declined, far less to lose
#   "decisive"        borrow only when the best die the row allows can
#                     actually close the gap to the Target. Declines the
#                     borrows that risk a die for a long shot.
#   "never"           never borrow. The control: if this beats the default,
#                     the model has been borrowing against its own interest
#                     and the borrow-table findings are about policy.
#
# IT DOES BEAT IT, BY 10 TO 12 POINTS - see simulation/price_borrow.py. The
# shipped policy is left in place because every published BAT figure was
# measured through it, but it is not a model of a competent table.
BORROW_POLICY = "short_best"

# ---------------------------------------------------------------------------
# NRJ overlay tiers. Each tier includes the ones before it.
#   I   - draw 1 of 6 Experimental Protocols at setup
#   II  - 6 Unauthorized Modifications shuffled into the Upgrade deck
#   III - 6 Research Notes, claimed on condition for a one-shot reward
# Card data from the PROTOCOLS / MODS / NOTES tables in generator/build_nrj.py.
# ---------------------------------------------------------------------------
# Accelerated Trials, as printed: -1 Target at printed Target 4+, and 2 of the
# active Rat's available dice exhausted after completing one. The two knobs
# below exist to test a narrower, costlier version of the card.
ACCEL_FLOOR = 5          # printed Target at which the -1 applies
ACCEL_COST_ALWAYS = True   # bill the dice on every attempt, not just a win
ACCEL_DICE = 2             # how many of the active Rat's dice it bills
# Billing AFTER the attempt charges dice the Rat has already spent, so the
# cost clause barely lands. Billing before it is a real cost.
ACCEL_COST_BEFORE = True
# The grant is for ambitious work; routine Experiments are self-funded. This
# is the complement of Accelerated Trials' Target 5+, so the two cards gate
# on opposite halves of the deck and read as different cards.
# Eight triggers were measured before this one landed in band. The old card -
# the lender recovers a die - was worth +0.1 despite firing 2.7 times a game,
# because the lender's dice are not the binding resource. Anything charged at
# resolve time was worth 0.0: the active Rat has already spent its dice by
# then, the same dead-clause problem Accelerated Trials had. Anything keyed to
# Upgrades held was dodged for free, because the Rat-selection policy already
# prefers the least-loaded Rat. Anything undodgeable was far too big - a setup
# banish is -11.0 and taxing the Red holder -10.5, with nothing in between,
# because a Rat owns only 4 dice. What works is a pre-attempt cost on a gate
# firing about half the time, which is also what fixed Accelerated Trials.
INDEP_ROUTINE_CEIL = 4     # tax printed Targets at or below this
INDEP_ROUTINE_DICE = 2
INDEP_ON_WIN = True        # retained: the old lender payout, now off by default
INDEP_LENDER_PAYOUT = True
# Questionable Methodology: splice the stronger Upgrade into the Tyrant for a
# replacement reveal. The printed card charged +1 Target for the privilege, so
# nobody took it; -1 makes it a bargain paid for in Tyrant strength.
METHODOLOGY_DELTA = 0
METHODOLOGY_FLOOR = 5      # the policy only takes the bargain on hard Experiments
# An OPTIONAL bargain can never be a difficulty card - the player only takes
# it when it helps. Forced, the Tyrant grows whether you want it or not.
METHODOLOGY_FORCED = True
# Cross-Contamination: a banished borrowed die Splices this many Upgrades.
CROSS_SPLICE_N = 3
# Shared Equipment Budget: dice pulled into the common pool at setup, and the
# dice a completed Experiment buys back by exchanging with it.
SHARED_EQUIP_DICE = 1
SHARED_EQUIP_RECOVER = 2

# Which module each tier adds. The printed campaign is protocol, mods, notes;
# permuting this answers whether a different order would give BAT the dip at
# Tier II that NAP and AoS have.
TIER_ORDER = ["protocol", "mods", "notes"]
# Flat Notes granted at setup, for measuring what one is worth. FIVE of the
# six printed Research Notes have conditions this model can observe - see
# Game.claim_notes, which checks them as printed. Only Controlled Failure is
# missing, because it claims on deliberately committing zero dice and no
# policy here does that. This knob prices the shortfall.
NOTES_BONUS = 0

# WHEN TO SPEND A CLAIMED NOTE. The NRJ campaign retains a claimed Note
# whether or not you cash it in, and one still HELD at the end is worth more
# to the finale than one spent - the campaign's challenge is to win each game
# using as few of these buffs as it can. There is only one discretionary
# spend in this model: ignoring the +1 Target a revealed Specimen adds.
#
#   greedy   ignore every Specimen you can. The shipped model, and the
#            default, so the calibrated win rates do not move.
#   hard     ignore it only when the Experiment is already at Target 5+.
#   hoard    never ignore it; take the +1 and keep the Note.
#
# The other spend - Unexpected Resilience, recovering a Rat's dice when the
# commit pool is empty - is not a policy: without it the attempt cannot
# proceed at all, so it always fires and no setting withholds it.
NOTES_POLICY = "greedy"

# HOW A NOTE IS CLAIMED. The printed conditions are free: all five this model
# can observe fire in 73-98% of games, so claiming costs nothing and the whole
# BAT carryover rests on the spend decision. NAP does not have that problem,
# because a Devious Opportunity has to be WORKED like an Assignment - you give
# up a Credit Task to bank it.
#
# The same shape here: a completed Experiment earns the active Rat an Upgrade,
# and you may bank a Research Note INSTEAD. Upgrades are the Rats' power and
# their damage soak, so the trade is paid in the game's own progress and needs
# no new cost mechanism.
#
# NOTES_INSTEAD is how many Upgrades the policy will trade away. 0 is off, so
# the calibrated win rates do not move.
NOTES_INSTEAD = 0

# AND THE TRADE IS NOT A PROPOSAL - BOTH RULEBOOKS PRINT IT.
#   rules/bat.html:  "Claiming one costs the next Upgrade a completed
#                     Experiment earns, so the Rats fight thinner for it."
#   rules/nrj.html:  "a Research Note costs the next Upgrade a completed
#                     Experiment earns, a Backdoor Routine the next Program
#                     Reward."
# Until 2026-11-06 nothing charged it, so every published BAT Tier III figure
# was measured with free Research Notes - the same defect AoS's Backdoor
# Routines had, found the same day by reading the rulebooks against the
# model. nrj.html QUOTED the price it was expecting, when this was written:
# "a Research Note costs BAT about 6 points of win rate and a second about
# 9 more". It does not say that now and no rulebook does - the percentages
# came out of all four on 2026-11-25 (eb35114) and check_app_sync has
# enforced their absence since. A withdrawn design intent, not a target.
#
# A claim now runs up a debt and the next completed Experiment pays it with
# the Upgrade it would have earned. NOTE_COSTS_UPGRADE = False restores the
# free claims every earlier figure was measured through.
NOTE_COSTS_UPGRADE = True
# HOW MANY TO CLAIM, which is a decision this model did not have while
# claiming was free. claim_notes fires about 4.3 times a game and each claim
# now costs an Upgrade, so taking every one offered is not a line any player
# would play. 2 is the number the finale can retain (rules/bat.html, "A Note
# you claimed is retained, up to 2"), and a third buys only its one-shot use.
NOTE_CLAIM_CAP = 2
# AND WHEN TO CLAIM, which matters more than it looks. The conditions fire
# early - claiming the moment one does lands both claims with 19 of the 20
# Experiments still in the deck, so the debt is paid with the two EARLIEST
# Upgrades, which are the two that compound longest. That is not a line any
# player takes; it is the model claiming reflexively, and it overstates the
# price of a Note by several points.
#
# A player claims when the Upgrade is cheapest to give up, which is late:
# the Rats are closer to their 3-Upgrade cap, fewer Experiments remain for
# the debt to be collected from, and the Note's own one-shot use still has
# the battle to be spent in. NOTE_CLAIM_FROM is how far into the Experiment
# deck claiming starts, counted in cards still undrawn. 20 claims from the
# first Experiment; 0 never claims at all.
#
# MEASURED 2026-11-06 at Standard, Tier III against a Tier II of 38.4%:
#
#   claim from 20 cards left   26.2%   -12.2     reflexive
#   claim from 16 cards left   40.4%    +2.0     <- shipped
#   claim from 12 cards left   40.2%    +1.8
#   claim from  8 cards left   37.5%    -0.9
#   claim from  4 cards left   38.0%    -0.4
#
# FOURTEEN POINTS BETWEEN THE FIRST TWO ROWS, and the card is identical in
# both: all that changes is whether the player waits four Experiments before
# claiming. A first cut of this cost shipped the top row by accident and made
# the Research Notes look like a trap, which is the same mistake this project
# has made once before and writes down every time - a figure measured against
# a weaker policy than the one a player would find.
#
# And at that timing the claim CAP lands where the finale's retention does:
# 0 / 1 / 2 / 3 / 6 claims read +0.0 / +0.9 / +2.0 / +1.6 / +1.1, so 2 is
# both the best line and the most the campaign can carry.
NOTE_CLAIM_FROM = 16

# WHAT A CLAIM BUYS. Until 2026-11-06 every claim went into ONE counter,
# self.notes, and any charge could be spent on either of the two rewards this
# model implemented - so six separate once-per-game cards were a pool of
# fungible tokens, and four of the six printed rewards did nothing at all.
# It is the same defect AoS's Backdoor Routines had, found here by looking
# for it after that one was fixed. The claim CONDITIONS were never the
# problem: claim_notes has always checked those as printed.
#
#   NOTE_REWARDS  True gives each claimed Note its own card and its own one
#                 use of what that card prints. False restores the pooled
#                 counter every figure before 2026-11-06 was measured on.
#   NOTE_ORDER    the six, in the order NOTES_BONUS hands them out.
#   NOTE_PICK     force exactly these Notes at setup, for pricing one reward
#                 at a time. This is also the only way to reach Controlled
#                 Failure, whose claim condition - deliberately committing
#                 zero dice - no policy in this model takes.
NOTE_REWARDS = True
NOTE_ORDER = ("resilience", "integration", "losses", "compatibility",
              "controlled", "red_means_go")
NOTE_PICK = None
# The two rewards the POOLED model implemented. With NOTE_REWARDS off the
# other four must stay dark, or "off" would be a third model - stronger than
# the one every figure before 2026-11-06 was measured on - rather than that
# model. This tuple is what makes NOTE_REWARDS = False a true reproduction.
POOLED_REWARDS = ("resilience", "integration")
# WHEN UNEXPECTED RESILIENCE FIRES. The card printed "Once per game, recover
# all of that Rat's dice" with no timing on it, and this model only ever
# reached for it when the Rat could not attack at all - 0% spent against a
# 91% claim rate, so the one reward the pooled model implemented besides
# Successful Integration was dead and six cards were really one.
#
# Modelling the other five exposed the real question: what is the card worth
# PLAYED? Unrestricted it is +10.2 on its own and takes Tier III to 57.9%,
# ABOVE the 53.2% solo column. Capping the DICE does not help - a single
# recovered die still reads +7.0 - because the Tyrant battle's binding
# constraint is the shared pool, so the value is in the timing. On
# 2026-11-06 the card took the restriction this model always assumed: "when
# a Rat has no available dice, recover all of them."
#   "empty"  the card as it now prints. Shipped.
#   "short"  the unrestricted card, spent whenever the Rat is under its
#            dice cap with RESILIENCE_FLOOR+ exhausted. Kept because it is
#            what the restriction is worth: 47.9% against 57.9%.
RESILIENCE_TRIGGER = "empty"
# How short "short" waits before spending, and how many dice come back.
# RESILIENCE_DICE = -1 is all of them; a positive number caps it. Swept
# 2026-11-06: 1 die 55.0%, 2 57.4%, 3 58.5%, all 57.9% - so the number of
# dice is not the lever and no cap on it would have saved the card.
RESILIENCE_FLOOR = 2
RESILIENCE_DICE = -1
# Controlled Failure discards a revealed Experiment and reveals the next.
# The deck is 2 Target-3, 13 Target-4 and 5 Target-5, so swapping away a 5
# trades a known 5 for an unknown 4.15 and swapping a 4 trades down. The
# card also BURNS a card from a finite deck, which shortens the phase.
#
# THIS DIAL DOES NOT MATTER, AND THAT IS THE MEASUREMENT. 4000 games a cell
# at Standard Tier III, the card granted free by NOTE_PICK against a +-1.1
# noise band on the difference: 6 never swaps +0.0, 5 as it ships -0.6, 4
# swap a 4 or a 5 +0.9, 3 swap anything -0.2. Every cell is zero, and a
# SIGHTED version - reveal the next and keep the lower Target, which is a
# card-text proposal and not a dial - reads +0.3. At 12,000 games the
# shipped card reads +0.9, so the -0.5 published on 2026-11-08 was noise
# read as a sign: the card is small and positive, not negative.
#
# WHAT ITS CLAIM CONDITION COSTS, which nothing had priced. "Deliberately
# committing zero dice" is a failed Experiment, and a failure Splices the
# strongest revealed Upgrade while the phase ends at five Splices. Forcing
# n thrown Experiments a game, 12,000 games a cell: 0 is 38.0%, 1 is 38.8%
# (+0.7), 2 is 36.2% (-1.8), 3 is 33.4% (-4.6), 4 is 25.4% (-12.6). THE
# FIRST ONE IS FREE and the fourth is a collapse, so the condition is a
# line a player can afford once - audit.NOTE_DECLARED used to say the
# opposite. What declines the card is NOTE_CLAIM_CAP, not the sacrifice.
#
# Two rewrites of the REWARD were priced the same day and both miss the
# band the other Notes sit in: "a failed Experiment recovers every die
# committed to it" reads +1.3 and "a failed Experiment Splices nothing"
# +1.2, against +2.7 to +3.2 for the three ordinary Notes and +12.7 for
# Acceptable Losses. Nothing was written to a card on the strength of
# either; the band is the open question and it is Acceptable Losses.
CONTROLLED_FLOOR = 5

# Candidate fixes for BAT's tier ladder, which currently rises where NAP's and
# AoS's dip. Both mirror what those two games already do:
#   TIER1_EXTRA_SPECIMEN - Tier I carries a flat handicap, the way Following
#       Setbacks and Nobulous Interference do, instead of only a Protocol.
#   MODS_REPLACE - the 6 Modifications REPLACE 6 ordinary Upgrades rather than
#       being added alongside, the way Imposter Tasks replace Credit Tasks.
# All of these are OFF: each tier should be one deck to swap in or add, not a
# card plus a side instruction. They remain so the measurements reproduce.
TIER1_EXTRA_SPECIMEN = False  # superseded by TIER1_BANISH
TIER1_BANISH = False       # Tier I banishes 1 non-Red die, as AoS Legacy Hardware does
TIER2_BANISH = False       # Tier II banishes a second one. Unlike Specimens this
                           # has no ceiling: there are only 8 Specimen cards, so
                           # a Specimen-based tier rule does nothing at Hard
                           # and Nobulous, which already use 7 and 8 of them.
TIER2_EXTRA_SPECIMEN = 0   # further Specimens once the Modifications arrive
# Every other game's tiers REPLACE cards rather than adding them. BAT adding
# 6 Modifications to the Upgrade deck handed the Rats more armor, which is
# why its tier columns used to run backwards.
MODS_REPLACE = True
TIER_INDEX = {"none": 0, "I": 1, "II": 2, "III": 3}


# Commit this much over the wall's Value, to cover the spread on the roll.
# RETUNED 2026-10-27 from 1.15 to 1.20, worth +6.7 points at Standard and
# +5.7 to +7.2 across the ladder. This is a cliff, not a slope: 1.16
# measures 46.3% and 1.17 measures 54.1%, because `total >= need * MARGIN`
# is tested against discrete dice EV and one hundredth flips whether a
# further die joins a common wall Value. 1.15 sat on the wrong side of it.
# 1.20 is mid-plateau - the 1.17-1.18 peak is worth about 0.9 more and is
# not worth standing next to an edge for. The real fix is an ADDITIVE
# margin, which removes the cliff; it would move every BAT figure again, so
# it is raised rather than done.
THRESHOLD_MARGIN = 1.20
# "Commit up to 6 dice from the shared battle pool." Overridable so the cap
# itself can be measured.
# "Commit as many dice as you like." The cap was removed after measuring
# that an uncapped pool opens nothing: chaining walls uncapped scores worse
# than under the cap, and dumping the pool is far worse than playing
# sensibly, because recovery of REC+2 is the real limiter.
RAT_DICE_CAP = 99


# "Exhaust an available die" - which one? Every clause used to walk
# rat.dice, which is COLORS order, so it took the PURPLE: the strongest die
# in the game. A player hands over the weakest. The difference is measurable,
# so it is a policy rather than an accident.
#   "color"     the card names a colour; that die goes, weakest otherwise
#   "weakest"   what an unconstrained player does - yellow every time
#   "strongest" what the model used to do by accident, kept for comparison
#   "random"    blind choice, the proxy used before colours were assigned
EXHAUST_PICK = "color"

# ---------------------------------------------------------------------------
# PLAYER MODEL. See the block of the same name in nap.py. DICE_ORDER is how
# a player picks dice to COMMIT; EXHAUST_PICK above is which die they hand
# over when a clause takes one, and the two are set independently because a
# player can be good at one and bad at the other.
# ---------------------------------------------------------------------------
DICE_ORDER = "strongest"


def pick_order(dice, rng=None):
    """The order a player takes dice in, per DICE_ORDER. Die objects."""
    if DICE_ORDER == "random" and rng is not None:
        out = list(dice)
        rng.shuffle(out)
        return out
    return sorted(dice, key=lambda d: EV[d.color],
                  reverse=DICE_ORDER != "weakest")


# The colour each Experimental Protocol names for its exhaust clause. A
# clause that always takes a yellow costs almost nothing; naming a colour is
# what makes it a real price, and it cannot be ducked - if the Rat holds none
# of that colour the weakest die goes instead.
PROTOCOL_COLOR = {
    "accelerated_trials": "purple",
    "independent_funding": "blue",
    "cross_contamination": "green",
    "shared_equipment": "yellow",
    "questionable_procurement": "green",
    "questionable_methodology": "blue",
}


def pick_exhaust(dice, n, rng, color=None):
    """The n dice a clause takes, by EXHAUST_PICK.

    With "color", dice of the named colour go first and the weakest make up
    any shortfall, so being out of that colour is not a free pass.
    """
    free = [d for d in dice if d.zone == "available"]
    if EXHAUST_PICK == "strongest":
        free.sort(key=lambda d: -EV[d.color])
    elif EXHAUST_PICK == "random":
        rng.shuffle(free)
    elif EXHAUST_PICK == "color" and color:
        free.sort(key=lambda d: (d.color != color, EV[d.color]))
    else:
        free.sort(key=lambda d: EV[d.color])
    return free[:n]


def module_active(name, tier):
    """True when `tier` has reached the tier this module is assigned to."""
    return TIER_INDEX.get(tier, 0) >= TIER_ORDER.index(name) + 1


# Each Rat is double-sided and one side is chosen at setup, so BAT's hero
# axis is four choices rather than one. Index = Rat, [front, back].
#   careful_borrower  reroll the banishment check on a die you borrowed
#   tool_keeper       a die lent out and not banished comes back available
#   jury_rig          once per Experiment, reroll one miss
#   fine_tuning       once per Experiment, reroll a basic hit, keeping it on a miss
#   self_sufficient   no borrow and no Red this Experiment: Target -1
#   prepared          recover 1 if a different Rat was active last turn
#   experimental      a revealed Specimen gives +1 STR and +1 recovery
#   adaptation        completing recovers 1 extra die per Specimen held
RAT_SIDES = [
    ["careful_borrower", "tool_keeper"],
    ["jury_rig", "fine_tuning"],
    ["self_sufficient", "prepared"],
    ["experimental", "adaptation"],
]

# Set to a protocol name to force it instead of drawing at random, for
# measuring what one card is worth on its own.
FORCE_PROTOCOL = None

PROTOCOLS = [
    "cross_contamination",      # a banished borrowed die Splices an Upgrade
    "shared_equipment",         # 2 dice into a common Equipment pool
    "accelerated_trials",       # Target 4+ gets -1, then exhaust 2 dice
    "questionable_procurement",  # +1 Specimen; first one is over the limit
    "independent_funding",      # the lender recovers 1 die
    "questionable_methodology",  # Splice the stronger Upgrade for -1 Target
]

# Unauthorized Modifications, in deck order: (Value, drawback while held).
# Either a Rat or the Tyrant may hold them. The drawbacks are the reason the
# cards are a mixed blessing, so each is modeled as printed rather than
# flattened into one generic penalty.
#   no_borrow  Extra Limbs        - may not borrow dice
#   no_red     Secondary Brain    - may not use the Red die
#   less_hp    Adrenal Gland      - 1 less Health, minimum 1
#   less_rec   Bone Plating       - -1 REC, minimum 1 (also blocks 2 damage)
#   no_streak  Redundant Organs   - cannot be active on consecutive turns
#   burn_die   Hypermetabolism    - exhaust 1 die per Experiment attempted
# A Modification is deliberately a high Value with a drawback attached: good
# armor while a Rat holds it, and a tall wall if the Tyrant splices it. Under
# threshold damage the second of those matters more.
MODS = [
    (4, "no_borrow"),
    (4, "no_red"),
    (5, "less_hp"),
    (4, "less_rec"),
    (5, "no_streak"),
    (4, "burn_die"),
]
# REDUNDANT ORGANS PRINTS A BENEFIT AS WELL AS A DRAWBACK, and until
# 2026-11-06 only the drawback was here: "The first time the holder would be
# knocked out, discard this card instead; the holder remains at 1 Health."
# Applied in resolve_attack. It is the mirror image of Unexpected
# Resilience - there a reward was implemented and never fired, here a cost
# was charged for a reward nothing had written - and it is why MOD_EFFECTS[4]
# was the only all-zero row in the three effect tables.
#
# ON THE TYRANT SIDE THE ZERO IS CORRECT and stays. damage_tyrant walks
# track(), which returns only SURVIVING Splices, and a blow that does not
# meet a card's Value bounces off entirely - so Health can only be reached
# once every Splice on the track is destroyed, and a Spliced Redundant
# Organs cannot be alive at the moment the Tyrant would fall. The card is
# unreachable there rather than unwritten.
REDUNDANT_ORGANS = 4
REDUNDANT_SAVES = True
# Lower the Modification bodies so the drawback is the point of the card.
MOD_VALUE_DELTA = 0

# What the second Strategy phase does.
#   extra_die        commit one further die (what the model has always done)
#   reroll_misses    reroll the dice that missed, keeping the hits
#   reroll_unbanked  also reroll a basic hit when the die is worth more than
#                    the 1 it scored - only Red (EV 1.17) and Purple (EV 1.0)
#                    qualify, and only while short of the Target
#   push             the printed rule: reroll misses, commit more dice, and
#                    reroll hits when only a Crit can still close the gap
PHASE2_POLICY = "push"
# A flat rise on every printed Experiment Target. Needs no new components -
# it is 20 numbers on 20 cards - so it is the cheapest way to move the whole
# ladder once the dice-side dial is exhausted. The +1 this dial proposed has
# been printed onto the cards, so it reads 0: EXPERIMENT_TARGETS above is now
# the printed deck, and this is a dial again rather than a pending change.
TARGET_DELTA = 0
MOD_VALUES = [v for v, _ in MODS]
MOD_CATS = ["Mobility", "Senses", "Power", "Defense", "Defense", "Senses"]

# Research Notes print restrictive claim conditions and are earned during
# play, not granted at setup - see Game.claim_notes.

# ---------------------------------------------------------------------------
# The frontmost-Splice effect.
#
#   "The Tyrant holds Spliced Upgrades differently. It never taps: the
#    frontmost Splice in its row applies its effect on every attack, free,
#    for as long as that card survives - so a Splice is armor and a weapon at
#    the same time, and killing it is how you switch off both."
#
# Every Upgrade and Specimen prints a tap effect, so whichever card sits at the
# front of the Tyrant's row fires that effect on every single attack. Because
# damage runs Buff HP, then DEFENSE Splices, then the rest, the frontmost card
# is usually one of the damage-reducers - which is exactly the point.
#
# Each entry is (damage added to the Tyrant's attack, damage soaked off the
# Rats' attack, successes removed from the Rats' attack, Rat dice exhausted,
# dice a RAT recovers by tapping this card). The last field only matters on the
# Rat side: effects that recover dice do nothing for a Tyrant whose six dice
# never exhaust, but dice are the Rats' binding constraint, so for them these
# are far from inert.
# ---------------------------------------------------------------------------
UPGRADE_EFFECTS = [
    (1, 0, 0, 0, 0),   # Serrated Claws     +1 per Blue/Green basic hit
    (2, 0, 0, 0, 0),   # Reinforced Jaw     +2 with a Purple hit
    (1, 0, 0, 0, 0),   # Capacitor Muscles  commits an extra die
    (2, 0, 0, 0, 0),   # Piercing Horn      +2, bypasses a Defense Upgrade
    (1, 0, 0, 0, 0),   # Spring-Loaded Legs rolls an extra Green
    (1, 0, 0, 0, 0),   # Prehensile Tail    rolls an extra Yellow
    (0, 0, 0, 1, 0),   # Tripwire Tendons   opponent exhausts a die
    (0, 0, 1, 0, 0),   # Evasive Reflexes   removes 1 success
    (0, 1, 0, 0, 0),   # Thickened Hide     reduce incoming by 1
    (0, 2, 0, 0, 0),   # Layered Carapace   reduce incoming by 2
    (0, 2, 0, 0, 0),   # Chromatic Plating  Blue and Green -1 each
    (0, 2, 0, 0, 0),   # Reactive Shell     Purple and Yellow -1 each
    (1, 0, 0, 0, 0),   # Acute Hearing      +1 STR next turn
    (1, 0, 0, 0, 0),   # Predatory Focus    +1 STR this attack
    (0, 0, 0, 0, 1),   # Rapid Metabolism   recovery only
    (0, 0, 0, 0, 2),   # Neural Overclock   recovery only
]

SPECIMEN_EFFECTS = [
    (3, 0, 0, 0, 0),   # Titanium-Toothed Mole  +3 damage
    (3, 0, 0, 0, 0),   # Voltaic Mantis         +2, and +2 more on a Crit
    (2, 0, 0, 0, 0),   # Blink Hare             rolls up to 2 extra dice
    (0, 0, 2, 0, 0),   # Ghost Gecko            removes 2 successes
    (0, 3, 0, 0, 0),   # Ironback Beetle        reduce incoming by 3
    (0, 2, 0, 0, 0),   # Prismatic Tortoise     two colors -1 per die
    (1, 0, 0, 0, 1),   # Echo Bat               +1 STR
    (0, 0, 0, 0, 3),   # Regenerator Newt       recovery only
]

MOD_EFFECTS = [
    (1, 0, 0, 0, 0),   # Extra Limbs        rolls an exhausted Green or Yellow
    (1, 0, 0, 0, 0),   # Secondary Brain    +1 STR
    (3, 0, 0, 0, 0),   # Adrenal Gland      +3 damage
    (0, 2, 0, 0, 0),   # Bone Plating       reduce incoming by 2
    (0, 0, 0, 0, 0),   # Redundant Organs   survives a knockout
    (0, 0, 0, 0, 2),   # Hypermetabolism    recovery only
]

NO_EFFECT = (0, 0, 0, 0, 0)


def splice_effect(card):
    kind, idx = card
    if kind == "s":
        return SPECIMEN_EFFECTS[idx % len(SPECIMEN_EFFECTS)]
    if kind == "m":
        return MOD_EFFECTS[idx]
    return UPGRADE_EFFECTS[idx]


class Die(object):
    __slots__ = ("color", "zone")

    def __init__(self, color):
        self.color = color
        self.zone = "available"  # available | exhausted | banished | tyrant


class Upgrade(object):
    """An Upgrade held by a Rat. A Rat may tap one per attack, instead of
    committing Red, for its printed effect; "the card cannot absorb damage
    until it untaps"."""
    __slots__ = ("value", "effect", "tapped", "name", "cat", "card")

    def __init__(self, value, effect, name="", cat="", card=None):
        self.value = value
        self.effect = effect
        self.tapped = False
        self.name = name
        self.cat = cat
        # The Upgrade deck entry this came from. A Rat holds a physical
        # card, and Field Retrofit has to be able to put it back.
        self.card = card


class Rat(object):
    def __init__(self, i):
        self.i = i
        self.hp = RAT_HP[i]
        self.rec = RAT_REC[i]
        self.upgrades = []  # Upgrade objects
        self.dice = [Die(c) for c in COLORS]
        self.down = False
        self.mod_ids = []   # indices of held Unauthorized Modifications
        self.side = 0       # 0 = front, 1 = back
        self.specimens = 0  # Specimens this Rat holds
        self.borrows = 0    # dice borrowed this phase, for BORROW_RULE

    @property
    def ability(self):
        # side 2 is a control with no ability, for measuring the other two.
        if self.side > 1:
            return None
        return RAT_SIDES[self.i][self.side]

    def has(self, drawback):
        return any(MODS[i][1] == drawback for i in self.mod_ids)

    @property
    def mods(self):
        return len(self.mod_ids)

    def take_mod(self, idx):
        self.mod_ids.append(idx)
        if MODS[idx][1] == "less_hp":
            self.hp = max(1, self.hp - 1)

    def drop_mod(self, card):
        """Discard the Modification an Upgrade card IS, if it is one.

        Keyed on the CARD and not on its Value. Adrenal Gland and Redundant
        Organs both print Value 5, so a Value lookup could discard the wrong
        one - and resolve_attack did not check that the Upgrade it lost was a
        Modification at all, so losing any Value-5 Upgrade used to discard a
        Value-5 Mod along with it.
        """
        if not card or card[0] != "m":
            return
        if card[1] in self.mod_ids:
            self.mod_ids.remove(card[1])

    def effective_rec(self):
        return max(1, self.rec - (1 if self.has("less_rec") else 0))


def splice_value(card):
    if card[0] == "m" and MOD_VALUE_DELTA:
        return max(1, MOD_VALUES[card[1]] + MOD_VALUE_DELTA)
    kind, idx = card
    if kind == "s":
        return SPECIMEN_VALUE
    if kind == "m":
        return MOD_VALUES[idx]
    return UPGRADE_VALUES[idx]


# JON'S TWO NUMBERS, 2026-11-18. A card's Value does two unrelated jobs:
# as a Tyrant Splice it is a THRESHOLD a blow must meet in one attack, and as
# a Rat's Upgrade it is... almost nothing. The printed rules are explicit -
# "A Rat's Upgrade blocks one attack and is spent" - so on the Rat side the
# Value only ranks the two revealed cards and feeds Predatory Instinct's
# targeting. Jon wants the Rat number to be the Tyrant number minus 1.
#
# BEWARE: A UNIFORM SHIFT IS VERY NEARLY A NO-OP, and the reason is worth
# writing down rather than rediscovering. Ranking two cards is unchanged by
# subtracting 1 from both, blocking spends the card whatever the blow was
# worth, and the borrow table reads the Upgrade COUNT. See
# simulation/price_split_values.py for what it measures at.
RAT_VALUE_DELTA = 0

# WHICH MAKES THIS THE DIAL THAT GIVES THE RAT NUMBER A JOB.
#   "spend"      the printed rule: an Upgrade blocks one attack and is spent,
#                whatever its Value and whatever the blow
#   "threshold"  an Upgrade may only block a blow its Value meets, the way a
#                Tyrant Splice does. Nothing blocks a bigger blow, and no
#                card is spent on one.
#   "absorb"     an Upgrade soaks up to its Value and is spent; anything over
#                that carries through to the Rat. A BUDGET rather than a
#                threshold, and the only reading measured that gives the Rat
#                number a job without falling off a cliff.
# "spend" IS THE PRINTED GAME, so every published figure stands with it.
RAT_BLOCK_RULE = "spend"

# AND THIS IS THE OTHER HALF: on a SUCCESS, the Rats may decline the Upgrade
# and Splice one of the two revealed cards onto the Tyrant instead, choosing
# WHICH. The card they Splice is the weaker of the two - the point of the
# rule is that a chosen Splice is a weak one, where a failure hands over the
# strong one. It also moves the phase a step closer to the battle.
#
#   "never"      the printed game: a success always offers the Upgrade
#   "when_full"  only when the Rat cannot take an Upgrade anyway. Today that
#                success is simply WASTED - the card is discarded - so this
#                reading costs the Rats nothing and is pure added agency.
#   "cheap"      also when the weaker revealed card is at or below
#                SPLICE_CHOICE_FLOOR, so there is something worth dumping
#   "always"     always Splice. The control: forced, so it should hurt.
SPLICE_CHOICE = "never"
SPLICE_CHOICE_FLOOR = 2

# WHAT A VOLUNTEERED SPLICE COSTS. The Splice track IS the clock - the phase
# runs while there are fewer than 5 Splices and the Tyrant wakes on the
# fifth - and play tops the track up to exactly 5 from unused Upgrades. So
# the Tyrant is always built of five cards and a volunteered Splice does not
# add to the wall: it SPENDS A TURN of the phase, which is why the choice
# measures as a trap rather than a gift.
#   "advance"    the reading built first: the card is appended and the clock
#                ticks, so the battle arrives one Experiment sooner. Costs
#                the Rats an Upgrade AND a turn.
#   "replace"    the card is Spliced OVER the strongest Splice already on
#                the track. The count does not grow, so the clock does not
#                tick: the price is the forgone Upgrade alone.
#   "free"       the card is appended but not counted toward the five, so
#                the phase runs its full length and the Tyrant ends with
#                MORE than five Splices. Pays in wall instead of clock.
# "advance" is the reading every figure published before 2026-11-19 was
# measured through, and with SPLICE_CHOICE "never" none of the three fires.
SPLICE_CHOICE_CLOCK = "advance"

# THE UPGRADE LIMIT, 3 as printed - AND IT NEVER BINDS. The Rats reach the
# Tyrant holding 3.7 Upgrades of a possible 12, so "when_full" fires 0.01
# times a game. A cap that binds is the only way the take-or-splice choice
# stops being optional, and an optional choice cannot apply pressure: a Rat
# that does not want to Splice simply takes the Upgrade instead.
UPGRADE_CAP = 3


# THE SAME GAP, PUT ON THE SIDE THAT DOES THE WORK. A Tyrant Splice's Value
# is a threshold a blow must MEET in a single attack, so every point added
# here is real; a Rat's Upgrade Value is read by almost nothing, so every
# point taken off there is free. RAT_VALUE_DELTA -1 and TYRANT_VALUE_DELTA +1
# describe the same two-number design and measure nothing alike.
TYRANT_VALUE_DELTA = 0


def rat_value(card):
    """What a card is worth AS A RAT'S UPGRADE.

    RAT_VALUE_DELTA 0 is the printed game, where one number serves both
    sides. Floored at 1 so a card never becomes valueless.
    """
    return max(1, splice_value(card) + RAT_VALUE_DELTA)


def tyrant_value(card):
    """What a card is worth AS A TYRANT SPLICE - a threshold, not a budget.

    TYRANT_VALUE_DELTA 0 is the printed game. Ranking the two revealed
    cards still uses splice_value, so a uniform shift here changes what a
    Splice COSTS to break without changing which card is the stronger.
    """
    return max(1, splice_value(card) + TYRANT_VALUE_DELTA)


def splice_name(card):
    kind, idx = card
    if kind == "s":
        return SPECIMEN_NAMES[idx % len(SPECIMEN_NAMES)]
    if kind == "m":
        return MOD_NAMES[idx]
    return UPGRADE_NAMES[idx]


def splice_cat(card):
    kind, idx = card
    if kind == "s":
        return SPECIMEN_CATS[idx % len(SPECIMEN_CATS)]
    if kind == "m":
        return MOD_CATS[idx]
    return UPGRADE_CATS[idx]


# ---------------------------------------------------------------------------
# Color commitment (proposed). Each Upgrade category has a color; while a
# Splice is leftmost, the attacking Rat must commit at least one die of its
# color, or - if it has none available - two dice of one other color as a
# wild. Specimens carry two colors and need BOTH. Red is not wild: it can
# never satisfy a color requirement.
#
# Weaker dice are tied to the more powerful Upgrades, so beating a strong
# Splice means spending dice you would otherwise leave in the pool.
# ---------------------------------------------------------------------------
CAT_COLOR = {"Power": "green", "Mobility": "blue",
             "Defense": "yellow", "Senses": "purple"}
# Each Specimen keeps its own category's color and adds one more, spread so
# every color appears as a second color exactly twice.
SPECIMEN_COLORS = [("green", "purple"), ("green", "yellow"),
                   ("blue", "purple"), ("blue", "yellow"),
                   ("yellow", "blue"), ("yellow", "green"),
                   ("purple", "blue"), ("purple", "green")]


def splice_colors(card):
    kind, idx = card
    if kind == "s":
        return SPECIMEN_COLORS[idx % len(SPECIMEN_COLORS)]
    cat = MOD_CATS[idx] if kind == "m" else UPGRADE_CATS[idx]
    return (CAT_COLOR[cat],)


# Dice a breaking Splice banishes, and how long the Tyrant can be contained.
# Both are printed numbers rather than switches, so they stay named.
BREAK_BANISH = 1
ROUND_LIMIT = 8


class Splice(object):
    """One card on the Tyrant track.

    Value is printed and never weakens: "it uses the card's printed Value -
    damage already marked on that card does not weaken it" (rules/bat.html).
    Damage marked on it is tracked separately.
    """
    __slots__ = ("value", "cat", "damage", "effect", "colors")

    def __init__(self, value, cat, effect=NO_EFFECT, colors=()):
        self.value = value
        self.cat = cat
        self.damage = 0
        self.colors = colors
        self.effect = effect

    @property
    def alive(self):
        return self.damage < self.value

    def soak(self, dmg):
        """Absorb up to the remaining Value; return what carries through."""
        room = self.value - self.damage
        hit = min(room, dmg)
        self.damage += hit
        return dmg - hit


class Game(object):
    def __init__(self, difficulty="Standard", rng=None,
                 tier="none", card_effects=False, dice_rule="six",
                 attacker_policy="healthiest", tapped_defends=False,
                 tap_bonus="none", attack_cards=True, tyrant_pool=6,
                 battle_rec_bonus=2, battle_rec="flat", rec_rule="strongest",
                 color_rule="attack_only", commit_policy="threshold",
                 sides=None):
        self.rng = rng or random.Random()
        self.specimens, self.start_health, self.start_buff = \
            DIFFICULTY[difficulty]
        if not BUFF_LAYER:
            self.start_buff = 0
        self.tier = tier
        # The printed tap effects on Upgrades and Specimens: the Tyrant's
        # frontmost Splice firing free on every attack, and the Rats tapping
        # one Upgrade per attack instead of Red. OFF by default - see the
        # note in run().
        self.card_effects = card_effects
        self.dice_rule = dice_rule
        self.attacker_policy = attacker_policy
        # Variant: a tapped Upgrade still soaks the Tyrant's reply, so tapping
        # costs nothing defensively.
        self.tapped_defends = tapped_defends
        # Proposed structural fixes for the dead tap effects:
        #   "mobility_senses" - a tapped Mobility or Senses Upgrade also
        #                       deals +1 damage, on top of its printed effect
        #   "all"             - every tap deals +1 damage
        #   "free"            - a Rat may tap AND commit Red, so tapping
        #                       carries no opportunity cost at all
        self.tap_bonus = tap_bonus
        # The 7 Tyrant Attack cards are base content and are ON by default.
        # They were unplayable at REC + 1 (under 1%); REC + 2 plus the
        # Terrifying Roar cap makes them land where the ladder wants them.
        self.attack_cards = attack_cards
        # Only 17 dice exist in the box, so the Tyrant's dice MUST be taken
        # out of the Rats' 16 personal dice - there is no separate pool. How
        # many it takes is therefore a real balance lever.
        self.tyrant_pool = tyrant_pool
        # The attacking Rat returns REC + this many of the dice it committed.
        #   "flat"     - REC + battle_rec_bonus; the rule is now +2, raised
        #                from +1 because the Rats bleed 3-4 dice a round out
        #                of a pool that starts at only 8.6
        #   "upgrades" - REC + the number of Upgrades the Rat holds, so the
        #                Splice phase pays for the battle's dice economy
        self.battle_rec_bonus = battle_rec_bonus
        self.battle_rec = battle_rec
        self.rec_rule = rec_rule
        # "off", "either" (Specimens accept either color) or "both"
        # (Specimens need one die of each of their two colors).
        self.color_rule = color_rule
        # "max": commit up to the cap every attack. "conserve": commit only as
        # many as REC + 2 will return, spending no dice permanently.
        self.commit_policy = commit_policy

        # --- NRJ overlay ---
        self.protocol = None
        self.notes = 0         # pooled charges, NOTE_REWARDS off
        self.note = {}         # the named Notes held, and their one use
        self.claimed_notes = 0   # claims made this game, against the cap
        self.owed_upgrade = 0    # Upgrades a claim has given up
        if module_active("protocol", tier):
            # The draw happens either way, so a forced protocol runs on the
            # same random stream a real game that drew that card would -
            # without it the six priced cells are not comparable with each
            # other. Same correction as INTF_PICK in aos.py; before it,
            # every FORCE_PROTOCOL figure was measured on a shifted stream.
            drawn = self.rng.choice(PROTOCOLS)
            self.protocol = FORCE_PROTOCOL or drawn
            if TIER1_EXTRA_SPECIMEN:
                self.specimens += 1
            self.tier1_banish = TIER1_BANISH
            if self.protocol == "questionable_procurement":
                self.specimens += 1

        self.rats = [Rat(i) for i in range(4)]
        for i, r in enumerate(self.rats):
            if sides == "random":
                r.side = self.rng.randint(0, 1)
            else:
                r.side = (sides[i] if sides else 0)
        # "Place the Red die on a randomly selected Lab Rat." Only the active
        # Rat may commit Red, and only if it is the Rat holding it.
        # "At setup, randomly select 2 personal dice from different Rats and
        # place them in a common Equipment pool." Those two Rats are a die
        # short all game; the exchange is modeled as the +1 recovery below.
        self.equipment_pool = 0
        if self.protocol == "shared_equipment":
            donors = [self.rats[i % len(self.rats)]
                      for i in range(SHARED_EQUIP_DICE)]
            for donor in donors:
                if donor.dice:
                    donor.dice.pop()
                    self.equipment_pool += 1
        if TIER2_BANISH and module_active("mods", tier):
            victim = self.rng.choice(self.rats)
            if victim.dice:
                victim.dice.pop()
        if getattr(self, "tier1_banish", False):
            # "At setup, banish 1 non-Red die." A flat handicap that works at
            # every difficulty, unlike an extra Specimen.
            victim = self.rng.choice(self.rats)
            if victim.dice:
                victim.dice.pop()
        self.red_holder = self.rng.choice(self.rats)
        self.red_aside = False
        # "afford" only: Red is exhausted and nobody has paid to lift it.
        self.red_down = False
        self.deck = list(range(20))
        self.rng.shuffle(self.deck)
        plain = 16 - (len(MOD_VALUES) if (MODS_REPLACE and module_active("mods", tier)) else 0)
        self.upgrade_deck = [("u", i) for i in
                             self.rng.sample(range(16), plain)]
        # "Shuffle that many RANDOM Specimens in with the 16 regular
        # Upgrades." Taking the first N would mean the last few Specimens
        # never appeared below Nobulous.
        # Specimen count may exceed the 8 printed cards when exploring what a
        # bigger Specimen pool would do. Extras are modelled as further cards
        # of the same profile: Value 5, and +1 Target when revealed.
        _pool = list(range(len(SPECIMEN_NAMES)))
        _picks = self.rng.sample(_pool, min(self.specimens, len(_pool)))
        while len(_picks) < self.specimens:
            _picks.append(self.rng.choice(_pool))
        self.upgrade_deck += [("s", i) for i in _picks]
        if module_active("mods", tier):
            self.upgrade_deck += [("m", i) for i in range(len(MOD_VALUES))]
            for _ in range(TIER2_EXTRA_SPECIMEN):
                pool=[i for i in range(len(SPECIMEN_NAMES))]
                self.upgrade_deck.append(("s", self.rng.choice(pool)))
        self.rng.shuffle(self.upgrade_deck)
        self.notes = NOTES_BONUS if module_active("notes", tier) else 0
        if NOTE_REWARDS:
            # Named cards rather than a pool. NOTE_PICK forces a hand for
            # pricing; otherwise NOTES_BONUS hands out the first few in
            # NOTE_ORDER, which is what the flat allowance meant.
            self.notes = 0
            if module_active("notes", tier):
                picks = NOTE_PICK or NOTE_ORDER[:NOTES_BONUS]
                self.note = {k: 1 for k in picks}
        # Research Notes claimed and not yet spent
        self.claimed = set()   # which Notes have been claimed
        self.worked = 0        # ...and how many were traded for, not met
        self.recent = []       # outcomes of the last four Experiments
        self.freeborrow = set()
        self.lender = None
        self.attack_deck = []  # the 7 Tyrant Attack cards, shuffled on use
        self.discard = []      # revealed Upgrades that were not kept
        self.splices = []
        self.volunteered = 0   # Splices the clock does not count
        self.splice_mods = 0   # Unauthorized Modifications the Tyrant holds
        self.tyrant_taps = 0
        self.last_destroyed = ()
        self.attack_color = None
        self.health = self.start_health
        self.buff = self.start_buff
        self.experiments = 0
        self.last_active = None
        self.tyrant_dice = []

    # ------------------------------------------------------------------
    # Splice Phase
    # ------------------------------------------------------------------
    def available(self, rat):
        return [d for d in rat.dice if d.zone == "available"]

    def grant_note(self, key):
        """Claim one Research Note - the named card, or a pooled charge.

        "Claiming one costs the next Upgrade a completed Experiment earns"
        (rules/bat.html), so a claim runs up a debt that the next completed
        Experiment pays. Declines once the claim cap is reached: an Upgrade
        is worth more than a card that can neither be retained nor used.
        """
        if NOTE_REWARDS and NOTE_PICK is not None:
            return       # pricing: the hand is fixed at setup, claims add none
        if NOTE_COSTS_UPGRADE:
            if self.claimed_notes >= NOTE_CLAIM_CAP:
                return
            if len(self.deck) > NOTE_CLAIM_FROM:
                return                  # too early to pay for it
            self.claimed_notes += 1
            self.owed_upgrade += 1
        if NOTE_REWARDS:
            self.note[key] = 1
        else:
            self.notes += 1

    def hold_note(self, key):
        """Is this Note's one use still available? Spends nothing."""
        if NOTE_REWARDS:
            return bool(self.note.get(key))
        return key in POOLED_REWARDS and self.notes > 0

    def use_note(self, key):
        """Spend this Note's one use, or one pooled charge when pooled."""
        if NOTE_REWARDS:
            if self.note.get(key):
                self.note[key] = 0
                return True
            return False
        if key in POOLED_REWARDS and self.notes > 0:
            self.notes -= 1
            return True
        return False

    def spend_note(self, target):
        """A revealed Specimen is about to add +1 Target. Spend a Note?"""
        if NOTES_POLICY == "hoard":
            return False
        if NOTES_POLICY == "hard":
            return target + 1 >= 5
        return True

    def claim_notes(self, rat, success, committed, used_red):
        """Tier III Research Notes are earned, not granted.

        Each prints a claim condition and can be claimed only once. Handing
        the player a flat allowance was the single biggest distortion in the
        BAT tier column, so the conditions are checked as printed. Five of
        the six are modelled here. Controlled Failure is not: it claims on
        deliberately committing zero dice to an Experiment, which no policy
        in this model takes.

        What a claim BUYS was a different matter until 2026-11-06: every
        claim went into one counter and any charge bought either of the two
        rewards this model implemented, so six separate cards were a pool of
        fungible tokens and four printed rewards did nothing. Each claim now
        grants its own named card - see NOTE_REWARDS, and grant_note below.
        """
        if not module_active("notes", self.tier):
            return
        self.recent.append(success)
        self.recent = self.recent[-4:]

        # Unexpected Resilience: completed without committing Red. The
        # printed card also barred Purple, which held it to 16% of games.
        if "resilience" not in self.claimed and success and not used_red:
            self.claimed.add("resilience")
            self.grant_note("resilience")
        # Successful Integration: a Rat holds a Specimen. The printed card
        # wanted two, which happened in 19% of games. Matched by name: two
        # Unauthorized Modifications also carry Value 5.
        _spec = sum(1 for u in rat.upgrades if u.name in SPECIMEN_NAMES)
        if "integration" not in self.claimed and _spec >= 1:
            self.claimed.add("integration")
            self.grant_note("integration")
        # Acceptable Losses: 3 Experiments failed in the same four-Rat rotation.
        if "losses" not in self.claimed and len(self.recent) == 4 and \
                self.recent.count(False) >= 3:
            self.claimed.add("losses")
            self.grant_note("losses")
        # Cross-Species Compatibility: claimed on the act of sharing, which
        # is what the card is about - its reward is tapping another Rat's
        # Upgrade. "All four Rats hold 2+ Upgrades" never happened in 1500
        # games, and "any two" only reached 16%: Upgrades are too scarce for
        # any threshold version of this card to fire.
        if "compatibility" not in self.claimed and success and \
                getattr(self, "borrowed_this_turn", False):
            self.claimed.add("compatibility")
            self.grant_note("compatibility")
        # Red Means Go: Red completed it and a borrowed die was in the throw.
        if "red_means_go" not in self.claimed and success and used_red and \
                getattr(self, "borrowed_this_turn", False):
            self.claimed.add("red_means_go")
            self.grant_note("red_means_go")

    def choose_splice(self, rat, options, best, cap):
        """Which revealed card the Rats Splice on a SUCCESS, or None to take
        the Upgrade instead. See SPLICE_CHOICE.

        The card offered to the Tyrant is always the WEAKER of the two: a
        chosen Splice is a cheap one, where a failed Experiment hands over
        `best`. That gap is the whole value of the choice.
        """
        rest = [c for c in options if c is not best]
        if not rest or SPLICE_CHOICE == "never":
            return None
        weakest = min(rest, key=splice_value)
        # At the Upgrade limit the success is wasted under the printed rule,
        # so every reading Splices here.
        full = len(rat.upgrades) >= cap
        if SPLICE_CHOICE == "always":
            return weakest
        if SPLICE_CHOICE == "when_full":
            return weakest if full else None
        if SPLICE_CHOICE == "cheap":
            return weakest if (full or splice_value(weakest)
                               <= SPLICE_CHOICE_FLOOR) else None
        return None

    def borrow_row(self, rat):
        """Which BORROWABLE row this borrow reads off. See BORROW_RULE."""
        if BORROW_RULE == "flat":
            return 0
        if BORROW_RULE == "worst":
            return 3
        if BORROW_RULE == "borrows":
            return rat.borrows
        if BORROW_RULE == "splices":
            return len(self.splices)
        return len(rat.upgrades)              # "upgrades", the printed game

    def borrow_for(self, rat, need=None):
        """Take the best die the borrower's Upgrade count still allows.

        `need` is how far short of the Target the hand is, which only the
        "decisive" policy consults.
        """
        allowed = BORROWABLE[min(3, self.borrow_row(rat))]
        # Cross-Contamination: "The first time each Rat borrows a die, it may
        # borrow any color regardless of Upgrade count."
        if self.protocol == "cross_contamination" and rat.i not in self.freeborrow:
            self.freeborrow.add(rat.i)
            allowed = BORROWABLE[0]
        if BORROW_POLICY == "never":
            return None
        pool = [(other, d) for other in self.rats if other is not rat
                for d in self.available(other) if d.color in allowed]
        if not pool:
            return None
        pick = min if BORROW_POLICY == "short_cheapest" else max
        lender, die = pick(pool, key=lambda od: EV[od[1].color])
        if BORROW_POLICY == "decisive" and need is not None \
                and EV[die.color] < need:
            # The best die on offer still does not close the gap, so risking
            # it buys a long shot. Decline, and the die stays with its owner.
            return None
        rat.borrows += 1
        die.zone = "borrowed"
        self.lender = lender
        return die

    def resolve_borrowed(self, die, rat):
        """"Roll the borrowed die by itself. On a miss it is banished -
        removed from the game permanently. On a hit or Crit it returns to its
        owner exhausted." """
        if die is None:
            return
        banished = roll(die.color, self.rng) == 0
        if banished and rat is not None and rat.ability == "careful_borrower":
            banished = roll(die.color, self.rng) == 0      # one reroll
        die.zone = "banished" if banished else "exhausted"
        lender = self.lender
        if not banished and lender is not None and lender.ability == "tool_keeper":
            die.zone = "available"
        self.lender = None
        if banished and self.protocol == "cross_contamination" and self.upgrade_deck:
            # "If that die is banished, reveal the top Upgrade and Splice it
            # into the Tyrant."
            for _ in range(CROSS_SPLICE_N):
                if not self.upgrade_deck:
                    break
                extra = self.upgrade_deck.pop()
                self.splices.append(Splice(tyrant_value(extra), splice_cat(extra), splice_effect(extra), splice_colors(extra)))
                if extra[0] == "m":
                    self.splice_mods += 1
        if INDEP_LENDER_PAYOUT and not banished \
                and self.protocol == "independent_funding" and \
                lender is not None and len(lender.upgrades) > len(rat.upgrades):
            # "when a Rat has lent a die to a Rat holding fewer Upgrades, the
            # lender recovers 1 die."
            if INDEP_ON_WIN:
                self.pending_funding = lender   # paid only if the Experiment lands
            else:
                for d in lender.dice:
                    if d.zone == "exhausted":
                        d.zone = "available"
                        break

    def splice_turn(self):
        """Resolve one Experiment. Returns True while the phase continues."""
        if not self.deck:
            return False
        # "Running out of Upgrade cards is not a malfunction - reshuffle the
        # Upgrade discard instead." The discard is every card revealed and not
        # kept, so the Upgrade deck is effectively inexhaustible.
        while len(self.upgrade_deck) < 2:
            # Only the reshuffle can refill the deck, so an empty discard
            # means fewer than the 2 cards this Experiment has to reveal
            # exist, and the phase ends here. Testing for an EMPTY deck
            # instead left one card and an empty discard spinning in a
            # no-op body forever - it cost a 20,000-game cross-tab run.
            if not self.discard:
                return False
            self.upgrade_deck += self.discard
            self.discard = []

        _exp = self.deck.pop()
        # Controlled Failure: "after revealing an Experiment, discard it and
        # reveal the next one instead." Blind - the replacement is unknown -
        # so it is only worth taking on the worst Target the deck prints.
        if self.deck and EXPERIMENT_TARGETS[_exp] >= CONTROLLED_FLOOR \
                and self.use_note("controlled"):
            _exp = self.deck.pop()
        self.exp_effect = EXPERIMENT_EFFECT.get(_exp)
        target = EXPERIMENT_TARGETS[_exp] + TARGET_DELTA
        if self.exp_effect == "burn_two":
            # "Discard the top 2 cards of the Experiment deck face down."
            del self.deck[-2:]
        # Accelerated Trials: Experiments with printed Target 4+ have -1 Target.
        accelerated = self.protocol == "accelerated_trials" and target >= ACCEL_FLOOR
        if accelerated:
            target -= 1
        self.accel_cost = accelerated and not ACCEL_COST_BEFORE
        options = [self.upgrade_deck.pop(), self.upgrade_deck.pop()]
        if self.exp_effect == "rereveal" and len(self.upgrade_deck) >= 2:
            # "Discard the revealed Upgrades and reveal 2 new Upgrades.
            # These become the Upgrades for this Experiment."
            self.discard += options
            options = [self.upgrade_deck.pop(), self.upgrade_deck.pop()]
        if self.exp_effect == "extra_upgrade" and self.upgrade_deck:
            # Structural Stress Trial: "Reveal 1 additional Upgrade."
            options.append(self.upgrade_deck.pop())
        if (self.protocol == "questionable_methodology" and target >= METHODOLOGY_FLOOR
                and (METHODOLOGY_FORCED or len(self.splices) < 4) and self.upgrade_deck):
            # Feed the Tyrant the better Upgrade in exchange for an easier
            # Experiment and a fresh reveal.
            strongest = max(options, key=splice_value)
            self.splices.append(Splice(tyrant_value(strongest), splice_cat(strongest),
                                       splice_effect(strongest), splice_colors(strongest)))
            if strongest[0] == "m":
                self.splice_mods += 1
            options.remove(strongest)
            options.append(self.upgrade_deck.pop())
            target = max(1, target + METHODOLOGY_DELTA)
        if any(kind == "s" for kind, _ in options):
            # Successful Integration: "ignore the +1 Target from revealing a
            # Specimen." NOTES_POLICY decides whether it is worth the card.
            if self.spend_note(target) and self.use_note("integration"):
                pass
            else:
                target += 1

        # Policy: pick the Rat with the most dice ready, then the best dice.
        # Redundant Organs blocks its holder from acting twice in a row.
        eligible = [r for r in self.rats if not r.down
                    and not (r is self.last_active and r.has("no_streak"))]
        if not eligible:
            eligible = [r for r in self.rats if not r.down]
        rat = max(
            eligible,
            # A READY Red, not merely a Red. Under RED_COSTS_REC="afford"
            # Red can be off the table with its holder unchanged, and
            # without red_down here the policy preferred a Rat for a die it
            # could not roll, ahead of a Rat with more dice ready. That cost
            # the withheld-Red arm about a point of its own measurement.
            # Neutral when the dial is off: red_down is then always False.
            key=lambda r: (r is self.red_holder and not self.red_aside
                           and not getattr(self, "red_down", False),
                           len(self.available(r)),
                           sum(EV[d.color] for d in self.available(r))),
        )
        previous = self.last_active
        self.last_active = rat
        eff = getattr(self, "exp_effect", None)
        if eff == "flip_side":
            rat.side = 1 - rat.side if rat.side < 2 else rat.side
        elif eff == "need_yellow" and not any(
                d.color == "yellow" for d in self.available(rat)):
            target += 1                       # "If unable, increase Target by 1"
        elif eff == "need_green" and len(options) > 1 and not any(
                d.color == "green" for d in self.available(rat)):
            # Rapid Response Trial: "discard the stronger revealed Upgrade
            # and continue the Experiment." Discarded, not removed from the
            # game - it comes back on the next reshuffle.
            _dropped = max(options, key=splice_value)
            options.remove(_dropped)
            self.discard.append(_dropped)
        elif eff == "need_purple" and not any(
                d.color == "purple" for d in self.available(rat)):
            # "Discard this Experiment and draw another one."
            if self.deck:
                _n = self.deck.pop()
                self.exp_effect = EXPERIMENT_EFFECT.get(_n)
                eff = self.exp_effect
                target = EXPERIMENT_TARGETS[_n] + TARGET_DELTA
        if (INDEP_ROUTINE_CEIL and self.protocol == "independent_funding"
                and target <= INDEP_ROUTINE_CEIL):
            for d in pick_exhaust(rat.dice, INDEP_ROUTINE_DICE, self.rng,
                                  PROTOCOL_COLOR["independent_funding"]):
                d.zone = "exhausted"
        if accelerated and ACCEL_COST_BEFORE:
            # "Exhaust 2 of the active Rat's available dice" - billed before
            # the attempt, while the Rat still has dice to lose.
            for d in pick_exhaust(rat.dice, ACCEL_DICE, self.rng,
                                  PROTOCOL_COLOR["accelerated_trials"]):
                d.zone = "exhausted"
        if rat.ability == "prepared" and previous is not None and previous is not rat:
            for d in rat.dice:
                if d.zone == "exhausted":
                    d.zone = "available"
                    break
        # Self-Sufficient: forgo borrowing and Red for a Target reduction,
        # but only when this Rat's own dice can cover the lower Target. Taken
        # unconditionally it costs more than the -1 is worth.
        solo_rat = False
        if rat.ability == "self_sufficient":
            own = sum(EV[d.color] for d in self.available(rat))
            if own >= target - 1:
                solo_rat = True
                target = max(1, target - 1)

        # "At the start of the next turn, after the active Rat has been
        # chosen, place the set-aside Red on any non-active Rat." So the turn
        # after Red is used, the active Rat cannot possibly hold it - Red is
        # available every other turn at best, not every turn.
        if self.red_aside:
            others = [r for r in self.rats if r is not rat and not r.down]
            if others:
                self.red_holder = self.rng.choice(others)
            self.red_aside = False
        has_red = self.red_holder is rat and not getattr(
            self, "red_down", False)
        if eff == "no_red":
            # "Place the Red die on the active Rat. Red cannot be used."
            self.red_holder = rat
            has_red = False

        if eff == "containment":
            # "You may choose to reduce the Target by 2. If you do, before
            # committing, roll a Yellow die. On a hit or Crit, banish one
            # available Blue die. Otherwise, banish that Yellow die."
            # Taken when the Rat's own dice look short of the printed Target,
            # which is when two off the Target is worth a die.
            gamble = next((d for d in self.available(rat)
                           if d.color == "yellow"), None)
            own = sum(EV[d.color] for d in self.available(rat))
            if gamble is not None and own < target:
                target = max(1, target - 2)
                if roll("yellow", self.rng):
                    victim = next((d for d in self.available(rat)
                                   if d.color == "blue"), gamble)
                else:
                    victim = gamble
                victim.zone = "banished"
        if eff == "methodology" and len(options) > 1:
            # "You may reduce the Target to 0. If you do, take the weaker
            # revealed Upgrade and Splice the stronger." Taken when the
            # Target is out of reach: a certain Upgrade beats a likely
            # failure, which would hand the Tyrant that card anyway.
            own = sum(EV[d.color] for d in self.available(rat))
            if own < target - 1:
                strongest = max(options, key=splice_value)
                self.splices.append(Splice(tyrant_value(strongest),
                                           splice_cat(strongest),
                                           splice_effect(strongest),
                                           splice_colors(strongest)))
                if strongest[0] == "m":
                    self.splice_mods += 1
                options.remove(strongest)
                target = 0
        excluded = None
        if eff == "exclude_die":
            # "Randomly select one available die belonging to the active Rat.
            # That die cannot be committed to this Experiment."
            free = self.available(rat)
            if free:
                excluded = self.rng.choice(free)
        successes = 0
        committed = []
        rolled = []          # (die, value) so a side can reroll one
        used_red = False
        borrowed = None
        if PHASE_CONCEDE:
            # Commit nothing, roll nothing, borrow nothing: the Experiment
            # fails and the Tyrant eats the revealed card. Jumping here
            # spends no dice and no RNG, which is the whole point - the
            # Rats arrive with every die they started with.
            target = 1
        cap_dice = 2 if eff == "max_two" else None
        specimen_up = any(kind == "s" for kind, _ in options)
        phases = STR_PHASES + (1 if (rat.ability == "experimental" and specimen_up) else 0)
        if PHASE_CONCEDE:
            phases = 0
        if eff in ("str_one", "no_phase_two"):
            phases = 1          # Endurance Trial: STR 1. Resource Depletion:
                                # no further dice in the second phase, which
                                # with nothing new to commit is the same thing.
        for phase in range(phases):
            if successes >= target:
                break
            pool = pick_order(self.available(rat), self.rng)
            if excluded is not None:
                pool = [d for d in pool if d is not excluded]
            if eff == "three_colors" and phase == 0:
                # "Committed dice must include 3 different colors" - lead with
                # one of each, strongest first, then fill normally.
                seen, spread = set(), []
                for d in pool:
                    if d.color not in seen:
                        seen.add(d.color)
                        spread.append(d)
                pool = spread + [d for d in pool if d not in spread]
            if phase == 0:
                take = []
                expected = 0.0
                for d in pool:
                    if expected >= target:
                        break
                    if cap_dice is not None and len(take) >= cap_dice:
                        break          # Workspace Efficiency Study: 2 dice
                    take.append(d)
                    expected += EV[d.color]
                # Secondary Brain forbids its holder the Red die.
                if expected < target and has_red and \
                        not rat.has("no_red") and not solo_rat:
                    used_red = True
                    expected += EV["red"]
                # Still short: borrow one die from another Rat. Extra Limbs
                # forbids its holder from borrowing at all.
                if expected < target and borrowed is None and \
                        not rat.has("no_borrow") and not solo_rat:
                    borrowed = (None if eff == "no_borrow"
                                else self.borrow_for(rat, target - expected))
            elif PHASE2_POLICY == "extra_die":
                take = pool[:1]  # second Strategy phase: one more die
            elif PHASE2_POLICY == "push":
                # Rerolling a miss is free: it scored nothing to lose.
                again = [k for k, (d, v) in enumerate(rolled) if v == 0]
                hits = [k for k, (d, v) in enumerate(rolled) if v == 1]
                # Commit further dice alongside them until the throw is
                # expected to cover what is still missing.
                extra = []
                expected = successes + sum(EV[rolled[k][0].color] for k in again)
                for d in [d for d in pool if d.zone == "available"]:
                    if expected >= target:
                        break
                    extra.append(d)
                    expected += EV[d.color]
                # Borrowing is not tied to the first roll either: one die for
                # the whole Experiment, whenever the Rat finds itself short.
                borrow_now = None
                if expected < target and borrowed is None and \
                        not rat.has("no_borrow") and not solo_rat:
                    borrowed = borrow_now = self.borrow_for(
                        rat, target - expected)
                    if borrow_now is not None:
                        expected += EV[borrow_now.color]
                # A thrown die comes back as at most a Crit. If that ceiling
                # still falls short, trading basic hits is the only way left
                # to find one - worth it only if enough of them get there.
                ceiling = (successes + sum(2 - rolled[k][1] for k in again)
                           + 2 * len(extra) + (2 if borrow_now is not None else 0))
                if ceiling < target:
                    for k in hits:
                        again.append(k)
                        ceiling += 1
                        if ceiling >= target:
                            break
                    else:
                        again = [k for k in again if rolled[k][1] == 0]
                # Everything chosen above goes in the cup together.
                for k in again:
                    die, old_value = rolled[k]
                    fresh = roll(die.color, self.rng)
                    successes += fresh - old_value
                    rolled[k] = (die, fresh)
                for d in extra:
                    value = roll(d.color, self.rng)
                    successes += value
                    rolled.append((d, value))
                    d.zone = "exhausted"
                    committed.append(d)
                if borrow_now is not None:
                    successes += roll(borrow_now.color, self.rng)
                continue
            else:
                # Reroll what was not worth banking. A miss is always worth
                # rerolling; a basic hit only on a die whose EV beats the 1 it
                # already scored, and only while the Target is still short.
                again = [(die, v) for die, v in rolled if v == 0]
                if PHASE2_POLICY == "reroll_unbanked":
                    again += [(die, v) for die, v in rolled
                              if v == 1 and EV[die.color] > 1.0]
                if not again:
                    break
                for die, old_value in again:
                    fresh = roll(die.color, self.rng)
                    successes += fresh - old_value
                    for k, (d2, v2) in enumerate(rolled):
                        if d2 is die:
                            rolled[k] = (die, fresh)
                            break
                continue
            if not take and not used_red:
                break
            for d in take:
                value = roll(d.color, self.rng)
                if (eff == "reroll_pb" and phase == 0 and value
                        and d.color in ("purple", "blue")):
                    # "Hits and Crits on Purple and Blue dice in the first
                    # Strategy phase must be rerolled."
                    value = roll(d.color, self.rng)
                successes += value
                rolled.append((d, value))
                d.zone = "exhausted"
                committed.append(d)
            if used_red and phase == 0:
                successes += roll("red", self.rng)
                # Red is set aside, not exhausted, and moves to a non-active
                # Rat at the start of the next turn.
                self.red_aside = True
                # Red Means Go: "place it directly on any non-active Rat
                # rather than setting it aside." Two things come with that -
                # Red skips the aside turn, so it is ready NEXT turn rather
                # than the one after, and the Rat is chosen rather than
                # random. The active-Rat policy prefers whoever holds a
                # ready Red, so this also steers the next turn.
                standing = [r for r in self.rats
                            if r is not rat and not r.down]
                if standing and self.hold_note("red_means_go") \
                        and self.use_note("red_means_go"):
                    self.red_holder = max(
                        standing,
                        key=lambda r: (len(self.available(r)),
                                       sum(EV[d.color]
                                           for d in self.available(r))))
                    self.red_aside = False
            if borrowed is not None and phase == 0:
                successes += roll(borrowed.color, self.rng)

        # Jury-Rig: reroll one miss. Fine Tuning: reroll a basic hit, keeping
        # the original if the reroll is worse.
        if rat.ability == "jury_rig" and successes < target:
            for d, v in rolled:
                if v == 0:
                    successes += roll(d.color, self.rng)
                    break
        elif rat.ability == "fine_tuning" and successes < target:
            for d, v in rolled:
                if v == 1:
                    successes += max(0, roll(d.color, self.rng) - 1)
                    break

        # The borrowed die is rolled again by itself; a miss banishes it.
        self.borrowed_this_turn = borrowed is not None
        self.resolve_borrowed(borrowed, rat)

        best = max(options, key=splice_value)
        # The card not taken or Spliced is discarded, and the discard is
        # reshuffled when the Upgrade deck runs dry.
        self.discard += [c for c in options if c is not best]
        if successes >= target and eff == "tyrant_minus_2":
            # Degraded Tissue Study: "If successful, reduce the Prototyrant's
            # Health dial by 2."
            self.health = max(0, self.health - 2)
        if successes >= target:
            # Questionable Procurement lets the first Specimen sit outside the
            # 3-Upgrade limit.
            cap = (UPGRADE_CAP + 1
                   if self.protocol == "questionable_procurement"
                   else UPGRADE_CAP)
            chosen = self.choose_splice(rat, options, best, cap)
            if chosen is not None:
                # "Instead of just choosing to take an upgrade, you can
                # choose whether to take the upgrade or splice one of them
                # onto the tyrant" - Jon, 2026-11-18. Both revealed cards
                # leave: the chosen one onto the Tyrant at its FULL value,
                # the other to the discard. The Rat gains nothing, and the
                # phase moves a step closer to the battle.
                if chosen in self.discard:
                    self.discard.remove(chosen)
                fresh = Splice(tyrant_value(chosen),
                               splice_cat(chosen),
                               splice_effect(chosen),
                               splice_colors(chosen))
                if SPLICE_CHOICE_CLOCK == "replace" and self.splices:
                    # Spliced OVER the Tyrant's biggest card, so the track
                    # does not grow and the clock does not tick. This is the
                    # reading that makes the choice cost only the Upgrade.
                    top = max(range(len(self.splices)),
                              key=lambda i: self.splices[i].value)
                    self.splices[top] = fresh
                else:
                    if SPLICE_CHOICE_CLOCK == "free":
                        self.volunteered += 1
                    self.splices.append(fresh)
                if chosen[0] == "m":
                    self.splice_mods += 1
            # A chosen Splice forgoes the Upgrade, so `took` is False and the
            # block below discards `best`. An owed Research Note is NOT paid
            # off by it: the debt is "forgo the next Upgrade a completed
            # Experiment earns", and this Experiment earned none.
            took = chosen is None and len(rat.upgrades) < cap
            if took and self.owed_upgrade:
                # The printed price of a Research Note, paid here: the Rat
                # forgoes the Upgrade this Experiment earned it.
                self.owed_upgrade -= 1
                took = False
            if took and self.worked < NOTES_INSTEAD:
                # The fork: bank a Research Note instead of the Upgrade. The
                # card the Rat does not take is discarded below, as it is at
                # the Upgrade limit.
                self.worked += 1
                # A traded Upgrade banks the first Note not already held.
                if NOTE_REWARDS:
                    spare = [k for k in NOTE_ORDER if k not in self.note]
                    if spare:
                        self.grant_note(spare[0])
                else:
                    self.notes += 1
                took = False
            if took:
                rat.upgrades.append(Upgrade(rat_value(best),
                                            splice_effect(best),
                                            splice_name(best),
                                            splice_cat(best), best))
                if best[0] == "m":
                    rat.take_mod(best[1])
                if best[0] == "s":
                    rat.specimens += 1
            else:
                # At the Upgrade limit the Rat keeps nothing, so the card it
                # could not take is discarded. It was held out of the discard
                # above as the card to be taken, and without this it left the
                # game entirely.
                self.discard.append(best)
            if eff == "retrofit" and rat.upgrades and chosen is None:
                # "If successful, you may swap one of the active Rat's
                # Upgrades with one of the revealed Upgrades. Specimens
                # cannot be swapped." Resolved after the take, because the
                # card pays at the Upgrade limit: there the Rat keeps
                # nothing, so the stronger revealed card is still on offer.
                mine = [u for u in rat.upgrades
                        if u.name not in SPECIMEN_NAMES]
                offer = [c for c in options
                         if c[0] != "s" and not (took and c is best)]
                if mine and offer:
                    worst = min(mine, key=lambda u: u.value)
                    pick = max(offer, key=splice_value)
                    # LIKE WITH LIKE: both sides of this comparison have
                    # to be Rat values, or a non-zero RAT_VALUE_DELTA makes
                    # every swap look like an upgrade.
                    if rat_value(pick) > worst.value:
                        rat.upgrades.remove(worst)
                        if worst.card is not None:
                            self.discard.append(worst.card)
                        if worst.name in MOD_NAMES:
                            rat.drop_mod(worst.card)
                        rat.upgrades.append(Upgrade(rat_value(pick),
                                                    splice_effect(pick),
                                                    splice_name(pick),
                                                    splice_cat(pick), pick))
                        if pick[0] == "m":
                            rat.take_mod(pick[1])
                        # The swapped-in card left the discard; the one that
                        # came off the Rat takes its place there.
                        if pick in self.discard:
                            self.discard.remove(pick)
            if accelerated:
                # "After completing one, exhaust 2 of the active Rat's
                # available dice."
                for d in pick_exhaust(rat.dice, 2, self.rng,
                                      PROTOCOL_COLOR["accelerated_trials"]):
                    d.zone = "exhausted"
        else:
            # Acceptable Losses: "choose which revealed Upgrade is Spliced."
            # The Tyrant otherwise eats `best`, which is the same card the
            # Rat would have taken on a success, so the card is worth the
            # gap between the strongest revealed Upgrade and the weakest.
            victim = best
            rest = [c for c in options if c is not best]
            if rest:
                weakest = min(rest, key=splice_value)
                if splice_value(weakest) < splice_value(best) \
                        and self.use_note("losses"):
                    victim = weakest
                    if victim in self.discard:
                        self.discard.remove(victim)
                    self.discard.append(best)
            self.splices.append(Splice(tyrant_value(victim),
                                       splice_cat(victim),
                                       splice_effect(victim),
                                       splice_colors(victim)))
            if victim[0] == "m":
                self.splice_mods += 1

        # Hypermetabolism burns a die every Experiment its holder attempts.
        if rat.has("burn_die"):
            # Hypermetabolism is Senses, so it eats a purple.
            for d in pick_exhaust(rat.dice, 1, self.rng, "purple"):
                d.zone = "exhausted"

        recovery = rat.effective_rec()
        if RED_COSTS_REC == "always" and used_red:
            # One REC slot, spent on getting Red back rather than on the
            # Rat's own dice. Floored at 0: a Rat with REC 1 that commits
            # Red recovers nothing that turn.
            recovery = max(0, recovery - 1)
        elif RED_COSTS_REC == "afford":
            if used_red:
                # Committing Red exhausts it. It is nobody's until paid for.
                self.red_down = True
            if getattr(self, "red_down", False) \
                    and recovery >= RED_AFFORD_FLOOR:
                # The slot buys Red back off the table. It still goes to a
                # non-active Rat on the next turn - red_aside does that.
                self.red_down = False
                recovery = max(0, recovery - RED_AFFORD_COST)
        elif RED_COSTS_REC and used_red:
            recovery = max(0, recovery - 1)      # legacy True == "always"
        if rat.ability == "experimental" and specimen_up:
            recovery += 1
        if rat.ability == "adaptation" and successes >= target:
            recovery += rat.specimens
        if self.protocol == "shared_equipment" and successes >= target:
            # "After completing an Experiment, the active Rat may exchange one
            # personal die with one Equipment die." The Equipment dice are
            # never exhausted by this Rat's turn, so a completed Experiment
            # effectively buys back one die.
            recovery += SHARED_EQUIP_RECOVER
        for d in committed[:recovery]:  # Recover equal to REC
            d.zone = "available"
        lender = getattr(self, "pending_funding", None)
        if lender is not None:
            self.pending_funding = None
            if successes >= target:
                for d in lender.dice:
                    if d.zone == "exhausted":
                        d.zone = "available"
                        break
        if getattr(self, "accel_cost", False) and (successes >= target or ACCEL_COST_ALWAYS):
            # Accelerated Trials bills the active Rat's available dice.
            for d in pick_exhaust(rat.dice, ACCEL_DICE, self.rng,
                                  PROTOCOL_COLOR["accelerated_trials"]):
                d.zone = "exhausted"
        self.claim_notes(rat, successes >= target, committed, used_red)
        self.experiments += 1
        return len(self.splices) - self.volunteered < 5

    # ------------------------------------------------------------------
    # Tyrant Battle
    # ------------------------------------------------------------------
    def start_battle(self):
        """Carve the Tyrant's six dice out of the Rats' own pool.

        There is no alternative: the box holds 17 dice and the Rats own 16.
        """
        # Each Modification the Tyrant holds may be tapped once in the battle.
        self.tyrant_taps = self.splice_mods
        self.round_no = 0
        # NO CARD IS FLIPPED, so there is no commit color until the Tyrant
        # has attacked once. See FIRST_ATTACK_FREE.
        self.attack_color = (None if FIRST_ATTACK_FREE else
                             ATTACK_COLORS[self.rng.randrange(ATTACK_COUNT)])
        need = []
        for color, count in TYRANT_NEED:
            need += [color] * count
        need = need[:self.tyrant_pool]
        for color, count in [(c, need.count(c)) for c in
                             sorted(set(need), key=need.index)]:
            alive = [d for r in self.rats for d in r.dice
                     if d.color == color and d.zone not in ("banished", "tyrant")]
            banished = [d for r in self.rats for d in r.dice
                        if d.color == color and d.zone == "banished"]
            for _ in range(count):
                pick = None
                if alive:
                    pick = alive.pop(0)
                elif banished:
                    pick = banished.pop(0)
                if pick is not None:
                    pick.zone = "tyrant"
                    self.tyrant_dice.append(pick)
        # Every surviving personal die joins the shared pool, all available.
        for r in self.rats:
            for d in r.dice:
                if d.zone == "exhausted":
                    d.zone = "available"
        self.rng.shuffle(self.splices)

    def shared_pool(self):
        return [d for r in self.rats for d in r.dice if d.zone == "available"]

    def splice_breaks(self, s):
        """A breaking Splice banishes a die of its own color.

        Its printed effect is NOT used. An earlier draft had it fire once as
        a parting shot; that was cut because the effects are ongoing or
        attack-time modifiers with nothing to attach to at the moment the
        card dies - and this function never implemented it anyway, so every
        measurement was already taken without it.
        """
        self.last_destroyed = s.colors
        for _ in range(BREAK_BANISH):
            pool = self.shared_pool()
            if not pool:
                pool = [d for r in self.rats for d in r.dice
                        if d.zone == "exhausted"]
            if not pool:
                return
            match = [d for d in pool if d.color in s.colors]
            (match or pool)[0].zone = "banished"

    def wall_queue(self):
        """The printed Values still standing, in the order damage meets them."""
        return [sp.value for sp in self.track()]

    def front_requirement(self):
        """The Value the next Splice needs, or None once they are all down."""
        front = self.track()
        return front[0].value if front else None

    def damage_tyrant(self, dmg):
        """A blow meets a Splice's printed Value or bounces off entirely.

        This is the rule a Rat's Upgrades already used, applied to the
        Tyrant: no card is ever left part-damaged. Overflow from a broken
        Splice carries on and may break the next one too; whatever survives
        all five comes off the core Health.

        THE OUTER LAYER COMES FIRST AND IT CHIPS. It is not a Splice: the
        card says to step the die down one space per point of damage, so a
        blow smaller than what is left takes what it can and stops there
        rather than bouncing. Only once the layer is gone in the same attack
        does the remainder reach a Splice - which is the point of it, and
        why a point of layer is worth more than a point of core: the five
        Splices keep their full Values, and the dice those Values draw, for
        the whole time it stands.
        """
        if self.buff > 0:
            take = min(self.buff, dmg)
            self.buff -= take
            dmg -= take
            if self.buff > 0 or dmg <= 0:
                return
        for s in self.track():
            if dmg < s.value:
                return                      # bounced: the attack is wasted
            s.damage = s.value              # destroyed outright
            dmg -= s.value
            self.splice_breaks(s)
        if dmg > 0:
            self.health = max(0, self.health - dmg)

    def rat_dice_cap(self, rat):
        """How many dice the attacking Rat may commit.

        "six" is the current rule: up to 6 from the shared pool.

        "highest_upgrade" is the proposed variant - the Rat may commit dice up
        to the Value of its highest Upgrade, tapped or not, with a minimum of
        2 if it holds none. That mirrors the Tyrant's own draw rule and makes
        an Upgrade do double duty: armor, and permission to roll dice.
        """
        if self.dice_rule == "six":
            return RAT_DICE_CAP
        if not rat.upgrades:
            return 2
        return min(6, max(2, max(u.value for u in rat.upgrades)))

    def commit_for_splice(self, cap):
        """Pick up to `cap` dice from the shared pool, honoring the leftmost
        Splice's color requirement when color_rule is on.

        The Rat takes its strongest dice, then - if the requirement is not
        met - swaps its weakest committed die for one of the required color.
        When no die of that color is available it needs a pair of one other
        color instead, which six strong dice almost always already contain.
        Buff HP and the Tyrant's own Health carry no requirement.
        """
        avail = pick_order(self.shared_pool(), self.rng)
        pick = avail[:cap]
        if self.color_rule == "off":
            return pick
        front = self.track()
        if self.color_rule == "attack_only":
            need = [self.attack_color] if self.attack_color else []
            return self._satisfy(pick, avail, need, cap, both=False)
        full = self.color_rule == "both_full"
        by_card = self.color_rule == "both_attack"
        if not front:
            # Tyrant Health: none, or under both_full it carries the color
            # of the last Splice destroyed.
            if by_card:
                # No card revealed yet is no color, not a color of None.
                need = [self.attack_color] if self.attack_color else []
            elif not (full and self.last_destroyed):
                return pick
            else:
                need = list(self.last_destroyed)
        else:
            need = list(front[0].colors)
        if self.color_rule == "either":
            need = [need[0]] if len(need) == 1 else need
        both = self.color_rule in ("both", "both_full", "both_attack")
        return self._satisfy(pick, avail, need, cap, both)

    def _satisfy(self, pick, avail, need, cap, both):
        """Make `pick` meet the color requirement `need`: one die of the
        color, or a same-color pair when none of it is available."""
        if not need:
            return pick
        rest = [d for d in avail if d not in pick]
        colors_needed = need if (both and len(need) > 1) else [None]
        for want in colors_needed:
            wanted = [want] if want else need
            if any(d.color in wanted for d in pick):
                continue
            cand = [d for d in rest if d.color in wanted]
            if cand:
                # swap the weakest committed die for the required color
                if len(pick) >= cap and pick:
                    rest.append(pick.pop())
                chosen = cand[0]
                pick.append(chosen)
                rest.remove(chosen)
            else:
                # none of that color available: need a same-color pair
                counts = {}
                for d in pick:
                    counts[d.color] = counts.get(d.color, 0) + 1
                if not any(n >= 2 for n in counts.values()):
                    for d in rest:
                        if d.color in counts:
                            if len(pick) >= cap and pick:
                                rest.append(pick.pop())
                            pick.append(d)
                            break
        return pick

    def recover_pick(self, rolled, keep):
        """Which committed dice come back to the shared pool.

        Every recovered die returns to the same pool, so with no other rule
        the choice is trivial: take the strongest. The alternatives are
        candidate rules for giving that choice some weight.

          strongest  - the current rule, and the only sensible play under it
          misses     - only dice whose final roll was a MISS come back; dice
                       that scored are spent. Strong dice rarely miss, so
                       committing them becomes a real, lasting cost.
          one_each   - at most one die of each color
          purple_2   - REC is a budget; a Purple die costs 2 of it
        """
        ranked = [d for d, _ in rolled]                  # strongest first
        if self.rec_rule == "misses":
            return [d for d, v in rolled if v == 0][:keep]
        if self.rec_rule == "one_each":
            out, seen = [], set()
            for d in ranked:
                if d.color not in seen and len(out) < keep:
                    out.append(d)
                    seen.add(d.color)
            return out
        if self.rec_rule == "hit_costs_2":
            # REC is a budget: a die that scored costs 2 to recover, a miss
            # costs 1. Spending strong dice is now a choice with a price.
            out, budget = [], keep
            for d, v in rolled:
                cost = 2 if v > 0 else 1
                if cost <= budget:
                    out.append(d)
                    budget -= cost
            return out
        if self.rec_rule == "crit_spent":
            # A die that rolled a Crit is spent this turn and cannot return.
            return [d for d, v in rolled if v < 2][:keep]
        if self.rec_rule == "purple_2":
            out, budget = [], keep
            for d in ranked:
                cost = 2 if d.color == "purple" else 1
                if cost <= budget:
                    out.append(d)
                    budget -= cost
            return out
        return ranked[:keep]

    def front_effect(self):
        """Always nothing: on the Tyrant a Splice is only its Value.

        It never taps and its printed effect is never used. An earlier rule
        had the frontmost Splice fire free on every attack, which compounded
        over a long fight until the win rate collapsed from 62%% to 16%% -
        inert or lethal with nothing in between. Kept as a method so the
        callers that unpack an effect tuple need no special case.
        """
        return NO_EFFECT

    def track(self):
        """Surviving Splices, left to right.

        The track is Buff HP, then the five Splices in random order, then the
        Health dial - so damage chews through them in the order they were laid
        down, and the leftmost surviving card is whichever that happens to be.
        rules/bat.html agrees and has for some time - "runs the five shuffled
        Splices, then Health. That is the order damage has to chew through" -
        and the phrase this note used to quote, "then its Defense Splices",
        is no longer anywhere in the rulebook.
        """
        return [s for s in self.splices if s.alive]

    def battle_round(self):
        self.round_no = getattr(self, "round_no", 0) + 1
        # "Untap. Every Upgrade tapped last round untaps now."
        for r in self.rats:
            for u in r.upgrades:
                u.tapped = False
        standing = [r for r in self.rats if not r.down]
        if not standing:
            return False
        # Under the proposed rule the attacker's dice are gated by its best
        # Upgrade, so the choice of attacker matters: lead with the Rat that
        # can actually roll. Under the current rule every Rat rolls 6, so this
        # falls back to picking the healthiest.
        if self.attacker_policy == "best_roller":
            rat = max(standing, key=lambda r: (self.rat_dice_cap(r), r.hp))
        else:
            rat = max(standing, key=lambda r: (r.hp, self.rat_dice_cap(r)))

        cap = self.rat_dice_cap(rat)
        if self.commit_policy == "conserve":
            # Commit only what will come back, so nothing is lost for good.
            cap = min(cap, rat.effective_rec() + self.battle_rec_bonus)
        elif self.commit_policy == "threshold":
            # Against a wall, dice below its Value are wasted entirely, so
            # commit enough to clear it and no more. Against the Buff dial or
            # bare Health there is no wall, so fall back to conserving.
            need = self.front_requirement()
            if need is None:
                cap = min(cap, rat.effective_rec() + self.battle_rec_bonus)
            else:
                avail = pick_order(self.shared_pool(), self.rng)
                total = EV_REROLL["red"]        # Red rides along for free
                want = None
                for i, d in enumerate(avail[:cap], start=1):
                    total += EV_REROLL[d.color]
                    if total >= need * policy_value(THRESHOLD_MARGIN, self):
                        want = i
                        break
                # Out of reach even at full commitment: swing anyway, because
                # stalling just hands the Tyrant free attacks.
                cap = want or cap
        elif self.commit_policy == "chain":
            # Spend to break as many consecutive walls as this throw can
            # afford. Costs more dice than taking them one at a time, but
            # saves rounds off the clock and Tyrant attacks.
            walls = self.wall_queue()
            avail = sorted(self.shared_pool(), key=lambda d: -EV[d.color])
            if not walls:
                cap = min(cap, rat.effective_rec() + self.battle_rec_bonus)
            else:
                running, targets = 0, []
                for v in walls:
                    running += v
                    targets.append(running)
                total, want = EV_REROLL["red"], None
                reached = 0
                for i, d in enumerate(avail[:cap], start=1):
                    total += EV_REROLL[d.color]
                    while reached < len(targets) and \
                            total >= targets[reached] * policy_value(
                                THRESHOLD_MARGIN, self):
                        reached += 1
                        want = i
                cap = want or cap
        pool = self.commit_for_splice(cap)
        spent = sum(1 for d in rat.dice if d.zone == "exhausted")
        # NOTE_REWARDS off is a reproduction of the pooled model, so the
        # trigger it ran on comes with it: "short" is a named-card policy.
        short = (NOTE_REWARDS and RESILIENCE_TRIGGER == "short"
                 and len(pool) < cap and spent >= RESILIENCE_FLOOR)
        if (not pool or short) and self.use_note("resilience"):
            # Unexpected Resilience: "recover all of that Rat's dice", or
            # RESILIENCE_DICE of them where the card caps the number.
            back = [d for d in rat.dice if d.zone == "exhausted"]
            if RESILIENCE_DICE >= 0:
                back = sorted(back, key=lambda d: -EV[d.color])
                back = back[:RESILIENCE_DICE]
            for d in back:
                d.zone = "available"
            # Re-pick through commit_for_splice, NOT a raw sort by EV: the
            # leftmost Splice's colour requirement applies to this throw
            # like any other. The raw sort was here from the start and was
            # harmless only because the branch never fired - the first
            # trigger that reached it handed the Rat a colour-illegal pool
            # and read +7 for a single recovered die.
            pool = self.commit_for_splice(cap)
        if not pool:
            return False

        rolled = [(d, roll(d.color, self.rng)) for d in pool]
        for i, (d, value) in enumerate(rolled):
            if value == 0:  # STR 2: reroll each miss once
                rolled[i] = (d, roll(d.color, self.rng))
        dmg = sum(v for _, v in rolled)

        # "Either tap one Upgrade or commit Red - not both", and a tapped
        # Upgrade cannot soak the Tyrant's reply.
        #
        # Because the Tyrant destroys at most one Upgrade with no carryover,
        # every untapped Upgrade blocks a whole attack outright. So the last
        # one is never worth tapping - spending it would expose the Rat's
        # Health - and a spare is only worth tapping when its effect beats
        # Red's 1.17 average damage.
        tappable = [u for u in rat.upgrades
                    if not u.tapped] if self.card_effects else []
        # Cross-Species Compatibility: "once during the Tyrant battle, the
        # active Rat may tap an Upgrade held by another surviving Rat." Only
        # from a Rat that keeps a blocker afterwards, by the same rule that
        # stops this Rat spending its last one: untapped, an Upgrade blocks
        # a whole attack outright, so the last is never worth tapping.
        lent = []
        if self.card_effects and self.hold_note("compatibility"):
            for other in self.rats:
                if other is rat or other.down:
                    continue
                free = [u for u in other.upgrades if not u.tapped]
                if self.tapped_defends or len(free) > 1:
                    lent += free
        tap_soak = 0
        # Three options: tap an Upgrade for damage, tap one for defense, or
        # commit Red for its 1.17 average. Pick whichever is worth most.
        # When a tapped Upgrade still defends, tapping costs nothing, so the
        # Rat will reach for it far more readily; otherwise the last Upgrade
        # is never worth spending, because untapped it blocks a whole attack.
        # Value every way a card can pay, in damage-equivalent terms:
        #   damage added; damage prevented (soaking, or removing the Tyrant's
        #   successes - the same thing from the Rat's side); and dice
        #   recovered, which are worth about a point of damage each since a
        #   die contributes ~1.1 damage and the pool is the real constraint.
        def bonus_for(u):
            if self.tap_bonus == "all":
                return 1
            if self.tap_bonus == "mobility_senses" and u.cat in ("Mobility",
                                                                 "Senses"):
                return 1
            return 0

        options = []
        for u in tappable + lent:
            own = any(u is t for t in tappable)
            dmg_v = u.effect[0] + bonus_for(u)
            def_v = u.effect[1] + u.effect[2]
            rec_v = u.effect[4] * EV_REROLL["green"]
            if dmg_v:
                options.append((dmg_v, "dmg", u, own))
            if def_v:
                options.append((def_v + bonus_for(u), "soak", u, own))
            if rec_v:
                options.append((rec_v + bonus_for(u), "recover", u, own))
        spare = self.tapped_defends or len(tappable) > 1
        # A Rat's own last Upgrade is never worth tapping. A borrowed one
        # came from a Rat that keeps a blocker, so it needs no such spare.
        offer = [o for o in options if spare or not o[3]]
        best = max(offer, key=lambda o: o[0]) if offer else None
        # Tapping normally forgoes Red, so an effect must beat Red's 1.17
        # average to be worth it. Under "free" there is nothing to forgo, so
        # any positive effect is worth tapping.
        floor = 0 if self.tap_bonus == "free" else EV_REROLL["red"]
        if best is not None and best[0] > floor:
            _, kind, card, own = best
            if not own:
                self.use_note("compatibility")
            card.tapped = True
            if self.tap_bonus == "free":
                dmg += roll("red", self.rng)
            if kind == "dmg":
                dmg += card.effect[0] + bonus_for(card)
            elif kind == "soak":
                tap_soak = card.effect[1] + card.effect[2]
                dmg += bonus_for(card) + roll("red", self.rng)
            else:
                recovered = card.effect[4]
                for r in self.rats:
                    for d in r.dice:
                        if recovered and d.zone == "exhausted":
                            d.zone = "available"
                            recovered -= 1
                dmg += bonus_for(card) + roll("red", self.rng)
        else:
            dmg += roll("red", self.rng)

        # A defensive Splice at the front blunts the Rats' attack. Only the
        # "remove successes" effects are applied here: the rule sits inside
        # the Tyrant's-attack step ("Add the effect of the frontmost Splice in
        # the row"), so the damage-reduction cards are read as applying to the
        # attack being resolved rather than as a standing aura. Reading them
        # as a permanent -1/-3 on every Rat attack drops BAT Standard to 14%,
        # which is not a game anyone shipped.
        # A defensive Splice at the front blunts the Rats' attack while it
        # survives - "Reduce incoming damage by 2", "Remove 1 success from the
        # opponent's next attack". Only the leftmost card's effect applies.
        _, soak, penalty, _, _ = self.front_effect()
        dmg = max(0, dmg - soak - penalty)

        self.damage_tyrant(dmg)
        if self.health <= 0:
            return False

        for d, _ in rolled:
            d.zone = "exhausted"
        if self.battle_rec == "upgrades":
            keep = rat.effective_rec() + len(rat.upgrades)
        elif self.battle_rec == "upgrades_plus":
            keep = rat.effective_rec() + 1 + len(rat.upgrades)
        else:
            keep = rat.effective_rec() + self.battle_rec_bonus
        for d in self.recover_pick(rolled, keep):  # Recover REC + bonus
            d.zone = "available"

        # --- the Tyrant attacks ---
        # "a number of dice equal to the highest Value among the Splices it
        # still holds - 2 if it holds none, never more than its 6". Value is
        # printed, so damage already marked does not reduce the draw.
        live = [s.value for s in self.splices if s.alive]
        draws = min(6, max(2, max(live) if live else 0))
        card = self.draw_attack()
        if card is not None:
            self.attack_color = ATTACK_COLORS[card]

        # Two cards retarget the attack away from the active Rat.
        target = rat
        if card == ADAPTIVE_STRIKE:
            # "This attack deals damage to the next Lab Rat (clockwise, with
            # wrapping)." A knocked-out Rat is set aside, so it is skipped.
            for step in range(1, len(self.rats) + 1):
                nxt = self.rats[(rat.i + step) % len(self.rats)]
                if not nxt.down:
                    target = nxt
                    break
        elif card == PREDATORY_INSTINCT:
            up = [r for r in self.rats if not r.down]
            if up:
                target = max(up, key=lambda r: sum(u.value for u in r.upgrades))

        hits = self.tyrant_dice_damage(draws)
        # And the frontmost Splice attacks for free, every attack.
        bonus, _, _, drain, _ = self.front_effect()
        if hits > 0:
            hits += bonus
        hits = max(0, hits - tap_soak)
        for _ in range(drain):
            live_dice = self.shared_pool()
            if live_dice:
                live_dice[0].zone = "exhausted"

        if card == OVERWHELMING_MASS:
            hits += 3
        elif card == SPLICED_REFLEXES:
            hits += sum(1 for sp in self.splices if sp.alive)
        elif card == TERRIFYING_ROAR:
            # "The Tyrant deals no damage this attack. Instead, exhaust
            # dice from the shared battle pool." Printed as 2 dice; capped at
            # 1, because against a pool that starts at only 8.6 dice a 2-die
            # burn was ending 86% of games on its own.
            hits = 0
            for _ in range(TERRIFYING_ROAR_DICE):
                pool_now = self.shared_pool()
                if pool_now:
                    pool_now[-1].zone = "exhausted"

        self.resolve_attack(target, hits, card)

        # "If the target was not knocked out, the Tyrant immediately attacks
        # again, committing 2 dice. Do not reveal a Tyrant Attack card."
        if card == UNSTABLE_GROWTH and not target.down:
            self.resolve_attack(target, self.tyrant_dice_damage(2))
        return True

    def draw_attack(self):
        """Reveal the top Tyrant Attack card, reshuffling the discard first
        if the deck has run out."""
        if not self.attack_cards:
            return None
        if not self.attack_deck:
            self.attack_deck = list(range(ATTACK_COUNT))
            self.rng.shuffle(self.attack_deck)
        return self.attack_deck.pop()

    def tyrant_dice_damage(self, draws):
        if not self.tyrant_dice:
            return 0
        drawn = self.rng.sample(self.tyrant_dice,
                                min(draws, len(self.tyrant_dice)))
        return sum(roll(d.color, self.rng) for d in drawn)

    def resolve_attack(self, rat, hits, card=None):
        """Land a Tyrant attack on one Rat, honoring its Attack card.

        A Tyrant attack destroys AT MOST ONE of a Rat's Upgrades and carries
        over nothing - if it cannot meet any held Upgrade's Value the Rat
        keeps it, and nothing reaches Health unless the Rat holds none. Two
        Attack cards deliberately break that: Adaptive Strike bypasses an
        Upgrade and carries through to Health, and Crushing Blow sends 1
        damage straight past the armor.

        rules/bat.html prints exactly this: "Choose one of its untapped
        Upgrades to take the blow: it stops the attack dead, and it is spent
        - discard it, whatever the blow was worth. At most one Upgrade is
        lost and nothing carries over."
        """
        if hits <= 0:
            return
        direct = 0
        if card == CRUSHING_BLOW:
            direct = min(1, hits)
            hits -= direct

        armor = ([u for u in rat.upgrades] if self.tapped_defends
                  else [u for u in rat.upgrades if not u.tapped])
        if armor and RAT_BLOCK_RULE == "absorb":
            # Spend the smallest card that soaks the whole blow; if none
            # does, spend the largest and let the remainder through.
            able = [u for u in armor if u.value >= hits]
            armor = [min(able, key=lambda u: u.value) if able
                     else max(armor, key=lambda u: u.value)]
        if armor and RAT_BLOCK_RULE == "threshold":
            # A Rat's Upgrade read the way a Tyrant Splice is read: it only
            # stops a blow its Value MEETS. Nothing stops a bigger one, and
            # no card is spent failing to. This is the dial that gives
            # RAT_VALUE_DELTA something to bite on.
            able = [u for u in armor if u.value >= hits]
            armor = [min(able, key=lambda u: u.value)] if able else []
        if armor:
            affordable = [u for u in armor if hits >= u.value]
            if affordable:
                lost = min(affordable, key=lambda u: u.value)
            else:
                # Blocking SPENDS the card, so a blow under every Value is
                # still paid for - armor is a budget, not a permanent wall.
                lost = min(armor, key=lambda u: u.value)
            if lost is not None:
                rat.upgrades.remove(lost)
                if rat.mods:
                    rat.drop_mod(lost.card)
            # "no carryover, ever" is the printed rule and the default.
            # Under "absorb" the Value is a budget, so the overflow lands on
            # the Rat - which is what makes RAT_VALUE_DELTA cost something.
            hits = (max(0, hits - lost.value)
                    if RAT_BLOCK_RULE == "absorb" and lost is not None
                    else 0)

        hits += direct
        if hits > 0:
            rat.hp -= hits
            if rat.hp <= 0:
                # REDUNDANT ORGANS: "The first time the holder would be
                # knocked out, discard this card instead; the holder remains
                # at 1 Health." Discarding the card is what makes it the
                # first time, so there is no counter to keep, and the Rat
                # keeps its other Upgrades - it was not knocked out.
                organs = [u for u in rat.upgrades
                          if u.card == ("m", REDUNDANT_ORGANS)]
                if REDUNDANT_SAVES and organs:
                    saver = organs[0]
                    rat.upgrades.remove(saver)
                    rat.drop_mod(saver.card)
                    self.discard.append(saver.card)
                    rat.hp = 1
                    return
                rat.hp = 0
                rat.down = True
                rat.upgrades = []         # knocked out: discard its Upgrades
                rat.mod_ids = []


    def play(self):
        while self.splice_turn():
            pass
        # "Splicing Machine Malfunction. If the Experiment deck runs out
        # first, randomly select enough UNUSED UPGRADE CARDS to bring the
        # Tyrant to exactly 5 Splices." Not Specimens - whatever is left.
        while len(self.splices) - self.volunteered < 5:
            if self.upgrade_deck:
                card = self.upgrade_deck.pop(
                    self.rng.randrange(len(self.upgrade_deck)))
            else:
                card = ("u", self.rng.randrange(16))
            self.splices.append(Splice(tyrant_value(card), splice_cat(card), splice_effect(card), splice_colors(card)))
        self.start_battle()
        for _ in range(500):
            if self.health <= 0:
                return True
            if all(r.down for r in self.rats):
                return False
            if getattr(self, "round_no", 0) >= ROUND_LIMIT:
                return False          # the Tyrant breaks containment
            if not self.battle_round():
                break
        return self.health <= 0


def run(difficulty="Standard", games=20000, seed=20,
        tier="none", card_effects=False, dice_rule="six", sides=None,
        attacker_policy="healthiest", tapped_defends=False,
        tap_bonus="none", attack_cards=True, tyrant_pool=6,
        battle_rec_bonus=2, battle_rec="flat", rec_rule="strongest",
        color_rule="attack_only", commit_policy="threshold"):
    """Win rate over `games` complete games.

    card_effects=True turns on the printed tap effects - the Tyrant's
    frontmost Splice firing free on every attack, and the Rats tapping one
    Upgrade per attack instead of committing Red. The default is OFF for
    historical reasons only: every caller in this package passes True, so
    the cross-tab, the sweep and all the audit tools run with the effects
    on. At Standard with no tier module, 20,000 games, measured 2026-10-27:
    42.8% with them off, 46.5% with them on.

    This docstring used to say the effects collapse BAT from 62.9% to about
    16%, and that one of those had to be wrong. Both figures came from a
    model that charged the adopted +1 on every Experiment Target twice and
    leaked Upgrade cards out of a deck the rules make inexhaustible. With
    those fixed the effects are worth +3.7 points, not -47. See README.md.
    """
    rng = random.Random(seed)
    wins = 0
    for _ in range(games):
        if Game(difficulty, rng, tier,
                card_effects, dice_rule, attacker_policy,
                tapped_defends, tap_bonus, attack_cards, tyrant_pool,
                battle_rec_bonus, battle_rec, rec_rule, color_rule,
                commit_policy, sides=sides).play():
            wins += 1
    return wins / float(games)


if __name__ == "__main__":
    print("%-10s %8s %8s %8s %8s" % ("difficulty", "none", "I", "II", "III"))
    for name in DIFFICULTY:
        row = ["%7.1f%%" % (100 * run(name, 4000, tier=t))
               for t in ("none", "I", "II", "III")]
        print("%-10s %s" % (name, " ".join(row)))
