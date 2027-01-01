import re
import sys; sys.path.insert(0, '/home/claude/cards')
from gen import render_deck, render_duplex, make_back, hdr_fit, title_cls, DOT, LANDSCAPE, PORTRAIT, subj_icon, ACCENT

# The shape of the cards being built, for header measurement.
CARD_SIZE = PORTRAIT

# THE IMPOSTER CLAUSE, one per Tier III card, used only in the Imposter
# Scenario and dead in the game the card comes from - so BAT, NAP and
# AoS keep every number they were calibrated to and only the finale has
# to be re-measured.
#
# It fires when you spend the card to answer an Exhibit, alongside the
# -2 rather than instead of it, and lasts that session only: nothing to
# track between sessions and nothing to track between games. A Candidate
# has no clause, which is what finally makes a retained card different
# from a card you merely did not throw away.
#
# Each one is modelled on what the card already prints at home, because
# that is the whole point - Red Means Go is the card where Red keeps
# working when it should have been spent, in the laboratory and in the
# chamber. Two of them (Diagnostic Port, Resource Fork) are their AoS
# Rewards word for word, since those were already written in the
# finale's own vocabulary.
#
# LENGTH IS A CONSTRAINT HERE, not a style note. The footer is the only
# room left on these cards; check_cards.py's ink pass prints the slack
# per card and three of these were trimmed to fit it.
IMP = {
 "Unexpected Resilience":
   "The first time Damage would take you to 0 Health this session, you "
   "remain at 1.",
 "Successful Integration":
   "Ignore the Damage of one standing Exhibit at this session's Resolve.",
 "Acceptable Losses":
   "Lose 1 Health to recover 2 exhausted dice.",
 "Cross-Species Compatibility":
   "Move the dice lying on one standing Exhibit to another standing "
   "Exhibit, successes and all.",
 "Controlled Failure":
   "Place a different Exhibit you just deployed on the bottom of the "
   "Dossier.",
 "Red Means Go":
   "Red does not exhaust this session.",
 "Borrow the Master's Notes":
   "Exhaust 2 available dice of any color to place 2 successes on an "
   "Exhibit you just deployed.",
 "Raid the Supply Cabinet":
   "Before a Strategy roll, recover 3 dice, or all of one non-Red color.",
 "Extra Credit?":
   "Deploy 1 more Exhibit now, recovering 2 dice for it rather than 1. "
   "You may answer it as well.",
 "Helpful Test Subject":
   "After a Strategy roll, reroll any number of misses.",
 "Nobulous Owes You One":
   "Spend this on an Exhibit of any domain.",
 "Definitely Curriculum-Approved":
   "Ignore the attention's color restriction for one Strategy roll this "
   "session.",
 "Diagnostic Port":
   "Reroll one entire Strategy roll.",
 "Privilege Escalation":
   "Spend this on an Exhibit deployed in an earlier session.",
 "Resource Fork":
   "Recover 2 exhausted dice.",
 "Packet Sniffer":
   "Look at the top 3 cards of the Dossier and return them in any order.",
 "Garbage Collection":
   "At this session's Resolve, committed dice that applied nothing do "
   "not exhaust.",
 "Root Access":
   "Treat one missed die as a Crit.",
}


def imp_ftr(n):
    """The Imposter clause of card `n`, as a run-in footer lead.

    NOT `imp`: that name is already the list of Imposter Task card HTML
    further down this file, and shadowing it fails at import.
    """
    return '<b>Imposter:</b> %s ' % IMP[n]


# Match each NRJ card to its base-game analog.
#
# OUT OF gen.ACCENT SINCE 2026-12-09, not typed again here. These three
# are not colours this file chose: they ARE the three families' header
# colours, and the whole point of a card carrying one is that it reads
# as belonging to that family. They were the same three literals twice
# over until NAP's moved and only one copy followed.
BAT_H, NAP_H, AOS_H = ACCENT['BAT'], ACCENT['NAP'], ACCENT['AoS']
CAT = {'Power': '#8a3d2e', 'Mobility': '#2c6e63', 'Defense': '#3c5a8a', 'Senses': '#6b4a8a'}
NAP_SETBACK, NAP_OPP = '#2f6ba8', '#c79a1e'
AOS_LIM = '#2f5966'
DOMAIN = {'Knowledge': NAP_H, 'Physical': BAT_H, 'Cover-Up': AOS_H}
MOD_STRIP = '#4a4238'


def C(title, sub, body, ftr='', warn=False, acc=None, tint=None, hdr=None,
      flavor=''):
    f = ('<div class="ftr%s">%s</div>' % (' warn' if warn else '', ftr)) if ftr else ''
    # Flavour sits under the rules and above the footer, as build_bat.C does.
    fl = ('<div class="flavor c">%s</div>' % flavor) if flavor else ''
    cls = title_cls(title, CARD_SIZE)
    st = ' style="--a:%s"' % acc if acc else ''
    bs = ' style="background:%s"' % tint if tint else ''
    # `hdr` fixes the header depth for a whole deck, so a two-line title does
    # not push the body down relative to a one-line one.
    hs = hdr_fit(title, cls, CARD_SIZE) if hdr is None else hdr
    return ('<div class="card nrj"%s><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">%s</div></div>'
            '<div class="body"%s>%s<div class="spacer"></div>%s%s</div>'
            '<div class="nrjtag">Nobulous Research Journal</div></div>'
            % (st, ' style="%s"' % hs if hs else '', cls, title, sub, bs, body, fl, f))


def dotspan(c):
    return '<span style="display:inline-block;width:2.8mm;height:2.8mm;border-radius:50%%;' \
           'background:%s;border:.4pt solid #6b6459;vertical-align:-.4mm"></span>' % DOT[c]


def successes_row(dot, count, color):
    """Same shape as the NAP Opportunity / Setback cards."""
    return ('<div class="row" style="gap:3mm;align-items:center">%s'
            '<div style="font-size:24pt;font-weight:bold;color:%s;line-height:1">%d</div>'
            '<div style="font-size:6.4pt;letter-spacing:.14em;text-transform:uppercase;color:#8a8272">'
            'Successes</div></div>' % (dotspan(dot), color, count))


def T(x, cls='txt'):
    return '<div class="%s">%s</div>' % (cls, x)


