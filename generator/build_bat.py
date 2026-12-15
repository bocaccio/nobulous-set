import sys; sys.path.insert(0, '/home/claude/cards')
from gen import render_deck, render_duplex, make_back, elements, hdr_fit, title_cls, LANDSCAPE, PORTRAIT, DOT

# The shape of the cards being built, for header measurement.
CARD_SIZE = PORTRAIT

SPEC_FTR = ('Target = the two revealed Splices&rsquo; combined Value minus this number, minimum 1.')
# NO FOOTER ON THE 16, from 2026-11-23. Every ordinary Splice used
# to print 'Tap to use. A tapped Upgrade cannot absorb damage.' -
# a rule out of the PRINTED game, where a Rat held its own Upgrades
# and the battle attacked Rats. NOTHING TAPS HERE: the Prototyrant
# holds grafts, the exposed one caps the round's dice and blocks an
# attack whether or not its effect was used, and 'tap' appears
# nowhere in rules/bat.html, in the lab, or in simulation/bat.py.
# So all 16 cards stated a rule that does not exist.
#
# CUT RATHER THAN REWORDED, Jon's call. Swapping 'Upgrade' for
# 'Splice' in it would have left the same phantom rule on every
# card and made it read like live text. C()'s ftr defaults to '',
# which prints no footer div at all, so the body simply gets the
# room back - check_cards.py's ink pass measures the result.
# If tapping is ever wanted, it belongs in the rulebook first.

