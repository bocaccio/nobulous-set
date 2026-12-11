import sys; sys.path.insert(0, '/home/claude/cards')
from gen import render_deck, render_duplex, make_back, hdr_fit, title_cls, DOT_NAP as DOT, LANDSCAPE, PORTRAIT, skulls, subj_icon, ACCENT

# Every NAP card built through C() is landscape.
CARD_SIZE = LANDSCAPE

ANA, ENG, PRO, THE = 'Anatomy', 'Engineering', 'Procedure', 'Theory'

# name, subject, dot, skulls, ReqTarget, req effect, DemTarget, dem effect, penalty
#
# THE DEMAND SIDE PAYS NOW, AND NO REWARD ASKS A QUESTION - the 2026-11-12
# revision. Three things changed together and none of them works alone:
#
#   1. EVERY EXACT-SUCCESS AND EXACT-DICE-COUNT CONDITION IS GONE. Fifteen of
#      the 26 Request effects read "If Exact", "If completed using exactly 3
#      dice", "If completed with exactly 2 successes across all committed
#      dice this strategy phase" - conditions a player has to reconstruct
#      after the fact from dice that have already been swept. They are
#      replaced by rewards that pay when the card is completed, full stop.
#   2. THE REWARD NAMES A COLOUR instead of "1 committed die". A named colour
#      is something you can plan a roll around; "one of the dice you just
#      used" is whatever happens to be left. Every fixed-colour REQUEST
#      recovery pays a colour OTHER than the card's own dot, because the dot
#      is what the Primary already queues for the next slot - recovering it
#      twice is half a reward. check_app_sync.py enforces that, including
#      both halves of the two-colour offers.
#   3. THE DEMAND SIDE GAINED A COMPLETION REWARD. A Demand was pure
#      downside: a harsher rule, a penalty one slot later, and nothing at all
#      for clearing it. Now clearing a Demand pays a die too, so a deliberate
#      flip is a decision rather than a failure. Some Demand rewards pay the
#      card's own dot on purpose - that is the die you just spent clearing it.
#
# AND SIX DEMAND TARGETS CAME DOWN FROM 9 TO 6: Align the Memory Probes,
# Recalibrate the Bone Saw, Prime the Synaptic Pump, Verify the Identity
# Matrix, Suture the Donor Incision and Dispose of Failed Samples, with
# Suture's Request rising 5 to 6. Those six are the Request-to-Demand gaps of
# 4 and 3 that the 2026-10-28 Target rise left behind - rules/RULES_CHANGELOG
# records the gap census, "0 x14, 1 x6, 3 x1, 4 x5" - and a 9 is not a Target,
# it is a card you have written off. A completion reward printed on a face
# nobody can clear is dead text, so (3) does not exist on those six until the
# Targets come within reach. This is the one place the revision moves a
# simulation-calibrated number; the measured cost is in RULES_CHANGELOG.
TASKS = [
 ("Organize the Specimen Cabinet", THE,'Y',0,3,"Recover 1 Green die.",3,"Nobulous Can't Find Anything: One Crit rolled here counts as 1 success. <b>Reward:</b> recover 1 Yellow die.","Exhaust 1 available die."),
 ("Prepare the Tissue Samples", ANA,'G',1,4,"Clean Cuts: Recover 1 Yellow die.",5,"Samples Are Degrading: Lose 1 stored success at the end of the Time Slot. <b>Reward:</b> recover 1 Green die.","Lose 1 Health."),
 ("Calibrate the Neural Imager", ENG,'B',1,5,"Fine Calibration: One Blue Crit counts as 3 successes here.",5,"Emergency Calibration: Blue Crits count as 1 success here. <b>Reward:</b> recover 1 Blue die.","Exhaust 2 available dice."),
 ("Stabilize the Prototype Brain", ANA,'P',2,6,"Stable Pattern: If dice of at least 3 colors contribute, add 1 success.",7,"Neural Cascade: No more than 2 dice may be stored here. <b>Reward:</b> recover 1 Purple die.","Lose 1 Health."),
 ("Sterilize the Surgical Tools", PRO,'Y',0,4,"Efficient Routine: Recover 1 Blue die.",4,"Contamination: One successful die rolled here each attempt cannot be stored. <b>Reward:</b> recover 1 Yellow die.","Exhaust 1 available die."),
 ("Label the Neural Samples", THE,'G',0,4,"Good Records: If this is the Primary, add 1 success after rolling.",4,"Mislabeling: +1 Target for each other unresolved Assignment here. <b>Reward:</b> recover 1 Yellow die.","Exhaust 1 available die."),
 ("Monitor the Growth Vats", ANA,'B',0,4,"Healthy Growth: If this is the Primary, gain 1 Health.",5,"Unstable Growth: Commit at least 2 dice per attempt. <b>Reward:</b> recover 1 Green die.","Lose 1 Health."),
 ("Tune the Cranial Resonator", ENG,'P',0,6,"Harmonic Match: Purple Crits count as 3 successes here.",6,"Resonance Drift: One Crit rolled here counts as 1 success. <b>Reward:</b> recover 1 Purple die.","Exhaust 1 available die."),
 ("Prepare the Transplant Rig", ENG,'G',1,5,"Organized Setup: Choose the next Special Recovery color (not Red).",5,"Rush Setup: Commit at least 3 dice per attempt. <b>Reward:</b> recover 1 Blue die.","Lose 1 Health."),
 ("Align the Memory Probes", ENG,'B',1,5,"Precise Alignment: You may take 1 additional Strategy roll this Time Slot.",6,"Signal Loss: You may store at most 2 dice here. <b>Reward:</b> recover 1 Blue die.","Exhaust 1 available die."),
 ("Test the Cerebral Coupler", ENG,'B',1,5,"Bench Test: Exchange 1 available die for 2 exhausted dice of its color.",5,"Live Test: Requires at least 2 Blue dice. <b>Reward:</b> recover 1 Blue die.","Exhaust 2 available dice."),
 ("Recalibrate the Bone Saw", PRO,'P',1,5,"Sharp Enough: One Purple Crit counts as 3 successes here.",6,"It's Binding: One Purple Crit counts as 1 success here. <b>Reward:</b> recover 1 Purple die.","Lose 1 Health."),
 ("Prime the Synaptic Pump", PRO,'P',1,6,"Steady Pressure: Recover up to 2 Blue dice.",6,"Pressure Drop: Each attempt must commit at least 2 dice. <b>Reward:</b> recover 1 Blue die.","Exhaust 1 available die."),
 ("Map the Council Brain", ANA,'P',1,7,"Breakthrough: +1 REC permanently.",7,"Incomplete Map: Stored progress here is capped at 4 successes. <b>Reward:</b> recover 1 Purple die.","Lose 1 Health."),
 ("Condition the Donor Tissue", ANA,'Y',1,4,"Fresh Tissue: Recover 1 Green die.",5,"Tissue Is Failing: After a failed attempt, exhaust 1 die stored here. <b>Reward:</b> recover 1 Green die.","Lose 1 Health."),
 ("Verify the Identity Matrix", THE,'B',2,5,"Cross-check: If dice of at least 3 colors contribute, add 1 success.",6,"Identity Conflict: One Crit rolled here counts as 1 success. <b>Reward:</b> recover 1 Purple die.","Exhaust 2 available dice."),
 ("Complete the Splice Protocol", PRO,'P',2,6,"Clean Splice: Recover 1 Green and 1 Blue die.",7,"Emergency Splice: No more than 3 dice may be stored here. <b>Reward:</b> recover 1 Green die.","Lose 1 Health."),
 ("Document the Procedure", THE,'G',0,4,"Clear Notes: You may move a Setback to a different Time Slot with room.",4,"Rewrite It: Requires at least 2 Green dice. <b>Reward:</b> recover 1 Yellow die.","Exhaust 1 available die."),
 ("Suture the Donor Incision", PRO,'Y',1,6,"Steady Hands: Recover 1 Green die.",6,"Torn Suture: One Crit rolled here counts as 1 success. <b>Reward:</b> recover 1 Green die.","Lose 1 Health."),
 ("Decode Nobulous' Lecture Notes", THE,'G',0,5,"Insight: Reorder the top 3 Assignments.",5,"Contradictions Everywhere: Requires at least 3 different die colors. <b>Reward:</b> peek at the top Assignment; you may put it on the bottom.","Exhaust 1 available die."),
 ("Update Nobulous' Lab Notes", None,'Y',0,4,"Useful Margin Note: Return 1 discarded, uncompleted Assignment to the top of the deck.",4,"Nobulous Wants Details: You may store no more than 1 die here. <b>Reward:</b> recover 1 Yellow die.","Exhaust 1 available die."),
 ("Inventory the Spare Organs", None,'G',0,4,"Found Something Useful: Recover 1 Yellow or Blue die.",4,"Where Is the Spleen?: +1 Target if another Assignment here is unresolved. <b>Reward:</b> recover 1 Yellow die.","Exhaust 1 available die."),
 ("Clean the Restraint Table", None,'B',0,5,"Quick Cleanup: Recover 1 Purple die.",5,"Scrub It Again: Stored dice here cannot be recovered by other effects. <b>Reward:</b> recover 1 Blue die.","Exhaust 1 available die."),
 ("Reassemble the Automaton Hand", None,'P',1,7,"Masterwork: +1 STR permanently.",8,"It Keeps Twitching: One Crit rolled here counts as 1 success. <b>Reward:</b> recover 1 Blue die.","Exhaust 1 available die."),
 ("Dispose of Failed Samples", None,'B',1,5,"Efficient Disposal: You may discard another unresolved Demand here without penalty.",6,"They're Leaking: If unresolved after an attempt, exhaust 1 additional available die. <b>Reward:</b> recover 1 Green die.","Lose 1 Health."),
 ("Sharpen the Surgical Implements", None,'P',0,5,"Razor Edge: Add 1 Yellow die as a hit to another Task here with stored progress.",5,"Dull Again: Crits count as 1 success here. <b>Reward:</b> recover 1 Purple die.","Exhaust 2 available dice."),
]