# ---- THE TWO PROTOCOLS THAT READ AN EXPERIMENT'S PRINTED TARGET, retuned
# 2026-12-14 when BAT flattened its 20 Experiment values to ten 3s and ten 4s
# (R53 in simulation/batrev.py). BOTH CARDS WERE WRITTEN AGAINST A RANGE OF
# TWO TO SIX AND NEITHER SURVIVED IT.
#
# Accelerated Trials helped "printed Target 5+", which after the flattening
# is no Experiment at all - a printed card that cannot fire. Independent
# Funding taxed "printed Target 4 or lower", which is now EVERY Experiment,
# so a conditional cost became an unconditional one. The Tier I table made
# both visible at once: Accelerated Trials and Questionable Methodology
# printed byte-identical figures on all four columns, which is what two
# different no-ops look like, and Independent Funding fell to the worst of
# the six.
#
# RETUNED TO THE SAME INTENT, not to the same fraction. Accelerated Trials
# helps the harder half and Independent Funding taxes the easier half, which
# is what each card is for; the halves are now 10 of 20 where they were 8 and
# 12. check_app_sync holds both thresholds against the deck the cards
# actually print, which nothing did before this - that is why a change to
# BAT could kill two NRJ cards in silence.
#
# AND THE COST CAME DOWN WITH THE TRIGGER, which the retune alone did not
# fix. Accelerated Trials paid two dice for its -1 Target against a trigger
# that fired on 8 of the 20 Experiments; the flat deck's dear half is 10 of
# 20, so the same bill arrives more often. Measured at Standard, 1,200 games
# a seed over three seeds, against the six-card baseline: two dice -4.2 of
# great third, one die +0.1, none at all +8.1, where the card measured +2.3
# before any of this. Two dice turned a Protocol a player wants into one
# they do not, so the cost is one die. ACCEL_DICE in batrev.py is the dial.
#
# AND BOTH WENT BACK TO RANGE WORDING ON R54, the same day, when two 2s
# and two 5s were put back into BAT's Experiment deck. With four values
# there is a dear half and a cheap half again, so the cards read "printed
# Target 4+" and "printed Target 3 or lower" - their original shape, and
# a truer statement of what each card is for than naming one exact value
# was. EACH STILL FIRES ON 10 OF THE 20, so neither price moved and
# neither needed re-measuring: ACCEL_FLOOR_REV and FUNDING_CEIL are
# unchanged at 4 and 3, and only the printed sentence changed.
PROTOCOLS = [
 ("Cross-Contamination", "The first time each Rat borrows a die, it may borrow any color. If that die is banished, the batch is spoiled: on each of your next 3 completed Experiments, the old Tyrant chooses which Splice it reclaims."),
 ("Shared Equipment Budget", "At setup, randomly select 1 personal die and place it in a common Equipment pool. After completing an Experiment, the active Rat may exchange up to 2 personal dice with Equipment dice."),
 ("Accelerated Trials", "Experiments with printed Target 4+ have -1 Target. Before every such attempt, exhaust 1 of the active Rat's available dice, Purple first; if it holds no Purple, exhaust its weakest."),
 ("Questionable Procurement", "Shuffle 1 additional random Specimen into the Splice deck."),
 ("Independent Funding", "At the start of each Experiment with printed Target 3 or lower, exhaust 2 of the active Rat's available dice, Blue first; if it holds no Blue, exhaust its weakest. The grant funds ambitious work only. When a Rat lends a die and that Experiment is completed, the lender recovers 1 die."),
 ("Questionable Methodology", "From Experiment 5 on, after the two Splices are revealed, the old Tyrant reclaims the stronger one at once and a replacement is revealed. This is not optional."),
]
# R34: THESE SIX WERE WRITTEN FOR A RAT THAT HELD THEM, and no Rat has
# held a Splice since rules/bat.html adopted the scavenged-Tyrant design on
# 2026-11-20. Every Experiment grafts a Splice to the Prototyrant and the old
# Tyrant reclaims the other, so a Modification ends up EXPOSED on one
# machine or the other and Health is one pooled track. The printed text
# still said "the holder may not borrow dice", "1 less Health", "cannot be
# selected as active on consecutive turns" and - on Redundant Organs - "the
# first time the holder would be knocked out", which rules/bat.html answers
# in as many words: no Rat is ever knocked out. The cards were describing
# the retired game, which is simulation/bat.py and not the model of record.
#
# THE RULINGS ARE batrev.py's R34, narrowest first, and they are live there
# as GRAFT_DAMAGE / GRAFT_SOAK / MOD_NO_RED / MOD_NO_BORROW /
# MOD_PASS_PENALTY / MOD_LAST_STAND / MOD_HP_COST / MOD_RECOVER. The taps
# went with the holder: in this structure an exposed graft's text is passive,
# because its Value is already doing three jobs - the Rats' dice cap, the
# Target they must meet, and the Tyrant's attack dice.
#
# HYPERMETABOLISM'S LAB COST IS PRINTED AND NOT MODELLED, which batrev.py
# declares ("OMITTED on the lab side, where its cost sits"). It is a cost,
# so the real game is HARDER than the figure, which is the safe direction.
MODS = [
 ("Extra Limbs", "Mobility &middot; Value 4", "+1 damage while this is the exposed graft. No Rat may borrow dice while it is exposed.",
  "The tailor asks how many sleeves. Nobulous asks how soon he needs to know."),
 ("Secondary Brain", "Senses &middot; Value 4", "+1 damage while this is the exposed graft. Red may not be committed while it is exposed.",
  "A second opinion, now available during the first."),
 ("Adrenal Gland", "Power &middot; Value 5", "+3 damage while this is the exposed graft. While it is grafted, the Prototyrant's Health track starts 1 lower, minimum 1.",
  "The gland arrives packed in ice. The ice is sweating."),
 ("Bone Plating", "Defense &middot; Value 4", "Soaks 2 while this is the exposed graft. The active Rat recovers 1 less on a pass while it is exposed.",
  "The skeleton has taken an interest in exterior work."),
 ("Redundant Organs", "Defense &middot; Value 5", "Soaks 1 while this is the exposed graft. The first time the Prototyrant would fall, it holds at 1 Health and this graft is destroyed instead.",
  "Nobulous counts the kidneys twice. He prefers the larger answer."),
 ("Hypermetabolism", "Senses &middot; Value 4", "Recovery +2 on a pass while this is the exposed graft. While it is grafted, exhaust 1 of the active Rat's available dice at the end of each Experiment, Purple first; if it holds no Purple, its weakest.",
  "The feeding schedule has been replaced by a chute."),
]
# UNEXPECTED RESILIENCE CARRIES ITS RESTRICTION ON THE CARD. It printed
# "Once per game, recover all of that Rat's dice" with no timing, and the
# model only ever reached for it when a Rat could not attack at all - so the
# card measured 0% spent against 91% claimed and the restriction existed
# only in simulation/bat.py. Played at any competent moment the unrestricted
# card is worth +10.2 on its own and puts BAT's Tier III at 57.9%, ABOVE its
# own 53.2% solo column, which is the one shape a tier must not have.
# Capping the DICE does not fix it - even a single recovered die reads +7.0,
# because the Tyrant battle's binding constraint is the shared pool and the
# value is in the timing, not the amount. So the timing is what the card now
# prints, and it is what the name always suggested.
# See RESILIENCE_TRIGGER in simulation/bat.py.
# R35: THE SIX NOTES, RE-EXPRESSED WHERE THE REVISION DELETED WHAT THEY
# REFERRED TO. Two of the six were broken outright and nobody could tell
# from the card: Cross-Species Compatibility asked the active Rat to tap an
# Upgrade held by another SURVIVING Rat, and the Rats leave the table at
# Wake-Up, so simulation/audit.py caught it firing in 0 of 1500 games;
# Successful Integration's "ignore the +1 Target from revealing a Specimen"
# was voided when R2 replaced the blanket surcharge with Target = combined
# Value - Experiment number, so it ignored a surcharge that no longer
# existed. Both now do what their names always promised.
#
# AND THE CLAIM COST NAMES WHAT IT ACTUALLY TAKES. "Your next earned
# Upgrade" is the retired game's currency; batrev.py has the bill fall due
# on the next COMPLETED Experiment, and what it costs is the PICK - which
# is exactly why Acceptable Losses, which refunds a pick, is the strongest
# Note in the deck. rules/nrj.html says it the same way now.
#
# ALL SIX REWARDS ARE MODELLED as of 2026-12-11 (batrev.py R35b), and the
# re-measure that followed said the opposite of what this comment used to
# predict. It read "Tier III is a LOWER BOUND - the real game is easier
# than the published column". It is HARDER. The rewards were never the
# point: the CONDITIONS were. Four of the six printed conditions this
# module's words had made unreachable, so an appetite of two Notes bought
# 1.16 of them and half the price went unsent. Six live conditions charge
# it. One Note now costs 5.2 points of great-lab win rate and the second
# 7.2 more, where the arm at 1 Note used to RISE - a tier making its own
# game easier, which is the defect simulation/tiers() ends on.
#
# AND SUCCESSFUL INTEGRATION'S CONDITION CHANGED THE SAME DAY, which is
# the only card text altered by any of this. It read "Claim WHEN the
# Prototyrant has a Specimen grafted" - a board state true in 92% of
# games, and the only one of the six that said "when" rather than naming
# an event. It was not a condition: the Note was claimed, the pick was
# paid, and nothing had been decided. It now asks for the thing the card
# is named after. Grafting a Specimen on a success costs a board decision,
# because the Rats choose which revealed part to keep and the Specimen may
# not be the stronger one.
#   MEASURED NOT TO RE-PRICE THE TIER, which is the point: six seeds at
# 1500 games move every arm by a point or less, inside this model's own
# noise bar, while claims at the two-Note arm fall 1.92 -> 1.81. The
# decision moved and the price did not. batrev.SI_CONDITION keeps the
# printed-until-today reading as "graft", and check_app_sync pins this
# sentence against the dial so the card and the model cannot drift again.
NOTES = [
 ("Unexpected Resilience", "Claim after a Rat completes an Experiment without committing Red. Claiming gives up your next completed Experiment's pick.", "Once per game, when there are no available dice, recover them all."),
 ("Successful Integration", "Claim after a Rat completes an Experiment and grafts a Specimen. Claiming gives up your next completed Experiment's pick.", "Once per game, treat a revealed Specimen as Value 2 for the Target."),
 ("Acceptable Losses", "Claim after failing 3 Experiments within the same four-Rat rotation. Claiming gives up your next completed Experiment's pick.", "Once per game after another failure, choose which revealed Splice the old Tyrant reclaims."),
 ("Cross-Species Compatibility", "Claim after a Rat completes an Experiment using a borrowed die. Claiming gives up your next completed Experiment's pick.", "Once during the battle, also use the graft you set aside this round."),
 ("Controlled Failure", "Claim after failing 2 Experiments in a row. Claiming gives up your next completed Experiment's pick.", "Once later, after revealing an Experiment, discard it and reveal a replacement from the undealt reserve."),
 ("Red Means Go", "Claim after Red provides the success that completes an Experiment and another Rat's die also contributed. Claiming gives up your next completed Experiment's pick.", "Once per game, place Red on a non-active Rat instead of setting it aside; in the battle, instead of exhausting it."),
]
NRJ_BLUE = '#1f4e6b'
# Card backs first: the deck PnPs interleave them behind the fronts.
make_back('CardBack_NRJ_Protocol', 'NRJ', 'Experimental Protocol', NRJ_BLUE)
make_back('CardBack_NRJ_ResearchNote', 'NRJ', 'Research Note', NRJ_BLUE)
make_back('CardBack_NRJ_Interference', 'NRJ', 'Nobulous Interference', NRJ_BLUE)
make_back('CardBack_NRJ_BackdoorRoutine', 'NRJ', 'Backdoor Routine', NRJ_BLUE)
# MIDNIGHT BLUE AS OF 2026-12-09, Jon's call, and it is the one
# back in the set that is not its own cards' header colour: the
# Council Test faces keep the Imposter purple, which NAP now
# shares, and the back is what tells the deck apart on the table
# from the four NRJ_BLUE backs it is shuffled beside.
COUNCIL_BACK = '#1a2b5c'
make_back('CardBack_NRJ_CouncilTest', 'Council Test',
          'Imposter Scenario', COUNCIL_BACK)