# THE VALUE IS THE TARGET'S SUBTRAHEND AND NOTHING ELSE in the base game
# (Target = Splice A + Splice B - this, minimum 1), so it is the one number
# that reshapes the Lab Phase without touching a graft's dice cap, its
# destruction threshold or a Splice's attack.
#
# FLATTENED ON 2026-12-14 and WIDENED BACK A STEP THE SAME DAY (R54): two
# 2s, eight 3s, eight 4s and two 5s, from four each of 2, 3, 4, 5 and 6.
# Jon liked the 3/4 centre and wanted a few 2s and 5s kept, which is what
# this is. THE MEAN IS UNCHANGED at 3.5, so the Target's mean does not move
# either - only its tails - and the two cards at each end are the ones that
# ORIGINALLY held that end, so nothing was promoted into an extreme it was
# not written for. Three of each measured |off| 3.42, well outside the 2.1
# bar, and one of each measured 1.50; two is what was asked for and reads
# 1.82 against the 1.84 this replaced.
#
# FLATTENED TO 3 AND 4 ON 2026-12-14, from four each of 2, 3, 4, 5 and 6.
# Measured at Standard over 3000 games, the old spread put the Target's MODE
# on its own floor: Target 1 was 26.6 per cent of every Experiment played and
# succeeded 99.4 per cent of the time, and Target 3 or less was 64.5 per cent
# of them at 85 to 99. The mean Target sat right on the dice in hand - the
# shape was wrong, not the average. Ten 3s and ten 4s put the mode at Target
# 3 (35.1 per cent), leave 7.4 per cent at Target 1 as the occasional
# reprieve, and retire Target 6 entirely. See R53 in simulation/batrev.py.
#
# THE ORDER IS LOAD-BEARING. The list runs easiest Target to hardest, and the
# restrictive effects were deliberately put where the Target is low: Endurance
# Trial costs a Strategy roll and sat at 6, Structural Stress Trial hands out
# an extra Splice and sat at 2. Flattening by position keeps that pairing -
# the first ten take 3, the last ten take 4 - so no card got its restriction
# and a harder Target in the same change. Full-Spectrum and Workspace
# Efficiency are the only two that move relative to the rest, from the middle
# of the old range to the harder half; audit_pnp.py and the per-card rates in
# the commit for this change are where that was checked.
EXPERIMENTS = [
    ("Baseline Calibration", 2, "Flip the active Lab Rat to its other side. That side remains active until another effect flips it.", "Nobulous checks your pulse, then marks the equipment fit for use."),
    ("Fine Motor Trial", 2, "A Yellow die must be committed to this Experiment. If unable to do so, increase the Target by 1.", "Tiny claws. Tiny screws. Absolutely no margin for error."),
    ("Structural Stress Trial", 3, "Reveal 1 additional Splice for this Experiment. Resolve the normal graft choice using all revealed options.", "Nobulous calls the third prototype a control. Nobody asks what it controls."),
    ("Contaminated Tissue", 3, "Discard the revealed Splices and reveal 2 new Splices. These become the Splices for this Experiment.", "The sample was sterile until Nobulous explained his definition of sterile."),
    ("Performance Trial", 3, "Discard the top 2 cards of the Experiment deck face down without resolving them.", "The schedule has been accelerated by removing the parts involving caution."),
    ("Load-Bearing Trial", 3, "A Purple die must be committed to this Experiment. If unable to do so, discard this Experiment and draw another one, replacing any revealed Splices.", "Add weight until something fails. Preferably not the researcher."),
    ("Diagnostic Trial", 3, "If you commit a Blue die to this Experiment, you may look at the next Experiment and return it to the top of the deck.", "The instruments say everything is fine. The smoke has submitted a dissenting report."),
    ("Rapid Response Trial", 3, "A Green die must be committed to this Experiment. If unable to do so, discard the stronger revealed Splice and continue the Experiment.", "There is no time to do it right, only time to make it testable."),
    ("Full-Spectrum Trial", 3, "Committed dice must include 3 different colors.", "Nobulous requested versatility. The equipment requested mercy."),
    ("Workspace Efficiency Study", 3, "You may only commit two dice to this Experiment.", "Four researchers. One bench. Zero lessons learned."),
    ("Restricted Materials Trial", 4, "Place the Red die on the active Rat. Red cannot be used for this Experiment.", "The best reagent is unavailable for reasons marked administrative."),
    ("Independent Performance Trial", 4, "You cannot borrow a die during this Experiment.", "Your colleagues may observe from behind the glass. Nobulous has disconnected the intercom."),
    ("Resource Depletion Study", 4, "During your second Strategy roll, you may commit no additional dice.", "There was a second prototype. Past tense."),
    ("Reliability Trial", 4, "Hits and Crits on Purple and Blue dice in the first Strategy roll must be rerolled.", "It only fails when you need it, which is remarkably consistent."),
    ("Reagent Exclusion Trial", 4, "Randomly select one available die belonging to the active Rat. That die cannot be committed to this Experiment.", "Science advances rapidly once you stop checking the labels."),
    ("Containment Failure", 4, "You may choose to reduce the Target by 2. If you do, before committing, roll a Yellow die. On a hit or Crit, banish one available Blue die. Otherwise, banish that Yellow die.", "The blast shield performed exactly as specified. The blast did not."),
    ("Endurance Trial", 4, "STR is 1 for this Experiment.", "The experiment is repeatable. Unfortunately, so is the overtime."),
    ("Field Retrofit Trial", 4, "If successful, you may swap one of the active Rat's grafts with one of the revealed Splices. Specimens cannot be swapped.", "The replacement fits perfectly once you stop asking what it replaced."),
    ("Methodological Optimization", 5, "Reduce the Target to 0. The old Tyrant retains the stronger revealed Splice and your Prototyrant grafts the weaker. If tied, you choose which it takes.", "Why test both prototypes when the Prototyrant can test the better one?"),
    ("Degraded Tissue Study", 5, "If successful, raise the Prototyrant's Health by 2.", "The tissue tears neatly along the dotted line Nobulous insists he did not draw."),
]