# name, dot, successes, effect, flavor
#
# THE COUPONS SAY WHEN THEY ARE SPENT, 2026-11-12. Four of the six printed an
# effect with no window - "add 1 success to a roll", "reduce one Assignment's
# remaining need by 2" - and a coupon with no window is a coupon the table
# argues about: before or after the dice are seen is the whole value of it.
# Each now prints "Before rolling" or "After rolling", and the two that reach
# the Final Exam say what they do there.
#
# Study Nobulous' Notes is the one that changed job. "Reduce one Assignment's
# remaining need by 2" is Borrow Better Instruments with a bigger number; it
# now FLIPS A DEMAND BACK TO ITS REQUEST SIDE, keeping the stored dice and
# progress, which is the only effect in NAP that undoes a flip. That is a
# genuine power increase and it is paid for by having to complete the
# Opportunity first - see rules/nap.html, Completed Opportunities.
OPPS = [("Take an Unauthorized Break",'Y',4,"Spend: cancel 1 Health loss.",
         "Nobulous noticed. It has been added to your file."),
        ("Raid the Supply Closet",'Y',4,"Spend before rolling: recover up to 2 dice of one non-Red color.",
         "Most of it is labeled. Very little of it is labeled correctly."),
        ("Borrow Better Instruments",'Y',5,"Spend after rolling: reroll 1 die.",
         "Return them before Nobulous notices. Nobulous always notices."),
        ("Study Nobulous' Notes",'Y',5,"Spend before rolling: flip a Demand here to its Request side. In an exam, reduce its Target by 2 instead.",
         "Half the margins are equations. The other half are grudges."),
        ("Salvage Useful Components",'G',4,"Spend after rolling: add 1 Green die as a Crit to an Assignment here or to this exam.",
         "One apprentice's scrap is another apprentice's promotion."),
        ("Practice on a Spare Brain",'G',5,"Spend after rolling: count 1 Crit as 3 successes.",
         "It was a spare. Nobody asked the brain.")]