print("card backs done")

prot = [C(n, "NRJ &middot; Experimental Protocol", '<div class="sub">Draw 1 at setup</div>' + T(e),
           'Tier I &mdash; Agenda.', acc=BAT_H) for n, e in PROTOCOLS]
mods = [C(n, "NRJ &middot; " + s,
            '<div style="background:%s;color:#fff;font-size:6.2pt;font-weight:bold;letter-spacing:.18em;'
            'text-transform:uppercase;text-align:center;padding:.9mm;margin:-2.4mm -2.4mm 0">'
            'Unauthorized</div>' % MOD_STRIP + T(e),
            'Grafted to the Prototyrant, or reclaimed by the old Tyrant. Tier II &mdash; Contamination.',
            flavor=fl, acc=CAT[s.split(' ')[0]], tint='#f6f2ea') for n, s, e, fl in MODS]
notes = [C(n, "NRJ &middot; Research Note", '<div class="sub">Claim when earned</div>' + T(c) +
            '<div class="sub" style="margin-top:2.5mm">Reward</div>' + T(r),
            imp_ftr(n) + 'Tier III &mdash; Exploitation.',
            acc=BAT_H) for n, c, r in NOTES]
print("Protocols", render_deck('NRJ_BAT_Protocols', prot, 'NRJ', back='CardBack_NRJ_Protocol'))
# THE SPLICE DECK'S BACK, NOT NRJ'S. rules/nrj.html's Tier II:
# "Remove 6 ordinary Splices from the Splice deck and shuffle the 6
# Unauthorized Modifications in to replace them" - so a Modification
# is drawn from the carcass like any Splice, and an NRJ back on it
# told the table which six cards they were before anyone turned one
# over. CARD_MANIFEST.txt has said CardBack_BAT_Upgrade since the
# module shipped, and tts/decks.py deals it; this line and
# build_catalog.py were the two that disagreed, so the PRINTED
# cards were the wrong ones. Found 2026-12-09, beside the Element
# mats, by a check that now holds the three owners together.
print("Modifications", render_deck('NRJ_BAT_Modifications', mods, 'NRJ', back='CardBack_BAT_Upgrade'))
print("Research Notes", render_deck('NRJ_BAT_ResearchNotes', notes, 'NRJ', back='CardBack_NRJ_ResearchNote'))


