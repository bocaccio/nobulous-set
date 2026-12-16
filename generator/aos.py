"""Canonical Automaton of Shale card data, including all flavor text."""

ROUTINE = [
    ("Maintain Balance", [2, 3, 2], 0, "hp1"),
    ("Lift a Heavy Object", [3, 2, 2], 1, "rec3"),
    ("Climb an Incline", [2, 2, 3], 0, "rec_up_remove"),
    ("Move at Speed", [2, 3, 2], 1, "unheat"),
    ("Navigate a Passage", [3, 2, 2], 2, "str_up_remove"),
    ("Cross Uneven Ground", [2, 2, 2, 2], 1, "opt_placeholder"),
    ("Manipulate an Object", [2, 3, 2], 2, "rec3"),
    ("Detect an Obstacle", [2, 2, 2, 3], 2, "unheat"),
]

SPECIALIZED = [
    ("Traverse Difficult Terrain", [3, 2, 3], 1, "hp1"),
    ("Move Without Detection", [2, 3, 2, 2], 0, "str_up_remove"),
    ("Track a Moving Subject", [3, 3, 2], 1, "rec3"),
    ("Climb a Vertical Surface", [2, 3, 2, 3], 3, "rec_up_remove"),
    ("Clear an Obstacle", [3, 2, 3], 0, "unheat"),
    ("Operate in Low Light", [3, 2, 3, 2], 2, "opt_placeholder"),
    ("Maintain a Pursuit", [2, 3, 3, 2], 1, "rec3"),
    ("Carry a Moving Load", [3, 2, 2, 3], 2, "unheat"),
]

UNSTABLE = [
    ("Navigate Without Guidance", [3, 2, 3, 2], 0, "hp1"),
    ("Evade Observation", [2, 3, 2, 3], 3, "rec_up_remove"),
    ("Overcome a Barrier", [3, 2, 3, 2], 2, "unheat"),
    ("Intercept a Moving Subject", [2, 3, 3, 2], 1, "str_up_remove"),
    ("Maintain Control of a Load", [3, 2, 2, 3], 0, "rec3"),
    ("Adapt to Changing Terrain", [2, 3, 2, 3], 3, "opt_placeholder"),
    ("Execute a Complex Route", [3, 3, 2, 3], 1, "rec3"),
    ("Operate Autonomously", [3, 2, 3, 2], 1, "unheat"),
]

# THE FOURTH CLASS, 2026-11-25. Unstable is the hardest card AoS prints, and
# ten cards is enough cards that an all-Unstable deck still wins 41.4% - so
# the bottom rung could not be reached by composition at all. Hardening
# Unstable was the wrong fix, because Unstable deals at EVERY rung and would
# have lowered all four. Volatile deals only at Nobulous, so it moves only
# Nobulous. See simulation/aosclass.py for the sweep that chose this profile
# over four others; the three harsher ones overshoot by 5 to 13 points.
#
# ONE STEP HARDER THAN UNSTABLE IN EXACTLY ONE RESPECT: four elements like
# Unstable, one colour dot like Unstable, the same six rewards in the same
# order - and three 3s where Unstable prints two. Every card carries the
# multiset {3,3,3,2}, permuted, so no card is harder than another.
VOLATILE = [
    ("Operate Past Tolerance", [3, 3, 3, 2], 0, "hp1"),
    ("Arrest a Fall", [3, 3, 2, 3], 2, "rec_up_remove"),
    ("Work Without Calibration", [3, 2, 3, 3], 1, "unheat"),
    ("Brace a Collapsing Frame", [2, 3, 3, 3], 3, "str_up_remove"),
    ("Continue Through Damage", [3, 3, 2, 3], 0, "rec3"),
    ("Act on Incomplete Data", [3, 2, 3, 3], 3, "opt_placeholder"),
    ("Run at Full Extension", [3, 3, 3, 2], 1, "rec3"),
    ("Stop Without Warning", [2, 3, 3, 3], 2, "unheat"),
]