# ---- PIERCING HORN PRINTS NO BYPASS, from 2026-12-13.
# It printed "Add +2 damage. If you roll a Yellow hit or Crit, bypass one
# Defense Upgrade when assigning this attack." - the last of the three
# strings that named the card on the RATS' side that soaks a hit, and the
# only one rules/bat.html said needed a battle decision rather than a
# rename. Crushing Blow and Predatory Instinct were settled 2026-12-03.
#
# THE DECISION IS THAT THERE IS NOTHING TO BYPASS. The clause fires on the
# Prototyrant's ATTACK, and on that side the wall is the old Tyrant's one
# exposed Splice: a Value a blow must meet in a single hit, with no
# absorber anywhere behind it. A Splice's printed effect fires only in
# retaliation - the book says "used only if it was not destroyed" - so
# even a Defense Splice the old Tyrant retains cannot reduce the blow
# coming at it. The referent was not missing from the model. It was
# missing from the GAME, exactly as per-Rat Health was that same morning.
#
# AND IT COULD NOT BE REAIMED. Damage above a Splice's Value is wasted:
# nothing chips and nothing carries over, so every attack-side reading of
# "bypass" collapses into "+1 damage". That is a new card, not a decision
# about this one. The condition it hung on is all but dead besides - over
# 23,358 real attacks a Yellow die is committed in 5.2% and lands a hit or
# Crit in 2.1%, because Yellow is the weakest die and the old Tyrant takes
# one of the four at setup.
#
# THE +2 IS UNTOUCHED, AND IT IS LOAD-BEARING. Pricing it out moves the
# great third by -6.2 / -7.4 / -3.6 / -3.5 and the direction holds on two
# further seeds. batrev has always modelled the flat +2 and never the
# bypass, so cutting the clause makes the card and the model of record
# agree for the first time: coverage.py's FIDELITY list LOSES a reduction
# instead of relabelling one.
#
# WHAT IT LEAVES, said here so it is not found again as news: two Power
# Splices at Value 3 both worth +2, one flat and one on "at least one
# Purple hit is applied". Purple hits on 5/6 and that condition is met in
# 80.7% of real attacks, so Reinforced Jaw averages about 1.6 against this
# card's 2.0 - a spread of roughly 0.4 damage an attack at equal Value.
# Measured, not assumed. It is a balance question if it ever reads as one,
# and it is not what this change was about.
UPGRADES = [
    ("Serrated Claws", "P1 - Power", 2, "+1 damage from each Blue or Green basic hit you apply during this attack.", "Fine motor control was sacrificed for a more persuasive handshake."),
    ("Reinforced Jaw", "P2 - Power", 3, "Add +2 damage to this attack if at least one Purple hit is applied.", "The bite test ended when the test fixture stopped existing."),
    ("Capacitor Muscles", "P3 - Power", 3, "Commit one exhausted Purple or Blue die to the current attack. It remains exhausted afterward.", "Why rest a muscle when you can overvolt it?"),
    ("Piercing Horn", "P4 - Power", 3, "Add +2 damage to this attack.", "Evolution took millennia. Nobulous used a drill press."),
    ("Spring-Loaded Legs", "M1 - Mobility", 2, "Roll 1 exhausted Green die. It must match a color already committed to the attack; exhaust it afterward.", "The landing remains an unsolved engineering problem."),
    ("Prehensile Tail", "M2 - Mobility", 3, "Roll 1 exhausted Yellow die. It must match a color already committed to the attack; exhaust it afterward.", "Another limb means another place to hold something dangerous."),
    ("Tripwire Tendons", "M3 - Mobility", 3, "Opponent exhausts one Green die; if unable, one Yellow die, if able.", "The first demonstration trips the observer."),
    ("Evasive Reflexes", "M4 - Mobility", 3, "Remove 1 success from the opponent's next attack.", "The nervous system now reacts several moments before good judgment."),
    ("Thickened Hide", "D1 - Defense", 3, "Reduce incoming damage by 1.", "Subtle? No. Puncture-resistant? Increasingly."),
    ("Layered Carapace", "D2 - Defense", 3, "Reduce incoming damage by 2.", "Nobulous adds another layer and orders wider doorways."),
    ("Chromatic Plating", "D3 - Defense", 3, "Reduce damage dealt by Blue and Green dice by 1 each. Yellow dice are unaffected.", "Color-coded armor saves Nobulous the trouble of remembering what he installed."),
    ("Reactive Shell", "D4 - Defense", 4, "Reduce damage dealt by Purple and Yellow dice by 1 each.", "It hardens on impact. It also hardens when startled."),
    ("Acute Hearing", "S1 - Senses", 3, "+1 STR during your next turn.", "You can hear the Tyrant coming. You can also hear Nobulous chewing."),
    ("Predatory Focus", "S2 - Senses", 3, "+1 STR for the current attack.", "Everything unnecessary disappears, including most ethical concerns."),
    ("Rapid Metabolism", "S3 - Senses", 3, "Recover 1 additional die this turn.", "Calories in. Violence out. The lab has charts."),
    ("Neural Overclock", "S4 - Senses", 4, "Recover 2 additional dice this turn.", "It solves the problem before Nobulous finishes explaining why it cannot be solved."),
]