# name, subject, recovery-color dot, ReqTarget, DemTarget, effect,
# Request reward, Demand reward.
# The dot is not decoration: Required Effort, completing, storing progress
# and the next slot's queued colour all read "that Assignment's color dot",
# so an Assignment without one is under-specified. One of each colour, each
# matching a colour its own subject already uses.
# Not IMPOSTERS, which is the five hero cards further down. These are
# NAP's four Tier II Assignments.
#
# THE LAST TWO COLUMNS WENT ON 2026-11-12, when the base Tasks gained Demand
# rewards. These four stay Mandatory and worth no Credit - that is the whole
# point of them, and they already displace four Credit Tasks - but a
# mandatory card that pays nothing on either face is upkeep wearing a name.
# A modest recovery on both sides lets clearing one help the next roll. The
# REQUEST recovery pays a colour other than the card's own dot, the same rule
# the base Tasks follow; a Demand recovery may match it.
#
# THE DEMAND SIDE NO LONGER REPEATS "If unresolved, flip to Demand". It
# printed that on the Demand face, where it is either already done or
# nonsense, and the flip is now one rule in rules/nrj.html for all four.
IMPOSTER_TASKS = [
 ("Neural Extraction Practicum", "Anatomy", 'P', 5, 6, "On completion, hold 1 contributing die here until End of Day.", "recover 1 Green or Blue die", "recover 1 Green die"),
 ("Load-Bearing Prosthetics", "Engineering", 'B', 4, 5, "At least 2 applied successes must come from the same color.", "recover 1 Purple or Green die", "recover 1 Blue die"),
 ("Emergency Specimen Handling", "Procedure", 'Y', 4, 5, "Commit at least 2 dice on your first attempt.", "recover 1 Green or Blue die", "recover 1 Green die"),
 ("Containment Drill", "Theory", 'G', 4, 5, "If unresolved, exhaust 1 available die before flipping.", "recover 1 Purple or Yellow die", "recover 1 Yellow die"),
]
# name, recovery-color dot, successes, effect
#
# ONE BASE SETBACK LEAVES FOR EACH FOLLOWING SETBACK THAT ARRIVES, which is
# what the footer below says as of 2026-11-07 and what all four owners now
# play.  It used to read "These 4 replace the 3 base Setbacks", and every
# owner had the 3 hard-coded: the whole base set was swept out for exactly 3
# Following cards.  That was only equivalent while the difficulty count was 3
# everywhere.  Once Hard and Nobulous carried 4 and 5 Setbacks, TURNING TIER I
# ON MADE THEM EASIER - the overlay was handing back a Setback, or two, in
# exchange for making three of them nastier.  See rules/RULES_CHANGELOG.txt.
#
# TWO OF THE FOUR WERE REWORDED 2026-11-12.
#
# WHERE DID I PUT THAT? printed "one die committed here cannot be recovered
# by Special Recovery", and a die committed here is normally STORED on the
# card - where Special Recovery cannot reach it anyway, because Special
# Recovery takes from the exhausted pool. So the clause named a die that was
# already ineligible and cost nothing in the common case. It now bites the
# recovery itself: the queued sweep leaves one die of that colour behind.
#
# UNSCHEDULED DEMONSTRATION went from once a Time Slot to once a ROLL. "At
# least one die here before committing dice to another Assignment in this
# Time Slot" is paid off by a single die in the slot's first roll and is
# then free; per roll, it is a tax on every roll the card survives, which is
# what the other three are.
FOLLOWING = [
 ("Nobulous Needs This Now", 'Y', 7, "While unresolved, the first die you commit to another Assignment each Time Slot must match that Assignment's recovery-color dot."),
 ("Unscheduled Demonstration", 'G', 7, "While unresolved, commit at least one die here before committing dice elsewhere on each roll."),
 ("Minor Laboratory Fire", 'B', 8, "At the end of each Time Slot this remains unresolved, exhaust 1 available die."),
 ("Where Did I Put That?", 'P', 8, "While unresolved, Special Recovery at the start of each Time Slot leaves 1 die of the queued color exhausted."),
]
# name, recovery-color dot, successes, effect
# name, dot, successes, effect, when: "exam" keeps the card for the Final Exam,
# "now" resolves on completion. Tier III banks its help for the exams, where NAP
# is actually lethal; the two immediate cards do things an exam has no room for.
# TARGETS RAISED 2026-11-06 to 4/4/5/5/4/5, which is what the six base
# Opportunities these REPLACE cost - nap.OPPORTUNITIES. They were 3/3/3/3/4/3,
# a mean of 3.17 against the base 4.50, so Tier III was handing out six cards
# that were both stronger and cheaper than the ones they displaced. Tier I's
# own note already states the principle: the Following Setbacks "displace base
# Setbacks of similar weight". This is the same rule applied to Tier III, and
# it is a cost correction, not a re-pitch - see simulation/RESULTS.txt.
#
# THREE WORDINGS TIGHTENED 2026-11-12, no Target moved.
#
# RAID THE SUPPLY CABINET gained the choice that makes it a different card
# from the base Raid the Supply Closet rather than a bigger one: 3 dice of
# DIFFERENT colours, or ALL the exhausted dice of one non-Red colour. The
# second branch is worth up to 4 and is the one an exam's colour restriction
# actually wants.
#
# EXTRA CREDIT? said "the most recently completed Task", which includes the
# six unmarked Tasks that carry no subject at all - so the card could name a
# subject out of nothing. It reads CREDIT Task now. Its second clause said
# "reveal an additional Assignment", which is the reveal-two-take-one
# language and implies a discard; it adds the top card to the active slot.
#
# BORROW THE MASTER'S NOTES says OPTIONAL, which rules out the four
# Mandatory Imposter Tasks a Tier II deck is carrying. "Non-Credit" alone
# would have let it clear one of those for free.
# REVISED 2027-01-01, TEXT ONLY. Every name, colour dot, Target and the
# now/exam split is UNTOUCHED: the names key finale.CLAUSE_WORTH and this
# file's own IMP table, the Targets were raised to the base Opportunities'
# on 2026-11-06 and hold Tier III at 81-88% of its own solo cell, and
# "four bank, two resolve" is what rules/nrj.html describes. What moved is
# the words, and why is below each card.
#
#   THE CARDS NAMED A MOMENT THE RULEBOOK NO LONGER HAS. rules/nap.html was
# rewritten around Final Examination Day on 2026-12-30 and says "strategy
# roll" fourteen times and "exam roll" NOT ONCE - and these cards' own
# IMPOSTER clauses, in IMP below, have said "Strategy roll" since they were
# written. So one face named one kind of moment two different ways, which is
# the Master Adept hub's fault of 2026-12-30 ("TURN A QUARTER AFTER EACH
# ROLL" beside edges reading AFTER STR PHASE) in a second deck. The exam
# clause now uses the words the Imposter clause already used.
DEVIOUS = [
 # "an optional, non-Credit Request" is rules/nap.html's DEFINITION of an
 # Opportunity, not its name, and "here" named no place. Same effect.
 ("Borrow the Master's Notes", 'G', 4, "Exhaust 2 available dice to complete another Opportunity in this Time Slot with a printed Target of 4 or less.", "now"),
 # THE SECOND HALF IS CUT - the one that returned a whole colour at once -
 # and cutting it moves no figure in this repository. It was never
 # implemented: nap.final_exam() does the first half only and napm.py's day
 # implements exactly what it does, so every NAP figure ever published was
 # measured without it. It had also become a DUPLICATE: Final Examination
 # Day's step
 # 2 reads the leftmost examination's dot and recovers every exhausted die
 # of that colour, free, three times a day. What is left is the half the
 # board does NOT grant - dice spread across colours, at a moment you pick.
 ("Raid the Supply Cabinet", 'Y', 4, "Final Exam: before a strategy roll, recover up to 3 exhausted dice of different colors.", "exam"),
 # "here" again.
 ("Extra Credit?", 'G', 5, "Gain 1 Credit in your last Credit Task's subject. Add the top Assignment to this Time Slot if there is room, ignoring its Skulls.", "now"),
 # THE OLD WORDING NAMED A ROLL AMBIGUOUSLY, in a way it had not been: one
 # strategy roll holds up to STR commit-and-roll steps, so there are up to
 # three throws inside one. "a roll" is rules/nap.html's coupon vocabulary ("Every
 # coupon prints when it may be spent, before or after a roll"), and "its
 # misses" names the throw whose misses are rerolled.
 ("Helpful Test Subject", 'B', 5, "Final Exam: after a roll, reroll any number of its misses.", "exam"),
 # "REDUCE ITS TARGET" HAD NO ANTECEDENT LEFT. A roll has no Target now -
 # examinations do, and one strategy roll allocates successes among THREE
 # of them - so the card named a quantity that had stopped existing. It
 # names the examination.
 #   AND IT REACHES THE STEP THE DAY IS LOST AT. All four coupons acted at
 # step 4 or later while every death in napm.py is an Evaluation, two
 # thirds of them in the Morning, and what kills is step 3: pay the whole
 # row's knowledge in full before a die is rolled, or forfeit at 1 Health
 # each. Not one of the four could be spent on it. This one can.
 #   BOTH HALVES ARE IMPLEMENTED, each in the ending that has the mechanic:
 # the target cut in nap.py and napm.py, the knowledge payment in napm.py,
 # because nap.py's shipped exam HAS NO KNOWLEDGE (0 mentions against 29).
 # That is also why this clause cannot move NAP's published Tier III
 # ladder, whose Nobulous rung clears its own solo cell by 0.2 points.
 ("Nobulous Owes You One", 'P', 4, "Final Exam: before a strategy roll, reduce one examination's success target by 3, or pay its knowledge cost in full instead.", "exam"),
 # rules/nap.html's own noun for these twelve is "examination".
 ("Definitely Curriculum-Approved", 'Y', 5, "Final Exam: ignore one examination's printed restriction.", "exam"),
]
DEV_FOOTER = {
 "now": "Optional. No storage. Resolve immediately. Tier III &mdash; Exploitation.",
 "exam": "Optional. No storage. When completed, keep this card: spend it once during the "
         "Final Exam, or discard it during the apprenticeship to ignore one Setback's "
         "restrictions for the rest of the game. Tier III &mdash; Exploitation.",
}
# Imposter Tasks use the base NAP Task layout: spine name, Request band top,
# Demand band bottom, key rule on the right spine.
CARD_SIZE = LANDSCAPE
imp = []
for n, subj, dot, rt, dt, e, rrew, drew in IMPOSTER_TASKS:
    # Same marks block as a base Task: subject icon, then the colour dot.
    marks = ('<div class="marks">%s<div class="dt" style="background:%s">'
             '</div></div>' % (subj_icon(subj), DOT[dot]))
    w = n.split()
    best, bi = 10**9, 1
    for i in range(1, len(w) or 1):
        m = max(len(' '.join(w[:i])), len(' '.join(w[i:])))
        if m < best:
            best, bi = m, i
    l1, l2 = ' '.join(w[:bi]), ' '.join(w[bi:])
    fs = max(6.4, min(9.4, 9.4 * 22.0 / max(best, 1)))
    left = ('<div class="spine l"><div class="track n">'
            '<div class="vert name" style="font-size:%.1fpt;width:40mm">'
            '<div style="white-space:nowrap">%s</div><div style="white-space:nowrap">%s</div>'
            '</div></div></div>%s' % (fs, l1, l2, marks))
    right = ('<div class="spine r" style="background:#f3eef7"><div class="track p">'
             '<div class="vert rr nowrap" style="width:52mm">'
             '<span class="penlbl" style="color:%s">Imposter Task &nbsp;</span>'
             '<span class="pen" style="color:%s">Grants no Credit</span>'
             '</div></div></div>' % (NAP_H, NAP_H))
    mid = ('<div class="mid">'
           '<div class="band" style="background:#3f7a4e">Request</div>'
           '<div class="half"><div class="row" style="gap:2.8mm;align-items:center">'
           '<div style="font-size:23pt;font-weight:bold;color:#3f7a4e;line-height:1">%d</div>'
           '<div style="font-size:9pt;line-height:1.26">%s <b>Reward:</b> %s.</div></div></div>'
           '<div class="rule"></div>'
           '<div class="half d"><div class="row" style="gap:2.8mm;align-items:center">'
           '<div style="font-size:23pt;font-weight:bold;color:#a8332c;line-height:1">%d</div>'
           '<div style="font-size:8.4pt;line-height:1.26">Mandatory. '
           'Tier II &mdash; Contamination. <b>Reward:</b> %s.</div></div></div>'
           '<div class="band d180" style="background:#a8332c">Demand</div>'
           '</div>' % (rt, e, rrew, dt, drew))
    imp.append('<div class="card nrj">%s%s%s'
                 '<div class="nrjtag">Nobulous Research Journal</div></div>' % (left, mid, right))