ADVANCED = [
    ("Rapid Approach", [2, 3, 3, 3, 2], 2),
    ("Unobserved Entry", [3, 3, 3, 3], 1),
    ("Subject Acquisition", [2, 3, 3, 3, 3], 3),
    ("Difficult Extraction", [3, 3, 3, 2], 0),
    ("Autonomous Infiltration", [3, 2, 3, 2, 3], 2),
    ("Controlled Restraint", [3, 3, 3, 3], 2),
    ("Adaptive Pursuit", [2, 3, 3, 3, 2], 1),
    ("Council Extraction Protocol", [3, 3, 3, 3, 3], 1),
]

REQ_MAP = {
    "Maintain Balance": ["G", None, None],
    "Lift a Heavy Object": ["P", None, None],
    "Climb an Incline": [None, None, "Y"],
    "Move at Speed": [None, "B", None],
    "Navigate a Passage": ["G", None, None],
    "Cross Uneven Ground": [None, None, "P", None],
    "Manipulate an Object": ["Y", None, None],
    "Detect an Obstacle": [None, None, "B", None],
    "Traverse Difficult Terrain": ["P", None, "Y"],
    "Move Without Detection": ["G", None, "B", None],
    "Track a Moving Subject": [None, "Y", "P"],
    "Climb a Vertical Surface": ["B", None, None, "G"],
    "Clear an Obstacle": ["P", "Y", None],
    "Operate in Low Light": [None, "G", None, "B"],
    "Maintain a Pursuit": ["Y", None, "P", None],
    "Carry a Moving Load": ["Y", "P", "B", "G"],
    "Navigate Without Guidance": ["P", None, None, None],
    "Evade Observation": [None, None, "Y", None],
    "Overcome a Barrier": [None, "B", None, None],
    "Intercept a Moving Subject": [None, None, "G", None],
    "Maintain Control of a Load": ["Y", None, None, None],
    "Adapt to Changing Terrain": [None, None, None, "P"],
    "Execute a Complex Route": [None, "G", None, None],
    "Operate Autonomously": [None, None, "B", None],
    "Operate Past Tolerance": ["P", None, None, None],
    "Arrest a Fall": [None, "B", None, None],
    "Work Without Calibration": [None, None, "G", None],
    "Brace a Collapsing Frame": [None, None, None, "Y"],
    "Continue Through Damage": [None, None, "P", None],
    "Act on Incomplete Data": ["B", None, None, None],
    "Run at Full Extension": [None, "G", None, None],
    "Stop Without Warning": [None, None, "Y", None],
    "Rapid Approach": ["P", None, "G", "Y", None],
    "Unobserved Entry": ["Y", "G", None, "B"],
    "Subject Acquisition": ["Y", None, None, "P", None],
    "Difficult Extraction": [None, "B", None, "G"],
    "Autonomous Infiltration": ["G", None, None, "Y", None],
    "Controlled Restraint": [None, "P", None, "B"],
    "Adaptive Pursuit": ["B", None, None, "G", None],
    "Council Extraction Protocol": ["Y", None, "P", None, None],
}