# name, dot, successes, flavor
SETBACKS = [("Power Failure",'Y',6,"Somewhere in the dark, something in a vat starts breathing faster."),
            ("Contaminated Workbench",'G',6,"Nobody admits to eating lunch here. The evidence disagrees."),
            ("Jammed Centrifuge",'G',7,"The centrifuge stopped spinning. The samples did not."),
            ("Broken Neural Imager",'B',7,"It still shows images. None of them are of the brain."),
            ("Escaped Specimen",'B',8,"It left a trail. It also left a note."),
            ("Automaton Malfunction",'P',8,"It is sweeping the ceiling with tremendous dedication.")]
SB_TEXT = ("No other Assignment may be worked until this Setback is resolved. "
           "At the start of this Time Slot, if this Setback has no stored dice, exhaust 1 available die.")

# name, subject, dot, base successes, requirement, flavor
#
# A Final Exam's requirement has to be written in the EXAM's idiom, which is
# successes against a Target and 1 Health for each one short - there is no
# completing an exam and no failing one, you pass by surviving it. Neural
# Response Screening printed "At least 1 Crit must contribute to complete
# this Assignment" until 2026-11-08, which is Assignment language, and the
# clause therefore said nothing a player could act on: read as a commit rule
# it is unsatisfiable, because no one commits FOR a Crit, and read as a gate
# it dealt the card's whole Target in 23% of the sittings it got, worth -3.9
# points of win rate on its own. It now reprices Crits instead, which is the
# idiom the other two Crit cards already use - "A Red Crit counts as 1
# success" and "One Yellow Crit counts as 3 successes" - and the only one of
# the three that applies to every colour. See rules/RULES_CHANGELOG.txt,
# 2026-11-08, and the note on simulation/nap.py's EXAMS.
EXAMS = [
 ("Cranial Integrity Inspection", ANA,'B',6,"Commit dice of at least 3 different colors.",
  "The Council taps your skull. It is supposed to sound like that."),
 ("Fine Motor Assessment", ANA,'Y',7,"At least 1 Yellow and 1 Blue die must contribute.",
  "Thread the needle. The needle is in a specimen that is still moving."),
 ("Physiological Stress Test", ANA,'P',7,"At least 2 Blue/Purple dice total must contribute.",
  "Your pulse is being monitored. So is the examiner's."),
 ("Council Etiquette Simulation", THE,'G',6,"Red cannot be committed; use at least 3 colors.",
  "Bow to the eldest member. Do not ask which one is the eldest."),
 ("Identity Recall Demonstration", THE,'P',7,"At least 1 Blue and 1 Purple die must contribute.",
  "State your name. Say it like you have always had it."),
 ("Final Imposter Examination", THE,'Y',8,"Use at least 4 different colors. A Red Crit counts as 1 success.",
  "Every answer is correct. That is what makes the Council suspicious."),
 ("Neural Response Screening", ENG,'G',5,"Each Crit counts as 1 success instead of 2.",
  "Electrodes on, lights off. Try not to think anything incriminating."),
 ("Adaptive Reasoning Trial", ENG,'B',7,"Commit at least 4 dice. One Yellow Crit counts as 3 successes.",
  "The rules change halfway through. So does the examiner."),
 ("Council Recognition Drill", ENG,'B',7,"Red cannot be committed. At least 1 Purple die must contribute.",
  "Match every face to a name. Some of the faces have been replaced."),
 ("Procedural Knowledge Review", PRO,'Y',7,"Red cannot be committed; use at least 3 different colors.",
  "Recite the procedure. Nobulous wrote it in a hurry and in the wrong order."),
 ("Unexpected Policy Debate", PRO,'P',8,"Commit at least 4 dice from at least 3 different colors.",
  "Nobody scheduled this debate. Everybody brought notes."),
 ("Nobulous' Comprehensive Review", PRO,'G',8,"Commit at least 5 dice from at least 3 different colors.",
  "Nobulous has prepared questions. Nobulous has also prepared excuses."),
]