fol = [C(n, "NRJ &middot; Following Setback",
            successes_row(d, t, NAP_SETBACK) + T(e),
            'Mandatory. Follows into the next Time Slot if unresolved, including Evening to the next '
            'Morning. 3 of these 4 go in; one base Setback leaves for each, '
            'as far as your difficulty has them. '
            'Tier I &mdash; Agenda.', warn=True, acc=NAP_SETBACK)
          for n, d, t, e in FOLLOWING]
dev = [C(n, "NRJ &middot; Devious Opportunity",
            successes_row(d, t, '#9a7410') + T(e),
            imp_ftr(n) + DEV_FOOTER[w],
            acc=NAP_OPP) for n, d, t, e, w in DEVIOUS]
print("Imposter Tasks", render_deck('NRJ_NAP_ImposterTasks', imp, 'NRJ', LANDSCAPE, back='CardBack_NAP_Assignment'))
print("Following Setbacks", render_deck('NRJ_NAP_FollowingSetbacks', fol, 'NRJ', LANDSCAPE, back='CardBack_NAP_Assignment'))
print("Devious Opportunities", render_deck('NRJ_NAP_DeviousOpportunities', dev, 'NRJ', LANDSCAPE, back='CardBack_NAP_Assignment'))
CARD_SIZE = PORTRAIT

# THE RECYCLE CLAUSE IS CAPPED AT ONCE PER PROGRAM. It read "WHEN an
# already-Overheated Program fails" until 2026-11-06, with no limit, and
# measured 1.2% at Tier I against a 51.8% solo column - a loss rather than a
# difficulty setting, drawn 1 game in 6. The clause is the whole of it: with
# the recycle off the card reads 52.1%, ABOVE the solo column, so this wants
# capping and not cutting. Normal escalation is regulated -> overheated ->
# aside; "begin all Programs Overheated" starts every Program at the SECOND
# step, so the clause replaced the THIRD and nothing could ever leave the
# deck. "The first time each" gives every Program one reprieve and reads
# 34.9%, which puts the card beside Memory Leak as the harshest of the six
# rather than outside the deck. See RECYCLE_LIMIT in simulation/aos.py.
INTF = [
 ("I Don't Have Time for This", "Begin all Programs Overheated. The first time each already-Overheated Program fails, cycle it to the bottom of its deck instead of setting it aside."),
 ("Legacy Hardware", "At setup, choose and banish 1 non-Red die."),
 ("Nobulous Was Here", "Randomly flip 2 Programs to their Overheated sides before play."),
 ("Undocumented Dependencies", "The first element of every Program must receive at least 1 die and no more than its Target."),
 ("Works on My Machine", "A Crit rolled on the second element counts as 3 successes. Crits on every other element count as basic successes."),
 ("Memory Leak", "Whenever you over-allocate an element, exhaust 1 additional available die after resolving the Program."),
]
CORRUPT = [
 ("Uneven Architecture", "The first element must receive more dice than the last."),
 ("Memory Collision", "No two adjacent elements may receive the same number of dice."),
 ("Circular Reference", "The first and final elements must receive different numbers of dice."),
 ("Hard-Coded Constant", "Randomly select one element. It must receive exactly its Target number of dice."),
 ("Deprecated Function", "Randomly select one color. Crits rolled by that color count as basic successes for this Program."),
 ("Stack Overflow", "If any element receives 5+ dice, exhaust one die committed to that element before rolling."),
]
# DIAGNOSTIC PORT ASKED FOR SOMETHING THE GAME NEVER DOES, until 2026-11-07.
# It read "no element over-allocated", and rules/aos.html caps an element at
# Target + 1 while the best allocation fills every element to that cap,
# because the free die is worth having. Measured over 18,000 games the
# condition was met in 0.2% of them, against 19.6 to 71.8% for the other
# five - and it was also a STRICT SUBSET of Resource Fork, since every
# element at or under its Target forces the total under the summed Targets,
# so the card could not be claimed even in those games without Resource Fork
# being on offer too. Asking for TWO such elements rather than all of them
# keeps what the card is about - allocation restraint, the one condition
# meant to bite - and reads 19.9 / 17.4 / 15.7 / 13.9% up the ladder.
# See simulation/RESULTS.txt and rules/RULES_CHANGELOG.txt.
BACKDOOR = [
 ("Diagnostic Port", "Claim after completing a Program with at least two elements holding no more than their Target in dice. Claiming gives up your next Program Reward.", "Later, reroll one entire Strategy roll."),
 ("Privilege Escalation", "Claim after completing an Overheated Program without failing an element. Claiming gives up your next Program Reward.", "Later, ignore one Limitation."),
 ("Resource Fork", "Claim after completing a Program while committing no more than Target + 1 dice in total beyond its summed Targets. Claiming gives up your next Program Reward.", "Later, recover 2 exhausted dice."),
 ("Packet Sniffer", "Claim after completing a Program with Crits on at least two different elements. Claiming gives up your next Program Reward.", "Later, look at the next Limitation before selecting a Program."),
 ("Garbage Collection", "Claim after completing a Program while at least 4 dice are exhausted. Claiming gives up your next Program Reward.", "Later, recover one die of each of two different colors."),
 ("Root Access", "Claim after completing a Program with Optimal Implementation on at least two elements. Claiming gives up your next Program Reward.", "In the finale, treat one failed element or mission as successful."),
]
intf = [C(n, "NRJ &middot; Nobulous Interference", '<div class="sub">Draw 1 at setup</div>' + T(e),
           'Tier I &mdash; Agenda.', acc=AOS_H) for n, e in INTF]