# THE EIGHT ADVANCED PROGRAMS LEFT THIS TABLE on 2026-11-24 with the deck
# itself. Six of those cards no longer exist; the two names that survive as
# Assembly backs - Rapid Approach and Unobserved Entry - carry their flavour
# in ASSEMBLY_FLAVOR, beside the design's. check_app_sync.py holds every
# line here against the lab's copy, and a dead entry here is a line the lab
# has nowhere to match.
FLAVOR = {
    "Maintain Balance": ("The shale frame holds steady while Nobulous adds one unnecessary clipboard.", "The frame still balances, provided nobody breathes near it."),
    "Lift a Heavy Object": ("The test mass rises smoothly, with Nobulous still standing on it.", "The test mass rises. The floor follows."),
    "Climb an Incline": ("It reaches the top. Nobulous raises the ramp.", "Each step lands harder than the last; the ramp files a complaint."),
    "Move at Speed": ("The timing gates agree: it is fast, controlled, and technically indoors.", "It clears the final gate before the first one stops shaking."),
    "Navigate a Passage": ("No contact with either wall. The plasterers are sent home.", "The corridor is now wider, though not by design."),
    "Cross Uneven Ground": ("The chassis crosses the rubble without spilling Nobulous's tea.", "The joints correct so violently that the ground becomes the stable part."),
    "Manipulate an Object": ("Stone fingers adjust a screw the apprentices have been rounding off all morning.", "The instrument turns three notches and ceases to be calibrated."),
    "Detect an Obstacle": ("It stops for the glass wall, to the disappointment of the spectators.", "It detects each obstruction immediately after impact."),
    "Traverse Difficult Terrain": ("Nobulous follows in its footsteps until the gaps become inconvenient.", "It reads the terrain correctly, then challenges every conclusion."),
    "Move Without Detection": ("Noise dampers reduce a stone machine to a passing draft.", "The dampers hold; the footprints still resemble impact craters."),
    "Track a Moving Subject": ("The assistant ducks behind a screen. The head keeps turning.", "The lock tightens until every movement looks like an escape attempt."),
    "Climb a Vertical Surface": ("A bell rings at the ceiling. Now for the descent.", "The anchors bite deeper; sections of wall begin climbing too."),
    "Clear an Obstacle": ("The apprentice is allowed to put the ladder away.", "It clears the barrier. The barrier does not clear it."),
    "Operate in Low Light": ("It finds the switch without needing the light.", "The map is perfect; the glowing heat signature is less subtle."),
    "Maintain a Pursuit": ("The subject slows to a walk. So does the automaton, with considerably less wheezing.", "Pursuit logic discards 'too quickly' as an unnecessary constraint."),
    "Carry a Moving Load": ("The crate objects throughout the journey but arrives upright.", "The load remains secure while everything beneath it shifts."),
    "Navigate Without Guidance": ("It takes the short route that Nobulous insists he was about to suggest.", "It builds several routes and attempts all of them at once."),
    "Evade Observation": ("Timing and cover reduce a stone chassis to a rumor.", "It avoids every observer except the ones staring at the new hole."),
    "Overcome a Barrier": ("The door opens. Nobulous checks that it can still close.", "It applies exactly enough force to redefine the obstruction."),
    "Intercept a Moving Subject": ("It waits at the corner while the assistant discovers how predictable he is.", "Prediction becomes certainty; the path has no remaining alternatives."),
    "Maintain Control of a Load": ("The crate stays level through every lunge from inside.", "Corrections accelerate until the cargo is the calmest thing in motion."),
    "Adapt to Changing Terrain": ("The gait rewrites itself as the ground changes.", "The gait keeps rewriting after the ground stops."),
    "Execute a Complex Route": ("It takes a turn missing from the diagram. Nobulous pencils it in.", "The sequence remains flawless; the surrounding architecture does not."),
    "Operate Autonomously": ("Nobulous leaves it to work and returns to find his instructions followed exactly.", "It completes a different objective with alarming confidence."),
    "Operate Past Tolerance": ("Every gauge sits in the red. The automaton declines to comment.", "The gauges have stopped reporting, which it treats as good news."),
    "Arrest a Fall": ("It catches itself one handspan from the floor, and waits there a moment for effect.", "It catches itself, the bench, and two apprentices who were not falling."),
    "Work Without Calibration": ("Nobulous removes the reference block. The work continues, slightly to spite him.", "It calibrates against itself, and is now perfectly consistent and entirely wrong."),
    "Brace a Collapsing Frame": ("Three tons of scaffold decide against collapsing today.", "The frame holds. Everything bolted to it does not."),
    "Continue Through Damage": ("A shoulder plate is missing. The task list is not.", "It routes around the damage, then around the parts doing the routing."),
    "Act on Incomplete Data": ("Half the sensors are dark. It commits anyway, and is right.", "It fills the gaps with confidence, which is cheaper than sensors."),
    "Run at Full Extension": ("Every joint reaches its stop at once. Nothing breaks, which surprises the room.", "It finds a little more travel in each joint than the drawings allow."),
    "Stop Without Warning": ("From full speed to perfectly still, with the dust arriving a moment later.", "It stops. The momentum continues on without it."),
}