# name, when the ability applies, ability. One ability per Apprentice.
APPS = [
 ("Prodigy", "Once per Time Slot",
  "When using two dice of the same color as wild, only one of those dice must roll a success."),
 ("Slacker", "Passive",
  "Your Time Slot rows hold a maximum of 3 Assignments instead of 4."),
 ("Technician", "Passive",
  "When you complete a Setback, recover 2 exhausted dice."),
 ("Savant", "Passive",
  "During special recovery, recover all but 1 exhausted die of the special color and recover 1 exhausted die of an adjacent color."),
 ("Opportunist", "Passive",
  "When you complete an Assignment on its Request side, recover 1 exhausted die of that Assignment's recovery-color dot."),
 ("Lab Rat", "Once per Day",
  "The first time you would lose Health, you may exhaust one available die instead."),
]



def C(title, sub, body, ftr='', warn=False, acc=None, bg=None, flavor=''):
    f = ('<div class="ftr%s">%s</div>' % (' warn' if warn else '', ftr)) if ftr else ''
    # Flavor text sits at the bottom of the card, just above the footer.
    fl = ('<div class="flavor c">%s</div>' % flavor) if flavor else ''
    st = ' style="--a:%s"' % acc if acc else ''
    bs = ' style="background:%s"' % bg if bg else ''
    cls = title_cls(title, CARD_SIZE)
    fit = hdr_fit(title, cls, CARD_SIZE)
    return ('<div class="card"%s><div class="hdr"%s><div class="t%s">%s</div><div class="s">%s</div></div>'
            '<div class="body"%s>%s<div class="spacer"></div>%s%s</div></div>'
            % (st, ' style="%s"' % fit if fit else '', cls, title, sub, bs, body, fl, f))