# THE REQUIRED-COLOUR EXCLUSION CAME OFF THESE CARDS ON 2026-11-06, and the
# tier only started working when it did. A Corrupted Limitation is drawn
# INSTEAD of a native one, and while it dodged the colours the Program
# needed it was the GENTLER of the two - a native Shortage has never
# consulted the requirements. So the whole of Tier II bought +0.1 points
# over Tier I: the relief of dodging a native Limitation paid for the
# corruption, and six cards cancelled themselves out.
#
# The clause was also protecting against a case the base game already
# prints a price for - rules/aos.html, "If you cannot supply a required
# color: Do not execute the Program. Lose 1 Health... treat the Program as
# failed". Taking it off removes an exception rather than adding a rule,
# and Tier II goes back to being the trough at 33.8% against Tier I's
# 39.7%, which is where it was calibrated (33.6%).
corr = [C(n, "NRJ &middot; Corrupted Limitation",
            T("Withhold 2 available dice of a <b>randomly selected</b> "
              "color.") +
            '<div class="sub" style="margin-top:2.5mm">Corruption</div>' + T(e),
            'Reveal before committing required-color dice. Withheld dice cannot be used in this Program. '
            'A withheld color cannot answer a required-color dot. Tier II &mdash; Contamination.',
            acc=AOS_LIM) for n, e in CORRUPT]
bkd = [C(n, "NRJ &middot; Backdoor Routine",
            '<div class="sub">Maximum 2 Backdoor Routines claimed per game</div>' + T(c) +
            '<div class="sub" style="margin-top:2.5mm">Reward</div>' + T(r),
            # THE CAP IS PRINTED ONCE, in the sub-head above
            # the condition, which is where a player reads it
            # while deciding whether to claim. The footer
            # said it again in different words until
            # 2026-11-30 - see CARD_AUDIT.md section 5.
            imp_ftr(n) + 'Tier III &mdash; Exploitation.',
            warn=True, acc=AOS_H) for n, c, r in BACKDOOR]
print("Interference", render_deck('NRJ_AoS_Interference', intf, 'NRJ', back='CardBack_NRJ_Interference'))
print("Corrupted Limitations", render_deck('NRJ_AoS_CorruptedLimitations', corr, 'NRJ', back='CardBack_AoS_Limitation'))
print("Backdoor Routines", render_deck('NRJ_AoS_BackdoorRoutines', bkd, 'NRJ', back='CardBack_NRJ_BackdoorRoutine'))

# The 24 Council Tests. The Scenario clause in the last column is the card's
# ORIGINAL text and is no longer rendered - see exhibit_body below. The
# printed Target stays 8 / 9 / 10 here because that spread is the deck's
# provenance and simulation/finale.py asserts it.
SCEN = [
 ("The Physician's Greeting", "Knowledge", "Anatomy - Relief", 8, "The first NAP card you spend here also performs its Special Recovery."),
 ("An Old Injury", "Knowledge", "Anatomy - Constraint", 9, "At least 2 Purple or Blue dice must contribute."),
 ("The Chamber Mechanism", "Knowledge", "Engineering - Reward", 8, "If you succeed, recover 2 exhausted dice."),
 ("Failed Apparatus", "Knowledge", "Engineering - Aggravator", 10, "If you fail, place two cards in the Suspicion row."),
 ("Order of Precedence", "Knowledge", "Procedure - Constraint", 9, "Commit dice of at least 3 different colors."),
 ("The Vote", "Knowledge", "Procedure - Reward", 8, "If you succeed, recover all exhausted dice of one color."),
 ("A Disputed Citation", "Knowledge", "Theory - Relief", 9, "This Scenario's Target is not increased by the Suspicion row."),
 ("The Long Argument", "Knowledge", "Theory - Constraint", 10, "You may spend at most one NAP card here."),
 ("The Ceremonial Seal", "Physical", "Power - Constraint", 8, "At least one Purple die must contribute."),
 ("An Unwelcome Embrace", "Physical", "Power - Reward", 9, "+1 STR for this Scenario."),
 ("The Narrow Stair", "Physical", "Mobility - Reward", 8, "If you succeed, the next Scenario's Target is reduced by 1."),
 ("A Sudden Fall", "Physical", "Mobility - Aggravator", 10, "Cannot be avoided with an AoS card."),
 ("The Long Session", "Physical", "Defense - Constraint", 9, "Commit at least 6 dice."),
 ("Tainted Wine", "Physical", "Defense - Aggravator", 10, "On failure you must lose 1 Health; you may not banish dice."),
 ("Across the Chamber", "Physical", "Senses - Reward", 8, "Before rolling, look at the top card of the Scenario deck."),
 ("The Darkened Corridor", "Physical", "Senses - Constraint", 9, "Yellow dice cannot contribute."),
 ("Tracks in the Yard", "Cover-Up", "Approach - Reward", 8, "If you succeed, recover 1 exhausted die of each of two colors."),
 ("The Night Watchman's Account", "Cover-Up", "Approach - Reward", 9, "A Crit counts as 3 successes here."),
 ("An Open Window", "Cover-Up", "Concealment - Constraint", 8, "At least 3 different colors must contribute."),
 ("Someone Was Seen", "Cover-Up", "Concealment - Aggravator", 10, "If avoided, place this on top of the deck rather than the bottom."),
 ("Rope Burns", "Cover-Up", "Restraint - Aggravator", 9, "Before rolling, discard one card from the Research Pool at random."),
 ("The Sedative Ledger", "Cover-Up", "Restraint - Reward", 9, "If you succeed, recover 3 exhausted dice."),
 ("The Missing Hours", "Cover-Up", "Extraction - Aggravator", 10, "+1 additional Target for each card in the Suspicion row."),
 ("A Second Search", "Cover-Up", "Extraction - Relief", 8, "Remove one card from the Suspicion row, then attempt this Scenario normally."),
]
# THE EXHIBIT FACE. An Exhibit's Target is the printed Council Test Target
# minus EXHIBIT_OFFSET, and it deals 2 Damage at BIG_TARGET or above and 1
# below it. Both were table arithmetic until 2026-10-30; they are printed
# now. The Scenario clause in SCEN above is kept as the record of what the
# card used to say and is no longer rendered - the finale uses none of it.
EXHIBIT_OFFSET = 5
BIG_TARGET = 5