SPECIMENS = [
    ("Titanium-Toothed Mole", "Power Specimen", "Add +3 damage to the current attack.", "It tunneled through the enclosure, the wall, and part of Accounting."),
    ("Voltaic Mantis", "Power Specimen", "Add +2 damage; one applied Crit deals +2 additional damage.", "Do not ground the specimen. Do not touch the specimen. Too late."),
    ("Blink Hare", "Mobility Specimen", "Roll up to 2 exhausted dice matching colors already committed to this attack.", "It does not teleport. Nobulous is almost certain."),
    ("Ghost Gecko", "Mobility Specimen", "Remove 2 successes from the opponent's next attack.", "The camera sees it. The eye does not. The paperwork sees neither."),
    ("Ironback Beetle", "Defense Specimen", "Reduce incoming damage by 3.", "The shell survived the press. The press has been replaced."),
    ("Prismatic Tortoise", "Defense Specimen", "Reduce damage from two colors of your choice by 1 per die for this attack.", "Nobulous spent an hour aiming at the wrong tortoise."),
    ("Echo Bat", "Senses Specimen", "+1 STR for this turn and recover 1 additional die afterward.", "One squeak maps the room. Two squeaks map your fillings."),
    ("Regenerator Newt", "Senses Specimen", "Recover 3 additional dice this turn.", "Nobulous stopped asking what grows back. The answer was \"yes.\""),
]

# TWO OF THESE SEVEN NO LONGER DO ANYTHING, and as of 2026-12-03 they say
# so. Adaptive Strike retargeted "the next Lab Rat clockwise" and Predatory
# Instinct "the Rat holding the greatest total Upgrade Value" - both written
# for the printed game, where the battle attacked Rats one at a time. The
# Prototyrant fights alone and its Health is pooled, so there is nothing
# left to retarget: batrev's hurt() ignores the Rat it is handed under
# SHARED_HP, and rat.down is unreachable behind the same guard. Neutering
# both branches on the same seeds moved all four rungs by EXACTLY +0.00
# over 8,000 games - not "within noise", zero.
#
# AND SINCE 2026-12-03 THEY TAKE A DIE INSTEAD, which is the lever that
# actually kills. simulation/whylose.py measures what ends a game in the
# column this set is pegged on: the clock takes 99.8% / 100% / 100% of the
# great third's losses at Standard, Hard and Nobulous while Health takes
# 0.2% / 0.0% / 0.0%, and of the quarter of all battle rounds that cannot
# break their Splice at all, 100% are short of DICE - never the commit
# color, never the cap. Four of these seven cards pushed Health -
# Overwhelming Mass, Spliced Reflexes, Crushing Blow and Unstable
# Growth - two did nothing at all, and Terrifying Roar already took a
# die. Stripping every rider off all seven moved the pegged column by
# -1.2 / -2.3 / -2.2 / -1.9: the deck's whole text was worth about two
# points a rung, spent on a resource that ends none of the games.
#   ONE RIDER, ON TWO CARDS, AND NOT MORE. Heavier decks were measured and
# every one COMPRESSED the ladder, because at Nobulous eight rounds against
# a six-Splice wall is already lost. This pair is worth -2.5 / -2.6 / -3.0 /
# -2.9 on the pegged column, a spread of 0.6, and it is PAID for by the
# Wake-Up recovery going back to 4 - see batrev.py R39. Net: |off| 2.1 ->
# 1.5 and shape 5.1 -> 3.1.
#   THE TWO CARDS PRINT THE SAME RULE. That is deliberate and not an
# oversight: the measurement above is of two identical riders, and giving
# one of them a different lever would need its own 20,000-game placement.
# They are told apart by their dots, which are real work - ATTACK_DOTS
# below gives Adaptive Strike the deck's only Blue, and the top of the
# discard sets the commit color.
#   AND THE REPOINTED DECK IS WORTH -3.2 / -3.8 / -5.3 / -5.1 by that
# same stripped-deck measure, against the old deck's -1.2 / -2.3 /
# -2.2 / -1.9. Two cards roughly doubled what the whole deck does,
# which is the size of the resource it had been aiming at.
#   "DRAWN AT RANDOM" IS WHAT THE MODEL DOES, and Terrifying Roar's old
# "The player chooses which die" was not: metered where it fires, the line
# takes a die of mean EV 0.733 against the pool's own 0.720, and letting
# the player really choose is worth about +0.6 to them. The CARD moved to
# the model, so every published figure stands. check_app_sync holds each
# card's printed color word to its own index in ATTACK_DOTS and refuses
# any Attack card that names a Rat, an Upgrade or a knockout.
#
# CRUSHING BLOW IS LIVE and was only misworded: direct=1 reaches hurt()
# before the graft defends, so the bypass really happens. It said "the
# target Rat's Health" and "absorbed by Upgrades" - two referents this
# design retired, where the Health is the Prototyrant's and the wall is the
# one exposed graft.
#
# UNSTABLE GROWTH'S CONDITION WAS DEAD TEXT: "if the target was not knocked
# out" can never fail, because nothing is ever knocked out. Its second
# attack is live, and the card now prints what the rules imply and the
# model already does - apply_attack is handed graft=None for it, because by
# then the exposed graft has been destroyed or has cycled back, so the
# second blow has nothing in front of it.
#
# NEITHER OF THESE LAST TWO TOUCHED A MODEL - the wording caught up with
# what the code already did, so every figure measured before 2026-12-03
# stands for them. Adaptive Strike and Predatory Instinct are the two
# that did move one, and the ladder was re-placed for them at 20,000
# games a rung a face; bathero.txt is that run.
ATTACKS = [
    ("Overwhelming Mass", "This attack deals +3 damage.",
     "The observation window is holding. Its frame is coming with it."),
    ("Adaptive Strike", "Resolve this attack, then <b>exhaust 1 die</b> from the shared battle pool, drawn at random.",
     "It changes its grip. The grip was never the problem."),
    ("Predatory Instinct", "Resolve this attack, then <b>exhaust 1 die</b> from the shared battle pool, drawn at random.",
     "Your finest work has attracted professional interest."),
    ("Spliced Reflexes", "This attack deals +1 damage for each Splice the Tyrant still holds.",
     "It remembers what each donated limb was for."),
    ("Terrifying Roar", "The Tyrant deals no damage this attack. Instead, <b>exhaust 1 die</b> from the shared battle pool, drawn at random.",
     "Nobulous reaches for his notes. Everyone else reaches for Nobulous."),
    ("Crushing Blow", "1 damage from this attack goes directly to <b>Health</b> and cannot be absorbed by the exposed graft. Any remaining damage is absorbed normally.",
     "The armor holds its shape better than its occupant."),
    ("Unstable Growth", "Resolve this attack. The Tyrant attacks again at once, <b>drawing 2 dice</b>. The graft has already defended, so that damage goes straight to <b>Health</b>. Reveal no Attack card for it.",
     "The measurements need revising. Please hold the tape while it grows."),
]