def dotspan(c):
    return '<span style="display:inline-block;width:2.8mm;height:2.8mm;border-radius:50%%;' \
           'background:%s;border:.4pt solid #6b6459;vertical-align:-.4mm"></span>' % DOT[c]


# Card backs first: the deck PnPs interleave them behind the fronts.
# THE BACK IS THE FAMILY'S OWN COLOUR, read from gen rather than
# typed again here: the two were the same literal in two files and
# NAP's colour moved on 2026-12-09.
make_back('CardBack_NAP_Assignment', 'NAP', 'Assignment',
          ACCENT['NAP'], LANDSCAPE)
make_back('CardBack_NAP_FinalExam', 'Final Exam', 'Set aside at setup', '#241f1a', LANDSCAPE)
# 'Time Slot', NOT 'Time Slot \u00b7 FINF', as of 2026-12-10. THIS BACK WAS
# SHARED: NAP_SlotsFINF printed three Time Slots and then three FINF
# cards, and a subtitle that named only one of them would have been
# wrong on half the sheet. FINF left the game that day and the sheet
# became three Time Slots under one back, so there is nothing left for
# the second half of that subtitle to name. Every other back in the
# project names its own deck and nothing else; this one now does too.
make_back('CardBack_NAP_TimeSlot', 'NAP', 'Time Slot', '#9f3f23', LANDSCAPE)
print("card backs done")