# The five Rewards that still pay in a currency this finale has. "If you
# succeed" is reworded to the event the finale actually has: the Exhibit
# falling. These five are worth +24 points of win rate - they were +7.8
# until the model started holding the Research Pool - and they are the
# reason REC is 3 rather than 4; see simulation/finale.py. DO NOT ADD TO THIS
# TABLE without re-running the grid; a sixth paying Reward is a balance
# change, not a text change.
EXHIBIT_REWARD = {
    "The Chamber Mechanism": "When this Exhibit falls, recover 2 exhausted dice.",
    "The Sedative Ledger": "When this Exhibit falls, recover 3 exhausted dice.",
    "The Vote": "When this Exhibit falls, recover all exhausted dice of one color.",
    "Tracks in the Yard": "When this Exhibit falls, recover 1 exhausted die of each of two colors.",
    "The Narrow Stair": "When this Exhibit falls, the next Exhibit you deploy has its Target reduced by 1.",
}

# THE OTHER NINETEEN ARE COURTESIES, AND THEY DO NOTHING. Every Exhibit
# prints a Reward band, because nineteen cards reading Target and Damage
# over an inch of white space look unfinished, and because a Reward band on
# only five of them tells a player across the table which five matter
# before anything is turned over. The courtesies cost nothing: they are
# flavour, set in italics where a real Reward is upright, and no simulation
# number moves.
#
# TWO RULES KEEP THEM READABLE AS FLAVOUR, and both are enforced below:
#   - a courtesy NEVER opens "When this Exhibit falls". That phrase belongs
#     to the five that pay, and it is the player's cue.
#   - a courtesy NEVER names a thing the game has. That is the checkable
#     form of "it must not read as a rule"; grammatical mood is not, since
#     "Help yourself to anything that isn't smoking" is imperative and
#     plainly flavour, while "the next Exhibit you deploy" is a statement
#     of fact and plainly a rule. What makes a line safe is that nothing
#     in it can be acted on: a brooch, a candlestick and a moth are not
#     components. COURTESY_FORBIDDEN is the list; check_app_sync.py reads
#     it from here and applies it, so a courtesy that drifts fails the
#     check people actually run rather than only the build.
# Sixteen of these cards were never Reward cards at all - they were
# Constraints, Aggravators and Reliefs, and the rework drops every Scenario
# clause. The other three (An Unwelcome Embrace, The Night Watchman's
# Account, Across the Chamber) WERE printed Rewards whose effect modified a
# single attempt, which this finale has no unit for. finale.py puts
# restoring them at +1.3 points, which is outside the one-point tolerance
# the four difficulty rungs hold to, so they get a courtesy like the rest.
EXHIBIT_COURTESY = {
    # Knowledge
    "The Physician's Greeting": "For once, the physician warms his hands.",
    "An Old Injury": "Your limp is entered into the minutes as a longstanding commitment to the institution.",
    "Failed Apparatus": "Help yourself to anything that isn’t smoking.",
    "Order of Precedence": "After considerable debate, you are permitted to enter before the sandwiches.",
    "A Disputed Citation": "The passage is found in the Chairman’s own book. He proposes a short recess.",
    "The Long Argument": "You have the last word, delivered to a room of empty chairs.",
    # Physical
    "The Ceremonial Seal": "A handsome lump of wax, yours to treasure.",
    "An Unwelcome Embrace": "Released at last, you discover that you have acquired a brooch and lost a button.",
    "A Sudden Fall": "“Excellent reflexes,” observes the member who was standing behind you.",
    "The Long Session": "By dawn, even your enemies are voting to let you leave.",
    "Tainted Wine": "A better vintage is brought up from the cellar while someone quietly waters the fern with yours.",
    "Across the Chamber": "A solitary clap greets your return. The moth had been bothering him all evening.",
    "The Darkened Corridor": "You may borrow the candlestick, provided you stop asking about the scratches around the lock.",
    # Cover-Up
    "The Night Watchman's Account": "The watchman retracts his statement in exchange for a chair facing away from the courtyard.",
    "An Open Window": "“Fresh air,” explains the Chairman, brushing soil from his cuffs.",
    "Someone Was Seen": "You are invited to supply a less distinctive description of yourself.",
    "Rope Burns": "The cord is returned to you in a gift box.",
    "The Missing Hours": "Midnight through three is struck from the inquiry. A member asks whether eleven might also be available.",
    "A Second Search": "This time they let you watch.",
}

# A narrative line under each of the five that pay. Flavour only, like a
# courtesy, and held to the same rules - it may not borrow the cue phrase
# and may not name a thing the game has. It is set in the courtesy's
# italics so that the bold Reward above it stays the thing you read.
EXHIBIT_REWARD_FLAVOR = {
    "The Chamber Mechanism": "The clerk demonstrates the catch from behind someone else’s chair.",
    "The Vote": "The Chairman empties his pockets. The motion passes.",
    "The Narrow Stair": "You are offered the service stairs, where fewer portraits can watch you struggle.",
    "Tracks in the Yard": "The gardener is asked to rake more discreetly.",
    "The Sedative Ledger": "Your dose is crossed out in a hand you recognize.",
}

# Words that name something the game has. A courtesy containing one of
# these is either a rule or reads like one; nineteen pieces of Council
# flavour have no business mentioning any of them.
COURTESY_FORBIDDEN = (
    "die", "dice", "target", "damage", "health", "exhibit", "exhibits",
    "card", "cards", "success", "successes", "crit", "crits", "recover",
    "exhaust", "exhausted", "color", "colors", "session", "sessions",
    "dossier", "suspicion", "deploy", "banish", "commit",
)

_overlap = sorted(set(EXHIBIT_REWARD) & set(EXHIBIT_COURTESY))
_absent = sorted(n for n, _d, _c, _t, _e in SCEN
                 if n not in EXHIBIT_REWARD and n not in EXHIBIT_COURTESY)
_flavour = dict(EXHIBIT_COURTESY, **EXHIBIT_REWARD_FLAVOR)
_cue = sorted(n for n, t in _flavour.items()
              if "When this Exhibit falls" in t)
_names = sorted(n for n, t in _flavour.items()
                if re.search(r'(%s)' % '|'.join(COURTESY_FORBIDDEN), t, re.I))
_unpaid = sorted(set(EXHIBIT_REWARD_FLAVOR) - set(EXHIBIT_REWARD))
if _overlap or _absent or _cue or _names or _unpaid:
    raise SystemExit("Exhibit Rewards: %s pay twice, %s print nothing, %s borrow "
                     "the cue phrase, %s name something the game has, %s carry a "
                     "Reward flavour line without a Reward"
                     % (_overlap, _absent, _cue, _names, _unpaid))