# ---- NO HP ON A LAB RAT. Every face printed one until 2026-12-13 -
#      "HP 1 | STR 2 | REC 2" on Rummage and Fidget, HP 2 on Whiz and
#      Mottle - and NOTHING IN THE GAME READ IT. rules/bat.html says so
#      in as many words, in the Wake-Up step that sets the Prototyrant's
#      Health: "It is the Prototyrant's alone: there is no Health per
#      Rat, and no Rat is ever knocked out."
#
#      IT CANNOT BE READ EVEN IN PRINCIPLE, which is what settles it.
#      Damage only ever lands in the Tyrant battle, and the battle is
#      the phase the Rats are not in - "Prototyrant fights alone: there
#      is no active Rat". There is no Rat for a blow to hit, so a
#      per-Rat Health track has no referent rather than no value.
#      batrev.py keeps RAT_HP for the SHARED_HP = False dial, which is
#      the retired per-Rat game and every figure measured before
#      2026-11-19; see batrev.py R46 for what the printed numbers were
#      measured to be worth.
#
#      THE PRECEDENT IS THIS GAME'S OWN, twice over. The Health Track
#      card was retired on 2026-11-23 for being "the one component in
#      BAT that existed only to hold a number", and the note below it
#      says why: "two things showing one number is how the printed
#      game's core Health and its Buff HP came to be confused for each
#      other in the first place". A second Health STAT printed on a
#      component is that same bug, and there is one Health in BAT.
#
#      STR AND REC STAY because both are read: rules/bat.html defines
#      STR ("how many Strategy rolls it gets", and every Lab Rat is STR
#      2, which Mottle's Side A moves), and step 9 spends REC by name.
#      The other three character cards in the set print all three stats
#      and all three are live on each; check_app_sync holds that apart
#      from this, so stripping HP from one of THEM fails.
RATS = [
    ("Rummage", "Scrounger - Side A", 2, 2, "Careful Borrower",
     "When checking whether a die Rummage borrowed is banished, you may reroll the check once."),
    ("Rummage", "Scrounger - Side B", 2, 2, "Tool Keeper",
     "When another Rat borrows one of Rummage's dice and it is not banished, return it available instead of exhausted."),
    ("Fidget", "Tinkerer - Side A", 2, 2, "Jury-Rig",
     "Once per Experiment, after Fidget rolls, reroll one miss. This does not use a Strategy roll."),
    ("Fidget", "Tinkerer - Side B", 2, 2, "Fine Tuning",
     "Once per Experiment, one of Fidget's basic hits counts as a Crit."),
    ("Whiz", "Prodigy - Side A", 2, 1, "Self-Sufficient",
     "If Whiz commits no borrowed die and does not use the Red die this Experiment, reduce the Experiment's Target by 1."),
    ("Whiz", "Prodigy - Side B", 2, 1, "Prepared",
     "If a different Rat was active on the previous turn, recover 1 of Whiz's exhausted dice after selecting Whiz and before committing dice."),
    ("Mottle", "Mutant - Side A", 2, 1, "Experimental Subject",
     "If at least one Specimen is revealed, Mottle has +1 STR for that Experiment and recovers 1 additional die this turn."),
    ("Mottle", "Mutant - Side B", 2, 1, "Specimen Adaptation",
     "Recover 1 additional die this turn for each Specimen grafted onto the Prototyrant."),
]