LIMITATIONS = [
    ("Yellow Shortage", "Withhold 2 Yellow dice.", "The precision components are on another bench. Nobulous has misplaced the bench."),
    ("Green Shortage", "Withhold 2 Green dice.", "Mobility actuators have been reassigned to a 'more urgent' prototype."),
    ("Blue Shortage", "Withhold 2 Blue dice.", "Sensor stock is low; confidence remains inexplicably high."),
    ("Purple Shortage", "Withhold 2 Purple dice.", "Load-bearing modules are delayed. The load is not."),
    ("Diversity Protocol", "Withhold 2 dice of different non-Red colors.", "Nobulous removes two components to demonstrate how little you needed them."),
    ("Red Quarantine", "Withhold the Red die.", "The emergency die is perfectly safe inside the locked cabinet."),
]


# ---------------------------------------------------------------------------
# Assembly cards (2026-11-24), which REPLACE the eight standalone Advanced
# Programs. One card, two faces, and the faces are not the same card's two
# moods the way a Program's Regulated/Overheated faces are:
#
#   FRONT  the design you fill during the game - BUILD slots, every slot
#          including repeats, each filled by one Program that SURVIVED its
#          run - at most one failed element, which is installing's bar and
#          not the Reward's - counting as ONE of its printed required
#          colours. This comment said "cleanly-run" until 2026-12-11, as
#          did both lines on the front; rules/aos.html has never agreed.
#   BACK   the Advanced Program that Assembly becomes in the finale, as
#          (colour, Target) elements.
#
# THE FRONT'S "ADVANCED COLORS" LINE IS DERIVED, NOT STORED - advanced_colors()
# below reads it off the back. It is there to tell a player which colours the
# finale will ask of this Assembly while concealing how many elements it has
# and what the Targets are, so a stored copy could only ever drift out of
# agreement with the thing it describes. SINCE 2026-12-15 NO ASSEMBLY
# prints front slots in its own back's two colours: five are wholly
# disjoint and four share exactly one colour, so the line always says
# something the Build line does not. That is the concealment working,
# not a transcription error, and it is why nothing may derive one from
# the other.
#
# WHAT THE LINE IS FOR, 2026-12-15: "which combination of Advanced
# colours do I want to deal with later". Before that date five of the
# nine printed the same two colours twice, once as Build and once as
# Advanced - Drive Train, Control Array, Load Frame, Power Regulator,
# the Articulated Arm - and on those the finale question had no answer
# of its own: choosing what to build chose what you would face, so there
# was no trade to weigh. A player who learned to skip the line on those
# five then met Balance Gyro, where Build is Purple-Green and the finale
# asks Blue-Yellow. An inconsistently informative line is the one that
# gets ignored.
#
# AND ALL SIX COLOUR PAIRS ARE ON THE ADVANCED SIDE NOW, where five
# were. Six is the ceiling, not a choice: a back is two colours over two
# or three elements - a third colour would announce a three-element back
# - and four colours make six pairs, so eight base cards must repeat two
# of them. The two repeats sit on cards whose BUILD differs (Power
# Regulator and the Articulated Arm both ask Purple-Blue; Load Frame and
# the Traction Module both ask Green-Yellow), so no two cards in one
# offer are ever the same option: 0 of the 56 base-game offers of five
# hold a duplicate, where 48 of 56 did.
#
# COLOUR IDENTITY ITSELF IS FREE, which is why the cost below is about
# readability and not about colours. The pool is four of each colour
# plus one red, there is exactly one Limitation per colour, choose_trio
# never reads a back and KEEP_INSTALLED is False, so nothing in the
# model can see WHICH two colours a back asks for - only its element
# count and its Targets, and the re-pairing moved neither. Measured on
# the way, on an intermediate deck that still kept the pairs: -0.44 at
# Standard over 96,000 games an arm, against a control that merely
# rotates every back's colours one step and read +0.24, both inside a
# standard error of 0.32.
#
# WHAT IT COST: THE LOOK-ALIKE PAIRS ARE GONE. Three pairs used to
# print the SAME front - same Build, same Advanced - over a two-element
# back and a three: Drive Train with Load Frame, Control Array with
# Power Regulator, Sensor Array with the Covert one. You could not tell
# a short back from a long one while choosing, and
# rules/RULES_CHANGELOG.txt calls that "the whew and the oh-shit" and
# says in capitals not to fix it as duplication. IT WAS RETIRED ON
# PURPOSE, on this measurement: the concealment is worth 0.76 points at
# Standard as the shipped deck built it (se 0.42), because five of the
# nine were already readable and one of those, the Articulated Arm, is
# a long back. Full readability is worth 3.01, so the re-pairing newly
# hands an experienced player 1.76 points and a first-time player
# nothing. The lever that pays it back is one card in LEVELS["Standard"],
# the way 2026-11-30 stepped it.
#
# AND ALL SIX PAIRS ARE ON THE BUILD SIDE TOO, 2026-12-15, which is the
# change the entry above called separate and left undone. The eight
# fronts used to carry four Build pairings, two cards each, so the
# rings - the loudest thing on the card - still read as four pairs at a
# glance however distinct the Advanced line underneath them was.
# Purple-with-Blue and Green-with-Yellow appeared on no Assembly at all.
# TWO CARDS MOVED and no other: the Articulated Arm goes Purple-Green ->
# Green-Yellow and the Traction Module Blue-Yellow -> Purple-Blue. The
# other six keep the Build they were printed with.
#
# IT IS FREE ON THE SETUP GATE AND THAT HAD TO BE MEASURED, because
# Build colours are the one thing on an Assembly that decides whether a
# deal can be built at all - aosbuild.py's whole subject. Dead Standard
# setups read 0.28% against the shipped 0.28%, three seeds of 20,000
# deals each, with mean buildable trios 7.65 against 7.63.
#   WHICH TWO PAIRS GET DOUBLED IS THE WHOLE OF IT, and the sweep is
# worth keeping: the six pairs can be laid out with Purple-Yellow and
# Blue-Green doubled, as here, for 0.28% - or with Purple-Blue and
# Green-Yellow doubled for 0.90%, or Purple-Green and Blue-Yellow for
# 0.91%, or Purple-Yellow and Green-Yellow for 1.27%. A four-pair
# layout can be worse than every one of those: PB/GY/PG/BY reads 2.25%,
# nine times the shipped rate. SO DO NOT REASON ABOUT THIS FROM THE
# COUNT OF PAIRS. The deck is not quite colour-symmetric - Specialized
# prints purple 5 and yellow 5 against blue 4 and green 4 - and every
# layout here asks each colour on exactly four of the sixteen slots, so
# the demand is level and the difference is in WHICH TRIOS can be
# coloured. Re-sweep aosbuild.py for any new layout; do not interpolate.
#
# WHAT IT COST: THREE FRONTS NOW NAME THEIR OWN CARD. Six pairs over
# nine cards leaves at least three worn by a single Assembly - 2+2+2 and
# three singletons is the best split there is - so the Balance Gyro
# (Purple-Green), the Articulated Arm (Green-Yellow) and the Traction
# Module (Purple-Blue) are each the only Assembly with their rings, and
# their rings therefore forecast how long their back is. That was true
# of none of them yesterday.
#   WHAT IT COST AN EXPERIENCED PLAYER IS NOTHING, because that reader
# had already lost it: since the Advanced line went distinct, ALL EIGHT
# base fronts name their own card to anybody who has learned the deck,
# and the one pair that still conceals - the Sensor Array and the Covert
# one - is never in an offer together. The three singletons move three
# cards from "hidden to a first game only" to "hidden to nobody", and
# the other five stay hidden to a first game. check_app_sync.py pins
# that count at THREE and names the three, so a fourth is a failure and
# not a drift.
#
# THE SENSOR ARRAY AND THE COVERT ONE STILL MATCH, and must: the Covert
# card is a forgery of the card it replaces at Tier III and the two are
# never in one offer. check_app_sync.py allows that pair by name and no
# other pair at all.
#
# Keyed by the ASSEMBLY name, never by the Advanced Program name: "Carry a
# Moving Load" is also a Specialized Program, and REQ_MAP and FLAVOR are
# name-keyed dicts that would silently overwrite each other. See
# check_app_sync.py, which asserts the two stay distinct cards.
ASSEMBLIES = [
    ("Drive Train",     ["P", "Y"],      "Rapid Approach",         [("B", 3), ("G", 3)]),
    ("Control Array",   ["B", "G"],      "Correct a Heading",      [("P", 2), ("Y", 4)]),
    ("Balance Gyro",    ["P", "G"],      "Recover from a Stumble", [("B", 3), ("Y", 3)]),
    ("Sensor Array",    ["B", "Y"],      "Unobserved Entry",       [("P", 4), ("G", 2)]),
    ("Load Frame",      ["P", "Y"],      "Carry a Moving Load",    [("G", 3), ("G", 2), ("Y", 3)]),
    ("Power Regulator", ["B", "G"],      "Sustain Peak Output",     [("P", 3), ("P", 2), ("B", 2)]),
    ("Articulated Arm", ["G", "Y"],      "Place a Fragile Load",   [("P", 2), ("B", 3), ("B", 2)]),
    ("Traction Module", ["P", "B"],      "Cross Broken Ground",    [("G", 3), ("Y", 3)]),
]