def exhibit_body(name, target):
    damage = 2 if target >= BIG_TARGET else 1
    # A FIXED top margin, not a centring spacer. Centring floats the
    # numbers higher on the five cards that also carry a Reward, and the
    # Target is the one thing a player reads across a row of face-up
    # Exhibits - it has to sit at the same height on all 24.
    stats = ('<div class="row" style="justify-content:center;gap:7mm;'
             'margin-top:6mm">'
             '<div><div class="big">%d</div><div class="biglbl">Target</div></div>'
             '<div><div class="big">%d</div><div class="biglbl">Damage</div></div>'
             '</div>' % (target, damage))
    # The band is on all 24; only the five in EXHIBIT_REWARD do anything.
    # Bold upright text is a rule, italic text is the Council being
    # gracious. The weight carries across a table where the italics do not:
    # at arm's length you can see WHICH Exhibit pays without reading it.
    # The <b> lives here rather than in EXHIBIT_REWARD so that the table
    # stays plain strings - check_app_sync.py and finale.py read it.
    def italic(text, top):
        # Mid-body, under the Reward subhead rather than above the footer, so
        # the top margin is the only thing set here; gen.py owns the rest.
        return ('<div class="flavor c" style="margin:%smm 0 0">%s</div>'
                % (top, text))

    stats += '<div class="sub" style="margin-top:3.2mm">Reward</div>'
    reward = EXHIBIT_REWARD.get(name)
    if reward:
        # The narrative line is tucked closer to the Reward than a courtesy
        # is to the band, so it reads as a remark on the Reward rather than
        # as a second clause of it.
        stats += T('<b>%s</b>' % reward, 'txt c sm')
        stats += italic(EXHIBIT_REWARD_FLAVOR[name], '1.6')
    else:
        stats += italic(EXHIBIT_COURTESY[name], '2')
    return stats


def _hdr_mm(style):
    return float(style.split(':')[1].rstrip('mm')) if style else 0.0


def _cls(title):
    return title_cls(title, CARD_SIZE)


# The deepest header any Exhibit title needs, applied to all of them, so the
# Target sits at one height across a row of face-up cards.
EXHIBIT_HDR = max((hdr_fit(n, _cls(n), CARD_SIZE) for n, _d, _c, _t, _e in SCEN),
                  key=_hdr_mm)

cards = [C(n, "%s Exhibit &middot; %s" % (dom, cat.split(" - ")[0]),
           exhibit_body(n, t - EXHIBIT_OFFSET),
           'Dossier. A retained %s card reduces this Target by 2, to a minimum of 1.'
           % {'Knowledge': 'NAP', 'Physical': 'BAT', 'Cover-Up': 'AoS'}[dom],
           acc=DOMAIN[dom], hdr=EXHIBIT_HDR) for n, dom, cat, t, e in SCEN]
print("Exhibits", render_deck('NRJ_ImposterScenarios', cards, 'IMP', back='CardBack_NRJ_CouncilTest'))


# ---- The Imposters: 5 two-sided cards, 10 abilities ------------------------
# WHO YOU ARE PRETENDING TO BE. Every side prints the finale's own statline,
# 5 HP / 2 STR / 3 REC, because the house rule across the set is that heroes
# differ only in ability text (AoS and NAP say so in as many words; see
# simulation/cards.py). The choice is one Imposter and one of its sides.
#
# WHAT THEY MAY NOT TOUCH, measured in simulation/finale.py:
#   STR         a point takes the finale from 48% to 79%
#   REC         REC 5 inverts the commit decision and REC 4 leaves about a
#               point of it, so the finale stops being a game of holding
#               dice back
#   the window  a third colour reads 67% and takes the recovery decision
#               off the policy the model plays
#   the PHASE   the attention wheel's phase swings the finale 19 points
#               (8 sessions 29.5%, 9 sessions 48.4%, 10 sessions 31.7%), so
#               a card that holds the dial is a difficulty dial. Measured at
#               +11.9 and cut.
#   dice back,
#   per session nine sessions of one recovered die IS the Nobulous handicap,
#               so these read +15 to +20 at the hard rungs while reading +2
#               at Easy. Every such side was rebuilt as once per Scenario.
#
# Each side is measured at Easy and at a handicapped rung, and has to pass
# both a LEVEL test (close to the others) and a UNIFORMITY test (worth about
# the same at both). See simulation/proto/imposters.py for the table.
IMP_STATS = (5, 2, 3)
IMPOSTERS = [
 ("The Archivist", "Records Clerk", 'A', "Passive", "Cross-Referenced",
  "A retained card may answer an Exhibit at Target 5 of <i>any</i> domain, not only its own.",
  "He finds your alibi filed under Building Maintenance."),
 ("The Archivist", "Records Clerk", 'B', "Once per Scenario", "Precedent",
  "Apply 1 die of <i>any</i> color, ignoring the attention entirely.",
  "Every ruling has a precedent. Finding it is merely clerical."),
 ("The Understudy", "Stand-In", 'A', "Once per Scenario", "Open Audition",
  "Discard 4 Candidates to reroll <i>every</i> committed die that applied nothing this Strategy roll.",
  "The part was always available. Nobody else wanted it."),
 ("The Understudy", "Stand-In", 'B', "Twice per Scenario", "Second Chair",
  "Discard 2 Candidates to reroll one committed die that applied nothing.",
  "Rehearsal is the performance nobody is charged for."),
 ("The Usher", "Doorkeeper", 'A', "Once per Scenario", "Early Admittance",
  "Apply 1 die of the color <i>one step beyond</i> the attention&rsquo;s two colors.",
  "The doors open at the hour. The hour is a matter of interpretation."),
 ("The Usher", "Doorkeeper", 'B', "Once per Scenario", "Double Doors",
  "For one session, the attention covers a <i>third</i> color &mdash; one step beyond its usual two.",
  "He admits your entourage before you have acquired one."),
 ("The Porter", "Chamber Hand", 'A', "Once per Session", "Sleight of Hand",
  "Take 1 die lying on a standing Exhibit and exhaust it. That Exhibit keeps its successes.",
  "Nothing was removed. Things were carried."),
 ("The Porter", "Chamber Hand", 'B', "Once per Scenario", "Heavy Lifting",
  "Exhaust 1 available die, then recover 2 exhausted dice.",
  "Two crates, one trip, and a brief disregard for the manifest."),
 ("The Steward", "Chamber Steward", 'A', "Once per Scenario", "Requisition",
  "Commit 1 exhausted die of a color the attention allows. It remains exhausted afterward.",
  "Your requisition was approved yesterday. He suggests dating it accordingly."),
 ("The Steward", "Chamber Steward", 'B', "Once per Scenario", "Standing Order",
  "Take a third Strategy roll this session.",
  "The session runs until the business concludes. He decides what the business is."),
]

IMP_ACC = {"The Archivist": NAP_H, "The Understudy": '#6b4a2e',
           "The Usher": '#3c5a8a', "The Porter": BAT_H,
           "The Steward": AOS_H}


def impcard(n, role, side, trig, an, at, fl):
    hp, st, rec = IMP_STATS
    return C(n, "Imposter &middot; %s &mdash; Side %s" % (role, side),
             '<div class="txt c" style="font-size:9.4pt;font-weight:bold;'
             'margin-top:.6mm">HP %d &nbsp;|&nbsp; STR %d &nbsp;|&nbsp; '
             'REC %d</div>'
             '<div class="sub" style="margin-top:3mm">%s &middot; %s</div>'
             '<div class="txt" style="margin-top:.4mm">%s</div>'
             '<div class="flavor c" style="margin:1.6mm 0 0">%s</div>'
             % (hp, st, rec, trig, an, at, fl),
             'Choose one Imposter and one of its sides at setup.',
             acc=IMP_ACC[n])


CARD_SIZE = LANDSCAPE
imp_a = [impcard(*i) for i in IMPOSTERS[0::2]]
imp_b = [impcard(*i) for i in IMPOSTERS[1::2]]
print("Imposters", render_duplex('NRJ_Imposters', imp_a, imp_b, 'IMP',
                                 LANDSCAPE), 'two-sided')
CARD_SIZE = PORTRAIT