# ---- Tasks: landscape, spine layout ----
cards = []
for n, subj, dot, sk, rt, rx, dt, dx, pen in TASKS:
    marks = ('<div class="marks">%s<div class="dt" style="background:%s"></div>%s</div>'
             % (subj_icon(subj), DOT[dot], skulls(sk, '3.4mm')))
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
            '</div></div></div>' % (fs, l1, l2)) + marks
    right = ('<div class="spine r"><div class="track p">'
             '<div class="vert rr nowrap" style="width:52mm">'
             '<span class="penlbl">Penalty &nbsp;</span><span class="pen">%s</span>'
             '</div></div></div>' % pen)
    mid = ('<div class="mid">'
           '<div class="band" style="background:#3f7a4e">Request</div>'
           '<div class="half"><div class="row" style="gap:2.8mm;align-items:center">'
           '<div style="font-size:23pt;font-weight:bold;color:#3f7a4e;line-height:1">%d</div>'
           '<div style="font-size:9pt;line-height:1.26">%s</div></div>'
           '</div><div class="rule"></div>'
           '<div class="half d"><div class="row" style="gap:2.8mm;align-items:center">'
           '<div style="font-size:23pt;font-weight:bold;color:#a8332c;line-height:1">%d</div>'
           '<div style="font-size:9pt;line-height:1.26">%s</div></div></div>'
           '<div class="band d180" style="background:#a8332c">Demand</div>'
           '</div>' % (rt, rx, dt, dx))
    cards.append('<div class="card">%s%s%s</div>' % (left, mid, right))
print("Tasks", render_deck('NAP_Tasks', cards, 'NAP', LANDSCAPE, back='CardBack_NAP_Assignment'))

cards = [C(n, "Opportunity &middot; Optional",
           '<div class="row" style="gap:3mm;align-items:center">%s'
           '<div style="font-size:24pt;font-weight:bold;color:#9a7410;line-height:1">%d</div>'
           '<div style="font-size:6.4pt;letter-spacing:.14em;text-transform:uppercase;color:#8a8272">'
           'Successes</div></div><div class="txt">%s</div>' % (dotspan(d), s_, e),
           'No storage. When completed, keep this card and spend it once, at any time. '
           'Last chance: if unresolved again, discard this Opportunity.',
           acc='#c79a1e', flavor=fl) for n, d, s_, e, fl in OPPS]
print("Opportunities", render_deck('NAP_Opportunities', cards, 'NAP', LANDSCAPE, back='CardBack_NAP_Assignment'))

cards = [C(n, "Setback &middot; Mandatory",
           '<div class="row" style="gap:3mm;align-items:center">%s'
           '<div style="font-size:24pt;font-weight:bold;color:#2f6ba8;line-height:1">%d</div>'
           '<div style="font-size:6.4pt;letter-spacing:.14em;text-transform:uppercase;color:#8a8272">'
           'Successes</div></div>' % (dotspan(d), s_),
           SB_TEXT, acc='#2f6ba8', flavor=fl) for n, d, s_, fl in SETBACKS]
print("Setbacks", render_deck('NAP_Setbacks', cards, 'NAP', LANDSCAPE, back='CardBack_NAP_Assignment'))

cards = [C(n, "Final Exam &middot; " + subj,
           '<div class="row" style="gap:2.6mm;align-items:center">%s%s'
           '<div style="font-size:24pt;font-weight:bold;color:#241f1a;line-height:1">%d</div>'
           '<div style="font-size:6.4pt;letter-spacing:.14em;text-transform:uppercase;color:#8a8272">'
           'Base successes</div></div>'
           '<div class="txt sm">Reduce this target by 1 for each %s Credit you earned.</div>'
           '<div class="txt">%s</div>' % (subj_icon(subj, '5.2mm'), dotspan(d), t, subj, e),
           '', acc='#241f1a', flavor=fl)
         for n, subj, d, t, e, fl in EXAMS]
print("Final Exams", render_deck('NAP_FinalExams', cards, 'NAP', LANDSCAPE, back='CardBack_NAP_FinalExam'))

def appcard(n, when, ability):
    return C(n, "Apprentice",
             '<div class="txt c" style="font-size:9.4pt;font-weight:bold;margin-top:.6mm">'
             'HP 2 &nbsp;|&nbsp; STR 2 &nbsp;|&nbsp; REC 3</div>'
             '<div class="sub" style="margin-top:3.4mm">%s</div>'
             '<div class="txt" style="margin-top:.6mm">%s</div>' % (when, ability),
             'Choose one Apprentice card and one side at setup.')