# R37/R38. PROTOTYRANT SYSTEMS - two landscape cards, four faces, and
# EXACTLY ONE of them in play. The composition chooses it, so the four have
# to match in VALUE: measured +1.6 / +3.3 / +2.6 / +2.8 at 20,000 games an
# arm, a spread of 1.7 against sigma 0.6. See simulation/batrev.py R37 and
# simulation/bathero.txt. If you retune one face, re-place all four - a
# face with a better economy would simply be the only face anyone takes.
#   THE PAIRS RULE FALLS ONTO THE PHYSICAL CARDS. Rummage and Fidget are
# the REC 2 pair and Whiz and Mottle the REC 1 pair, so the first pair
# picks the card and the second picks which way up. That splits
# the sixteen compositions 4 / 4 / 4 / 4, which bucketing by the NUMBER of
# B sides cannot do - C(4,k) is 1, 4, 6, 4, 1.
#   THE ECONOMY BLOCK LEFT THE PRINT ON 2026-12-08, Jon's call, and the
# cards turned landscape with it - the two went together, because that
# block is the whole reason decks.py called these portrait while every
# other hero card in the set is landscape. It printed the seated Red die,
# the dice cap's floor of 4 and the flat 3-dice recovery pass, word for
# word the same on all four faces, which is reference and not a face
# effect. rules/bat.html already owned every sentence of it: the Red die
# section's battle paragraph, "the cap is never below 4" in the committing
# step, and the recovery-pass box. A face now prints its OWN effect and
# nothing else.
#   DO NOT PUT IT BACK TO SAVE A LOOK AT THE BOOK. Four faces that share
# three sentences means the shared text is a rule, and a rule printed in
# two places is the Buff HP mistake in miniature - the book moves and the
# card does not. Buff HP stays on the dial and no face prints it either.
# ORDER IS LOAD-BEARING: [0::2] are the fronts and [1::2] the backs, so
# Matched Assembly backs Flush Reserve and Welded Mounts backs Improvised
# Frame. Reordering this list reshuffles which face each composition gets.
PROTO = [
    ("Matched Assembly", "Same &middot; Same",
     "The Prototyrant ignores the <b>commit color</b>. Every attack it makes is "
     "unrestricted, and it never commits two dice of another color instead."),
    ("Flush Reserve", "Same &middot; Split",
     "Once per battle, a <b>recovery pass</b> recovers <b>4</b> dice instead of 3."),
    ("Welded Mounts", "Split &middot; Same",
     "Once per battle, when the <b>exposed graft</b> would be destroyed, "
     "it is <b>retained</b> instead and cycles back into the Prototyrant&rsquo;s pile."),
    ("Improvised Frame", "Split &middot; Split",
     "Once per battle, commit <b>1 additional die</b>. That die is not exhausted: "
     "return it to the shared pool available."),
]


CAT = {'Power': '#8a3d2e', 'Mobility': '#2c6e63', 'Defense': '#3c5a8a', 'Senses': '#6b4a8a'}
# LIGHTER THAN THE #4a1f1f THIS REPLACES. Jon's call: the old
# maroon was nearly black on the band and on the back. Not lighter
# still - at #7c3636 the muted THE NOBULOUS SET line on the back
# stops holding against it.
ATTACK_ACC = '#6e3030'
SPEC_GOLD = '#b08a2e'