# The ninth Assembly, printed in the NRJ supplement and offered only in a
# Tier III setup, where it replaces the standard Sensor Array. Same Build
# design as the card it displaces, so Tier III's build problem is the base
# game's; only the finale stage it becomes differs.
COVERT = ("Covert Sensor Array", ["B", "Y"], "Erase the Audit Trail",
          [("P", 2), ("G", 3), ("G", 2)])

ALL_ASSEMBLIES = ASSEMBLIES + [COVERT]

COLOR_NAME = {"P": "Purple", "B": "Blue", "G": "Green", "Y": "Yellow"}


def advanced_colors(elements):
    """The front's Advanced colors line: each colour of the back once, in
    order of first appearance. Count and Targets stay concealed."""
    out = []
    for c, _ in elements:
        if c not in out:
            out.append(c)
    return out


ASSEMBLY_FLAVOR = {
    # (front - the parts on the bench, back - the Program it can now run)
    "Drive Train": ("Two housings, a shaft, and a note reading &lsquo;DO NOT OVER-TIGHTEN&rsquo; in Nobulous&rsquo; hand.",
                    "It reaches the target before the warning can become an alarm."),
    "Control Array": ("A lattice of linkages that answers the wrong lever twice before settling.",
                      "The heading corrects itself so smoothly that nobody admits it was wrong."),
    "Balance Gyro": ("It spins up quietly and stays level while the bench does not.",
                     "The stumble is absorbed on the second step. The first step is still under review."),
    "Sensor Array": ("Lenses, whiskers and one component Nobulous insists is a sensor.",
                     "Locks open, cameras loop, and the corridor never learns it was occupied."),
    "Load Frame": ("Ribs and crossmembers, rated for a mass Nobulous has not disclosed.",
                   "The crate arrives upright, having objected throughout."),
    "Power Regulator": ("A governor, two reservoirs, and a gauge that only reads &lsquo;ADEQUATE&rsquo;.",
                        "Output holds flat for the full duration, which surprises the gauge."),
    "Articulated Arm": ("Three joints, each tested by Nobulous handing it something fragile.",
                        "It sets the vessel down without a sound and waits to be told it may let go."),
    "Traction Module": ("Treads, grousers, and a spare set because the first set is &lsquo;learning&rsquo;.",
                        "The broken ground is crossed. Some of it is carried along."),
    "Covert Sensor Array": ("The same array, with the indicator lamps quietly omitted.",
                            "The ledger agrees with itself again. It never agreed with anything else."),
}