app_a = [appcard(*a) for a in APPS[0::2]]
app_b = [appcard(*a) for a in APPS[1::2]]
print("Apprentices", render_duplex('NAP_Apprentices', app_a, app_b, 'NAP', LANDSCAPE), 'two-sided')

# THESE CARDS PRINTED THE OLD RULE UNTIL 2026-12-11, and it was the half
# of it that decides which dice come back. The tail said "After exhausting
# non-stored dice, complete special color recovery", which is
# nap.SPECIAL_RECOVERY_AGE = False - the reading every NAP figure
# published BEFORE 2026-11-25 was measured through. That day the rule
# became a sequencing change, Jon's candidate A, paid for with REC 3 and
# the Credit goals one lower: Special Recovery happens BEFORE the dice you
# spent this slot are exhausted, so they are still in front of you and it
# cannot reach them. rules/nap.html has said so since, the model has
# SPECIAL_RECOVERY_AGE = True, and the shipped ladder was measured through
# it. Only the three reference cards were left saying the opposite.
#
# AND THE DIAL IS SET WHEN THE PRIMARY IS REVEALED, which is step 1 of the
# rulebook's slot and was the tail's last sentence here - so the card put
# both ends of the slot in the wrong order, and said "the recovery shown
# on the dial" twice in two different places. The lead is the reveal now
# and the tail is the end of the slot, in the book's own order.
TAIL = ('At the end of the slot, perform Special Recovery for the dial color, and only then exhaust '
        'the non-stored dice you committed. Then advance the chip.')
SLOTS = [("Morning", "#9f3f23", "Set the dial to the Primary Assignment's recovery-color dot as you reveal it. No special color recovery on Day 1 Morning."),
         ("Afternoon", "#086c70", "Set the dial to the Primary Assignment's recovery-color dot as you reveal it."),
         ("Evening", "#363c82", "Set the dial to the Primary Assignment's recovery-color dot as you reveal it.")]
cards = []
for nm, band, lead in SLOTS:
    cards.append('<div class="card" style="background:#fbf9f3;border-color:#b8b0a0">'
                 '<div style="height:20mm;background:%s;border-bottom:1mm solid #ffffff33;'
                 'display:flex;align-items:center;justify-content:space-between;padding:0 5mm;color:white">'
                 '<span style="font-size:6.5pt;font-weight:bold;letter-spacing:.16em">TIME SLOT</span>'
                 '<strong style="font-family:DejaVu Serif,serif;font-size:21pt;line-height:1">%s</strong></div>'
                 '<div style="flex:1;padding:4mm 5mm;display:flex;flex-direction:column;'
                 'justify-content:center;color:#2a2119">'
                 '<div style="color:%s;font-size:6.5pt;font-weight:bold;letter-spacing:.12em;'
                 'text-transform:uppercase;margin-bottom:2mm">%s</div>'
                 '<div style="font-size:8pt;font-weight:bold;line-height:1.28">%s</div>'
                 '<div style="font-size:6.5pt;line-height:1.25;color:#655b4e;margin-top:2mm">%s</div>'
                 '</div></div>' % (band, nm, ACCENT['NAP'],
                 {'Morning':'Start the day','Afternoon':'Continue the work','Evening':'Close the day'}[nm],
                 lead, TAIL))
# THE SHEET WAS NAP_SlotsFINF AND 6x1 UNTIL 2026-12-10, three Time Slots
# then three FINF cards, and it was the ONLY sheet in the project whose
# cards did not share one back - FINF shuffled into the Assignment deck
# and took that back, so the list was per card. FINF left the game that
# day; what is left is three cards with one back and a name that says so.
print("Slots", render_deck('NAP_Slots', cards, 'NAP', LANDSCAPE,
            back='CardBack_NAP_TimeSlot'))