def C(title, sub, body, ftr='', warn=False, acc=None, tint=None, flavor='', dot=None):
    f = ('<div class="ftr%s">%s</div>' % (' warn' if warn else '', ftr)) if ftr else ''
    # A dotted card pads its header's right edge out to clear the dot, so
    # the title has 7.6mm less room than the rest of the set. Say which
    # style it is or title_cls measures a card that is not this one.
    hstyle = 'dot' if dot else ''
    cls = title_cls(title, CARD_SIZE, hstyle)
    st = ' style="--a:%s"' % acc if acc else ''
    bs = ' style="background:%s"' % tint if tint else ''
    flavor_html = ('<div class="flavor c">%s</div>' % flavor) if flavor else ''
    # An optional color dot sits in the top-right corner of the title band.
    fit, dot_html = hdr_fit(title, cls, CARD_SIZE, hstyle), ''
    hs = ' style="%s"' % fit if fit else ''
    if dot:
        hs = ' style="position:relative;padding-right:10mm;%s"' % fit
        dot_html = ('<span style="position:absolute;top:2mm;right:2.4mm;width:5.6mm;height:5.6mm;'
                    'border-radius:50%%;background:%s;border:.8pt solid #fff"></span>' % dot)
    return ('<div class="card"%s><div class="hdr"%s>%s<div class="t%s">%s</div><div class="s">%s</div></div>'
            '<div class="body"%s>%s<div class="spacer"></div>%s%s</div></div>'
            % (st, hs, dot_html, cls, title, sub, bs, body, flavor_html, f))


# Card backs first: the deck PnPs interleave them behind the fronts.
make_back('CardBack_BAT_Encounter', 'BAT', 'Experiment', '#2c5f4a')
make_back('CardBack_BAT_Upgrade', 'BAT', 'Splice', '#2c5f4a')
make_back('CardBack_BAT_TyrantAttack', 'BAT', 'Tyrant Attack', ATTACK_ACC)
print("card backs done")

cards = []
for n, t, e, flavor in EXPERIMENTS:
    cards.append(C(n, "Build-a-Tyrant Experiment",
                   '<div class="big">%d</div><div class="biglbl">Method</div>'
                   '<div class="txt c">%s</div>' % (t, e), SPEC_FTR, flavor=flavor))
print("Experiments", render_deck('BAT_Encounters', cards, 'BAT', back='CardBack_BAT_Encounter'))

# THE WAKE-UP CARD, on the Experiment back so it cannot be told from one
# face-down. Shuffled with the last two of the eight dealt Experiments, it
# is what makes the lab six, seven or eight turns long without the Rats
# knowing which.
wake = [C('Wake-Up', 'Build-a-Tyrant &middot; the old Tyrant stirs',
          '<div class="txt c">The Lab Phase ends at once.</div>'
          '<div class="txt">Combine the old Tyrant&rsquo;s undrawn deck and its discard, shuffle them, and stand them up as its Splices. Shuffle the Prototyrant&rsquo;s grafts into their own pile. Set the Prototyrant&rsquo;s Health to 12.</div>',
          'Whatever you have built is what you fight with.',
          flavor='The tank stops bubbling. Something in it is listening.')]
print("Wake-Up", render_deck('BAT_WakeUp', wake, 'BAT', back='CardBack_BAT_Encounter'))

# BAT'S 16 ORDINARY SPLICES. They were UPGRADES until 2026-11-23 - Jon's
# call, and the last of the generic words to go after 'part'. The SHEET
# STEM STAYS BAT_Upgrades: it is a filename, and renaming it would move
# every baked art URL in the mod, this back's among them, which NRJ's
# Modifications deck also prints.
cards = [C(n, s, '<div class="big">%d</div><div class="biglbl">Value</div><div class="txt">%s</div>' % (v, e),
           acc=CAT[s.split(' - ')[1]], flavor=f) for n, s, v, e, f in UPGRADES]
print("Splices", render_deck('BAT_Upgrades', cards, 'BAT', back='CardBack_BAT_Upgrade'))

cards = [C(n, s,
           '<div style="background:%s;color:#fff;font-size:6.4pt;font-weight:bold;letter-spacing:.2em;'
           'text-transform:uppercase;text-align:center;padding:.9mm;margin:-2.4mm -2.4mm 0">Specimen</div>'
           '<div class="big" style="margin-top:2mm">4</div><div class="biglbl">Value</div>'
           '<div class="txt">%s</div>' % (SPEC_GOLD, e),
           'Specimen. At most 1 may be retained for the Imposter Research Pool.',
           acc=CAT[s.split(' ')[0]], tint='#faf5e8', flavor=f) for n, s, e, f in SPECIMENS]
print("Specimens", render_deck('BAT_Specimens', cards, 'BAT', back='CardBack_BAT_Upgrade'))

# Each Attack card carries a color dot in the corner of its title band. The
# most recently revealed card sets the color the attacking Rat must commit
# (one die of it, or a same-color pair if none is available). 3 Green, 3 Yellow, 1 Blue - weighted to the weak
# dice, so the requirement usually costs the Rats something.
ATTACK_DOTS = ['G', 'B', 'Y', 'G', 'Y', 'G', 'Y']

cards = [C(n, "Tyrant Attack",
           '<div class="sub">Reveal on retaliation</div>'
           '<div class="txt">%s</div>' % e,
           'Discard after resolving. Reshuffle the discard when the deck is empty.',
           acc=ATTACK_ACC, tint='#f7f0ee', flavor=fl,
           dot=DOT[ATTACK_DOTS[i]]) for i, (n, e, fl) in enumerate(ATTACKS)]
print("Attacks", render_deck('BAT_TyrantAttacks', cards, 'BAT', back='CardBack_BAT_TyrantAttack'))

def ratcard(n, s, st, rec, an, at):
    return C(n, s,
             '<div class="txt c" style="font-size:9.4pt;font-weight:bold;margin-top:.6mm">'
             'STR %d &nbsp;|&nbsp; REC %d</div>'
             '<div class="sub" style="margin-top:3mm">%s</div>'
             '<div class="txt" style="margin-top:.4mm">%s</div>' % (st, rec, an, at),
             'Choose one side of each Lab Rat at setup.')


CARD_SIZE = LANDSCAPE
sides_a = [ratcard(*r) for r in RATS[0::2]]
sides_b = [ratcard(*r) for r in RATS[1::2]]
print("Rats", render_duplex('BAT_Rats', sides_a, sides_b, 'BAT', LANDSCAPE), 'two-sided')
CARD_SIZE = PORTRAIT

PROTO_FTR = ('Rummage &amp; Fidget choose the card, Whiz &amp; Mottle the side: '
             'matching sides Same, mixed Split.')


def protocard(n, pairs, at):
    return C(n, 'Prototyrant Systems - %s' % pairs,
             '<div class="txt" style="margin-top:.6mm">%s</div>' % at,
             PROTO_FTR)


# LANDSCAPE, like the Rats above - and CARD_SIZE has to say so as well as
# render_duplex, or title_cls and hdr_fit measure the four titles against a
# portrait card that is not being printed and the long ones wrap.
CARD_SIZE = LANDSCAPE
print("Prototyrant Systems",
      render_duplex('BAT_Prototyrant', [protocard(*p) for p in PROTO[0::2]],
                    [protocard(*p) for p in PROTO[1::2]], 'BAT', LANDSCAPE),
      'two-sided')
CARD_SIZE = PORTRAIT


# ---- NO HEALTH CARD. The Prototyrant's Health is a number you keep.
#
#      THERE WAS A CARD HERE UNTIL 2026-11-23: a 15-space grid, printed
#      green, with the Health die standing on 12 and stepped down one
#      space per point nothing absorbed. It was the Tyrant's Buff HP
#      before 2026-11-20 and the Prototyrant's shared Health after it,
#      and in both lives it was the one component in BAT that existed
#      only to hold a number.
#
#      IT LEFT THE TABLE FIRST, THEN THE BOOK, THEN THIS FILE. The dial
#      beside the battle pool took the number over on 2026-11-21; the
#      rulebook stopped listing it as a component on 2026-11-22; Jon
#      retired the print on 2026-11-23. TRACK_GREEN, TRACK_CSS,
#      track() and the `buff` deck went with it, as did its card back,
#      its pack.py entry, its catalog entry and its line in
#      tts/decks.py - the mod's bag is built from that manifest, so a
#      deck left there is a deck still in the box.
#
#      DO NOT PUT IT BACK WITHOUT THE BOOK. Every other count in the
#      set is a number the table keeps, and two things showing one
#      number is how the printed game's core Health and its Buff HP
#      came to be confused for each other in the first place.
#
#      THE NAME IS NOT RETIRED, THOUGH - only the component. Jon's call
#      of 2026-12-01: the book may call the dial BUFF HP, and the
#      simulation may call it anything. What went wrong in 2026-11-12
#      was two STATS, not two names for one, and there is one stat now.
#      check_app_sync stopped banning the string that day. This
#      paragraph still stands: no card, no sheet, no deck entry. A name
#      on a dial is not a component.

