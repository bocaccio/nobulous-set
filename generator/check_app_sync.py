"""Cross-check the playtest lab's card data against the generators.

    python check_app_sync.py

AGENTS.md: "Keep BAT, NAP, AoS and NRJ card data synchronized with the
authoritative generator and rule sources." Nothing enforced that, so this
does. It found one divergence the day it was written: the lab printed the
Overheated face of the eighth Advanced Program with the extra success on
the wrong element.

Neither side is executed. The generators have no `if __name__` guard, so
importing one would render every card; they are walked as an AST instead
and only module-level literal assignments are evaluated. The dist JS is
matched bracket-by-bracket and parsed as JSON once trailing commas are
stripped and JS's unquoted object keys are quoted.

Exit status is the number of failed checks, so it can gate a commit.
"""
import ast
import hashlib
import io
import json
import math
import os
import re
import sys
from html import unescape as _unescape
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def py_tables(rel):
    """Module-level literal assignments of a generator, in file order."""
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    env = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        for t in node.targets:
            # `ANA, ENG, PRO, THE = 'Anatomy', ...` is a tuple target, and
            # the subject constants the card tables reference are bound that
            # way - skipping it left every table unresolvable.
            if isinstance(t, (ast.Tuple, ast.List)):
                try:
                    vals = _ev(node.value, env)
                except (ValueError, KeyError, TypeError):
                    continue
                if len(vals) == len(t.elts):
                    for sub, v in zip(t.elts, vals):
                        if isinstance(sub, ast.Name):
                            env[sub.id] = v
                continue
            if not isinstance(t, ast.Name):
                continue
            try:
                env[t.id] = _ev(node.value, env)
            except (ValueError, KeyError, TypeError):
                pass
    return env


def _ev(n, env):
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.Name):
        return env[n.id]            # KeyError -> skipped by the caller
    if isinstance(n, (ast.Tuple, ast.List)):
        return [_ev(x, env) for x in n.elts]
    if isinstance(n, ast.Dict):
        return dict((_ev(k, env), _ev(v, env))
                    for k, v in zip(n.keys, n.values))
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
        return _ev(n.left, env) + _ev(n.right, env)
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        return -_ev(n.operand, env)
    raise ValueError("not a literal")


def bat_colors():
    """The four non-Red die colours, from the module that owns them."""
    sys.path.insert(0, os.path.join(ROOT, "simulation"))
    try:
        import dice
        return list(dice.COLORS)
    finally:
        sys.path.pop(0)


def js_array(rel, name):
    """The array literal assigned to `name` in a dist JS file."""
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        s = f.read()
    m = re.search(r"\b(?:const|let|var)\s+" + re.escape(name) + r"\s*=\s*\[", s)
    if not m:
        raise KeyError("%s not found in %s" % (name, rel))
    i = m.end() - 1
    depth, j, instr, esc = 0, i, False, False
    while j < len(s):
        c = s[j]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                instr = False
        elif c == '"':
            instr = True
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    body = s[i:j + 1]
    body = re.sub(r",(\s*[\]\}])", r"\1", body)        # trailing commas
    return json.loads(body)


def js_literal(rel, name):
    """Like js_array but also takes an object literal, and tolerates the
    unquoted keys JS allows (NAP_EXAMS and PROGRAM_TARGETS both use them)."""
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        s = f.read()
    m = re.search(r"\b(?:const|let|var)\s+" + re.escape(name) + r"\s*=\s*[\[{]", s)
    if not m:
        raise KeyError("%s not found in %s" % (name, rel))
    i = m.end() - 1
    depth, j, instr, esc, quote = 0, i, False, False, ""
    while j < len(s):
        c = s[j]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                instr = False
        elif c in "\"'":
            instr, quote = True, c
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return js_parse(s[i:j + 1])


def js_parse(body):
    out, i, n = [], 0, len(body)
    while i < n:
        c = body[i]
        if c == "'":                      # single-quoted string -> double
            j, buf = i + 1, []
            while j < n and body[j] != "'":
                if body[j] == "\\":
                    buf.append(body[j:j + 2]); j += 2; continue
                buf.append('\\"' if body[j] == '"' else body[j]); j += 1
            out.append('"' + "".join(buf) + '"'); i = j + 1; continue
        if c == '"':
            j = i + 1
            while j < n and body[j] != '"':
                j += 2 if body[j] == "\\" else 1
            out.append(body[i:j + 1]); i = j + 1; continue
        out.append(c); i += 1
    s = "".join(out)
    s = re.sub(r"([\{,]\s*)([A-Za-z_$][\w$]*)(\s*:)", r'\1"\2"\3', s)
    s = re.sub(r",(\s*[\]\}])", r"\1", s)
    return json.loads(s)



FAILS = []
SKIPPED = []


def check(label, ok, detail=""):
    print("  %-52s %s%s" % (label, "PASS" if ok else "FAIL",
                            "" if ok else "  " + detail))
    if not ok:
        FAILS.append(label)


def skip(label, why):
    """A check that could not run here.

    NOT a pass. The whole value of this file is that a line it prints
    was tested, so a check that never ran printing PASS is the one lie
    it must not tell - and it was telling it: the Pillow guard below
    called check(..., True, "skipped"), and check() only prints a
    detail when it FAILS, so a missing tool read as a clean pass.
    """
    print("  %-52s SKIP  %s" % (label, why))
    SKIPPED.append("%s - %s" % (label, why))


def rows(label, a, b, fields):
    """Compare two row lists field by field. `fields` maps a name to a pair
    of index-getters, (from a, from b)."""
    if len(a) != len(b):
        check(label, False, "%d rows vs %d" % (len(a), len(b)))
        return
    bad = []
    for i, (ra, rb) in enumerate(zip(a, b)):
        for name, (ga, gb) in fields.items():
            try:
                va, vb = ga(ra), gb(rb)
            except (IndexError, KeyError, TypeError) as ex:
                bad.append("row %d %s: %s" % (i, name, ex))
                continue
            if va != vb:
                bad.append("row %d %s: %r vs %r" % (i, name, va, vb))
    check("%s (%d rows)" % (label, len(a)), not bad,
          "; ".join(bad[:4]) + (" ..." if len(bad) > 4 else ""))


def text(rel):
    with io.open(ROOT + "\\" + rel, encoding="utf-8") as f:
        return f.read()


G = lambda i: (lambda r: r[i])

print("NAP - generator/build_nap.py and simulation/nap.py vs playtest")
gn = py_tables("generator/build_nap.py")
sn = py_tables("simulation/nap.py")
jt = js_literal("playtest/dist/suite.js", "NAP_TASKS")
# generator TASKS: name, subject, dot, credits, Req, req effect, Dem, ...
rows("build_nap TASKS vs nap.py TASKS", gn["TASKS"], sn["TASKS"],
     {"request": (G(4), G(0)), "demand": (G(6), G(1)),
      "color": (G(2), G(2)), "credits": (G(3), G(3))})
je = js_literal("playtest/dist/suite.js", "NAP_EXAMS")
# "restriction" is the printed clause itself, and nothing compared it until
# 2026-11-08: the four rows below are what a Final Exam IS, and the clause
# was the one field the card, the lab and the model could disagree about in
# silence. Neural Response Screening did, for weeks, in all three at once.
# AND THE MODEL'S COPY OF THE SAME THREE NUMBERS, which nothing compared
# either: the check above holds the card against the LAB, and nap.py carries
# its own (subject, dot, Target) for all twelve. A Target that moves on the
# card now has to move in both other owners. Neural Response Screening's
# Target came down to 5 on 2026-11-08 and this is what makes that one edit
# three.
rows("build_nap EXAMS vs nap.py EXAMS", gn["EXAMS"], sn["EXAMS"],
     {"subject": (G(1), G(0)), "color": (G(2), G(1)),
      "target": (G(3), G(2))})
_exam_text = dict((r[0], r[4]) for r in gn["EXAMS"])
_nrs = "Each Crit counts as 1 success instead of 2."
_suite = text("playtest/dist/suite.js")
check("Neural Response Screening prints one clause in all three owners",
      _exam_text.get("Neural Response Screening") == _nrs
      and sn["EXAMS"][6][3].get("crit_val") == {"any": 1},
      "card=%r model=%r" % (_exam_text.get("Neural Response Screening"),
                            sn["EXAMS"][6][3]))
# A key in a rule dict is a table entry, and AGENTS.md's warning applies: the
# lab has to be caught READING it. "critAll1" sat in NAP_EXAMS for one commit
# with nothing scoring it, which is the shape of every claim in this repo
# that has ever passed while the card did nothing.
# The lab blocked Resolve until the restriction was met, so a clause the dice
# decide - and that STR cannot be spent to retry once it is gone - could
# dead-end an exam with no way forward. Only roll-outcome clauses can do
# that, and this was the only one that was unanswerable.
check("no Final Exam still prints Assignment language",
      not any("complete this Assignment" in r[4] for r in gn["EXAMS"]),
      "an exam still asks to COMPLETE itself, which exams do not do")
check("EXAM_CRIT_GATE still restores the printed gate and ships off",
      sn["EXAM_CRIT_GATE"] is False
      and 'if EXAM_CRIT_GATE and rule.get("crit")' in text("simulation/nap.py"),
      "EXAM_CRIT_GATE=%r" % (sn.get("EXAM_CRIT_GATE"),))
js = js_literal("playtest/dist/suite.js", "NAP_SETBACKS")

# -----------------------------------------------------------------------
# THE 2026-11-12 ASSIGNMENT REVISION. Three things changed on all 26 Tasks
# at once - the Request conditions went, the reward names a colour, and the
# Demand side gained a reward of its own - and the lab prints that text to
# the player. Nothing compared the EFFECT STRINGS until now: the tables
# above compare names, Targets, dots and Skulls, so a card could be
# reworded in the generator and the lab could go on teaching the old rule
# indefinitely. Both faces, string for string.
# -----------------------------------------------------------------------
# EVERY DEMAND FACE PAYS. That is the whole of the revision's second half,
# and it is the kind of thing that is true on 25 of 26 cards for a week.
_norew = [r[0] for r in gn["TASKS"] if "<b>Reward:</b>" not in r[7]]
check("every one of the 26 Demand faces prints a Reward", not _norew,
      "%r" % (_norew[:3],))

# AND A FIXED-COLOUR REQUEST RECOVERY NEVER PAYS THE CARD'S OWN DOT. The dot
# is what the Primary queues for the next Time Slot, so recovering it twice
# is half a reward - the design rule behind the whole colour column. Read
# off the printed text, both halves of a two-colour offer, so a card
# reworded to pay its own dot fails here rather than at the table.
_DOTNAME = {"Y": "Yellow", "B": "Blue", "G": "Green", "P": "Purple"}
_selfpay = []
for _r in gn["TASKS"]:
    # (?:die|dice), NOT dice? - which matches "dic" and "dice" and never
    # "die", so this check saw nothing on any single-die reward and
    # passed vacuously on 21 of the 26 cards. Found by mutation, not by
    # reading it: a card edited to pay its own dot stayed green.
    _m = re.search(r"[Rr]ecover (?:up to \d+ )?(.+?) (?:die|dice)\.", _r[5])
    if not _m:
        continue
    _named = [c for c in _DOTNAME.values() if c in _m.group(1)]
    if _DOTNAME[_r[2]] in _named:
        _selfpay.append((_r[0], _r[2], _m.group(1)))
check("no Request recovery pays the colour the card's own dot queues",
      not _selfpay, "%r" % (_selfpay[:3],))


print()
print("AoS - generator/aos.py and simulation/aos.py vs playtest")
ga = py_tables("generator/aos.py")
sa = py_tables("simulation/aos.py")
jpt = js_literal("playtest/dist/app.js", "PROGRAM_TARGETS")
# AGAINST THE MODEL, NOT THE LAB, since 2026-11-25. This loop used to
# hold generator/aos.py's Targets against playtest/dist/app.js, and when
# the lab stopped being maintained that made it the ONLY owner the
# Targets were checked against - which would have left them checked
# against nothing. simulation/aos.py carries the same two faces, so it
# takes the job over.
#
# FOUR DECKS NOW. The three-deck list was already a gap: Volatile was
# added on 2026-11-25 and this loop would have skipped it silently, which
# is the failure mode the whole file exists to prevent.
#
# The marks are not compared directly - the model has no PROGRAM_MARKS,
# it carries the consequence instead - so the Overheated face IS the
# assertion: the back must be the front with +1 on the ringed element,
# and a wrong mark cannot survive that.
_spt = sa["PROGRAM_TARGETS"]
for deck, key in (("Routine", "ROUTINE"), ("Specialized", "SPECIALIZED"),
                  ("Unstable", "UNSTABLE"), ("Volatile", "VOLATILE")):
    src = ga[key]
    rows("aos.py %s vs the model's front Targets" % deck,
         src, _spt[deck]["front"], {"targets": (G(1), lambda r: r)})
    want = []
    for name, t, mark in [(r[0], list(r[1]), r[2]) for r in src]:
        t[mark] = min(4, t[mark] + 1)
        want.append(t)
    rows("%s back == front +1 at the mark" % deck,
         want, _spt[deck]["back"], {"targets": (lambda r: r, lambda r: r)})

# ---- Assemblies: one card, two faces, and four owners ----------------
# The front conceals the back on purpose, so the two must NOT be derivable
# from each other - except the Advanced colors line, which IS derived from
# the back and is the one thing that must never be stored twice.
_gasm = ga["ASSEMBLIES"] + [ga["COVERT"]]
_sasm = sa["ASSEMBLIES"] + [sa["COVERT"]]
check("generator and model hold the same nine Assemblies",
      _gasm == _sasm, "%r" % ([a for a, b in zip(_gasm, _sasm) if a != b][:2],))
check("...and there are nine of them, eight base and one Tier III",
      len(ga["ASSEMBLIES"]) == 8 and ga["COVERT"][0] == "Covert Sensor Array",
      "%d base, ninth is %r" % (len(ga["ASSEMBLIES"]), ga["COVERT"][0]))

# EVERY BACK IS TWO COLOURS ACROSS TWO OR THREE ELEMENTS, which is what
# makes the Advanced colors line short enough to print and vague enough to
# conceal the element count.
_badback = [a[0] for a in _gasm
            if len({c for c, _ in a[3]}) != 2 or not 2 <= len(a[3]) <= 3]
check("every Assembly back is two colours over two or three elements",
      not _badback, "%r" % (_badback,))

# EVERY DESIGN IS TWO COLOURS. It was measured in aosbuild.py when designs
# were two or three slots - a design asking three DISTINCT colours is three
# chances to be blocked where two is two, and respeccing them that way made
# dead setups WORSE (23.4% against 15.4%), so a third slot always doubled a
# colour. Since 2026-12-09 there is no third slot, and two slots of two
# colours are necessarily distinct; the invariant is the same one, and
# restore_big_fronts() brings the doubled kind back.
_badbuild = [a[0] for a in _gasm if len(set(a[1])) != 2]
check("...and every design asks exactly two colours",
      not _badbuild, "%r" % (_badbuild,))

# THE SLOT COUNT IS NOT A SIGNAL ANY MORE, 2026-12-09, and this is the
# invariant the whole change exists for. The number of Build slots was the
# only cost a front showed, so it decided every pick - 92% of trios were
# the 2-slot ones - and it also told a player how long the back was,
# because slots and elements matched on seven of the nine cards. Flatten
# the fronts and the slot count says nothing: the three-element backs went
# from 4.6% of all reveals to 37.6%, Load Frame alone from 1.9% to 12.9%,
# and it fails 43.6% of the stages it is in.
#   SO BOTH HALVES ARE CHECKED: every front the same size, and the backs
# still differing - a flat front is only worth printing if what it conceals
# varies. A set whose backs were all one length would pass the first check
# and make the reveal ceremony.
#   AND IT IS ASKED OF BOTH TABLES, not just the generator's. The equality
# check above would catch a model that disagreed, but this is the invariant
# the game has to hold and it should fail where it is stated: a three-slot
# design in simulation/aos.py alone passed the first version of this.
_slotsizes = sorted({len(a[1]) for a in _gasm + _sasm})
_backsizes = sorted({len(a[3]) for a in _gasm + _sasm})
check("every Assembly front asks the same number of Programs",
      _slotsizes == [2], "slot counts %r" % (_slotsizes,))
check("...and the backs still vary, so the flip has something to reveal",
      len(_slotsizes) == 1 and len(_backsizes) > 1,
      "slots %r backs %r" % (_slotsizes, _backsizes))

# AND NO FRONT MAY DETERMINE ITS BACK'S LENGTH, which is the whole claim
# and the one the other two only approach. Flat fronts hide the element
# count only while the colours do not give it away instead: group the
# Assemblies by the pair of colours their slots ask for, and every group
# with more than one card in it has to hold more than one back length.
# It does, three times over - Drive Train against Load Frame, Control
# Array against Power Regulator, and the Sensor Array against the Covert
# one. A set that printed identical fronts over identical back lengths
# would pass both checks above and conceal nothing.
#   THOSE THREE USED TO BE THE LOOK-ALIKE PAIRS and are no longer: since
# 2026-12-15 each of the three differs in its Advanced colors line, so
# they share RINGS and not a front. The Traction Module was a fourth
# member of the Sensor Array's ring group until the Build re-pairing
# moved it to Purple-Blue, where it is alone.
#   AND THE CLAIM WAS NARROWED ON 2026-12-15, because the deck stopped
# satisfying the broad one and this check could not see it. Grouping by
# BUILD SLOTS models a player reading the rings; a player who has learned
# the deck reads the Advanced colors line too, and since that line went
# distinct ALL EIGHT base fronts name their own card. So the property the
# game actually holds is "hidden to a first game", and that is what the
# first check below says. Asking it of the whole front instead would fail
# on seven of eight and would be the right check for a claim nobody is
# making - the experienced player's gain is MEASURED, at 1.76 points, not
# forbidden. See generator/aos.py.
#   THE SECOND CHECK IS THE ONE THE BUILD RE-PAIRING NEEDED. Six Build
# pairs over nine cards leaves at least three worn by a SINGLE Assembly,
# and a front no other Assembly shares names the card and so names its
# back even to a first-timer. Three is the arithmetic minimum and three
# is what shipped, so the count is PINNED and the three are NAMED: a
# fourth is a failure and not a drift. Before 2026-12-15 there were none
# and this check simply forbade them.
#   KEYED ON THE SORTED PAIR, because a player reads two rings and not
# their order; the first version keyed on the list as written, so
# ["P","B"] and ["B","P"] would have been two different fronts.
_byfront = {}
for _a in _gasm + _sasm:
    _byfront.setdefault(tuple(sorted(_a[1])), set()).add((_a[0], len(_a[3])))
_tells = sorted(k for k, v in _byfront.items()
                if len(v) > 1 and len({_n for _, _n in v}) == 1)
_alone = sorted(next(iter(v))[0] for v in _byfront.values() if len(v) == 1)
check("every Assembly front that two cards share still hides its back's "
      "length",
      not _tells, "the front of %r forecasts its back" % (_tells,))
check("...and exactly three fronts are worn by one Assembly, these three",
      _alone == ["Articulated Arm", "Balance Gyro", "Traction Module"],
      "%r" % (_alone,))

# AND ALL SIX BUILD PAIRINGS ARE PRINTED, 2026-12-15, which is the other
# half of that change and the half a player sees first. The eight fronts
# carried FOUR pairings two cards each until then, so the rings read as
# four pairs however distinct the line beneath them was, and
# Purple-with-Blue and Green-with-Yellow were on no Assembly. Counted
# over the BASE eight, because the Covert card is a forgery of one of
# them and would otherwise make a pairing look twice as common as it is.
_bpairs = {tuple(sorted(_a[1])) for _a in ga["ASSEMBLIES"]}
check("every pairing of two colours is some Assembly's Build design",
      len(_bpairs) == 6, "%d of 6: %r" % (len(_bpairs), sorted(_bpairs)))

# AND THE OLD SHAPE KEEPS ITS DIAL, because every AoS figure published
# before 2026-12-09 was measured through two-and-three fronts and one
# forgiven failure - aosgrid.txt's older rows, aosdeadline.txt, aosends.txt.
_asrc_f = text("simulation/aos.py")
check("simulation/aos.py can put the 2-and-3 slot mix back",
      "def restore_big_fronts():" in _asrc_f and "BIG_FRONTS = {" in _asrc_f
      and '"Load Frame": ["P", "P", "Y"]' in _asrc_f)

# Short colour codes to the names the rest of the file uses. It lived in
# the lab-export block until that went on 2026-11-25; the Assembly checks
# below still need it.
_LONGA = {"P": "purple", "B": "blue", "G": "green", "Y": "yellow"}

# THE ADVANCED COLORS LINE IS DERIVED, and the point of saying so here is
# that every one of the nine prints FRONT slots in colours its own back
# does not ask for. That is the concealment working: a line repeating the
# Build line tells a player nothing, and five of the nine repeated it
# until the re-pairing of 2026-12-15.
#   THE COUNT WAS FOUR UNTIL THEN, and this comment said that nine would
# mean somebody had derived one face from the other. That was backwards:
# deriving either face from the other makes all nine AGREE, so the
# derivation symptom is ZERO here and never was nine. Nine is now the
# intended state and the count stays pinned, because any drift in either
# table moves it and a human should look at a deck that conceals less.
_hidden = [a[0] for a in _gasm
           if {_LONGA[c] for c in a[1]} != {_LONGA[c] for c, _ in a[3]}]
check("no Assembly builds in its own back's two colours",
      len(_hidden) == 9, "%r" % (_hidden,))

# AND NO TWO CARDS IN ONE OFFER MAY READ THE SAME, 2026-12-15. This is
# the invariant the three checks above do NOT cover, and the reason the
# look-alike pairs went three weeks unexamined: those group by BUILD
# SLOTS alone, while a player reads the whole front - the slots AND the
# derived Advanced colors line. Until today three pairs printed both the
# same, so the two cards were one option under two names, and two of
# those pairs collided in 48 of the 56 base-game offers of five.
#   THE COVERT PAIR IS NAMED, NOT COUNTED. That card is a forgery of the
# Sensor Array it replaces at Tier III - the whole of what it is for -
# and lua.lua drops the card it copies, so the two are never in one
# offer. Any OTHER collision is a duplicate option, whatever it is
# called, and a count would let one trade places with this one.
#   COMPARED AS SETS, because a player reads two colours and not their
# order: a back that printed the same pair the other way round would
# read identically on the shelf.
def _advset(els):
    return frozenset(_LONGA[c] for c, _ in els)


_sigs = {}
for _a in _gasm:
    _sigs.setdefault((frozenset(_LONGA[c] for c in _a[1]), _advset(_a[3])),
                     []).append(_a[0])
_dups = sorted(tuple(sorted(v)) for v in _sigs.values() if len(v) > 1)
check("no two Assemblies read the same front, but the Covert forgery",
      _dups == [("Covert Sensor Array", "Sensor Array")], "%r" % (_dups,))

# THE MOD DROPS 'Assembly 4' AT TIER III, because a card's nickname is its
# index in this table and the standard Sensor Array is the card the Covert
# one replaces. Reordering ASSEMBLIES has to fail here, not at the table.
check("the Sensor Array is the fourth Assembly, which tts/lua.lua drops by index",
      ga["ASSEMBLIES"][3][0] == "Sensor Array",
      "fourth is %r" % (ga["ASSEMBLIES"][3][0],))
check("...and lua.lua still drops that index at Tier III",
      "dropCard(asm, 'Assembly 4')" in text("tts/lua.lua"))
# ...AND THE DECK IT DROPS IT FROM IS THE ONE-SIDED ONE, SINCE 2026-12-27.
# The index above is an index into THIS table, and the table has not been
# what the mod deals since the one-sided Assemblies became the cards
# construction puts out. build_aosfinale.py holds its own card list, and
# that list was in its OWN order - the five unchanged designs first, then
# the three v2 wanted a third Build slot for - which nothing noticed while
# these were kit cards addressed by nobody. 'Assembly 4' would have been
# the Articulated Arm, so Tier III would have dealt the standard Sensor
# Array AND the Covert one.
#
# AN INDEX IS AN INVARIANT ACROSS TWO FILES THE MOMENT A SECOND FILE
# PRINTS THE CARDS. _assert_shipped_fronts() holds the order at import
# now; this is the same claim from outside, so a reorder fails whether or
# not WeasyPrint is installed.
check("...and the deck it drops it from is in the same order",
      [n for n, _s, _f, _t in (py_tables("generator/build_aosfinale.py")
                               .get("ASSEMBLIES") or [])]
      == [a[0] for a in ga["ASSEMBLIES"]],
      "%r" % ([n for n, _s, _f, _t in (py_tables("generator/build_aosfinale.py")
                                       .get("ASSEMBLIES") or [])],))

# ONE NAME IS SHARED BY TWO CARDS THAT ARE BOTH IN PLAY. The Assembly back
# "Carry a Moving Load" is also a Specialized Program, and both are on the
# table in the same game. It is deliberate - the handed-over mockup names
# it - but a SECOND collision would be a mistake, and name-keyed tables
# like REQ_MAP and FLAVOR would swallow it silently.
_progs = {r[0] for k in ("ROUTINE", "SPECIALIZED", "UNSTABLE", "VOLATILE")
          for r in ga[k]}
_collide = sorted(a[2] for a in _gasm if a[2] in _progs)
check("exactly one Assembly back shares a name with a Program still in play",
      _collide == ["Carry a Moving Load"], "%r" % (_collide,))

# THE SETUP NUMBERS, in the book, the Lua, the sweep and the model. FOUR
# OWNERS, and until 2026-12-15 this check bound two of them: the number
# that decides how many Assemblies a player is dealt also lives in
# tts/lua.lua as AOS_OFFER and in simulation/aosbuild.py as OFFER, and
# neither was read here. The offer going six -> five is what found it.
#
# IT IS PINNED ONCE AND DERIVED THREE TIMES, deliberately. A check that
# only compared the four against each other would pass with all four
# wrong, which is the shape that let the Wake-Up card ship unprinted; a
# check that typed 5 into four places would need four edits and would
# still not say they are the same number. So the model is the anchor, the
# anchor is pinned against the one literal below, and the book, the Lua
# and the sweep are checked against the anchor.
check("the model offers five Assemblies and floors the colours at two",
      sa["OFFER_SIZE"] == 5 and sa["COLOR_FLOOR"] == 2,
      "offer %r floor %r" % (sa.get("OFFER_SIZE"), sa.get("COLOR_FLOOR")))
_offer = sa["OFFER_SIZE"]
check("...and tts/lua.lua deals that many, so the table matches the model",
      re.search(r"^AOS_OFFER = (\d+)$", text("tts/lua.lua"), re.M)
      and int(re.search(r"^AOS_OFFER = (\d+)$",
                        text("tts/lua.lua"), re.M).group(1)) == _offer,
      "lua %r model %r"
      % (re.search(r"^AOS_OFFER = (\d+)", text("tts/lua.lua"), re.M),
         _offer))
check("...and simulation/aosbuild.py sweeps the offer the game deals",
      py_tables("simulation/aosbuild.py").get("OFFER") == _offer,
      "sweep %r model %r"
      % (py_tables("simulation/aosbuild.py").get("OFFER"), _offer))
# AGAINST THE RAW BOOK, not _RULES: that is built further down this file
# and strips the tags these phrases are made of.
#   ALL FOUR PHRASES ARE DERIVED FROM THE OFFER, including the two the
# Tier III paragraph prints, because the Covert Sensor Array takes one of
# the places and the remaining seven supply the rest - so a change to the
# offer moves four sentences and not one. The book said "always one of the
# 6" for three weeks while the Covert card was one of six; it would have
# gone on saying so.
_aoshtml = text("rules/aos.html")
# AND A COLLAPSED COPY, because a phrase that spans a line break is a check
# that fails when somebody re-flows a paragraph - see AGENTS.md on
# build_aosfinale.py's _book_check, which learned this the same way. Use
# _aosflat for any phrase long enough to wrap.
_aosflat = " ".join(_aoshtml.split())
check("...and rules/aos.html prints the offer and the floor",
      "reveal <b>%d</b> of them" % _offer in _aoshtml
      and "Return the other %d to the box" % (len(ga["ASSEMBLIES"]) - _offer)
          in _aoshtml
      and "at least two</b> of your 10 Programs" in _aoshtml,
      "offer %d, box %d" % (_offer, len(ga["ASSEMBLIES"]) - _offer))
check("...and its Tier III paragraph counts the Covert card into that offer",
      "always one of the %d</b> revealed" % _offer in _aoshtml
      and "other %d come from the remaining %d"
          % (_offer - 1, len(ga["ASSEMBLIES"]) - 1) in _aoshtml,
      "one of %d, other %d of %d"
      % (_offer, _offer - 1, len(ga["ASSEMBLIES"]) - 1))
# AND THE MOD'S OWN NOTEBOOK SAYS IT IN WORDS, which no derived phrase
# above reaches: build_mod.py writes the setup summary a player reads at
# the table, and it spelled "reveals 6 of the 8 Assemblies" in prose.
_bmod = text("tts/build_mod.py")
check("...and the mod's notebook tells the player the same number",
      "reveals %d of the 8 Assemblies" % _offer in _bmod
      and "%d go back in the box unturned" % (len(ga["ASSEMBLIES"]) - _offer)
          in _bmod,
      "notebook: %r"
      % (re.search(r"reveals (\d+) of the 8 Assemblies", _bmod),))
# THE SAME NUMBER SPELLED OUT, one paragraph further down the notebook,
# where no digit appears to catch it. A word does not look like a stale
# constant and that is exactly why it survives a change.
_WORDS = {4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
check("...and its Tier III sentence spells that offer the same",
      "one of the %s." % _WORDS[_offer] in _bmod,
      "wanted %r" % ("one of the %s." % _WORDS[_offer],))

# THE FINALE'S THRESHOLD, which is the whole endgame: at most TWO failed
# elements across three stages since 2026-12-09, and at least 1 Health. It
# forgave one from the handover, and the second forgiveness is what pays
# for the uniform fronts: flat fronts put the three-element backs into
# circulation, which reads 59.6 / 42.8 / 32.5 / 20.8 at one forgiven
# failure against the old shape's 63.8 / 45.8 / 34.2 / 21.8, and
# 65.5 / 48.5 / 35.5 / 22.8 at two. Raising BUILD_TARGET was the other
# candidate and four Assemblies is a rout, 30.8 at Standard.
check("the model scores the finale on two failed elements across all of it",
      sa["FINALE_ALLOWED"] == 2 and sa["BUILD_TARGET"] == 3
      and sa["ROUNDS"] == 3,
      "allowed %r build %r rounds %r"
      % (sa.get("FINALE_ALLOWED"), sa.get("BUILD_TARGET"), sa.get("ROUNDS")))
# AND THE BOOK NO LONGER PRINTS IT, which is the 2026-12-27 rewrite and
# not drift. rules/aos.html described the stages ending - the one those
# three dials score - until the attrition finale was folded into it; the
# model still carries the stages ending because it is the only AoS ending
# any measurement in this repository is about, so the dials above are
# checked against the MODEL alone from here on. What the book has to print
# is the ending the table plays, which is the next check.
check("...and rules/aos.html prints the ending the table actually plays",
      "<b>Complete every mission the difficulty demands and you have won.</b>"
          in _aosflat
      and "<b>an empty pool is <b>not</b> a loss</b>" in _aosflat
      and "At most two</b>, and <b>at least 1" not in _aosflat,
      "the book still scores the finale on failed elements")
# THE STAGES ENDING SURVIVES BESIDE THE MODEL AND NOWHERE ELSE. Its card
# faces are still in generator/aos_faces.py - deliberately, in the same
# spirit as tts/lua.lua keeping startAdvanced - and build_aos.py stopped
# RENDERING them the day aos.html stopped describing them. Both halves are
# asserted, because keeping the faces is only defensible while nothing
# prints a second set of Assembly cards.
check("...and the stages ending survives beside the model, not in the print",
      "A 3rd failed element across the finale loses the game."
      in text("generator/aos_faces.py")
      and "render_duplex('AoS_Assemblies'" not in text("generator/build_aos.py")
      # THE CALL AND NOT THE NAME: the comment that replaced these two
      # decks says what aos_faces.assembly_back was for, which is the
      # point of leaving it there.
      and 'assembly_back(' not in text("generator/build_aos.py")
      # AND THE SHEETS ARE ACTUALLY GONE, which is the only half a reader
      # of the generator cannot verify: deploy.py --prune removes output a
      # deck that stopped rendering left behind, and AGENTS.md records
      # that it CANNOT do so for a deck still sitting in generator/out/.
      and not any(os.path.exists(os.path.join(ROOT, "images", _f))
                  for _f in ("AoS_Assemblies_TTS.png",
                             "NRJ_AoS_CovertAssembly_TTS.png")))

# AND THE SECOND FAILED ELEMENT IS NOT FREE. The three stages are one
# Program, so the second failed element anywhere in the finale is that
# Program's Catastrophic Failure and costs its 1 Health - once, and not
# once a stage. It charged nothing until 2026-12-09 because the game ended
# on that element before any Health could be taken; raising the allowance
# to two without this would have made the second failure free, which is
# the whole of what the allowance bought. It is worth about a point a
# rung: 66.3 / 49.3 / 36.8 / 23.9 free against 65.5 / 48.5 / 35.5 / 22.8.
check("the model charges the finale's second failed element 1 Health",
      sa.get("FINALE_CAT_COSTS_HP") is True
      and "FINALE_CAT_COSTS_HP and not self._finale_cat" in _asrc_f,
      "dial %r" % (sa.get("FINALE_CAT_COSTS_HP"),))
# THE BOOK'S HALF OF THIS WENT WITH THE STAGES ENDING on 2026-12-27. It
# asserted the sentence "costs 1 Health - once", which only means anything
# where the finale is one Program in three stages. The dial above is still
# the model's and still checked.

# THE OLD ENDGAME IS GONE EVERYWHERE, which is the check that would have
# caught a book still telling a player to face three Advanced Programs.
_ghosts = [w for w in ("Advanced Programming", "AoS_Advanced")
           if w in _aoshtml or w in text("playtest/dist/app.js")]
# AND THE STAGES VOCABULARY, in rules/aos.html only. The frozen lab still
# plays that ending and still says so, which is what freezing means; the
# shipped book must not, and a positive check on the new wording cannot see
# the old wording left beside it - the leftover lesson, in the one file
# where it is cheap to ask.
_ghosts += [w for w in ("three stages", "Advanced Program", "design side up",
                        "double&#8209;sided, the <b>design</b>")
            if w in _aoshtml]


# Required-colour dots. simulation/aos.py's PROGRAM_REQS is GENERATED from
# generator/aos.py's REQ_MAP, so the only way it goes wrong is someone
# editing a dot on one side and not the other. Dot counts are NOT uniform
# per deck: rules/aos.html claims two for Specialized and Advanced and three
# cards disagree, which is a card-vs-rulebook question rather than drift.
_LONG = {"G": "green", "P": "purple", "Y": "yellow", "B": "blue"}
_req = ga["REQ_MAP"]
_sim_req = sa["PROGRAM_REQS"]
_wrong = []
for deck, key in (("Routine", "ROUTINE"), ("Specialized", "SPECIALIZED"),
                  ("Unstable", "UNSTABLE"), ("Volatile", "VOLATILE")):
    for pid, row in enumerate(ga[key]):
        name, targets = row[0], row[1]
        want = [_LONG[d] if d else None
                for d in (list(_req.get(name, [])) + [None] * len(targets))
                [:len(targets)]]
        got = list(_sim_req[deck][pid])
        if got != want:
            _wrong.append("%s: %r != %r" % (name, got, want))
        elif len(got) != len(targets):
            _wrong.append("%s: %d dots for %d elements"
                          % (name, len(got), len(targets)))
check("PROGRAM_REQS matches generator REQ_MAP for all 32 Programs",
      not _wrong, "; ".join(_wrong[:3]))
_asrc = text("simulation/aos.py")
check("the model actually applies required colours",
      "REQUIRED_COLORS = True" in _asrc and "PROGRAM_REQS[deck][pid]" in _asrc)
check("a required die is not charged for twice",
      "for held in locked:" in _asrc)
check("rules/aos.html still teaches the required-colour commitment",
      "required&#8209;color dice" in text("rules/aos.html"))

# THE ALLOCATION FLOOR has three owners and they must agree: the rulebook
# prints it, simulation/aos.py enforces it through seed_minimum, and the lab
# has enforced it all along in rollElement. The rulebook used to say the
# OPPOSITE - "an element may be left with no dice at all" - which is what
# made deliberate single-element sacrifice free and worth up to 27 points.
_arules = text("rules/aos.html")
check("rules/aos.html prints the allocation floor",
      "Every element must receive at least one die." in _arules
      and "never fewer than one" in _arules)
check("rules/aos.html no longer says an element may be left bare",
      "may be left with no dice at all" not in _arules)
check("simulation/aos.py enforces the floor (MIN_DICE_PER_ELEMENT %r)"
      % sa.get("MIN_DICE_PER_ELEMENT"),
      sa.get("MIN_DICE_PER_ELEMENT") == 1
      and "def seed_minimum" in _asrc)

# A CORRUPTED LIMITATION WITHHOLDS A COLOUR THE PROGRAM DOES NOT REQUIRE.
# Four owners: the card, the supplement, the model and the lab. The lab is
# the one that can silently go wrong, because it is the only one that has to
# CHOOSE the colour, and it needs the dots to do it.
_jsrc_a = text("playtest/dist/app.js")
# THE EXCLUSION CAME OFF ON 2026-11-06 and all four owners had to drop it
# together, so these four checks now assert its ABSENCE. It made the Tier II
# card gentler than the native Limitation it is drawn instead of, and the
# whole tier was worth +0.1 points over Tier I because of it.
check("the Corrupted Limitation card no longer excludes required colours",
      "does <b>not</b> require" not in text("generator/build_nrj.py")
      and "A withheld color cannot answer a required-color dot."
      in text("generator/build_nrj.py"))
check("and the card drops the all-colours escape clause with it",
      "If the Program requires every color, select any."
      not in text("generator/build_nrj.py"))
check("rules/nrj.html drops the exclusion too",
      "a color the Program does not require" not in text("rules/nrj.html"))
check("the model draws any colour (CORRUPT_AVOID_REQUIRED %r)"
      % sa.get("CORRUPT_AVOID_REQUIRED"),
      sa.get("CORRUPT_AVOID_REQUIRED") is False)
# Each reveal re-rolls: the cards say "Randomly select one color." and
# "Randomly select one element.", which is per card, not per game.
#   RE-QUOTED 2026-12-04. This had quoted "a randomly selected color"
# and "randomly select one element", and build_nrj.py has neither - the
# first is gone outright, the second only differs by its capital, and a
# comment in quotation marks is a claim either way.
# rules/aos.html must not claim a uniform dot count: one card breaks it.
# IT NO LONGER NAMES THE CARD, as of 2026-11-25, when the rulebooks were
# stripped of text about specific cards. So the claim being held is the one
# that is still a rules error if it goes wrong: the book must tell a player
# to read the card, and must not assert a count the deck contradicts. The
# count itself is checked against generator/aos.py further down.
check("rules/aos.html does not claim a uniform dot count",
      "some cards ask for more" in _arules
      and "carry two required&#8209;color dots; Routine" not in _arules)
# PERCENTAGES ARE OUT OF THE SUPPLEMENT ENTIRELY, 2026-11-25. They used to
# be allowed on condition the book said where they came from, and the
# "About the percentages" box was that disclosure. The rulebooks no longer
# carry model output, commentary on impact, or design rationale at all, so
# the disclosure has nothing left to disclose and the check is inverted:
# nothing in the supplement may quote a rate again. This is the editorial
# rule made testable, and it fails on the next figure someone pastes in.
_nrules = text("rules/nrj.html")
_rates = [_p for _p in ("win rate", "about 1 in", "about 2 in", "about 3 in",
                        "about 4 in", "in the model", "design simulation",
                        "% chance", "points of win")
          if _p in _nrules]
check("rules/nrj.html quotes no model percentages",
      not _rates, "still quotes: %r" % (_rates,))
check("no bare win-rate claim is left in rules/aos.html",
      "points of win rate" not in _arules)
# THE WIN CONDITION IS SURVIVAL, AND THE RULEBOOK HAS TO SAY SO. aos.play()
# ends `return self.hp > 0` after the third Advanced Program, so an Advanced
# Program you fail still counts as faced. The rulebook once said "Complete
# all three with Health remaining", where "complete" reads as "succeed at" -
# the one phrase that made the deliberate-failure route look open on paper.
# Fixed 2026-11-03 in e812c7e; HANDOFF.md went on calling it open for five
# days because nothing held the sentence to the model. This is that.
# AND THE WIN CONDITION CHANGED AGAIN ON 2026-11-24, the other way. It is
# no longer survival: the Assembly finale is scored on ONE failed element
# across three stages, so a stage you fail twice does lose the game. The
# old danger was a book that read as "succeed at all three" when surviving
# was enough; the new one is a book that still says surviving is enough.
# AND THEN IT STOPPED BEING SCORED ON THEM AT ALL, 2026-12-27. The book
# describes the attrition finale now: the win condition is completing every
# mission the difficulty demands, and the two losses are the payload and
# Health. Both retired wordings are still refused - "succeed at all three"
# and "surviving is enough" were the two ways the stages ending could be
# told wrong - because a book that reacquired either would be describing an
# ending nothing in the AoS bag can set up.
check("rules/aos.html scores the finale on the missions, not the stages",
      "Complete every mission the\ndifficulty demands" in _arules
      and "running out of dice is not one of them" in _arules
      and "Work through all three with Health remaining" not in _arules
      and "still counts as faced" not in _arules
      and "failed elements across" not in _arules)
check("simulation/aos.py still scores the STAGES ending the same way",
      "self.finale_failed > FINALE_ALLOWED" in _asrc
      and "return self.hp > 0 and self.finale_failed <= FINALE_ALLOWED" in _asrc)
# THE DEADLINE IS THE OTHER HALF, and it is the half the measurement says
# decides the game: 63.5% of Standard losses are reaching the end of round
# three without three Assemblies built. A book that forgets to print it
# leaves a player with no reason to hurry.
check("rules/aos.html prints the three-round deadline",
      "three rounds</b> to <b>build three Assemblies" in _aosflat
      and "without three Assemblies\nbuilt</b>".replace("\n", " ") in _aosflat)
# AND THE SIZE OF AN ASSEMBLY, which the book states once and the cards
# print nine times. A book still saying "a row of Build slots" would be
# true and useless; one saying two is the promise the flat fronts make.
check("...and that every Assembly is two Build slots",
      "<b>two Build slots</b>" in _aoshtml)
check("...and the model enforces it",
      "if len(done) < BUILD_TARGET:" in _asrc)
# And the brake that makes survival-as-the-rule safe to print: Health is
# only ever regained by a Program Reward, and a Reward needs no failed
# element, so dumping Programs forfeits the only healing in the game.
# AGAINST THE RAW BOOK, so every phrase here has to be one the source
# does not wrap across a line - _arules is text(), not _plain().
# THE PROSE THAT ARGUED THIS IS GONE, 2026-11-25 - it was rationale, and
# the rulebooks no longer carry any. What made the argument true is still
# printed, and it is two card-facing conditions rather than a paragraph, so
# those are what this holds now. If either stops being printed, failing
# deliberately becomes a free move again and no other check would say so.
# READ WHITESPACE-INSENSITIVELY, unlike the check it replaces. The old
# one matched the raw source and carried a comment warning that every
# phrase had to be one the book does not wrap across a line - which made
# it a check on the typesetting as much as on the rule, and it broke the
# moment the paragraph above it got shorter and the clause moved up onto
# one line. 2026-11-25.
_aflat = " ".join(_arules.split())
check("rules/aos.html prints both halves of the failure price",
      "no failed elements at all" in _aflat
      and "never above 6" in _aflat
      and "without a Catastrophic Failure" in _aflat)

# THE ATTRITION FINALE IS IN THE AoS RULEBOOK, and its mission table is the
# second copy of eight sentences. generator/build_aosfinale.py holds the
# cards and rules/aos.html prints them again as a table, because a player
# reading the rules wants to see the deck without dealing it.
#
# IT HAD A BOOK OF ITS OWN FOR ONE DAY and that was one day too many: while
# rules/aos_finale_attrition.html existed, the book in the AoS bag under
# 'AoS Rules' described the stages ending no button had started since
# 2026-12-26, so AoS shipped two rulebooks that disagreed about how it ends.
# A second book is the right shape for a draft ending BESIDE a shipped one
# and the wrong shape for THE ending.
#
# TWO OWNERS AND NO THIRD, which is the difference from the kit this
# replaced. The AoSD missions took their Targets from simulation/aos.py's
# MISSION_DECK_V5, so there was a model to appeal to. NOTHING MODELS THE
# ATTRITION FINALE - aos.py describes the two earlier endings and cannot
# represent this one - so the cards and the book are the whole of it, and
# this check is the only thing that compares them cheaply. A reworded card
# fails here without WeasyPrint, without pdftoppm and without six minutes.
#
# AND IT ASSERTS THE OTHER CHECK IS STILL THERE, the way the panel-fit
# checks assert tts/test_setup.py's. A check that lives in a build script
# is only run when somebody rebuilds; the cheapest way for it to go
# missing is for the script to be tidied by someone who never ran it.
_kit = py_tables("generator/build_aosfinale.py").get("MISSIONS") or []
_kitbook = text("rules/aos.html")
_kitrows = re.findall(
    r"<tr><td>(\d)</td><td><b>([^<]+)</b></td><td>([^<]*)</td>"
    r"<td>(.*?)</td></tr>", _kitbook, re.S)
_strip = lambda t: " ".join(re.sub(r"<[^>]+>", "", t).split())
_kitwant = sorted((int(t), n, _strip(w), _strip(x))
                  for t, n, w, x, _f in _kit)
_kitgot = sorted((int(t), n, _strip(w), _strip(x))
                 for t, n, w, x in _kitrows)
check("the attrition finale's rulebook prints the kit's own eight missions",
      len(_kit) == 8 and _kitgot == _kitwant,
      "book %r vs cards %r" % (_kitgot, _kitwant))
check("...and build_aosfinale.py still holds that book against its cards",
      "def _book_check" in text("generator/build_aosfinale.py")
      and "_book_check()" in text("generator/build_aosfinale.py")
      and "def verify" in text("generator/build_aosfinale.py"))
# AND THAT ITS ASSEMBLIES HAVE NOT LEFT CONSTRUCTION BEHIND. The whole
# reason these cards can be swapped in at the finale is that their Build
# fronts ARE the shipped fronts - Jon, 2026-12-26: "the construction phase
# stays as previously designed" - and v2's own table promised that in a
# comment while changing three of them. The build script asserts it at
# import; this asks that the assertion is still in the file.
check("...and that its Assembly fronts are still pinned to the shipped ones",
      "_assert_shipped_fronts" in text("generator/build_aosfinale.py")
      and "from aos import ASSEMBLIES as SHIPPED"
          in text("generator/build_aosfinale.py"))
# A KIT BOOKLET REACHES print-and-play/ OR IT IS NOT PRINTABLE, 2026-12-30.
# deploy.py builds its PnP copy list from pack.GAMES, and a kit deck is
# outside GAMES on purpose, so NAPM_Kit_PnP.pdf sat in generator/out/ for
# four days while the Master Adept's 14 cards were in the mod, on the
# sheets and in every manifest - the Wake-Up card one level up, right in
# every source and in no list that decides what a player can print.
#   WHAT IS CHECKED IS THE WIRING, not the files: print-and-play/ is
# gitignored, so this offline check cannot look at the box. deploy.py has
# to NAME the booklets, GUARD them before it copies anything, KEEP them
# from --prune and carry them into release/print, and pack.py has to write
# them into the contents file a player reads. Drop any one of the five and
# the booklet silently stops shipping again.
check("kit booklets are wired into deploy.py and the contents file",
      "KIT_PNP = (" in text("generator/deploy.py")
      and "def _check_kits(" in text("generator/deploy.py")
      and "if _check_kits():" in text("generator/deploy.py")
      and "set(KIT_PNP)" in text("generator/deploy.py")
      and "_Kit_PnP.pdf" in text("generator/pack.py"))
# THE MISSION DRAFT BOOK IS RETIRED, 2026-12-30. This check used to ask
# the OPPOSITE - that rules/build.py still knew how to rebuild it, since a
# draft outside BOOKS is a draft nobody rebuilds and AoS_Rulebook.pdf
# shipped a version behind its own HTML on 2026-11-25 for exactly that
# reason. That argument needs a PDF to go stale. The PDF is gone, the HTML
# stays as a design document, and what is checked now is that no registry
# builds one again: deploy.py promotes rules/*.pdf by listing, so a PDF
# back in that folder is a second AoS rulebook back in release/print.
# A SUBSTRING CANNOT TELL A COMMENT FROM A REGISTRATION - this file and
# rules/build.py both EXPLAIN the retirement by name - so what is read is
# the REGISTRATION, a key with a value after it.
check("the AoS mission draft book is retired everywhere",
      "'aos_mission_draft':" not in text("rules/build.py")
      and not os.path.exists(os.path.join(ROOT, "rules",
                                          "AoS_Rulebook_MISSION_DRAFT.pdf"))
      and os.path.exists(os.path.join(ROOT, "rules",
                                      "aos_mission_draft.html")))
# AND THE SECOND AoS BOOK IS GONE FROM EVERY OWNER. It is not enough for
# rules/build.py to stop building it: the file, the PDF, the mod's RULEBOOK
# map and its RULES_NICK nickname are four places, and a book left in any
# one of them is a book the table can still put in the corner.
# A SUBSTRING CANNOT TELL A COMMENT FROM A REGISTRATION, which is the
# AGENTS.md lesson from the first leftover sweep for the AoSD kit: all of
# these files EXPLAIN what the second book was and why it went, so a bare
# "aos_finale_attrition" is in them on purpose. What is checked is the
# REGISTRATION - a key with a value after it.
_second = [w for w in ("'aos_finale_attrition':", "'AoSF':")
           if w in text("rules/build.py") or w in text("tts/build_mod.py")]
check("the attrition finale's own rulebook is retired everywhere",
      not _second
      and not os.path.exists(os.path.join(ROOT, "rules",
                                          "aos_finale_attrition.html"))
      and not os.path.exists(os.path.join(ROOT, "rules",
                                          "AoS_Finale_Attrition.pdf"))
      and "DRAFT_BOOK" not in text("tts/lua.lua").split(
          "IT BRANCHED UNTIL")[0],
      "still named in: %r" % (_second,))

# THE DECK MIX IS AoS'S DIFFICULTY DIAL and it had three unchecked copies:
# simulation/aos.py's LEVELS, the lab's AOS_LEVELS and the printed table.
# Retuned 2026-11-03, so hold them together from here on.
_slv = sa["LEVELS"]
_mix_wrong = []
for lvl in ("Easy", "Standard", "Hard", "Nobulous"):
    want = list(_slv[lvl])
    # the printed table prints the same numbers on one row. FOUR of them
    # since 2026-11-25, so this is built from the tuple rather than from a
    # fixed count - the next deck added here must not need this edited.
    row = "<tr><td>%s</td>%s</tr>" % (
        lvl, "".join("<td>%d</td>" % n for n in want))
    bold = "<tr><td><b>%s</b></td>%s</tr>" % (
        lvl, "".join("<td><b>%d</b></td>" % n for n in want))
    if row not in _arules and bold not in _arules:
        _mix_wrong.append("%s: not printed as %r" % (lvl, want))
check("the deck mix agrees between the model and the rulebook",
      not _mix_wrong, "; ".join(_mix_wrong[:4]))
# THE PIN ON SPECIALIZED CAME OFF on 2026-11-25. This used to read "every
# rung still holds Specialized at 3", which was the printed sentence's
# promise - and that sentence went the same day, as commentary, in eb35114.
# Jon then asked for Volatile at two rungs, which the pin made impossible:
# with S fixed and Routine already 0 by Hard, the only cards a bottom rung
# had left to spend were Unstable ones and Unstable is capped at 8 printed.
# So the shape this holds is the shape that is still TRUE of every rung,
# rather than a count that is now a design choice per rung:
#
#   the deck is ten cards, because aosdeck.py chose ten; and
#   no rung asks for more of a class than the 8 that are PRINTED, which is
#   the one way this table can name a deal nobody can physically make.
#
# A rung's own counts are free, and aosvol.py is what measures them.
_deck_wrong = []
for _l, _mix in _slv.items():
    if sum(_mix) != 10:
        _deck_wrong.append("%s deals %d cards, not 10" % (_l, sum(_mix)))
    for _d, _n in zip(("Routine", "Specialized", "Unstable", "Volatile"),
                      _mix):
        if _n > 8:
            _deck_wrong.append("%s asks for %d %s, and 8 are printed"
                               % (_l, _n, _d))
check("every rung deals ten Programs and no more of a class than is printed",
      not _deck_wrong, "; ".join(_deck_wrong[:4]))
# AND THE MOD CAN STILL DEAL IT. tts/lua.lua builds the Program deck by
# cutting ONE class down and moving the others into it, so the class it
# starts from has to be a real Deck - two cards at least, since a one-card
# "deck" in TTS is a loose card and cutTo(0) is nothing at all. While
# Specialized was pinned at 3 the Lua could name it outright and the
# comment there said so. It now picks the largest count at runtime, which
# only works if SOME class is at 2 or more on every rung - true of any
# ten-card split, but checked rather than assumed, because the sweep's own
# floor at Nobulous was 0/1/5/4 and that mix would have been dealt as a
# single Specialized card.
# VOLATILE IS EXCLUDED, the same way the Lua excludes it: pad(2) is the one
# pad the Corrupted Limitations borrow back at Tier II, and a base deck's
# remainder stays out for the rest of the game. So this reads the first
# three counts only - which matters at Nobulous, where Volatile is 4 and the
# largest count of all, and reading max() over the whole tuple would pass a
# rung the mod cannot deal.
check("...and every rung leaves the mod a class of 2 or more to deal from",
      all(max(_mix[:3]) >= 2 for _mix in _slv.values()),
      "%r" % ({_l: _slv[_l] for _l in _slv},))
# THE TRADE RULE IS NO LONGER DESCRIBED IN PROSE, 2026-11-25: the sentence
# explained what the difficulty table already shows, which is commentary on
# what the mix does rather than a rule. The table is held against
# simulation/aos.py by the check above, so the numbers cannot drift; what is
# gone is only the paragraph about them.

# THE FOURTH COPY.  7f01a88 retuned the mix in three places and said there were
# three; the <option> labels in index.html are a fourth, and they were missed,
# so the lab built 3/3/2 under a label reading "Standard 4/3/1" - a mix that is
# still real, one rung along, which is why it did not look wrong.  Read the
# labels and compare them with the models.  NAP's are checked too: they were
# right, but nothing was holding them either.
_idx = text("playtest/dist/index.html")


def options(select_id):
    """The (value, label) pairs of one <select>, in document order."""
    m = re.search(r'<select id="%s"[^>]*>(.*?)</select>' % select_id,
                  _idx, re.S)
    if not m:
        return []
    return [(v, lab.strip()) for v, lab in
            re.findall(r'<option value="([^"]*)"[^>]*>(.*?)</option>',
                       m.group(1), re.S)]


# AND THE AoS ARM CAME OUT ON 2026-11-25 TOO, a few hours after NAP's and
# for the same reason - see the note directly below, which is the one this
# check should have been retired alongside. It compared the frozen page's
# deckSelect labels with aos.LEVELS, so releasing the pin on Specialized
# failed it with nothing to fix: the lab is frozen, it is not an owner of
# any rule, and AGENTS.md says not to update it when a ladder changes. Two
# lab checks have now outlived the cull by being quiet rather than by being
# live, and both were found by a ladder moving under them.
#
# THE MIX HAS FOUR LIVE OWNERS and all four are checked: aos.LEVELS above,
# the printed table in rules/aos.html above that, AOS_MIX in tts/lua.lua
# further down, and THE NOTEBOOK LINE in tts/build_mod.py - "Easy 5-2-3-0,
# Standard 1-4-5-0, ..." - whose check is beside the NAP one at the mod
# arm. This paragraph said THREE until 2026-11-30 and was wrong the whole
# time: the notebook arm was already written and already passing, so
# nothing failed, and the count in the prose was simply out by one. It cost
# a Standard mix shipped in three places while the notebook taught the
# fourth, caught by the check rather than by the comment. THE COMMENT THAT
# COUNTS OWNERS IS ITSELF AN OWNER; this is the second time that has bitten
# here - see the FOURTH COPY note above, which was written about exactly
# this failure and then undercounted in the same breath.
# The options() helper stays because the NRJ arm below still uses it.

# THE NAP DIFFICULTY LABELS IN THE LAB WERE CHECKED HERE UNTIL 2026-11-25,
# against a derived "Easy - 4 Cr, 1 Setback" string. The lab is frozen and is
# no longer an owner of any rule (AGENTS.md), and this check was one of the
# ones the lab-removal pass missed: it reads the frozen page's dropdown,
# which is keyed by the CREDIT GOAL, so moving the goals to 3/4/5/6 the same
# day failed it with nothing to fix. The ladder the mod really deals is
# checked below instead, which is a live owner.

# AND A SEVENTH OWNER, found when the ladder stepped to 4/1, 5/2, 6/3, 7/4 on
# 2026-11-12: the notice the lab prints when you pick a level carried its own
# goal -> name map, hand-typed inside the onchange handler. Nothing compared
# THE SETBACK COUNT IS PRINTED, so three sources carried it: nap.LEVELS, the
# difficulty table in rules/nap.html, and NAP_SETBACK_COUNT in suite.js - and
# NOTHING COMPARED THEM until the 2026-11-06 re-peg had to change all three by
# hand. THE LAB ARM CAME OUT 2026-11-25 with the freeze; the two live owners
# are the model and the book, and the mod's own copy of the ladder is checked
# further down. It is the same gap that let the End-of-Day burn sit unplayed
# in simulation/nap.py for weeks while the other two sources played it, and
# the note below records that one.
_nap_sb = []
_rules_rows = re.findall(
    r"<tr><td>(?:<b>)?(Easy|Standard|Hard|Nobulous)(?:</b>)?</td>"
    r"<td>(?:<b>)?(\d+) Credits(?:</b>)?</td>"
    r"<td>(?:<b>)?(\d+)(?:</b>)?</td></tr>", text("rules/nap.html"))
_rules_sb = dict((int(g), int(s)) for _l, g, s in _rules_rows)
for lvl in ("Easy", "Standard", "Hard", "Nobulous"):
    goal, sb = sn["LEVELS"][lvl]
    if _rules_sb.get(goal) != sb:
        _nap_sb.append("%s: nap.py %d, rules/nap.html %r"
                       % (lvl, sb, _rules_sb.get(goal)))
check("the Setbacks per level agree in nap.py and the rules",
      len(_rules_sb) == 4 and not _nap_sb, "; ".join(_nap_sb[:4]))

# AND THE MOD DEALS THE SAME LADDER, which NOTHING compared until
# 2026-11-25. The Credit goals moved 4/5/6/7 -> 3/4/5/6 that day to pay for
# the Special Recovery age rule, and the mod carries the ladder TWICE -
# NAP_DIFF, which is what it really deals, and the line the NAP quick
# reference prints. Both are derived from nap.LEVELS here, so neither can
# drift from the model again; the lab used to be the third copy and is
# frozen out of this check deliberately.
_want_diff = ("NAP_DIFF = { Easy = {%d, %d}, Standard = {%d, %d}, "
              "Hard = {%d, %d}, Nobulous = {%d, %d} }"
              % tuple(n for lvl in ("Easy", "Standard", "Hard", "Nobulous")
                      for n in sn["LEVELS"][lvl]))
_want_ref = ("  " + "   ".join(
    "%s %d and %d" % ((lvl,) + tuple(sn["LEVELS"][lvl]))
    for lvl in ("Easy", "Standard", "Hard", "Nobulous")))
check("the mod deals the ladder nap.LEVELS plays",
      _want_diff in text("tts/lua.lua"), _want_diff)
check("the mod's NAP quick reference prints that same ladder",
      _want_ref in text("tts/build_mod.py"), _want_ref)
# AND THE SETUP STEP NO LONGER RESTATES THE FOUR SETBACK COUNTS,
# 2026-12-10, at Jon's call: the step now says "Setbacks corresponding to
# your selected difficulty level - see the Difficulty table below" and the
# check that pinned "2, 3, 3 or 5 of the 6" to nap.LEVELS is retired with
# it. THIS IS A DELETION AND NOT A DILUTION, which is worth being exact
# about, because a check removed quietly is how a number starts drifting.
#
# WHAT IS GIVEN UP: the prose copy is gone, so the book says the counts in
# ONE place. That is the point - there is no second copy left to drift.
# WHAT STILL HOLDS THE COUNTS: step a Setback count in nap.LEVELS and
# SEVEN checks fail. Measured the day this one was retired, not assumed,
# and listed because the number is the whole argument for retiring it:
#   * the Setbacks per level agree in nap.py and the rules
#   * the mod deals the ladder nap.LEVELS plays
#   * the mod's NAP quick reference prints that same ladder
#   * rules/nrj.html names the Tier I split each rung really gets
#   * every shipped rulebook PDF prints the current ladder
#   * tts/lua.lua NAP_DIFF matches nap.LEVELS
#   * the TTS notebook prints NAP's Credit goal per difficulty
#
# THE CREDIT GOALS ARE A DIFFERENT MATTER and their prose copy SURVIVES in
# the same Setup step, so the check below stays exactly as it was.
# ...AND THE FOUR CREDIT GOALS IT NAMES IN THE SAME BREATH, which had no
# check at all until 2026-11-27. Every check above reads the goals out of
# the difficulty TABLE, where they key the Setback comparison, and the
# prose step ABOVE that table names all four again - "Easy 3, Standard 4,
# Hard 5 or Nobulous 6 Credits" - with nothing holding it to the model.
# It sat because no goal had moved since the checks were written: the
# 2026-11-25 re-peg and every one before it spent SETBACKS, which this
# line does not carry. The 7-Credit Nobulous step is the first goal change
# in the checked era and it exposed the gap at once. Same shape as the AoS
# notebook's dot classes, found the day before: a second copy in prose,
# beside a first copy that was checked.
# RETIRED 2026-12-10. Jon took the four goals out of the Setup step the
# same day he took the Setback counts and the Apprentice stats out of it -
# the step now reads "Choose a difficulty level." and the Difficulty table
# below it is the only place the book prints the numbers. That is a
# deliberate de-duplication and not a drift, so the sentence is not being
# restored to satisfy a check.
#
# MEASURED BEFORE RETIRING IT, by stepping Nobulous 7 -> 6 Credits: SEVEN
# checks failed, this one among them, so SIX still catch a stepped goal -
# the Difficulty-table comparison, the mod's dealt ladder, the mod's NAP
# quick reference, the TTS notebook's per-difficulty goal, NAP_DIFF in
# tts/lua.lua, and the shipped PDF. All six derive from nap.LEVELS.
#
# WHAT IS NO LONGER GUARDED is a player reading Setup and finding no
# numbers there at all. No check can see that, because it is a question
# about what the book chooses to repeat, not about whether two copies
# agree. It is the third such sentence to go this way today.

# THE TIER I SETBACK SWAP, and the count it must not change.
#
# Four owners carry it - the Following Setback footer in build_nrj.py, the
# Tier I row in rules/nrj.html, nap.FOLLOWING_REPLACE_ALL, and the Tier I
# branch of buildNAPDeck in the lab - and three of them had the number 3
# hard-coded until 2026-11-07, sweeping the base Setbacks out entirely for
# exactly 3 Following cards. That matched the model only while every
# difficulty played 3 Setbacks. After the re-peg gave Hard 4 and Nobulous 5,
# TURNING TIER I ON HANDED A SETBACK BACK and the tier measured EASIER than
# no module at all on both rungs - Tier I 40.1% against a solo 38.6% at Hard.
# The checks below are about the swap being one for one, which is the
# property that was violated; the counts themselves are checked above.
# AND THE PER-RUNG SPLIT IN PROSE, which nothing read until 2026-11-12. The
# supplement names what each difficulty ends up with, and the retune to
# 0/1/2/4 Setbacks made all four of those numbers wrong at once - Easy,
# Standard and Hard now have nothing to give back, so Tier I RAISES their
# count to 3 instead of swapping. Derived from nap.LEVELS, so the sentence
# cannot drift from the table again.
_t1 = ", ".join(
    ("%s 3 Following and %d base" % (lvl, max(0, sn["LEVELS"][lvl][1] - 3)))
    if lvl == "Easy" else
    ("%s 3 and %d" % (lvl, max(0, sn["LEVELS"][lvl][1] - 3)))
    for lvl in ("Easy", "Standard", "Hard", "Nobulous"))
check("rules/nrj.html names the Tier I split each rung really gets",
      _t1 in " ".join(text("rules/nrj.html").split()), _t1)
# The printed card may no longer promise a 3-for-3 swap either: at three of
# the four rungs there are not 3 base Setbacks to replace.
check("the Following Setback footer does not promise 3 for 3",
      "replace 3 of your" not in text("generator/build_nrj.py")
      and "one base Setback leaves for each" in text("generator/build_nrj.py"))

check("nap.py swaps Setbacks one for one at Tier I, not all for 3",
      sn["FOLLOWING_REPLACE_ALL"] is False,
      "FOLLOWING_REPLACE_ALL = %r sets EVERY base Setback aside, which makes "
      "Hard and Nobulous EASIER at Tier I" % (sn["FOLLOWING_REPLACE_ALL"],))
# The lab has no table to read here, so this reads the one expression that
# carries the rule: the leftover base Setbacks concatenated onto the three
# Following ones. Without the concat the Tier I deck holds 3 Setbacks at
# every difficulty, which is the inversion.
_tier1 = re.search(r"const sb=\(tier===\"1\".*?: setbacks;",
                   text("playtest/dist/suite.js"), re.S)
# And no owner may still PRINT the old sweep. "Never use both kinds together"
# was the printed rule and is exactly what the fix repeals, so the phrase
# surviving in the book is the inversion coming back in words; the card
# footer carried its own copy.
#
# EACH PHRASE IS LOOKED FOR WHERE IT WOULD BE PRINTED, not anywhere in the
# file. A first cut of this searched build_nrj.py whole and failed on the
# comment above FOLLOWING that QUOTES the old footer to explain the fix -
# a check that punishes you for recording what changed is a worse check than
# none.
_fol = re.search(r"\nfol = \[C\(.*?for n, d, t, e in FOLLOWING\]",
                 text("generator/build_nrj.py"), re.S)
_sweep = []
if "Never use both kinds together" in text("rules/nrj.html"):
    _sweep.append("rules/nrj.html still prints it")
if not _fol:
    _sweep.append("the Following Setback card block was not found")
elif "replace the 3 base Setbacks" in _fol.group(0):
    _sweep.append("the Following Setback footer still prints it")
check("no owner still states the all-for-3 sweep it replaced",
      not _sweep, "; ".join(_sweep))

# ---------------------------------------------------------------------------
# THE NUMBERS THE RULEBOOKS PRINT, against the thing that owns each one.
#
# Added 2026-11-06. Until then the rules were the one source here with no
# number check at all: the block above asks whether a rulebook still CONTAINS
# a phrase, which catches a deletion and not a wrong figure. A read of all
# four books against their sources that day turned up a rulebook
# contradicting ITSELF on required-colour dots, and two printed claim costs
# that no model was charging - so a figure in a rulebook is exactly as likely
# to drift as a figure anywhere else in this repo.
#
# Each check pulls the number OUT of the rulebook with a pattern and holds it
# against the generator or the model. Rewording near the number is fine; the
# number moving is not.
# ---------------------------------------------------------------------------
def _plain(rel):
    """A rulebook with its markup taken off.

    These checks are about what the book PRINTS, so they read it the way a
    player does: tags gone, entities resolved, whitespace flattened. Matching
    the raw HTML instead makes a check fail the moment a number is wrapped in
    <b>, which is a formatting change and not an error.

    THE THREE BLOCKS BELOW COME OFF FIRST, added 2026-12-13, because a
    PLAYER DOES NOT READ THEM EITHER and this function used to hand them
    over. `<[^>]+>` eats from a "<" to the NEXT ">", and a stylesheet is
    full of ">" - child selectors - so a style block came apart into
    fragments at every one of them: some CSS survived, some vanished, and
    so did the provenance notes this project writes in /* */ inside the
    style block. Measured on rules/bat.html the day it was found, "margin"
    and a whole paragraph of the Piercing Horn note were in here while
    "padding" and ".foot" were not. That made every `in _RULES[...]` check
    satisfiable BY A NOTE ABOUT the book instead of by the book, which is
    the shape this file exists to stop - R47's own note names the string
    its check looks for, so the two were one edit apart from agreeing with
    each other and nothing else.
    """
    t = text(rel)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<style[^>]*>.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<script[^>]*>.*?</script>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", "", t)
    for a, b in (("&#8209;", "-"), ("&mdash;", " - "), ("&ndash;", "-"),
                 ("&rsquo;", "'"), ("&lsquo;", "'"), ("&ldquo;", '"'),
                 ("&rdquo;", '"'), ("&middot;", "-"), ("&nbsp;", " "),
                 ("&amp;", "&")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


_RULES = dict((g, _plain("rules/%s.html" % g))
              for g in ("bat", "nap", "aos", "nrj"))
# AND NO BOOK HANDS ITS OWN NOTES TO A CHECK (2026-12-13). _plain leaked
# fragments of the <style> block and of the /* */ provenance notes written
# inside it, because the tag regex runs from a "<" to the next ">" and CSS
# child selectors are full of ">". This walks every such note and refuses
# to find any long word of it in the text the checks read as printed. It
# is deliberately the WHOLE note and not a sentinel: a sentinel would have
# to be planted, and the notes that leaked were ordinary prose nobody
# thought of as a string.
#   IT MATCHES RUNS OF WORDS AND NOT WORDS. Single words fail honestly -
# "Prototyrant's" and "difficulty's" are in both a note and the printed
# page, as they should be, and the first draft of this check reported
# them. Eight consecutive words shared with a note is not a coincidence.
_NOTE_RUN = 8
_note_leak = []
for _g in ("bat", "nap", "aos", "nrj"):
    _raw = text("rules/%s.html" % _g)
    _notes = re.findall(r"/\*(.*?)\*/", _raw, re.S)
    _notes += [_m.group(1) for _m
               in re.finditer(r"<!--(.*?)-->", _raw, re.S)]
    for _note in _notes:
        _ws = _note.split()
        for _i in range(0, max(0, len(_ws) - _NOTE_RUN), 3):
            _run = " ".join(_ws[_i:_i + _NOTE_RUN])
            if _run in _RULES[_g]:
                _note_leak.append("%s: %r" % (_g, _run[:52]))
check("no rulebook's own notes reach the text a check reads as printed",
      not _note_leak,
      "; ".join(sorted(set(_note_leak))[:4]) + " (+%d more)"
      % max(0, len(set(_note_leak)) - 4))
# AND THE DETECTOR ABOVE HAS TEETH. Raising _NOTE_RUN past the longest note
# turns that check into a tautology and nothing noticed when it was tried -
# so the same scan runs against a DELIBERATELY UNSTRIPPED book, where the
# answer has to be non-empty. This is the half a name cannot satisfy: it
# fails if the strips are removed AND if the run length is inflated to hide
# what they catch.
_note_probe = []
for _g in ("bat", "nap", "aos", "nrj"):
    _raw = text("rules/%s.html" % _g)
    _bare = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", _raw))
    _notes = re.findall(r"/\*(.*?)\*/", _raw, re.S)
    for _note in _notes:
        _ws = _note.split()
        for _i in range(0, max(0, len(_ws) - _NOTE_RUN), 3):
            if " ".join(_ws[_i:_i + _NOTE_RUN]) in _bare:
                _note_probe.append(_g)
check("  ...and that check would still see a leak if one came back",
      # the probe alone only goes blind once _NOTE_RUN passes the LONGEST
      # note, and these notes run to hundreds of words - 400 still passed.
      # So the dial is bounded here as well: eight words is the claim, and
      # anything above a dozen is not a sensitivity setting, it is an off
      # switch.
      bool(_note_probe) and _NOTE_RUN <= 12,
      "the detector finds nothing even in an unstripped book, or its run "
      "length was raised past the point of proving anything")


def _num(game, pattern, label):
    """The integer a rulebook prints at `pattern`, or None if it is gone."""
    m = re.search(pattern, _RULES[game])
    if not m:
        _rulenum_missing.append("%s: %s" % (game, label))
        return None
    return int(m.group(1))


def rulenum(game, pattern, want, label):
    got = _num(game, pattern, label)
    check("rules/%s.html: %s" % (game, label),
          got == want, "rulebook %r, source %r" % (got, want))


_rulenum_missing = []

# -- BAT ---------------------------------------------------------------------
# BAT'S MODEL OF RECORD IS batrev.py as of 2026-11-20, when rules/bat.html
# adopted the scavenged-Tyrant design. simulation/bat.py models the printed
# game that preceded it and is retired: its card tables are still the
# transcription every other table here is held against, and nothing else in
# it describes BAT. Both are loaded, and the retirement is checked below so
# that bat.py cannot quietly become the model of record again.
_bat = py_tables("simulation/bat.py")        # retired, card tables only
# ...AND A NAME THAT NOTHING REBINDS. `_bat` is reused three times
# further down this file - for rules/bat.html's text, for a list of
# bag names and for BAT's ladder figures - so a check written below
# any of those and reading `_bat["SOME_TABLE"]` raises TypeError on a
# list instead of comparing anything. That is how R53's first draft
# failed, which is the cheap version of this bug; the expensive one
# is a predicate that happens to be truthy against the wrong object.
_batt = py_tables("simulation/bat.py")
_brev = py_tables("simulation/batrev.py")    # the model of record


# WHICH BATTLE SHIPS IS A DIAL NOW, so a pin that reads the raw global is a
# pin on whichever battle happens to be switched off. batrev reads its three
# moved dials through cap_floor(), opening_recovery() and specimens_in_pool();
# this is the same rule, offline, and it is the ONLY way this file is allowed
# to ask for one of the three. PROTO_HERO shipped on 2026-12-03 - the Lab Rats
# leave at the Wake-Up and the Prototyrant fights alone - so the hero's values
# are the printed ones and the plain globals are the pre-hero battle that
# batpeg.py still sets explicitly to reproduce the peg.
def _shipped(name):
    """batrev's value for a dial the hero moves, as the printed game has it."""
    return (_brev["PROTO_HERO_" + name] if _brev.get("PROTO_HERO")
            else _brev[name])


_satr = text("simulation/batrev.py")
_gbat = py_tables("generator/build_bat.py")
check("simulation/bat.py says it is retired, and batrev.py says it is not",
      "RETIRED: the PRINTED Build-a-Tyrant" in text("simulation/bat.py")
      and "BAT'S MODEL OF RECORD IS simulation/batrev.py"
          in text("simulation/bat.py")
      and "BAT'S MODEL OF RECORD" in text("simulation/batrev.py")
      and "retired" in text("simulation/batrev.py"),
      "one of the two modules stopped saying which one the game is")
rulenum("bat", r"(\d+) Experiment cards", len(_gbat["EXPERIMENTS"]),
        "the Experiment deck size")
# THE TABLE IS STILL CALLED UPGRADES IN build_bat.py, and the book
# calls what it prints Splices: the generator's variable is a name in
# a file and the book's is the word on the card. 2026-11-23.
rulenum("bat", r"(\d+) Splice cards", len(_gbat["UPGRADES"]),
        "the Splice deck size")
rulenum("bat", r"(\d+) Specimen cards", len(_gbat["SPECIMENS"]),
        "the Specimen count")
rulenum("bat", r"(\d+) Tyrant Attack cards", len(_gbat["ATTACKS"]),
        "the Tyrant Attack count")
# THE ROUNDS ARE THE LADDER NOW, so the book prints four of them and the
# setup table is where they live. Read out of the plain text of that table
# rather than matched as a phrase, and compared against batrev's own dict,
# so renaming a rung or reordering the columns fails here.
# THE SETUP TABLE HAS NO WHITESPACE BETWEEN CELLS, so _plain collapses
# "Easy 5 12" into "Easy512" and no digit regex can split it. Read the
# ROWS out of the markup instead, which also fails if a column is
# reordered or a rung renamed.
_rows = re.findall(r"<tr><td>(?:<b>)?(Easy|Standard|Hard|Nobulous)"
                   r"(?:</b>)?</td><td>(\d+)</td><td>(\d+)</td></tr>",
                   text("rules/bat.html"))
_book_rounds = [(a, int(b), int(c)) for a, b, c in _rows]
_want_rounds = [(k, _shipped("SPECIMENS_IN_POOL")[k], _brev["ROUND_LIMITS"][k])
                for k in ("Easy", "Standard", "Hard", "Nobulous")]
check("rules/bat.html prints batrev's Specimens and rounds per rung",
      _book_rounds == _want_rounds,
      "book %r, source %r" % (_book_rounds, _want_rounds))
# AND THE WORD 'PART' IS NOT A GAME TERM ANY MORE, 2026-11-23. A card in
# the carcass is a SPLICE and it is a GRAFT once the Prototyrant takes
# it; both words were already in the book, and what went was the generic
# one sitting in front of them.
#
# A COUNT, NOT A SPELLING. The book still says 'Red is not part of the
# pool', which is ordinary English, so this cannot ask for the string to
# be absent - it asks that the five places that NAMED the thing name a
# Splice, and that the section heading is not Parts any more.
#
# ANCHORED ON THE NAME, NOT THE SENTENCE AROUND IT (2026-11-24). Three of
# the five phrases this used to match died in one editing pass that renamed
# nothing: the reveal step now says 'from the Carcass deck', the Target line
# was rewritten as 'Splice A value + Splice B value - Experiment value', and
# the box says 'Thirteen Splices on the carcass'. All three still called the
# card a Splice, so the check failed on prose while the rule it guards held -
# exactly what its own 'A COUNT, NOT A SPELLING' note above warns against.
# Each anchor is now the NAME plus the one word that places it, and the count
# carries the rest of the book (49 at the time of writing).
check("rules/bat.html calls a card out of the carcass a Splice",
      "2 Splices from the" in _RULES["bat"]          # revealing a pair
      and "Splice A value" in _RULES["bat"]          # working out the Target
      # RE-ANCHORED 2026-11-26: this was "Splices leave the deck", and
      # that sentence went when a success started returning one of them
      # to the bottom of the deck. The resolution step still has to
      # name the card, so it anchors on the choice itself.
      and "Splices to graft" in _RULES["bat"]        # resolving the Experiment
      and "Thirteen Splices" in _RULES["bat"]        # the conservation box
      and _RULES["bat"].count("Splice") >= 30        # ...and everywhere else
      and "<h2>Splices</h2>" in text("rules/bat.html")
      and "<h2>Parts</h2>" not in text("rules/bat.html"),
      "the book half-renamed the thing both halves of the table hold")
# ...AND THE FELT SAYS THE SAME, because the overlay is the only rules
# text some tables ever read, and it is the one Jon renamed first.
_tmpl_bat = text("tts/make_template.py")
check("...and so does the overlay",
      '"REVEALED\\nSPLICES"' in _tmpl_bat
      # RETAINED since 2026-11-26: a success returns the card the Rats
      # did not graft to the bottom of the carcass, so the only cards
      # that reach the lower pile are kept for good. The book has to
      # use the same word, and the old one must be gone from both.
      and '"RETAINED\\nSPLICES"' in _tmpl_bat
      and '"RECLAIMED\\n' not in _tmpl_bat
      # AND THE OTHER WAY A SPLICE LEAVES THE WALL, 2026-11-30: the
      # Rats destroy it. Both piles are named on the felt now and
      # the pair is what makes either name mean anything - one pile
      # called RETAINED, with the destroyed ones going wherever
      # there was room, is the half-rename this check exists for.
      and '"DESTROYED\\nSPLICES"' in _tmpl_bat
      and '"DESTROYED\\nGRAFTS"' in _tmpl_bat
      and '"GRAFTS\\nDESTROYED"' not in _tmpl_bat
      and "Retained Splices" in _RULES["bat"]
      and '"REVEALED\\nPARTS"' not in _tmpl_bat
      and '"TYRANT\\nRECLAIMED"' not in _tmpl_bat
      # AND THE CARDS, 2026-11-30. This check read the overlay and the
      # book and not the card data, so the Experiment Methodological
      # Optimization went on printing "the old Tyrant reclaims the
      # stronger revealed Splice" for four days after the word left
      # every rulebook - found by the card audit, not by this. A
      # comment ABOUT the rename is still allowed to use the old word;
      # what may not appear is the phrase a card prints.
      and "Tyrant reclaims" not in text("generator/build_bat.py")
      and "reclaims" not in _RULES["bat"]
      # AND THE NOTEBOOK, 2026-12-04 - the fourth owner, found the
      # same way the cards were. It is the one some tables read
      # INSTEAD of the book, and it still told a player the old
      # Tyrant "reclaims" the other Splice and that the wall was
      # "everything it reclaimed". The felt was renamed first
      # (11-26), the book followed (11-30), the cards were caught by
      # the audit, and this owner outlasted all three.
      #   NOT A GLOBAL SEARCH, AND NOT _lua_code EITHER. _lua_code
      # strips each line at the first "--", which the notebook uses
      # INSIDE its own strings as a dash, so it would truncate the
      # very sentences this arm is about and pass on a word sitting
      # after one. Whole-line comments are prose about the mod and
      # stay free to quote the old wording - the comment above
      # batTyrantDeckX does, on purpose - so what is pinned is every
      # line that is NOT one, plus the sentence itself, so that
      # deleting it cannot pass where renaming it fails.
      and "Tyrant retain the other" in text("tts/lua.lua")
      and not [_l for _l in text("tts/lua.lua").splitlines()
               if "reclaim" in _l.lower()
               and not _l.lstrip().startswith("--")],
      "the felt, the book, the cards and the notebook disagree about "
      "what a card is called")
# ...AND THE HEALTH LABEL CLEARS THE DISC IT NAMES. It was two lines
# 2.1 below the dial's centre until 2026-11-23 and the token sat over
# the first of them - a thing no harness here could see, because the
# overlay is a picture and nothing measures a picture.
#
# SO THE DRAWING MEASURES ITSELF. make_template.py works the position
# out from the ring and the top of the exhausted corner and then
# ASSERTS the gap both ways, against the text's own measured height -
# so putting the label back under the dial fails the build that draws
# it. What this check does is stop that assertion being deleted, which
# is the only way the property can be lost quietly.
check("...and the overlay proves its Health label clears the dial",
      "hp_half = glyphs.text_size(hp_txt, LABEL_PT, FONT)" in _tmpl_bat
      and "assert hp_z + hp_half < float(g.BAT_CHIP_Z) - CHIP_R"
      in _tmpl_bat
      and "assert hp_z - hp_half > EXHAUSTED[2]" in _tmpl_bat
      # ...AND ONE RADIUS SERVES THE RING AND THE CLEARANCE, so a ring
      # drawn at one size cannot be measured at another. That is what
      # the last clause is for: no circle may carry a literal again.
      and "CHIP_R = 1.1" in _tmpl_bat
      and "circle(d, float(g.BAT_CHIP_X), float(g.BAT_CHIP_Z), CHIP_R)"
      in _tmpl_bat
      and not re.search(r"circle\(d, [^)]*, 1\.1\)", _tmpl_bat),
      "the label can go back under the disc without failing a build")

# AND THE PARTS DECK IS ONE NUMBER ON EVERY RUNG. It was 12/13/14/15 for a
# day; a deck card is a whole Splice, which is a whole attack out of ten
# rounds, so the rungs could not be spaced with it.
_parts = set(_brev["PARTS_AT_SETUP"].values())
# CASE-INSENSITIVE ON THE VERB SINCE 2026-12-01: the sentence was
# split in two and "deal" became "Deal", which is a full stop and not a
# rules change. The number and its sentence are what this reads.
rulenum("bat", r"[Dd]eal (\d+) at random", sorted(_parts)[0],
        "the old Tyrant's Splice deck")
check("...and that deck is the same size on every rung",
      len(_parts) == 1, "%r" % (_brev["PARTS_AT_SETUP"],))
# THERE IS NO GRAFT LIMIT, and the book has to say so: a Rat held at most 3
# Upgrades in the printed game, and the Prototyrant holds everything it is
# given. The borrow table below is the only thing a graft count still gates.
check("rules/bat.html: no limit on grafts, and batrev has no cap for one",
      "There is no limit on grafts" in _RULES["bat"]
      # NO_GRAFT_CAP is the dice cap for a round with no graft revealed,
      # which is a printed rule. What must not exist is a cap on how MANY
      # grafts the Prototyrant may hold.
      and not [k for k in _brev
               if k in ("UPGRADE_CAP", "GRAFT_LIMIT", "MAX_GRAFTS")],
      "%r" % ([k for k in _brev if "CAP" in k or "LIMIT" in k],))
# AND THE CLOCK IS THE EXPERIMENT DECK, not a Splice count. Eight dealt and
# a three-card packet holding the Wake-Up gives six, seven or eight.
rulenum("bat", r"shuffle the 20 Experiments and deal (\d+)",
        _brev["EXPERIMENTS_DEALT"], "the Experiments dealt")
check("rules/bat.html prints the Wake-Up window batrev deals",
      "six, seven or eight" in _RULES["bat"]
      and _brev["WAKEUP_PACKET"] == 3
      and _brev["EXPERIMENTS_DEALT"] == 8,
      "dealt %r, packet %r" % (_brev.get("EXPERIMENTS_DEALT"),
                               _brev.get("WAKEUP_PACKET")))

# The commit-colour dot is the card; the model reads its own copy of the
# order. Nothing compared them until 2026-11-06.
_dots = {"G": "green", "B": "blue", "Y": "yellow"}
check("the Tyrant Attack dots agree in build_bat.py and bat.py",
      [_dots[d] for d in _gbat["ATTACK_DOTS"]] == _bat["ATTACK_COLORS"],
      "%r vs %r" % (_gbat["ATTACK_DOTS"], _bat["ATTACK_COLORS"]))
_want = {"green": 3, "yellow": 3, "blue": 1}
_got = dict((c, _bat["ATTACK_COLORS"].count(c))
            for c in set(_bat["ATTACK_COLORS"]))
check("rules/bat.html: 3 Green, 3 Yellow and 1 Blue Attack dots",
      _got == _want and "3 Green, 3 Yellow and 1 Blue" in _RULES["bat"],
      "%r" % (_got,))

# AND SINCE 2026-12-03 TWO ATTACK CARDS PRINT A COLOUR WORD, so the dot is a
# string in two places and nothing was holding them together. Adaptive Strike
# and Predatory Instinct had stopped doing anything when the Prototyrant
# became the one who fights - hurt() ignores the Rat it is handed under
# SHARED_HP - so each was cut back to naming its own dot. Reorder ATTACK_DOTS
# and both cards lie, in print, with every check above still passing.
#
# THE PREDICATE IS THE CARD'S OWN INDEX, not a tally: a card may name no
# colour at all, but one that names any must name the colour its dot gives.
_dotword = {"G": "Green", "B": "Blue", "Y": "Yellow"}
_lie = []
for _i, _a in enumerate(_gbat["ATTACKS"]):
    _mine = _dotword[_gbat["ATTACK_DOTS"][_i]]
    _named = sorted(w for w in _dotword.values() if w in _a[1])
    if _named and _named != [_mine]:
        _lie.append("%s has a %s dot and prints %r" % (_a[0], _mine, _named))
check("no Tyrant Attack card names a commit colour that is not its own dot",
      not _lie, "; ".join(_lie))
# AND THE THREE CARDS THAT TAKE A DIE SAY HOW, in the words the model can
# actually honour. batrev.exh_pick returns av[-1], which metered where it
# fires takes a die of mean EV 0.733 from a pool of 0.720 - a fair draw,
# which is what "drawn at random" claims. Terrifying Roar printed "The
# player chooses which die" until 2026-12-03, and that reading is worth
# about +0.6 a rung to the player: the CARD moved to the model, so the
# published figures stand, and this stops it drifting back.
#   THE OTHER HALF IS THE DIAL. If ATTACK_DICE_RIDERS ever goes False the
# two cards stop taking anything and the print is a lie, so the predicate
# reads batrev and not only the generator.
_dice_cards = ("Adaptive Strike", "Predatory Instinct", "Terrifying Roar")
_dicebad = [_a[0] for _a in _gbat["ATTACKS"]
            if _a[0] in _dice_cards
            and not ("exhaust 1 die" in _a[1] and "drawn at random" in _a[1])]
if _brev.get("ATTACK_DICE_RIDERS") is not True:
    _dicebad.append("batrev.ATTACK_DICE_RIDERS is %r"
                    % (_brev.get("ATTACK_DICE_RIDERS"),))
if _brev.get("ATTACK_EXH_CHOICE") != "last":
    _dicebad.append("batrev.ATTACK_EXH_CHOICE is %r, so the model lets the "
                    "player choose and the cards do not say so"
                    % (_brev.get("ATTACK_EXH_CHOICE"),))
check("every Tyrant Attack that takes a die prints how, and the dial is on",
      not _dicebad, "; ".join(_dicebad))
# ...AND NO CARD MAY PROMISE THE PLAYER A CHOICE THE MODEL DOES NOT GIVE.
# The word, not the sentence: a reworded choice is the same broken promise.
_chose = [_a[0] for _a in _gbat["ATTACKS"] if "chooses which" in _a[1]]
check("...and none of them offers a choice exh_pick cannot honour",
      not _chose, "%r" % (_chose,))

# AND NO ATTACK CARD MAY NAME A REFERENT THE BATTLE NO LONGER HAS. Four did
# until 2026-12-03 and every one of them read as live text: "the active Rat"
# and "the next Lab Rat clockwise" on two cards that could not retarget
# anything, "the greatest total Upgrade Value" where the wall is one exposed
# graft, and "if the target was not knocked out" on a condition that can
# never fail. THE WORD, not the sentence - a reworded retarget is the same
# phantom rule - and the effect text only, because a flavour line may say
# "Rat" and mean the people at the table.
_gone = ("active Rat", "Lab Rat", "Upgrade", "knocked out")
_ghost = ["%s: %r" % (_a[0], _w) for _a in _gbat["ATTACKS"]
          for _w in _gone if _w in _a[1]]
check("no Tyrant Attack card names a Rat, an Upgrade or a knockout",
      not _ghost, "; ".join(_ghost))

# AND THE SAME HOLDS FOR THE NRJ OVERLAY, which is where this went wrong.
# The check above reads ATTACKS and nothing else, so when base BAT was
# cleaned of Upgrades, holders and knockouts it passed while all eighteen
# NRJ BAT cards went on printing them - six Protocols, six Modifications,
# six Research Notes, describing the retired game for three weeks. It was
# not subtle text either: Cross-Species Compatibility asked for an Upgrade
# held by a SURVIVING Rat, and simulation/audit.py had already caught it
# firing in 0 of 1500 games. Nothing compared the overlay to the design.
#
# A NARROWER WORD LIST THAN _gone ON PURPOSE. "active Rat" and "Lab Rat"
# are retired for an ATTACK card, which cannot retarget anything, but they
# are live here: batrev.py's R21 and R22 both turn on which Rat is active,
# and Bone Plating and Hypermetabolism are written against it. Only the
# three referents the revision really deleted belong in this tuple, and
# flavour text is excluded for the same reason it is excluded above.
# CASE-INSENSITIVE, because the first cut of this was not and a mutation
# walked straight through it: "While held, the holder may not borrow dice"
# was caught on "While held", but the same clause rewritten as a sentence
# of its own - "The holder may not borrow dice." - matched nothing, since
# the tuple spelled it "the holder". A reworded ghost is the same ghost,
# which is the rule the ATTACKS check above states and this one has to
# keep. "held by" is here for Cross-Species Compatibility's own wording.
_nrj_gone = ("upgrade", "knocked out", "while held", "the holder", "held by")
# gr is built 500 lines below, so this reads its own copy.
_gnrj = py_tables("generator/build_nrj.py")
_nrj_eff = ([(_p[0], _p[1]) for _p in _gnrj["PROTOCOLS"]]
            + [(_m[0], _m[2]) for _m in _gnrj["MODS"]]
            + [(_n[0], _n[1] + " " + _n[2]) for _n in _gnrj["NOTES"]])
_nrj_ghost = ["%s: %r" % (_n, _w) for _n, _t in _nrj_eff
              for _w in _nrj_gone if _w in _t.lower()]
check("no NRJ BAT card names an Upgrade, a holder or a knockout",
      not _nrj_ghost, "; ".join(_nrj_ghost))
check("  ...and all 18 of them were read",
      len(_nrj_eff) == 18, "read %d" % len(_nrj_eff))

# AND THE LAB RAT DECK WAS NEVER IN THIS SWEEP AT ALL. The two checks above
# read ATTACKS and the NRJ tables; NOTHING in this file read RATS until
# 2026-12-11, and Mottle's Side B had been printing "recover 1 additional
# die for each Specimen MOTTLE HOLDS" ever since the revision deleted
# per-Rat ownership. No Rat holds a Splice in rules/bat.html - "which side
# holds it" names three states, the carcass, the Prototyrant and the old
# Tyrant, and a Rat is none of them - so the card named nothing a player
# could count. It is the same defect as "the target Rat's Health" on
# Crushing Blow, found the same way, and it outlived that pass by eight
# days because the pass was written against one deck.
#   WORSE THAN DEAD TEXT: batrev.py had quietly re-pointed the card at the
# PROTOTYRANT's Specimen grafts, under a heading called LEGACY OWNERSHIP
# (R11), so the model and the card were playing different games - 1.88
# extra dice an Experiment against a card that handed out none. The card
# prints R11's reading now; see batrev.py R42 for what each candidate
# reading was measured to be worth.
#   THE EFFECT TEXT ONLY and case-insensitive, for the reasons the two
# checks above give. "Rat", "Lab Rat" and "active Rat" are all LIVE here -
# every one of these eight faces is about a Rat - so the test is not a word
# list of names but the one thing a Rat cannot do: hold a part. Both word
# orders, because a reworded ghost is the same ghost, and neither pattern
# may cross a sentence.
_grat = py_tables("generator/build_bat.py")["RATS"]
# FIELDS 4 AND 5 SINCE 2026-12-13, when the HP every face printed came
# off the card and the tuple lost it. The names moved; nothing else did.
_rat_eff = [("%s %s" % (_r[0], _r[4]), _r[5]) for _r in _grat]
_RAT_PART = r"(?:splices?|specimens?|grafts?|upgrades?)"
_RAT_WHO = r"(?:rummage|fidget|whiz|mottle|rats?|it)"
_RAT_HOLD = [re.compile(_RAT_PART + r"[^.]{0,24}?" + _RAT_WHO
                        + r"\s+(?:still\s+)?holds?\b", re.I),
             re.compile(_RAT_WHO + r"\s+(?:still\s+)?holds?\b[^.]{0,24}?"
                        + _RAT_PART, re.I)]
# A Rat DOES hold the Red die and the rules say so, so the patterns above
# are about parts and nothing else. These three are flat words the
# revision deleted outright, exactly as _gone spells them.
_rat_gone = ("upgrade", "knocked out", "'s health")
_rat_ghost = ["%s: %r" % (_n, " ".join(_m.group(0).split()))
              for _n, _t in _rat_eff for _re in _RAT_HOLD
              for _m in _re.finditer(_t)]
_rat_ghost += ["%s: %r" % (_n, _w) for _n, _t in _rat_eff
               for _w in _rat_gone if _w in _t.lower()]
check("no Lab Rat card has a Rat holding a part, an Upgrade or a knockout",
      not _rat_ghost, "; ".join(_rat_ghost))
check("  ...and all 8 faces were read",
      len(_rat_eff) == 8, "read %d" % len(_rat_eff))
_rat_hit = lambda t: any(r.search(t) for r in _RAT_HOLD)
check("  ...and the patterns bite both ways round, and spare the Red die",
      _rat_hit("recover 1 additional die for each Specimen Mottle holds")
      and _rat_hit("Mottle holds a Specimen")
      and _rat_hit("while the Rat still holds an Upgrade")
      and not _rat_hit("Recover 1 additional die this turn for each"
                       " Specimen grafted onto the Prototyrant.")
      and not _rat_hit("may commit the Red die if it holds it")
      and not _rat_hit("If Whiz commits no borrowed die and does not use"
                       " the Red die this Experiment, reduce the"
                       " Experiment's Target by 1."),
      "the hold patterns do not bite what they are for")

# AND A LAB RAT CARD MAY GRANT +1 STR ONLY WHILE A RAT PRINTS AN STR TO
# ADD IT TO. Mottle's Side A is the one card in the set that moves a Rat
# off STR 2, and until 2026-12-11 rules/bat.html named STR exactly once -
# "STR 2 gives a second Strategy roll here too", in the BATTLE, where Lab
# Rat abilities do not apply and the Rats have left the table. So STR 3
# had no printed meaning and the card's first clause was unplayable
# rather than merely weak. batrev.py grants the roll (attempt()'s
# `phases += 1`), so the fix was the book's and no measured figure moved.
#   WHAT THE CHECK ASKS FOR CHANGED ON 2026-12-16, BECAUSE THE TERM IS
# NOT OURS. STR is 20 Strong's own word, defined in 20 Strong's own
# rulebook, which every player of this fan set already owns and which
# this repository deliberately does not reproduce - see README.md on the
# dice and the Chip. A Nobulous book restating it was never the thing
# holding the card up, and bat.html stopped restating it that day.
#   SO THE DEPENDENCY THAT IS REALLY LOCAL IS THE BASELINE, not the
# definition: "+1 STR" needs a printed number to be +1 to, and that
# number is on the Rat's own face - build_bat.py prints "STR n | REC n"
# on every one of the eight. Drop STR from the faces and the grant
# dangles again exactly as it did, with no book to catch it. THAT is
# checked here; the meaning of the word is checked by owning 20 Strong.
# Deleting the faces' STR to satisfy this would fail the pairing below,
# which is the same guard the HP check uses and for the same reason.
_rat_str = [_n for _n, _t in _rat_eff if "STR" in _t]
_str_printed = "'STR %d &nbsp;|&nbsp; REC %d</div>'" in text(
    "generator/build_bat.py")
_str_values = sorted(set(_r[2] for _r in _grat))
check("a Lab Rat grants +1 STR only because every Rat face prints an STR",
      not _rat_str or _str_printed,
      "%r grant STR; no Rat face prints one" % (_rat_str,))
check("  ...and that printed STR is a number, the same one, on all eight",
      _str_values == [2],
      "the Rat faces print STR %r, so +1 STR has no single baseline"
      % (_str_values,))


# AND THE SET SPEAKS ONE WORD FOR A STRATEGY ROLL. Five cards said
# "Strategy phase" - Resource Depletion Study, Reliability Trial, Jury-Rig,
# Open Audition and Standing Order - and NO rulebook has ever contained
# the phrase: bat.html says "Strategy roll" three times, nap.html five,
# aos.html once, and nrj.html called the step "Strategy, twice" and named
# the two throws nothing at all. So a player reading Jury-Rig's "this does
# not use a Strategy phase" had to guess that the phase was the roll, on
# the one card whose entire value is that it is free, and The Steward's
# "take a third Strategy phase" asked for a third of something NRJ's book
# did not have a first of. Fixed on all five cards on 2026-12-12, and in
# nrj.html, which now names its two.
#   THE CHECK IS THE WORD ITSELF, in every family, because a term with no
# definition anywhere is not a near miss - it is a word the game does not
# have. Full-line comments are excluded: build_nap.py quotes the old
# phrase while explaining why a card was rewritten, which is provenance
# and not card text, exactly as the Upgrade checks above read it.
_STRAT_SRC = dict(
    (_g, "\n".join(_l for _l in text("generator/build_%s.py" % _g)
                   .splitlines()
                   if not _l.lstrip().startswith("#")).lower())
    for _g in ("bat", "nap", "aos", "nrj"))
_phase = sorted(_g for _g, _s in _STRAT_SRC.items() if "strategy phase" in _s)
check('no card in the set says "Strategy phase", which no book defines',
      not _phase, "%r still print it" % (_phase,))
_roll = sorted(_g for _g, _s in _STRAT_SRC.items() if "strategy roll" in _s)
_undef = [_g for _g in _roll if "strategy roll" not in _RULES[_g].lower()]
check('  ...and every family whose cards say "Strategy roll" defines it',
      not _undef, "%r print it with no definition in the book" % (_undef,))
check("  ...and nrj.html names the two rolls its own cards count from",
      "nrj" not in _roll or "two Strategy rolls" in _RULES["nrj"],
      "an NRJ card counts Strategy rolls the book does not name")

# AND A CARD ASKS FOR A "BASIC HIT" ONLY WHILE A BOOK HAS ONE. Two BAT
# cards did: Serrated Claws, "+1 damage from each Blue or Green basic hit
# you apply during this attack", and Fidget's Side B, "reroll one of
# Fidget's basic hits". The phrase was in none of the four rulebooks until
# 2026-12-12.
#   NEITHER CARD SAYS IT NOW, 2026-12-16: both read "hit", and the term is
# retired rather than defined. Serrated Claws is a real buff by that - a
# Blue or Green CRIT now earns its +1 as well, which it did not before -
# and the models never counted the hits at all (GRAFT_DAMAGE is a flat 1),
# so no published BAT figure moves and none covers the buff either. It is
# declared as a widened reduction in coverage.FIDELITY. Fine Tuning is
# unchanged in play: a Crit that "counts as a Crit" is a no-op, so the
# card still means the hit the player picks is the non-Crit one.
#   THE FIRST CHECK IS KEPT POINTING THE OLD WAY ON PURPOSE. It is now
# vacuous, and it should be: if the phrase ever comes back it has to come
# back with a definition, and a check that only ever passed because the
# words went is a check that stops asking the question the day they
# return. The SECOND one could not be left that way - see below.

#   FINE TUNING IS THE CARD THAT COULD NOT BE PLAYED WITHOUT IT, and not
# for the term alone. It turns one of Fidget's basic hits into a Crit, so
# the whole card is the difference between the two - and the lab, alone in
# the set, never said what either was worth. The battle prices them
# ("every hit is 1 damage and every Crit is 2"), aos.html says "a hit is 1
# success, a Crit is 2" and nrj.html the same; the lab said only "Hits and
# Crits count toward the Target", so the card paid in a currency with no
# printed rate. Both halves are checked, because defining the term without
# pricing the faces would leave it exactly as dead. (Until 2026-12-13 the
# card REROLLED the hit and kept the original on a miss, which needed the
# same clause for the same reason and was worth a sixth as much.)
_basic = sorted(_g for _g, _s in _STRAT_SRC.items() if "basic hit" in _s)
_basic_undef = [_g for _g in _basic if "basic hit" not in _RULES[_g].lower()]
check('a card asks for a "basic hit" only where the book defines one',
      not _basic_undef, "%r print it undefined" % (_basic_undef,))
# THE PRICING GUARD WAS HUNG ON THE WORD, AND THE WORD HAS GONE. It read
# `"basic hit" not in _STRAT_SRC["bat"] or ...`, so retiring the phrase on
# 2026-12-16 would have satisfied it vacuously and quietly taken the lab's
# "a hit is 1 success and a Crit is 2" out of anybody's care - while Fine
# Tuning still pays in exactly that difference and is worth nothing
# without it. The trigger is the CARD'S PAYOUT now, not its vocabulary,
# which is the thing that was actually load-bearing all along.
check("  ...and the BAT lab prices a hit and a Crit, which is Fine Tuning's"
      " whole value",
      "counts as a Crit" not in _STRAT_SRC["bat"]
      or ("count toward the Target: a hit is 1 success and a Crit is 2"
          in _RULES["bat"]),
      "a hit becomes a Crit the lab does not price")


# AND FINE TUNING'S PAYOUT HAS TWO OWNERS, pinned the way Successful
# Integration's is further down this file and for the same reason: the
# card and batrev.py said different things about Specimen Adaptation for
# ten days, and nothing compared them. Side B was strengthened on
# 2026-12-13 from a reroll worth 1/6 of a success to a CERTAIN Crit,
# because measured against Side A as printed it was worth a seventh as
# much - 0.03 an Experiment against 0.18 - and the Prototyrant's face is
# read off the Rats' A/B composition, so a side nobody picks costs that
# choice. The reroll survives as the dial it was measured through, which
# is why this check cannot be satisfied by deleting the question.
_ft = dict(_rat_eff).get("Fidget Fine Tuning", "")
check("Fine Tuning pays what it prints, and batrev agrees",
      "counts as a Crit" in _ft and "reroll" not in _ft.lower()
      and _brev["FINE_TUNING"] == "crit"
      and 'if FINE_TUNING == "crit":' in _satr
      and "max(0, roll(basics[0].color" in _satr,
      "the card and batrev disagree about what a basic hit becomes")

# AND NO LAB RAT PRINTS A STAT THE BOOK DENIES IT HAS. Every face printed
# "HP 1 | STR 2 | REC 2" or HP 2 until 2026-12-13 and nothing in the game
# read it: rules/bat.html says so in as many words in the Wake-Up step -
# "there is no Health per Rat, and no Rat is ever knocked out" - and it
# cannot be read even in principle, because damage only lands in the
# battle and the battle is the phase with no active Rat at all.
#   THE CHECK IS A PAIRING, not a ban, because the denial is what makes
# the absence right. If someone ever gives the Rats Health back, the
# sentence has to go in the same change or this fails.
# THE TUPLE SHAPE IS PART OF IT: a re-added HP would go back in front of
# STR, where a bare "HP" search in the effect text would never see it.
_rat_hp = [_n for _n, _t in _rat_eff if "HP" in _t]
_rat_shape = all(len(_r) == 6 and isinstance(_r[2], int)
                 and isinstance(_r[3], int) and isinstance(_r[4], str)
                 for _r in _grat)
check("no Lab Rat card prints an HP, and the book says why",
      not _rat_hp and _rat_shape
      and "'STR %d &nbsp;|&nbsp; REC %d</div>'" in text(
          "generator/build_bat.py")
      and "HP %d" not in text("generator/build_bat.py")
      and "there is no Health per Rat" in _RULES["bat"]
      and "no Rat is ever knocked out" in _RULES["bat"],
      "a Rat prints HP (%r, shape %s) or bat.html stopped denying it"
      % (_rat_hp, _rat_shape))
# ...AND THE RETIRED TRACK IS STILL BEHIND ITS DIAL. batrev keeps RAT_HP
# for SHARED_HP = False, which is the per-Rat game and every figure
# measured before 2026-11-19. A predicate a NAME cannot satisfy: the
# assignment AND both arms of the branch that reads it.
check("  ...and batrev keeps the per-Rat track as a dial, not as play",
      _brev["SHARED_HP"] is True
      and "self.hp = RAT_HP[i]" in _satr
      and "rat.hp -= n" in _satr
      and "if rat.hp <= 0 and not rat.down:" in _satr,
      "the retired per-Rat Health track lost its dial")
# ...AND THIS DOES NOT SPREAD. The other three character cards print all
# three stats and all three are LIVE on each of them, so a pass that
# "tidied" HP off one of those would be deleting a rule. Spelled per file
# because that is the thing being asserted.
_char_hp = [_f for _f in ("generator/build_nap.py", "generator/build_aos.py")
            if "HP 2 &nbsp;|&nbsp; STR 2 &nbsp;|&nbsp; REC 3" not in text(_f)]
check("  ...and the set's other character cards still print all three",
      not _char_hp
      and "HP %d &nbsp;|&nbsp; STR %d &nbsp;|&nbsp; "
          in text("generator/build_nrj.py"),
      "%r stopped printing a live statline" % (_char_hp,))

# AND THE RECOVERY STEP SAYS WHOSE DICE IT TAKES. Step 9 read "Recover
# dice equal to the active Rat's REC" and stopped there, which gives the
# NUMBER an owner and the DICE none. Six cards ride on that step without
# naming one either - Rapid Metabolism, Neural Overclock, Echo Bat,
# Regenerator Newt and both Mottle sides all say "recover N additional
# dice this turn" - so the one sentence that could settle it was the one
# sentence that did not. Everywhere else in the set an owner IS named when
# it is not the default: Whiz B says "one of Whiz's exhausted dice",
# Independent Funding says "the lender recovers 1 die", Bone Plating says
# "the active Rat recovers 1 less".
#   batrev.py has always drawn from the ACTIVE RAT'S OWN, and that is what
# the book says now. MEASURED BEFORE IT WAS WRITTEN, because a wording fix
# that moves the ladder is not a wording fix: over 2000 games a rung
# recovery asks for 1.76 dice a lab turn, the active Rat can pay 1.72 of
# them and any Rat could have paid 1.75 - a gap of 0.03 dice a turn, and
# the strict reading falls short on 3.1% of turns. The active Rat has just
# committed, so it nearly always has more exhausted dice than its REC.
_rec_said = ("Recover dice equal to the active Rat's REC, from its own"
             " exhausted dice" in _RULES["bat"])
check("the lab's recovery step says whose dice it takes",
      _rec_said, "rules/bat.html leaves step 9's owner unsaid")
check("  ...and batrev draws from that Rat and no other",
      not _rec_said
      or ("ex = self.exhausted(rat)" in _satr
          and 'return [d for d in rat.dice if d.zone == "exhausted"]'
          in _satr),
      "the book names an owner batrev does not restrict to")

# AND THE BOOK AGREES WITH ITSELF ABOUT THE RED DIE. The lab sequence said
# "Exhaust the committed personal dice AND THE RED DIE" while the Red die
# section four screens later says "in the lab, after Red is used it is set
# aside RATHER THAN EXHAUSTED" - a flat contradiction inside one book,
# found while reading the step below it. Nothing had to be decided: the
# Red die section, batrev.py and Red Means Go's reward ("rather than
# setting it aside") already agreed, and only the sequence disagreed.
#   IT MATTERS BECAUSE RED IS COMMUNAL. It belongs to no workbench, so an
# EXHAUSTED Red is in no Rat's exhausted dice and the step above would
# never bring it back - one use and gone for the lab. Set aside, it
# returns at the next Experiment to a non-active Rat. The two readings are
# a whole die apart every turn, which is why this one is pinned in both
# directions and in both places.
#   A CHECK FOR THIS ALREADY EXISTED AND COULD NOT SEE IT. 2000 lines
# below, "rules/bat.html sets Red aside in the lab and exhausts it in the
# battle" asserts the Red die SECTION, word for word, and passed every day
# the sequence contradicted it - because a check that reads one passage
# cannot see a second passage denying it. That is the gap this pair
# closes, and the reason it is a new check rather than another clause on
# that one: the two passages have to be read against EACH OTHER.
_red_aside = "set aside rather than exhausted" in _RULES["bat"]
check("the lab sets the Red die aside, in the sequence and in its own section",
      _red_aside
      and "set Red aside" in _RULES["bat"]
      and "and the Red die (if applicable)" not in _RULES["bat"],
      "the sequence and the Red die section disagree about Red")
_rec_body = (_satr.split("ex = self.exhausted(rat)")[1].split("def ")[0]
             if "ex = self.exhausted(rat)" in _satr else "")
check("  ...and recover() is what brings it back, as the book says",
      _red_aside and _rec_body.count("self.red_aside = False") == 1,
      "recover() no longer clears the lab's Red set-aside")

# AND THE SAME WORDS NOWHERE ELSE IN THE FILE, outside its comments. The
# table check above reads PROTOCOLS, MODS and NOTES, and the Modifications'
# ownership rule is not in any of them - it is the shared FOOTER literal in
# the render call, which said "Either a Rat or the Tyrant may hold this
# card" on all six until 2026-12-11. The table check passed on all 18 cards
# while six of them printed the retired rule under the flavour line, which
# is the ATTACKS check's own blind spot reproduced one level down. This one
# cannot be escaped by moving a string: it reads every line that is not a
# full-line comment, so the provenance notes above may quote the dead words
# and a CARD may not.
# TWO ASSET NAMES ARE EXEMPT AND ONLY TWO, by name. The Splice deck's
# files are still called CardBack_BAT_Upgrade and BAT_Upgrades: the deck
# PRINTS "Splice" and the check 2000 lines below pins exactly that pairing,
# because renaming the images would rename their content-hashed URLs and
# break every mod save built against them. A filename is not card text.
# Spelled out rather than loosened to "ignore quoted identifiers", so a
# third one has to be added here deliberately.
_nrj_src = "\n".join(l for l in text("generator/build_nrj.py").splitlines()
                     if not l.lstrip().startswith("#")).lower()
for _asset in ("cardback_bat_upgrade", "bat_upgrades"):
    _nrj_src = _nrj_src.replace(_asset, "")
_nrj_loose = [_w for _w in _nrj_gone if _w in _nrj_src]
check("  ...and no retired word survives anywhere else in build_nrj.py",
      not _nrj_loose, "%r" % (_nrj_loose,))

# AND THE WORD JON RETIRED ON 2026-11-23 WAS NEVER ON ANY BAN LIST AT ALL.
# "A card in the old Tyrant's carcass is a Splice, and it is a graft once
# the Prototyrant takes it" - build_bat.py records the call, bat.html was
# swept that day, and TEN uses of 'part' sat in NRJ's BAT cards until
# 2026-12-13: six Modifications saying "while this is the exposed part",
# Redundant Organs saying it twice, two Protocols naming the two reveals,
# Questionable Procurement naming a "parts deck" the set does not have,
# and Acceptable Losses picking a "revealed part". Every one of them is
# text a player resolves. _nrj_gone above lists four retired referents
# and this was the fifth, so the sweep of 2026-12-11 walked past them.
#   EFFECT TEXT ONLY, and that is the whole reason this is a check of its
# own rather than a sixth entry in _nrj_gone: _nrj_loose reads every
# non-comment line in the file, and three FLAVOUR lines use the ordinary
# English word - Performance Trial's "the parts involving caution",
# Titanium-Toothed Mole's "part of Accounting", and The Understudy's "The
# part was always available", which is a theatre pun and not even a BAT
# card. A ban that caught those would be renamed out of the language.
#   BOTH FAMILIES, because the 2026-11-23 pass was written against one
# file and this is the second time that shape of miss has cost something
# here: see the Lab Rat note above, where Mottle outlived a one-deck pass
# by eight days.
_PART = re.compile(r"\bparts?\b", re.I)
_eff_all = ([(_e[0], _e[2]) for _e in _gbat["EXPERIMENTS"]]
            + [(_u[0], _u[3]) for _u in _gbat["UPGRADES"]]
            + [(_s[0], _s[2]) for _s in _gbat["SPECIMENS"]]
            + [(_a[0], _a[1]) for _a in _gbat["ATTACKS"]]
            + [(_p[0], _p[2]) for _p in _gbat["PROTO"]]
            + _rat_eff + _nrj_eff)
_part_ghost = sorted("%s: %r" % (_n, _PART.search(_t).group(0))
                     for _n, _t in _eff_all if _PART.search(_t))
check("no card's effect text says 'part', the word retired 2026-11-23",
      not _part_ghost, "; ".join(_part_ghost))
check("  ...and that read every effect in both BAT families",
      len(_eff_all) == 20 + 16 + 8 + 7 + 4 + 8 + 18,
      "read %d" % len(_eff_all))
# ...AND THE THREE FLAVOUR LINES ARE STILL THERE, so the check above is
# known to be narrow rather than merely passing. Delete one of these and
# the exemption it pays for stops being paid for.
check("  ...and the ordinary English word survives in flavour, as it must",
      "the parts involving caution" in text("generator/build_bat.py")
      and "part of Accounting" in text("generator/build_bat.py")
      and "The part was always available" in text("generator/build_nrj.py"),
      "a flavour line this check is scoped around has gone")

# AND WHILE _eff_all IS BUILT, THE OTHER RETIRED REFERENTS GO THROUGH IT
# TOO. _gone above reads ATTACKS and _rat_gone reads RATS; EXPERIMENTS,
# UPGRADES, SPECIMENS and PROTO were read by neither, which is four decks
# and 48 effects that no retired-word check has ever covered. Sweeping
# them found exactly one survivor, and it is one this repository already
# knows about by name.
#   THERE IS NO EXEMPTION ANY MORE, and the one there was lasted a single
# day. Piercing Horn printed "bypass one Defense Upgrade", and
# rules/bat.html's note of 2026-12-03 said why that was NOT a word swap:
# the three stale strings needed a battle decision, and Crushing Blow and
# Predatory Instinct got theirs that day while this one did not. IT GOT
# ITS DECISION THAT EVENING - the attack side has no absorber at all, the
# three shared a referent and not a DIRECTION, so the clause went and the
# flat +2 stayed. The sweep below therefore runs with no name in it, which
# is the shape it should have had all along: an exemption keyed to a NAME
# is the thing AGENTS.md warns about, and it was only tolerable while it
# was asserted from both ends.
_EFF_GONE = ("upgrade", "knocked out", "the holder", "held by",
             "while held")
_eff_ghost = sorted("%s: %r" % (_n, _w) for _n, _t in _eff_all
                    for _w in _EFF_GONE if _w in _t.lower())
check("no card's effect text names a referent the revision deleted",
      not _eff_ghost, "; ".join(_eff_ghost))
# AND THE DECISION IS PINNED ACROSS ITS THREE OWNERS, read through the
# same table the sweep reads rather than through the file, so a card
# renamed out of RATS/UPGRADES cannot satisfy it. The +2 is in BOTH damage
# tables because the card acts from both sides, and both are the numbers
# the great third was measured through: pricing them to 0 costs
# -6.2 / -7.4 / -3.6 / -3.5.
_horn = [_t for _n, _t in _eff_all if _n == "Piercing Horn"]
check("  ...and Piercing Horn's bypass is decided, not exempted",
      len(_horn) == 1 and _horn[0] == "Add +2 damage to this attack."
      and "THERE IS NOTHING TO BYPASS" in text("rules/bat.html")
      and "PIERCING HORN CAME OFF THIS LIST" in text("simulation/coverage.py")
      and "Piercing Horn's Defense bypass is folded"
          not in text("simulation/coverage.py")
      and _brev["GRAFT_DAMAGE"]["Piercing Horn"] == 2
      and _brev["SPLICE_DAMAGE"]["Piercing Horn"] == 2,
      "Piercing Horn, its note and its price did not move together")

# WHAT A RETAINED SPLICE CAN DO, PINNED FROM BOTH ENDS (R48, 2026-12-13).
# The book promised that a surviving Splice applies its effect, and sixteen
# of the twenty-four cannot fire in the old Tyrant's hands: they are
# written for the side that holds dice, a Health track and a recovery step.
# The six Defense cards were the ones needing a RULING rather than a shrug,
# because a surviving Splice stays exposed and is attacked again, so
# "reduce incoming damage" had a live reading worth -1.2/-3.3/+0.1/-0.4 on
# the mild trigger and -9.7/-15.0/-4.2/-3.8 on the hard one. The book
# denies it; this holds the denial against the model that assumes it.
#   THE NAMES COME FROM THE GENERATOR AND THE NUMBERS FROM batrev, so
# neither file can drift alone, and no card is listed here by hand.
_bdmg, _bsoak = _brev["GRAFT_DAMAGE"], _brev["GRAFT_SOAK"]
_bspl = _brev["SPLICE_DAMAGE"]
_sp_names = [_u[0] for _u in _gbat["UPGRADES"]] + [_s[0] for _s in
                                                   _gbat["SPECIMENS"]]
_sp_text = dict([(_u[0], _u[3]) for _u in _gbat["UPGRADES"]]
                + [(_s[0], _s[2]) for _s in _gbat["SPECIMENS"]])
_wall_live = [_n for _n in _sp_names if _n in _bspl]
_def_names = [_u[0] for _u in _gbat["UPGRADES"] if "Defense" in _u[1]]
_def_names += [_s[0] for _s in _gbat["SPECIMENS"] if "Defense" in _s[1]]
check("no Defense card can soak for the old Tyrant, and the book says so",
      len(_def_names) == 6
      and not [_n for _n in _def_names if _n in _bspl]
      # the assignment form only: R47 and R48 both name these tables in
      # prose to say they do not exist, which a bare substring would read
      # as the table itself.
      and "SPLICE_SOAK = " not in _satr and "WALL_SOAK = " not in _satr
      and "damage reduction never defends it" in _RULES["bat"]
      # "if it can act on you" until 2026-12-16; Jon's "if applicable"
      # says the same thing about a retained Splice's effect, and the
      # denial this check is really holding - that no DEFENCE card is in
      # SPLICE_DAMAGE - is asserted from the generator and batrev above.
      and "if applicable" in _RULES["bat"],

      "a Defense card soaks on the wall, or the book stopped denying it")
# AND ONLY DAMAGE ADDERS REACH THE RATS, which is the general form of it:
# SPLICE_DAMAGE is the whole of what a retained Splice does, and every name
# in it that is a Splice or Specimen is one that prints added damage.
check("  ...and the five that DO act on the Rats are the damage adders",
      sorted(_wall_live) == ["Piercing Horn", "Reinforced Jaw",
                             "Serrated Claws", "Titanium-Toothed Mole",
                             "Voltaic Mantis"]
      and all("damage" in _sp_text[_n] for _n in _wall_live),
      "SPLICE_DAMAGE stopped being the damage adders and nothing else")
# AND COVERAGE COUNTS THE MODEL OF RECORD, NOT THE RETIRED ONE. Both BAT
# part claims counted non-zero tuples in bat.py until 2026-12-13 and read
# 16 of 16 and 8 of 8 while batrev implements five and three. The numbers
# are recomputed here from batrev's own tables against the generator's own
# names, so a claim edited to agree with itself still fails.
_cov = text("simulation/coverage.py")
_bcol = _brev["GRAFT_SOAK_COLORS"]
_cov_up = len([_u[0] for _u in _gbat["UPGRADES"]
               if _u[0] in _bdmg or _u[0] in _bsoak or _u[0] in _bcol])
_cov_sp = len([_s[0] for _s in _gbat["SPECIMENS"]
               if _s[0] in _bdmg or _s[0] in _bsoak or _s[0] in _bcol])
check("coverage counts BAT's parts in the model of record, not the retired one",
      (_cov_up, _cov_sp) == (7, 4)
      and 'Claim("BAT", "Splices", 7,' in _cov
      and 'Claim("BAT", "Specimens", 4,' in _cov
      and "splice_faces(bat.UPGRADE_NAMES)" in _cov
      and "splice_faces(bat.SPECIMEN_NAMES)" in _cov
      and "bat.UPGRADE_EFFECTS if t != bat.NO_EFFECT" not in _cov
      and "bat.SPECIMEN_EFFECTS if t != bat.NO_EFFECT" not in _cov
      # AND splice_faces STILL ASSERTS THE THREE CALL SITES. Gutting one
      # of its reads() to True was the single mutation of 2026-12-13 that
      # neither gate caught: the claim would then count dict keys alone,
      # which is the shape the repoint was FOR. Each string has to be in
      # both files - batrev because it must still do the read, coverage
      # because it must still require it.
      and all(_r in _cov and _r in _satr for _r in (
          "dmg += graft_damage(graft.name)",
          "hits = max(0, hits - graft_soak(graft.name))",
          "hits += splice_damage(splice.name)",
          "hits = max(0, hits - color_soak(graft.name, rolled))")),
      "a BAT part claim drifted from batrev's tables, or went back to bat.py")

# THE COLOUR-KEYED DEFENCE CARDS SOAK THE COLOURS THEY PRINT (R50,
# 2026-12-13). Three of the six Defense cards reduce damage PER DIE of a
# named colour, which no flat GRAFT_SOAK entry can hold, so they have a
# table of their own. The colours are read back OUT OF THE CARD TEXT here
# rather than listed, because the wrinkle is real: Chromatic Plating names
# THREE colours and means two - "Yellow dice are unaffected" is a
# clarification, and a check that scraped colour words would have put
# yellow in the table and been wrong in the same direction as the card.
_bcol_aff = dict(
    (_n, set(_c for _sent in _sp_text[_n].split(".")
             if "unaffected" not in _sent.lower()
             for _c in ("purple", "blue", "green", "yellow")
             if _c in _sent.lower()))
    for _n in _bcol)
_col_bad = []
for _n in sorted(_bcol):
    _spec = _bcol[_n]
    if isinstance(_spec, int):
        if _spec != 2 or "two colors of your choice" not in _sp_text[_n].lower():
            _col_bad.append("%s: %r vs %r" % (_n, _spec, _sp_text[_n]))
    elif set(_spec) != _bcol_aff[_n]:
        _col_bad.append("%s: table %s vs text %s"
                        % (_n, sorted(_spec), sorted(_bcol_aff[_n])))
check("each colour-keyed Defence card soaks the colours its own card names",
      len(_bcol) == 3
      and sorted(_bcol) == ["Chromatic Plating", "Prismatic Tortoise",
                            "Reactive Shell"]
      and all(_n in _def_names for _n in _bcol)
      and not _col_bad,
      "; ".join(_col_bad) or "the colour table is not the three Defense cards")
# AND NO CARD IS COUNTED TWICE. A flat entry and a colour entry would both
# fire at the defence, which is the one way this table can silently double
# a card's soak.
check("  ...and none of them also holds a flat damage or soak entry",
      not [_n for _n in _bcol
           if _n in _bdmg or _n in _bsoak or _n in _bspl],
      "a colour-keyed card is in a flat table as well")
# THE DRAW THOSE CARDS READ (R49). bat.html prints "at random, without
# looking", and batrev took the first `draws` of TYRANT_BAG in bag order
# until 2026-12-13 - purple first, every time, and since no wall part has a
# Value above 5 the yellow die was never rolled in any figure this project
# published. A colour-keyed soak measured against that draw measures the
# bug: Reactive Shell soaked 1.69 a time under it and 1.12 under the
# printed rule, against Chromatic Plating's 0.88 and 1.03, though the two
# cards name colour pairs of identical strength (5/6+2/6 and 4/6+3/6).
# Without replacement, because the book caps the draw at the bag's own six.
check("the Tyrant draws its dice the way the book says it does",
      _brev["BAG_DRAW"] == "random"
      # TWO WORDS, NOT ONE PUNCTUATED PHRASE, since 2026-12-16: the book
      # reads "at random (without looking)" where it read "at random,
      # without looking", and a comma that became a bracket is not a
      # drifted rule. Both halves are still required, because "at random"
      # alone would pass a book that let the Tyrant choose its dice.
      and "at random" in _RULES["bat"]
      and "without looking" in _RULES["bat"]

      and 'self.rng.sample(self.bag, draws) if BAG_DRAW == "random"' in _satr
      and "self.bag[:draws]" in _satr          # the dial still restores it
      # the Values come from the GENERATOR for Splices and from the card
      # tables for the other two kinds; batrev imports both from bat.py.
      and max([_u[2] for _u in _gbat["UPGRADES"]]
              + [_bat["SPECIMEN_VALUE"]]
              + _brev["MOD_VALUES"]) < len(_brev["TYRANT_BAG"]),
      "BAG_DRAW drifted from the printed draw, or a part outgrew the bag")

# AND WHICH SIX DICE THOSE ARE, which a note in rules/bat.html claimed for
# one day the book never said. IT SAYS IT IN SETUP STEP 3 and always has:
# "give 2 Purple, 2 Blue, 1 Green and 1 Yellow to the old Tyrant", carved
# out of the Rats' combined pool. TYRANT_BAG is that multiset exactly.
#   The false claim survived a day of searching because every search was
# for the word "bag": the retaliation step USES the term and step 3 BUILT
# the thing without naming it, so the only line that holds the data
# matched nothing. Step 3 says "as its bag" now, and this check compares
# the sentence with the list rather than trusting either.
#   Parsed, not matched as a string, so wrapping a number in <b> or
# reordering the colours is a formatting change and not a failure - but a
# changed COUNT is a failure on both sides at once.
#   Mutation-tested 2026-12-14: nine of nine mutations to the DATA caught -
# a colour swapped, a die added or dropped on either side, the sentence
# reworded, the term unnamed, the cap gone, the carve loop renamed. Two
# mutations to THIS CHECK's own source were not caught, and deliberately
# have no clause against them. Yesterday's equivalent miss got a clause
# that pins call-site strings, because the gutted code was in coverage.py
# and this is a DIFFERENT FILE reading it. Nothing here can do that for
# itself: a hand that empties the comparison empties the clause guarding
# it in the same edit. The cross-file pin is worth writing; the self-pin
# is a comment that looks like a check.
# THE LEAD-IN AND THE TERM BOTH MOVED ON 2026-12-16 and the DATA did not:
# step 3 reads "From the set of available dice, give 2 Purple, 2 Blue, 1
# Green and 1 Yellow to the old Tyrant (these are its attack dice)", and
# the word "bag" is now in this book only inside an HTML comment. So the
# parse follows the sentence and the term follows the book - but the
# SOURCE of the carve is a real change and is pinned separately below,
# because "available dice" is a smaller set than the combined pool step 3
# used to carve from, and batrev still takes the combined one. Re-pointing
# the regex alone would have turned a rule disagreement into a PASS, which
# is the one thing this file must not do.
_bag_sent = re.search(r"From the set of available dice[^.]*\.", _RULES["bat"])

_bag_book = []
for _n, _c in re.findall(r"(\d+)\s+(Purple|Blue|Green|Yellow)",
                         _bag_sent.group(0) if _bag_sent else ""):
    _bag_book += [_c.lower()] * int(_n)
check("the book says which six dice are in that bag, and the model holds them",
      _bag_sent is not None
      and len(_bag_book) == len(_brev["TYRANT_BAG"])
      and sorted(_bag_book) == sorted(_brev["TYRANT_BAG"])
      # the term is defined where it is first filled, not only where used
      and "these are its attack dice" in _RULES["bat"]

      and "never more than its six" in _RULES["bat"]
      # and the model carves them out of the Rats' dice, as step 3 says
      and "for want in TYRANT_BAG:" in _satr,
      "book %s vs TYRANT_BAG %s"
      % (sorted(_bag_book), sorted(_brev["TYRANT_BAG"])))

# AND WHERE THE CARVE TAKES THEM FROM, which is the half of step 3 that
# REALLY changed on 2026-12-16 and the reason the regex above was moved
# rather than deleted. The step read "From this combined pool" - the Rats'
# dice available and exhausted alike - and now reads "From the set of
# available dice", a strictly smaller set, with the shortfall taken from
# the exhausted pile first and the banished set only "if necessary".
# batrev's carve still accepts any die whose zone is not "banished", so it
# takes an exhausted die ahead of nothing and never looks at the order the
# book now prints.
#   batrev MOVED TO THE BOOK on 2026-12-16, measured first: BAG_SOURCE
# ships "available" and costs about 1.1 points on the great third
# (-2.3 / -1.4 / +1.3 / -1.8 at 9,000 games a rung, the sign flipping at
# Hard, so this is the weaker of the two R55 measurements). "any" restores
# the combined-pool carve every earlier BAT figure was measured through.
#   THE ZONE ORDER IS THE RULE, so it is read off the source and not
# trusted to a dial name: available first, exhausted second, and the
# banished set only through BAG_SHORTAGE below.
check("  ...and batrev carves them from the dice the book names",
      'BAG_SOURCE = "available"' in _satr
      and '("available", "exhausted") if BAG_SOURCE == "available"' in _satr
      # the dial that restores the old carve is still there to restore it
      and 'd.zone != "banished"' in _satr,
      "batrev no longer carves the bag out of the available dice the book "
      "names, or the dial that restores the combined pool has gone")



# AND THE SHORTAGE PROCEDURE, step 3's second sentence (R51). If borrowing
# banished more of a colour than the bag asks for, the book makes the
# shortfall up with dice OF THAT COLOUR out of the banished set, so the
# bag's colour mix survives whatever the Rats did to the pool - which is
# what the three colour-keyed Defence cards read off it. batrev took the
# best remaining colour by EV, of any colour, until 2026-12-14: a bag of
# the wrong COLOURS, not merely the wrong dice.
#   MEASURED AND IT NEVER FIRED: over 3,600 battles under the old path the
# bag came out with the wrong colours in 0.00 of them, because borrowing
# does not banish three of one colour often enough to matter. So this
# changed no figure and is in for correctness, not for the ladder. The
# check is the point - the branch is too rare to be caught by playing.
check("a colour the bag is short of is made up in that colour",
      _brev["BAG_SHORTAGE"] == "printed"
      # WHEN, not only WHAT TO DO. Pinning the remedy alone left the
      # trigger free: "If a color is short - borrowing banished too many
      # of them" could be inverted to "plentiful ... banished none" with
      # this check still green, which was a real miss on 2026-12-14. The
      # cause is named here; the lead-in itself is not, so rewording "is
      # short" stays a formatting change.
      # REWORDED AND REORDERED 2026-12-16. The trigger was "If a color is
      # short - borrowing banished too many of them" and is now "If a
      # color is unavailable"; the remedy gained a FIRST step, the
      # exhausted pile, with the banished set demoted to "if necessary".
      and "If a color is unavailable" in _RULES["bat"]
      and "from the exhausted pile" in _RULES["bat"]
      and "from the set of banished dice" in _RULES["bat"]
      and "remove all other banished dice from the game" in _RULES["bat"]
      # THE ORDER IS THE RULE, and a substring pair cannot see an order:
      # both halves would still be present in a book that reached for the
      # banished set first. Read as positions in the one sentence that
      # prints them, so swapping them fails here.
      and (_RULES["bat"].index("from the exhausted pile")
           < _RULES["bat"].index("from the set of banished dice"))

      and 'if d.color == want and d.zone == "banished"' in _satr
      and 'BAG_SHORTAGE == "printed"' in _satr
      # the dial still restores the figures published before the fix
      and "max(left, key=lambda d: EV[d.color])" in _satr
      # and "removed from the game" holds: recovery reads the exhausted
      # pool only, so no banished die can come back during the battle
      and '[d for d in self.all_dice() if d.zone == "exhausted"]' in _satr,
      "BAG_SHORTAGE drifted from step 3, or a banished die can return")

# AND THE BOOK STILL GAVE A RAT THE MODIFICATIONS TO HOLD. The footer came
# off all six cards on 2026-12-11 and _nrj_loose above is what keeps it
# off - but rules/nrj.html's Tier II table went on saying "Either a Rat or
# the Tyrant may hold them" until 2026-12-13, which is the SAME blind spot
# one file over: the sweep read build_nrj.py and not the book describing
# those cards. Both sides are read here now.
check("the NRJ book does not hand a Rat a Modification either",
      "may hold them" not in _RULES["nrj"]
      and "Either a Rat or the Tyrant" not in _RULES["nrj"]
      # the positive anchor, so deleting the Tier II row cannot satisfy
      # this. It said "ordinary Splices from the Splice deck" until
      # 2026-12-14, when "Splice deck" came out of both books: it named
      # BAT's sixteen here and the battle's face-down pile there.
      and "16 ordinary Splices" in _RULES["nrj"],
      "rules/nrj.html still gives the Modifications a holder")

# AND "SPLICE DECK" NAMED TWO DIFFERENT DECKS, one in each book, and was
# defined in neither. 2026-12-14.
#   bat.html's battle round drew "the top Splice from the Tyrant's Splice
# deck" - the face-down pile Wake-Up builds, which that step already names
# "a face-down deck of Tyrant Splices" two sections earlier. nrj.html's
# Tier II removed "6 ordinary Splices from the Splice deck" - BAT's pool of
# SIXTEEN, before the Carcass deck is dealt from it, which is a different
# set of cards at a different moment. A player reading both books had one
# undefined term for two things; a player reading one had a term the book
# never introduced.
#   Both now use the name their own book defines, so this check pins the
# bare term out and the two definitions in. It does NOT try to verify that
# every deck a rulebook mentions is defined somewhere - that wants a parse
# of the prose and would fail on every reasonable rewording. The specific
# pair is what went wrong and the specific pair is what is held.
_splice_deck = [_g for _g in ("bat", "nap", "aos", "nrj")
                if "Splice deck" in _RULES[_g]]
check("no rulebook says \"Splice deck\", which named two decks and defined none",
      not _splice_deck
      # the battle draws from the deck Wake-Up builds, by that name
      and "form a face-down deck of Tyrant Splices" in _RULES["bat"]
      and "from the Tyrant Splices deck" in _RULES["bat"]
      # and Tier II takes its six out of the sixteen, not out of a deck
      and "16 ordinary Splices" in _RULES["nrj"]
      and "in with the 16" in _RULES["bat"]
      and "ordinary Splices" in _RULES["bat"]
      # which is what the model does: six dropped from a 16-wide pool
      # BEFORE the carcass is sampled from it
      and _brev["MODS_DISPLACE"] == 6
      and "ords = list(range(16))" in _satr
      and "drop = self.rng.sample(ords, min(MODS_DISPLACE, len(ords)))" in _satr
      # and the REDUCED list is what the carcass is sampled from. Pinning
      # the drop alone left it computable and ignorable: swapping `ords`
      # for range(16) one line down puts all sixteen back in the pool with
      # the Modifications added on top, and every clause above still held.
      # A real miss on 2026-12-14, from a mutation written to replace a
      # no-op one.
      and 'pool = ([("u", i) for i in ords]' in _satr,
      "; ".join(_splice_deck) or "a book stopped naming the deck it draws from")

# SUCCESSFUL INTEGRATION'S CLAIM CONDITION HAS TWO OWNERS, and the whole
# of R35b is what happens when nobody compares them: the card said one
# thing and batrev.py modelled another for three weeks with every check
# green. The card asks for a completed Experiment that GRAFTS a Specimen -
# the thing it is named after - and SI_CONDITION selects that reading by
# name. Changed 2026-12-11, because the old wording ("Claim WHEN the
# Prototyrant has a Specimen grafted") was a board state true in 92% of
# games: not a condition, and the only one of the six that did not name an
# event.
#   The old reading survives as a DIAL, so this check cannot be satisfied
# by deleting the question - the figures published before that day were
# measured through it, and "two_grafts" is pinned too so the candidate set
# itself cannot quietly shrink to one.
_si_cond = dict((_n[0], _n[1]) for _n in _gnrj["NOTES"]).get(
    "Successful Integration", "")
check("Successful Integration asks the card's own name, and batrev agrees",
      "Claim after a Rat completes an Experiment and grafts a Specimen."
      in _si_cond
      and 'SI_CONDITION = "integrate"' in _satr
      and 'if SI_CONDITION == "integrate":' in _satr
      and "return self.si_earned" in _satr
      and "self.si_earned = True" in _satr
      and 'SI_CONDITION == "two_grafts"' in _satr
      and 'specs >= 1' in _satr,
      "the card and batrev disagree about when the Note can be claimed")

# AND CONTROLLED FAILURE, the same pairing for the same reason. It read
# "Claim after DELIBERATELY committing zero dice to an Experiment" until
# 2026-12-11, and batrev.py could not commit zero dice on purpose at all -
# attempt() commits whatever the active Rat holds - so the condition was
# measured at 4% of games, which was the model's incapacity and not the
# card. Given the move, a deliberate pass turned out to be the worst play
# in the lab at every rate it happens: it burns a turn off the Experiment
# deck, which IS this game's clock, forfeits the graft, and lets the old
# Tyrant retain the better part. The card asked about five points for a
# reward worth one, so it sat unclaimed - dead rather than a trap.
#   CF_PASS stays wired because it is what measured that, and pinning it
# here means the measurement cannot be deleted along with the question.
# "all_in" is pinned too: it was the other candidate, met in 93% of games,
# and ruling it out is the reason this card did not repeat Successful
# Integration's defect a second time.
_cf_cond = dict((_n[0], _n[1]) for _n in _gnrj["NOTES"]).get(
    "Controlled Failure", "")
check("Controlled Failure asks for a failure, and batrev agrees",
      "Claim after failing 2 Experiments in a row." in _cf_cond
      and 'CF_CONDITION = "two_fails"' in _satr
      and 'if CF_CONDITION == "two_fails":' in _satr
      and "return self.fail_streak >= 2" in _satr
      and "self.fail_streak = 0 if ok else self.fail_streak + 1" in _satr
      and 'CF_CONDITION == "all_in"' in _satr
      and "def deliberate_pass(" in _satr,
      "the card and batrev disagree about when the Note can be claimed")

# NO NOTE MAY ASK FOR A BOARD STATE AGAIN. Both conditions changed on
# 2026-12-11 for the same defect, found a day apart: Successful
# Integration said "Claim WHEN the Prototyrant has a Specimen grafted",
# true in 92% of games, and the candidate that nearly replaced Controlled
# Failure's - "commit every available die and fail" - measured 93%. A
# condition a player meets by existing is not a condition, it is a toll.
# All six say "Claim after" now, and this keeps them saying it.
_note_when = [_n[0] for _n in _gnrj["NOTES"]
              if not _n[1].startswith("Claim after ")]
check("every Research Note names an event, not a board state",
      not _note_when, "%r" % (_note_when,))

# "Take 2 Purple, 2 Blue, 1 Green and 1 Yellow out of the Rats' personal dice"
check("rules/bat.html: the Tyrant's six dice match bat.TYRANT_NEED",
      "2 Purple, 2 Blue, 1 Green and 1 Yellow" in _RULES["bat"]
      and [list(x) for x in _bat["TYRANT_NEED"]]
      == [["purple", 2], ["blue", 2], ["green", 1], ["yellow", 1]],
      "%r" % (_bat["TYRANT_NEED"],))

# -- NAP ---------------------------------------------------------------------
_nap, _gnap = sn, gn
rulenum("nap", r"with the (\d+) Tasks", len(_gnap["TASKS"]), "the Task count")
rulenum("nap", r"the (\d+) Final Exams\b", len(_gnap["EXAMS"]),
        "the Final Exam count")
rulenum("nap", r"maximum of (\d+) Assignments", _nap["ROW_MAX"],
        "the row limit")
# THE BOOK NO LONGER DRAWS THREE EXAMS, 2026-12-30. rules/nap.html
# describes the Master Adept's day - nine examinations in a 3 x 3 grid -
# so there is no such sentence to read a number out of. The shipped draw
# is still in simulation/nap.py and in startExam, and the checks below
# hold those two to each other instead of to the book.

# -- AoS ---------------------------------------------------------------------
_aos = sa
rulenum("aos", r"(\d+) Limitation cards", len(_aos["LIMITATIONS"]),
        "the Limitation deck size")
# ONE MAT PER ELEMENT, so the count is the deepest Program in the set and
# NOT a number kept here. It was a literal 5 until 2026-12-16 and the
# fifth mat had never been reachable: the deepest Program carries 4
# elements and an Assembly back 3, and no NRJ card adds one. A literal
# would have had to be edited to 4 by the same hand that edited the book,
# which is the drift this file exists to catch, so it is derived - print a
# 5-element Program and this asks for the fifth mat back.
_deepest = max(max(_r) for _r in _aos["ELEMENT_COUNTS"].values())
rulenum("aos", r"(\d+) Element allocation mats", _deepest, "the element mats")

rulenum("aos", r"never above (\d+)", 6, "the Health cap")
rulenum("aos", r"Optimal Implementation: recover (\d+) exhausted dice",
        _aos["OPTIMAL_BONUS"], "what Optimal Implementation recovers")
rulenum("aos", r"exhaust (\d+) misses on failed elements",
        _aos["MISSES_TO_NEGATE"], "the misses that negate a Catastrophe")
rulenum("aos", r"at most Target \+ (\d+) dice", 1, "the allocation cap")

# THE REQUIRED-COLOUR DOT COUNTS, per deck, which is where rules/aos.html was
# caught contradicting itself: the dot-count paragraph names the three
# exceptions and the Advanced Programming section then said "each carries 2",
# while two of the eight carry three.
_byDeck = dict((d, [sum(1 for x in r if x) for r in rows])
               for d, rows in _aos["PROGRAM_REQS"].items())
check("rules/aos.html: Routine and Unstable carry one dot each",
      set(_byDeck["Routine"]) == {1} and set(_byDeck["Unstable"]) == {1},
      "%r %r" % (_byDeck["Routine"], _byDeck["Unstable"]))
# THE BOOK NO LONGER NAMES IT, 2026-11-25, so only the deck is checked:
# seven Specialized Programs carry two dots and exactly one carries four.
# That is the fact the dropped sentence was reporting, and it is the half
# that can actually break.
check("generator/aos.py: one Specialized Program carries four colours",
      sorted(_byDeck["Specialized"]) == [2, 2, 2, 2, 2, 2, 2, 4],
      "%r" % (_byDeck["Specialized"],))
# AND THE ASSEMBLY BACKS, which took the Advanced Programs' place: every
# element of one carries a colour, so the count is the element count and
# the old "each carries 2, except these two" question does not arise. What
# can still go wrong is a back whose dots stop matching its own elements.
# THE DOTS THEMSELVES ARE CHECKED IN THE ASSEMBLY BLOCK ABOVE, against
# generator/aos.py, because the model and the lab both DERIVE them from
# the Assemblies rather than transcribing them - there is no third copy
# here to hold against a second. What is worth checking at this end is
# that the book tells a player the rule at all: a finale element always
# asks a colour, where a Program element usually does not, and a player
# who does not know that plans the wrong dice.
# THAT RULE WAS THE STAGES ENDING'S AND WENT WITH IT, 2026-12-27. A finale
# element always asked a colour where a Program element usually does not,
# and a player who did not know planned the wrong dice. The attrition
# finale has no elements at all - a Program is spent for a flat 3 or 2 -
# so what the book owes a player instead is that price, in both halves.
check("rules/aos.html tells a player what a Program is worth in the finale",
      "regulated 3 successes" in _RULES["aos"].lower()
      and "overheated 2 successes" in _RULES["aos"].lower(),
      "the book never prices a Program in the finale")

# -- NRJ and the finale ------------------------------------------------------
_fin = py_tables("simulation/finale.py")
rulenum("nrj", r"Play (\d+) sessions", _fin["SESSIONS"], "the session count")
rulenum("nrj", r"claim at most (\d+) per game", _aos["BACKDOOR_CLAIMS"],
        "the Backdoor claim cap")
rulenum("nrj", r"takes (\d+) off the Target of one Exhibit",
        _fin["CARD_VALUE"], "what a retained card is worth")
check("rules/nrj.html: the Imposter's 5 HP / 2 STR / 3 REC",
      "5 HP / 2 STR / 3 REC" in _RULES["nrj"]
      and (_fin["HEALTH"], _fin["STRAT"], _fin["REC_BASE"]) == (5, 2, 3),
      "%r" % ((_fin["HEALTH"], _fin["STRAT"], _fin["REC_BASE"]),))
check("rules/nrj.html: 5 Knowledge, 5 Physical and 5 Cover-Up Exhibits",
      "5 Knowledge, 5 Physical and 5 Cover-Up" in _RULES["nrj"]
      and _fin["DEAL"] == 5, _fin["DEAL"])

# THE TWO PRINTED CLAIM COSTS. Both rulebooks print them and NEITHER MODEL
# CHARGED THEM until 2026-11-06, so both Tier III columns were measured with
# free cards. These two checks are the reason that cannot happen quietly
# again: the rulebook says the price and the model has to be charging it.
# BAT'S PRICE IS RE-EXPRESSED, because the printed wording charges twice in
# this structure: the part the Prototyrant forfeits is a part the old Tyrant
# reclaims, so a graft is lost AND a Splice joins the wall. Measured at 30
# points of great-lab win rate against the 6 nrj.html advertises. The book
# charges the PICK instead, and batrev has to be charging the same thing.
check("rules/bat.html prints the Research Note claim cost, and batrev.py "
      "charges it",
      "Claiming one costs you the choice" in _RULES["bat"]
      # RETAINS, since 2026-11-30: the last "reclaim" a player
      # could read. The felt has said RETAINED since 2026-11-26.
      and "the old Tyrant picks the Splice it retains" in _RULES["bat"]
      and _brev["NOTE_PRICE"] == "choice",
      "NOTE_PRICE=%r" % (_brev.get("NOTE_PRICE"),))
check("rules/aos.html prints the Backdoor Routine claim cost, and aos.py "
      "charges it",
      "costs the next Program Reward" in _RULES["aos"]
      and _aos["BACKDOOR_COSTS_REWARD"] is True,
      "BACKDOOR_COSTS_REWARD=%r" % (_aos.get("BACKDOOR_COSTS_REWARD"),))
# THE SUPPLEMENT'S COPY OF THIS WENT WITH THE "Tier III is a loan" BOX on
# 2026-11-25. Both costs are still printed where they are charged - in
# rules/bat.html and rules/aos.html - and the two checks directly above hold
# each of those against the model that charges it, which is the pairing that
# matters. The supplement was a third copy of the same two facts.
check("rules/nrj.html states the claim costs where it claims",
      "giving up your next completed" in _RULES["nrj"]
      and "or the next Program Reward" in _RULES["nrj"])

# AND THE CONDITION THE COST BUYS HAS TO BE ONE THE GAME CAN MEET.
# Diagnostic Port printed "no element over-allocated" while rules/aos.html
# caps an element at Target + 1 and the best allocation fills every element
# to that cap, so the condition was met in 0.2% of games and was a strict
# subset of Resource Fork besides. The card asks for 2 such elements as of
# 2026-11-08; DIAG_RESTRAINT = None is the old reading. The rate itself is
# measured by simulation/audit.py, which now prints how often each of the
# six CONDITIONS is met and flags any under 5%.
check("the Diagnostic Port card and aos.py ask for the same restraint",
      _aos["DIAG_RESTRAINT"] == 2
      and "at least two elements holding no more than their Target in dice"
          in dict((n, t) for n, t, _r
                  in py_tables("generator/build_nrj.py")["BACKDOOR"]
                  )["Diagnostic Port"],
      "DIAG_RESTRAINT=%r" % (_aos.get("DIAG_RESTRAINT"),))

# A CORRUPTED LIMITATION IS A CARD IN THE LIMITATION DECK and withholds dice
# on top of its printed corruption - both halves, which the model had wrong
# in both directions on 2026-11-06 before this check existed.
check("rules/nrj.html: Corrupted Limitations go INTO the Limitation deck",
      "Corrupted Limitations into the Limitation deck" in _RULES["nrj"]
      and _aos["CORRUPT_MODE"] == "cards", _aos.get("CORRUPT_MODE"))
check("rules/nrj.html: and withhold dice on top of their corruption",
      "on top of their printed corruption" in _RULES["nrj"]
      and _aos["CORRUPT_WITHHOLD"] == 2, _aos.get("CORRUPT_WITHHOLD"))

check("every rulebook number this block looks for is still there",
      not _rulenum_missing, "; ".join(_rulenum_missing[:4]))

# END OF DAY IS PRINTED, SO ALL THREE SOURCES MUST PLAY IT. rules/nap.html:
# "Reveal and discard the top card of the Assignment deck." The lab burned a
# card from the day it shipped and simulation/nap.py never did, so every
# published NAP figure measured a game missing a printed rule until
# 2026-11-05. Nothing compared the three, which is why it sat.
_nap_rules = text("rules/nap.html")
check("rules/nap.html still prints the End-of-Day burn",
      "top card of the Assignment deck" in _nap_rules)
check("simulation/nap.py plays the printed End-of-Day burn",
      sn.get("END_OF_DAY_BURN") is True,
      "END_OF_DAY_BURN = %r" % (sn.get("END_OF_DAY_BURN"),))

# THE 2026-11-11 REVISION, SENTENCE BY DIAL. Five rules in rules/nap.html
# changed that day and simulation/nap.py implemented all five the old way -
# which is how NAP's published ladder came to describe a game the book no
# longer does. Each check reads the VALUE out of nap.py rather than matching
# a name, so flipping a dial back without touching the page fails here.
#
# The rulebook side is matched against the page with its whitespace
# collapsed: these sentences wrap, and a rewrap is not a rules change. That
# lesson is already paid for twice over - "Separate"/"Set aside the 12 Final
# Exams" and "a row"/"one row" both failed checks that nothing had broken.
_napflat = " ".join(_nap_rules.split())


def _says(phrase):
    return " ".join(phrase.split()) in _napflat


check("Assignments stay in their Time Slot, in the book and the model",
      _says("they do not follow you into the next Time Slot")
      and sn.get("SLOT_ROWS") is True,
      "SLOT_ROWS = %r" % (sn.get("SLOT_ROWS"),))
check("a Demand-side Assignment bills once and is discarded",
      _says("<b>inflicts its printed Demand penalty</b> and is then discarded")
      and sn.get("DEMAND_ONCE") is True,
      "DEMAND_ONCE = %r" % (sn.get("DEMAND_ONCE"),))
check("REC recovers at End of Day and nowhere else",
      _says("REC only occurs at the end of the day")
      and _says("Then recover exhausted dice equal to your <b>REC</b>")
      and sn.get("REC_AT_END_OF_DAY") is True,
      "REC_AT_END_OF_DAY = %r" % (sn.get("REC_AT_END_OF_DAY"),))

# THE COLOUR RULE'S GATE LIFTS ON STORED PROGRESS, 2026-12-10 - and
# NOTHING IN THIS SUITE PINNED THE COLOUR RULE AT ALL until that day. The
# book was rewritten that morning and the five checks that failed were all
# about OTHER sentences; the rule the whole game turns on could be moved
# without a single failure, because the dial lived in simulation/nap.py and
# no check had ever asked the book what it printed. Three owners carry it
# now: the dial, rules/nap.html and the mod's notebook.
#
# THE PAIR IS THE RULE, so both halves are pinned. "Without stored
# progress" needs the legal die; "with stored progress" does not. Pinning
# only the second would pass on a book that had quietly dropped the first,
# which is the colour rule gone altogether.
check("the colour rule's gate lifts on stored progress, book and model",
      sn.get("STORED_WAIVES_COLOR") is True
      and _says("To <b>complete an Assignment without stored progress</b>,"
                " the successes you apply must include a die matching its"
                " color dot, Red (as wild), or two successful dice of"
                " another color.")
      and _says("To <b>complete an Assignment with stored progress</b>, you"
                " may add successes for any committed dice to the card.")
      and "complete an Assignment or store progress on it" not in _napflat,
      "STORED_WAIVES_COLOR = %r" % (sn.get("STORED_WAIVES_COLOR"),))
# AND IT IS COUNTED AT THE CALL SITES, not looked up by name. The commit
# side refuses before the roll is ever made - commit_for returns [] with no
# legal lead in the pool - so a lift applied only after the roll leaves the
# card exactly as stranded as before, and a check that merely found the
# dial defined would have passed on that half-change.
#
# AND card.stored, NEVER card.stored_dice: a roll whose successes miss the
# colour banks nothing and still locks its dice, so keying on the dice
# would open the gate after one illegal roll - more generous than the book,
# whose store rule still demands a legal die to bank anything at all.
_napsrc = text("simulation/nap.py")
check("...and the model lifts it at both sites, the commit and the roll",
      _napsrc.count("STORED_WAIVES_COLOR and card.stored") == 2
      and "STORED_WAIVES_COLOR and card.stored_dice" not in _napsrc,
      "%d call site(s), stored_dice keyed: %r"
      % (_napsrc.count("STORED_WAIVES_COLOR and card.stored"),
         "STORED_WAIVES_COLOR and card.stored_dice" in _napsrc))
check("...and the mod's notebook teaches the lift as well",
      "ONCE A CARD HOLDS STORED PROGRESS THE GATE IS PAID"
      in text("tts/build_mod.py")
      and "complete a card or store progress on it"
      not in text("tts/build_mod.py"),
      "tts/build_mod.py still prints the gate-on-every-roll colour rule")
# THE SPECIAL RECOVERY AGE RULE, 2026-11-25. The complaint it answers is
# Jon's: "I know I will get back all purple at the end of afternoon. Let me
# roll them all now." The Primary's dot used to name the NEXT slot's
# recovery colour, so a queued colour was one you may as well spend to the
# floor - the dice stopped being a cost and became a loan already granted.
#
# IT IS PRINTED AS A SEQUENCING CHANGE and that is the thing to hold
# together: the recovery is now the LAST step of the slot, before the dice
# you used in it are exhausted, so those dice are still in front of you and
# out of its reach. There is no second pile and no marker. The old step 1
# and its "Do not recover again" warning are both gone, and a book that
# still carried either would be describing the exploitable game - so this
# checks for their ABSENCE as well as for the new wording.
check("the Special Recovery is the last step of the slot, not the first",
      sn.get("SPECIAL_RECOVERY_AGE") is True
      and _says("Perform <b>Special Recovery</b> for the color on the dial,"
                " and <b>only then</b> exhaust the")
      and _says("non&#8209;stored dice you committed this Time Slot")
      and "Do not recover again" not in _napflat
      and "nothing queued, so there is none" not in _napflat,
      "SPECIAL_RECOVERY_AGE = %r" % (sn.get("SPECIAL_RECOVERY_AGE"),))
# AND THE BOX HAS TO SAY WHAT THAT COSTS YOU - in whatever words.
# RE-PINNED 2026-12-10, when Jon rewrote the box and THE RULE DID NOT MOVE:
# the dice you spent this slot are still in front of you, out of the
# exhausted pool and out of the recovery's reach, exactly as before. Every
# word of the sentence this used to match changed, and nothing was broken.
# A check that fails on a REWRAP is noise - _napflat exists for that - and
# one that fails on a REWORDING of an unchanged rule is the same noise with
# a longer fuse. This one had it: of the five failures the rewrite produced
# that morning, this was the one that meant nothing.
#
# SO IT PINS THE THREE FACTS SEPARATELY rather than one sentence whole, and
# names the missing one. Each is a different thing the reader needs and each
# can go missing on its own: the dice are still in front of you, they are
# neither exhausted nor recovered, and THEY DO COME BACK LATER. The third
# is the one to guard hardest - without it the first two read as a
# confiscation, which is a harsher game than the one the model plays.
#
# AND THE DIAL IS ASKED HERE TOO, so the box cannot explain a rule the model
# has stopped playing. The sibling check above pins the SEQUENCING and the
# absence of the pre-2026-11-25 wording; this one pins the CONSEQUENCE.
_age_facts = ("the dice you used during this Time Slot are still in front"
              " of you",
              "they are not in the exhausted pool and are not recovered",
              "They can come back during a later Special Recovery or during"
              " normal recovery at the end of the day")
_age_miss = [_q for _q in _age_facts if not _says(_q)]
check("the book says what the age rule costs you, in the recovery box",
      not _age_miss and sn.get("SPECIAL_RECOVERY_AGE") is True,
      "the recovery box does not say %r (SPECIAL_RECOVERY_AGE = %r)"
      % (_age_miss, sn.get("SPECIAL_RECOVERY_AGE")))
check("the mod's quick reference puts the recovery last too",
      "4 SPECIAL RECOVERY LAST" in text("tts/build_mod.py")
      and "WHAT YOU SPEND IN A SLOT, YOU SPEND" in text("tts/build_mod.py")
      and "Do NOT recover again" not in text("tts/build_mod.py"),
      "tts/build_mod.py still prints the pre-2026-11-25 slot order")
check("two Setbacks revealed: the higher Target is the one you take",
      _says("If two Setbacks are revealed, take the one with the higher"
            " Target")
      and sn.get("SETBACK_PICK_HIGHER") is True,
      "SETBACK_PICK_HIGHER = %r" % (sn.get("SETBACK_PICK_HIGHER"),))

# AND TWO THAT ARE NOT NEW, just never played. Both were printed long before
# the revision and both lived in the same silent `return` in draw_into_row.
check("a blocked Skull rotates its own Assignment, as the box says",
      _says("instead rotate the Skull&#8209;generating Assignment to its"
            " Demand side once")
      and sn.get("SKULL_BLOCKED_DEMAND") is True,
      "SKULL_BLOCKED_DEMAND = %r" % (sn.get("SKULL_BLOCKED_DEMAND"),))
check("the Slacker's row holds the 3 the card prints",
      "maximum of 3 Assignments instead of 4" in text("generator/build_nap.py")
      and sn.get("SMALL_ROW_CAPS_ADDS") is True
      and "self.row_cap()" in text("simulation/nap.py"),
      "SMALL_ROW_CAPS_ADDS = %r" % (sn.get("SMALL_ROW_CAPS_ADDS"),))

# NAP'S NAME, ONE SPELLING. rules/nap.html is the authority and its <h1>
# reads "Nobulous Apprenticeship Program (NAP)". Until 2026-11-05 the set
# printed it three ways: "Nobulous' Apprentice Program" in build_catalog.py
# - so in catalog.json, which the lab reads and DISPLAYS - and twice in
# index.html, plus "Nobulous' Apprenticeship Program" in nap.py and
# table.py. Nothing compared them, so all three looked deliberate.
_NAP_NAME = "Nobulous Apprenticeship Program"
_nap_h1 = re.search(r"<h1>(.*?)</h1>", text("rules/nap.html"), re.S)
_nap_h1 = " ".join(re.sub(r"<[^>]+>", " ", _nap_h1.group(1)).split()) if _nap_h1 else ""
check("rules/nap.html still prints the canonical NAP name",
      _NAP_NAME in _nap_h1, _nap_h1[:60])
_nap_strays = []
for _rel in ("generator/build_catalog.py", "playtest/dist/index.html",
             "playtest/dist/catalog.json", "simulation/nap.py",
             "simulation/table.py", "README.md", "rules/nrj.html",
             "rules/make_editable.py"):
    _t = text(_rel)
    for _wrong in ("Nobulous' Apprentice Program",
                   "Nobulous' Apprenticeship Program",
                   "Nobulous Apprentice Program"):
        if _wrong in _t:
            _nap_strays.append("%s has %r" % (_rel, _wrong))
check("NAP's name is spelled one way across every source",
      not _nap_strays, "; ".join(_nap_strays[:3]))

# NO ORPHAN ASSETS. AoS_Full_Rules.pdf lived in playtest/dist/assets from
# 17 September to 2026-11-05 with nothing linking it. The lab served it at
# HTTP 200, it contradicted the shipping rulebook on seven points - it still
# printed "An element may receive no dice and will then fail", the sentence
# the allocation floor replaced - and deploy.py's ASSET_KEEP protected it
# from --prune BY NAME, so no promotion could ever clear it. Anyone who
# found it got the old game. This fires on the next one.
_assets_dir = os.path.join(ROOT, "playtest", "dist", "assets")
_asset_pdfs = sorted(f for f in os.listdir(_assets_dir) if f.endswith(".pdf"))
_orphan_pdfs = [f for f in _asset_pdfs if f not in _idx]

# THE TRANSCRIPTS MUST NAME THE CURRENT LADDER. RESULTS.txt and
# simulation/README.md each carry a hand-maintained copy of the AoS grid, and
# on 2026-11-05 both were TWO generations stale - indexed by a ladder that had
# moved twice, with figures from before required colours. The figures cannot
# be checked here, since they need a 20,000-game run, but the row LABELS can,
# and a row labelled with a mix the model no longer has is the tell that the
# numbers beside it are stale too.
_aos_mixes = ["/".join(str(n) for n in sa["LEVELS"][k])
              for k in ("Easy", "Standard", "Hard", "Nobulous")]
for _rel in ("simulation/RESULTS.txt", "simulation/README.md"):
    _missing = [m for m in _aos_mixes if m not in text(_rel)]
    check("%s names the current AoS ladder" % _rel,
          not _missing, "does not mention %s" % ", ".join(_missing))

# THE SIX TECHNICIAN ABILITIES ARE WRITTEN TWICE: in generator/build_aos.py,
# which prints them on the cards, and in playtest/dist/app.js, which shows
# them to the playtester. Nothing compared them until 2026-11-05, so a card
# whose text changed could have gone to print while the lab taught the old
# ability - the same shape of bug as the difficulty labels. The lab joins the
# ability name to its text with an em dash; that is the only difference
# allowed.
_gen_techs = py_tables("generator/build_aos.py").get("TECHS") or []
_lab_techs = js_literal("playtest/dist/app.js", "TECHS")
_tech_bad = []
if len(_gen_techs) != len(_lab_techs):
    _tech_bad.append("%d on the cards, %d in the lab"
                     % (len(_gen_techs), len(_lab_techs)))
else:
    for _g, _lab in zip(_gen_techs, _lab_techs):
        _name, _ability, _txt = _g
        if _lab.get("name") != _name:
            _tech_bad.append("order: %s vs %s" % (_name, _lab.get("name")))
        elif _lab.get("ability") != u"%s — %s" % (_ability, _txt):
            _tech_bad.append(_name)
check("the lab prints the Technician abilities the cards print",
      _gen_techs and not _tech_bad, "; ".join(_tech_bad[:3]))

# TWO CADENCES, printed and implemented, and they are NOT the same one.
# Optimize went to "once per cycle and once in Advanced Programming" on
# 2026-11-05; Debug was tried on that same clause the same day and then
# replaced outright, because metering was never the fix - a reroll only
# pays when you are short by exactly 1, so its value climbed with the
# difficulty and flattened the ladder. Debug is now a pre-roll swap and is
# back to once per Program. The lab has to agree in CODE as well as in
# card text, and the two cards want OPPOSITE answers at all three reset
# sites, so each is checked on its own.
# RENAMED WITH THE PHASE IT NAMED, 2026-11-24: a cycle is a round now and
# Advanced Programming is the finale, so the card could not keep pointing
# at either. The cadence itself - once per pass through the deck, and once
# more at the end - is unchanged, which is why this is still one string
# checked at every site rather than a new rule.
CADENCE = "Once per round and once in the finale"
_tech_txt = {_g[0]: _g[2] for _g in _gen_techs}
check("the Optimizer card is the per-cycle wording",
      CADENCE in _tech_txt.get("Optimizer", ""),
      _tech_txt.get("Optimizer", "")[:60])
check("the Debugger card is the pre-roll swap, not a reroll",
      "swap 1 of its dice" in _tech_txt.get("Debugger", "")
      and "reroll" not in _tech_txt.get("Debugger", "").lower(),
      _tech_txt.get("Debugger", "")[:60])
_app = text("playtest/dist/app.js")


def _body(fn):
    """The source of one top-level function in app.js, brace-matched."""
    m = re.search(r"function %s\(" % re.escape(fn), _app)
    if not m:
        return ""
    i = _app.index("{", m.end() - 1)
    depth, j = 0, i
    while j < len(_app):
        if _app[j] == "{":
            depth += 1
        elif _app[j] == "}":
            depth -= 1
            if depth == 0:
                return _app[i:j + 1]
        j += 1
    return ""


_draw, _adv = _body("drawProgram"), _body("beginAdvanced")
_cycle_turn = re.search(r"state\.cycle \+= 1;[^\n]*", _draw)
# One regex, reused: the cycle-turn line is where Optimize comes back.
_draw_np = _draw.replace(_cycle_turn.group(0), "") if _cycle_turn else _draw
check("the lab does not refresh Optimize every Program",
      _draw and "state.optimizerUsed = false" not in _draw_np,
      "drawProgram() still clears it per Program")
check("the lab refreshes Optimize when a cycle turns over",
      _cycle_turn and "state.optimizerUsed = false" in _cycle_turn.group(0))
check("the lab refreshes Optimize for Advanced Programming",
      _adv and "state.optimizerUsed = false" in _adv)
check("the lab refreshes Debug every Program",
      _draw and "state.debuggerUsed = false" in _draw_np,
      "drawProgram() does not clear it")
check("the lab does not hand Debug back at a cycle turn",
      _cycle_turn and "state.debuggerUsed = false" not in _cycle_turn.group(0))
check("the lab does not hand Debug back in Advanced Programming",
      _adv and "state.debuggerUsed = false" not in _adv)
# ...and the reroll route has to be gone, not merely unused: a disabled
# button and a live handler is how a replaced ability comes back.

# EVERY LAB ASSET MUST CARRY THE CACHE TOKEN, on ONE token. AGENTS.md: a
# cached index.html "pins you to an old build however often you bump them",
# and the symptom "reads exactly like code that was never written".
# bat_experiments.js carried none until 2026-11-04 and nothing noticed.
_assets = re.findall(r'(?:src|href)="([^"]+\.(?:js|css)[^"]*)"', _idx)
_untokened = sorted(set(a for a in _assets if "?v=" not in a))
# Read the tokens out of the LINKS, not out of the file text: index.html's
# own comment recounts the ?v=dpi300 incident, and a check that scanned the
# prose counted that as a live second token.
_linked = re.findall(r'(?:src|href)="([^"]*\?v=[^"]*)"', _idx)
_tokens = sorted(set(re.findall(r"\?v=([A-Za-z0-9._-]+)", " ".join(_linked))))

jsrc = text("playtest/dist/app.js")
check("rules/aos.html states the negate rule",
      "exhaust 2 misses" in text("rules/aos.html").lower())
check("build_aos.py footers state the negate rule",
      text("generator/build_aos.py").count("exhaust 2 misses on them") >= 3)
# THE FINAL EXAM POOL, IN ALL FOUR OWNERS. "Randomly select 1 Final Exam
# card from each subject... shuffle the 4 selected cards and draw 3", as of
# 2026-11-12. It replaced a Credit-weighted pool - 1 card at 0-1 Credits in
# that subject, 2 at 2-3, 3 at 4+ - which two of the four owners implemented
# by taking the FIRST cards of each subject in table order, so eight of the
# twelve printed exams could not come up at all on an empty transcript.
#
# Four owners have to agree: the book, the model, the lab and the mod. Each
# is read for the thing it actually does, not for a phrase - a dial's VALUE
# in nap.py, the per-subject pick in suite.js, the constant in lua.lua - so
# an owner left behind on the old rule fails here.
_pool_say = _says("Randomly select <b>1 Final Exam card from each subject</b>")
_pool_sim = sn.get("EXAM_POOL_BY_CREDITS") is False
_pool_lab = "pool.push(shuffle(ofSubject)[0])" in text("playtest/dist/suite.js")
_pool_mod = "EXAM_POOL_PER_SUBJECT = 1" in text("tts/lua.lua")
# THE BOOK LEFT THIS AGREEMENT ON 2026-12-30 and the other three did not.
# rules/nap.html describes the Master Adept now, so it says nothing about a
# per-subject pool; the model, the lab and startExam still play the shipped
# Final Exam, and holding THEM together is what keeps the published NAP
# ladder meaningful. _pool_say is kept and asserted FALSE, because a book
# that started printing this sentence again would mean somebody had put the
# retired ending back without saying so.
check("the exam pool is 1 card per subject in the model and the mod",
      _pool_sim and _pool_mod and not _pool_say,
      "book=%s model=%s mod=%s" % (_pool_say, _pool_sim, _pool_mod))

# A RESTRICTION THE POOL CANNOT ANSWER, printed 2026-11-25. Jon sat a Fine
# Motor Assessment with no Blue in hand and the book had no answer: it
# waived Required Effort "only if no legal commitment/assignment is
# possible" and said nothing about the exams. The model had always waived
# silently, so the three owners agreed by accident on a rule none of them
# printed - which is the same shape as the End-of-Day burn, where two
# sources played a rule and the one publishing the figures did not.
#
# THE FREE WAIVER IS THE CLAIM, not merely the waiver. A price was
# measured and rejected: 1 Health on the colour-contribution clauses reads
# -7.5 points at Standard and -21.6 with the commitment counts added
# (simulation/napharder.txt), which is difficulty arriving at random -
# whether it fires depends on which colour you ran out of. So
# EXAM_WAIVER_COST must be 0 for the book to be telling the truth, and the
# check reads the DIAL rather than the prose that explains it.
_waive_say = _says("<b>one you cannot meet is waived at no cost.</b>")
_waive_sim = sn.get("EXAM_WAIVER_COST") == 0
_waive_mod = ("A RESTRICTION YOU CANNOT MEET is waived for free"
              in text("tts/build_mod.py"))
# SAME SPLIT AS THE POOL ABOVE, same day, same reason: the sentence left
# rules/nap.html with the rest of the shipped Final Exam, and the dial and
# the mod that still play it are held to each other.
check("an unmeetable exam restriction is waived free in the model and the mod",
      _waive_sim and _waive_mod and not _waive_say,
      "book=%s model=%s (cost=%r) mod=%s"
      % (_waive_say, _waive_sim, sn.get("EXAM_WAIVER_COST"), _waive_mod))
# AND THE BOOK PRINTS THE RULE, NOT THE REASONING, because NAP's book has
# no room for the reasoning. It was four pages with its last column full to
# the line: one wrapped line anywhere in the exam section spills the footer
# onto a fifth page, and a fifth page holding a footer is not a rulebook.
# The sentence paid for itself by retiring "and you never know which exam
# is next" from the draw paragraph, which the paragraph above it already
# says as "turning each over only as you come to it". No rule was cut.
#
# SO WHICH KIND OF CLAUSE PAYS FOR ITSELF lives in the mod's quick
# reference and beside EXAM_WAIVER_COST, and this holds the mod to it: a
# count of dice or colours charges itself in successes the Health rule
# already takes, so only the colour-contribution clauses are really
# forgiven. Dropping it would leave the free waiver reading more generous
# than it is.
#
# WHAT THE NOTEBOOK NO LONGER CARRIES, as of 2026-11-25, is the ARGUMENT
# for that ruling - the worked example with no Blue in hand, and that a
# restriction constrains which dice you choose. The notebook took the
# same pass the four books took and is prose about how to play, not about
# why. The ruling itself is how a class of clause RESOLVES, so it stayed,
# and this check is pointed at it rather than at the paragraph that used
# to defend it. The argument survives beside EXAM_WAIVER_COST in
# simulation/nap.py, which no player reads.
check("the mod says a clause demanding a COUNT needs no waiver",
      "needs no" in text("tts/build_mod.py")
      and "dice you cannot commit are successes you do" in
          text("tts/build_mod.py"))
# THE 75% IS GONE, 2026-11-25, with every other figure in the rulebooks.
# The draw it described is still printed and still checked above; what the
# figure added was the consequence, which is commentary.
# AND THE BOOK NO LONGER PRINTS THE DRAW, 2026-12-30 - this check is
# TURNED AROUND rather than deleted, which is what this file does with a
# guard whose premise dies. What it asserts now is the retirement itself:
# the shipped Final Exam's draw is gone from rules/nap.html and the Master
# Adept's day is there in its place. A positive phrase check cannot see a
# leftover, so both arms are needed.
check("rules/nap.html describes the Master Adept and not the shipped draw",
      not _says("Each subject can appear at most once")
      and not _says("Building the Final Exam pool")
      and _says("set by the <b>Master Adept</b>"))

# BOTH FACES PAY, in the model and in the lab. The model's call site was
# gated on `not card.on_demand` and the lab's on `a.demandSide`, because a
# Demand face printed no reward at all until 2026-11-12. A reward table with
# 26 entries proves nothing on its own - AGENTS.md's warning - so this reads
# the branch that pays, and the absence of the gate that used to stop it.
_nap_src = text("simulation/nap.py")
_lab_src = text("playtest/dist/suite.js")
check("the model pays a Task reward on whichever face completed it",
      "table = DEMAND_REWARD if card.on_demand else REQUEST_REWARD" in _nap_src
      and "self.apply_task_reward(card.index, card, take," in _nap_src
      and 'if card.kind in ("task", "impostor") and not card.on_demand:'
      not in _nap_src,
      "simulation/nap.py still gates the reward on the Request side")
# AND AN IMPOSTER TASK PAYS TOO, which is its own branch in both.
check("an Imposter Task's recovery is paid in the model",
      "self.apply_imposter_reward(card.index, card)" in _nap_src
      and "IMPOSTER_REWARD[index][1 if card.on_demand else 0]" in _nap_src)

# THE DEMAND-TARGET CENSUS, READ OFF THE CARDS. rules/nap.html used to say an
# unresolved Task flips to "a harsher printed effect, and often a higher
# Target", and this check only looked for that phrase - so it could not tell
# whether "often" was true. It was not: the 2026-10-28 Target rise left 14 of
# 26 printing the same number on both faces. The 2026-11-12 revision brought
# the six Demands of 9 down to 6, which moved the census again.
#
# So count the gaps instead of matching a word. The book now prints both
# numbers, and a Target that moves on a card has to move in the book.
_gaps = [r[6] - r[4] for r in gn["TASKS"]]
_up = sum(1 for _g in _gaps if _g > 0)
_same = sum(1 for _g in _gaps if _g == 0)
# THE BOOK STOPPED PRINTING THE COUNTS on 2026-11-25 - a deck census is a
# statement about what the cards do rather than a rule - so the two numeric
# clauses are gone and the card-side invariant is what is left: no Demand
# Target is more than 1 above its Request. That is the thing a reprint can
# break. The book still has to promise no more than "sometimes".
check("no Demand Target is more than 1 above its Request",
      _up + _same == len(_gaps) and max(_gaps) == 1
      and "sometimes a higher Target" in _nap_rules,
      "cards: %d up by 1, %d level, widest gap %d" % (_up, _same, max(_gaps)))

print()
# build_nrj's own tables. The binding lived in the generator-vs-lab loop
# until that went on 2026-11-25, and the checks below still read it.
gr = py_tables("generator/build_nrj.py")

# THE IMPOSTER TASK DOTS. Every NAP Assignment prints a recovery-colour dot
# and three printed rules read "that Assignment's color dot" - Required
# Effort, completing or storing progress, and the colour the Primary queues
# for the next Time Slot. The 4 Imposter Tasks printed none until 2026-10-31,
# so the card, the model (which inherited the replaced Task's dot) and the
# lab (which fell back to "P") all disagreed, and nothing here could see it.
IMP_DOTS = (("Neural Extraction Practicum", "P"),
            ("Load-Bearing Prosthetics", "B"),
            ("Emergency Specimen Handling", "Y"),
            ("Containment Drill", "G"))
gen_imp = {r[0]: r[2] for r in gr["IMPOSTER_TASKS"]}
js_imp = {r[0]: r[2] for r in js_literal("playtest/dist/suite.js",
                                         "NAP_IMPOSTER_TASKS")}
# Indexed rather than unpacked: nap.IMPOSTER_TASKS grew a fifth column on
# 2026-11-06 when the four printed effects were modelled.
sim_imp = dict((r[0], r[1])
               for r in py_tables("simulation/nap.py")["IMPOSTER_TASKS"])
# Indexed, not unpacked: the table grew a Request reward and a Demand
# reward on 2026-11-12 and would have grown this line a TypeError.
sim_subj = {r[0]: r[1] for r in gr["IMPOSTER_TASKS"]}
bad = [n for n, d in IMP_DOTS
       if gen_imp.get(n) != d or js_imp.get(n) != d
       or sim_imp.get(sim_subj.get(n)) != d]

# The Tier III decks the lab keeps outside suite.js. Every field is compared,
# because the claim CONDITION now carries the cost clause that prices it -
# "Claiming gives up..." - and a lab that kept the old wording would teach the
# player a rule the rulebooks no longer have.
# INTF and CORRUPT joined this list on 2026-11-06, when the recycle clause on
# "I Don't Have Time for This" was capped: app.js:280 prints the Interference
# card's text to the player and app.js:414 prints the Corrupted Limitation's,
# so a copy that keeps the old wording teaches a rule no card has. Nothing
# was comparing either deck until the cap had to be made in two places.
# BAT'S TIER MODULES ARE NOT PORTED TO THE SCAVENGED-TYRANT LAB YET, so
# the lab must carry NO copy of their text rather than a stale one - the
# revision rewrites every card (R33/R34/R35) and an old copy would teach a
# rule no card has, which is exactly what this block exists to stop. The
# pair of conditions is the point: no stale data AND a notice where a
# playtester sees it. When the modules are ported, BAT_NOTES comes back and
# this check is replaced by the loop below.
# THE RECYCLE CAP, in the card and in the model. Uncapped, this one card
# measured 1.2% at Tier I against a 51.8% solo column and was drawn 1 game in
# 6, so the two copies drifting apart is a 33-point drift in one sixth of all
# AoS campaign games.
check("'I Don't Have Time for This' caps the recycle at once per Program",
      "The first time each already-Overheated Program fails"
      in text("generator/build_nrj.py"))
check("aos.py caps it the same way (RECYCLE_LIMIT / RECYCLE_SCOPE)",
      "RECYCLE_LIMIT = 1" in text("simulation/aos.py")
      and 'RECYCLE_SCOPE = "program"' in text("simulation/aos.py"))

# SHORTENED 2026-11-30, from ten words to seven, and still on the card.
# The audit found both clauses printed six times each and the obvious
# move - one rule in the book, as the Imposter Tasks' flip became on
# 2026-11-12 - is the wrong one here: the cost is what a player weighs
# while deciding whether to claim, so it belongs where the decision is.
# What went was "the next Upgrade a completed Experiment earns", which
# is how an Upgrade is earned and the rules already say so.
#
# AND ON 2026-12-11 THE BAT HALF STOPPED SAYING "Upgrade" AT ALL. There are
# no Upgrades in the scavenged-Tyrant design rules/bat.html adopted on
# 2026-11-20 - parts are grafted, and what a claim costs is the PICK on the
# next completed Experiment, which is batrev.py's rule and the reason
# Acceptable Losses (which refunds a pick) is the deck's strongest Note.
check("the Tier III claim cost is printed on all 12 BAT and AoS cards",
      text("generator/build_nrj.py").count(
          "Claiming gives up your next completed Experiment's pick.") == 6
      and text("generator/build_nrj.py").count(
          "Claiming gives up your next Program Reward.") == 6)

# AND THE CAP IS PRINTED ONCE. It was in the sub-head above the condition
# AND in the footer below the reward, in different words, on all six
# Backdoor Routines - the same rule twice on one card. The sub-head is
# the one a player reads while deciding; the footer sentence is gone.
check("the Backdoor claim cap is printed once a card, not twice",
      "Maximum 2 Backdoor Routines claimed per game"
      in text("generator/build_nrj.py")
      and "Once you have claimed 2, you cannot claim more"
      not in text("generator/build_nrj.py"))

check("the campaign is Tier III only in all four books",
      ("Tier III\nonly" in text("rules/nrj.html")
       or "Tier III only" in text("rules/nrj.html"))
      and all(re.search(r"Tier III\s*(only|\))", text(f))
              for f in ("rules/bat.html", "rules/nap.html",
                        "rules/aos.html")))

# HOW MANY CARDS ARE RETAINED, in the three places that say so. NAP 3, BAT 2,
# AoS 2: with one card value the pool is just a count, and seven is the count
# that reads 50.6%. Six reads 41.5% and eight 57.8%, so a place that drifts by
# one card drifts by about eight points of win rate.
check("finale.py retains 3 NAP / 2 BAT / 2 AoS",
      "RETAIN = (3, 2, 2)" in text("simulation/finale.py"))
check("nrj.html's standalone mode deals the same",
      "<b>3 Opportunities, 2 Notes and 2 Routines</b>" in text("rules/nrj.html")
      and "At most seven retained cards" in text("rules/nrj.html"))

# RETAINED OR NOT - one value. The spent/unspent split was dropped on
# 2026-10-30 because nothing on the table records which a card is. A file
# that kept it would be asking the player for bookkeeping the others do not.
check("a retained card is worth 2, with no spent/unspent split",
      "Card(game, CARD_VALUE)" in text("simulation/finale.py")
      and "CARD_VALUE = 2" in text("simulation/finale.py"))
check("no file still halves a card for having been spent",
      "SPENT" not in text("simulation/finale.py")
      and "never spent it" not in text("rules/nrj.html"))

# THE DIFFICULTY LADDER names its dice, so all three files carry the same
# four rows of yellow / green / blue / purple or the lab is not playing the
# game the book describes. The counts are not interchangeable: the same
# total taken from different colours measured 28.7% against 38.4%.
LADDER = (("easy", (3, 3, 3, 3)), ("standard", (3, 3, 4, 4)),
          ("hard", (3, 3, 4, 4)), ("nobulous", (3, 3, 4, 4)))
# AND THE HEALTH ROW, which is new on 2026-11-16 and is the first time this
# ladder has been cut on two axes. Sixteen is every colour die there is and
# the cap still read 27% once the model scored its hand, so the last rung
# lowers Health instead. Four files carry it and all four have to agree:
# the rulebook's own table is the owner, exactly as it is for the dice.
LADDER_HP = (("easy", 5), ("standard", 5), ("hard", 4), ("nobulous", 3))
sim = text("simulation/finale.py")
check("finale.py carries the ladder as a per-colour table",
      'TIRED_COLOURS = ("yellow", "green", "blue", "purple")' in sim
      and all('"%s": (%s)' % (lvl, ", ".join(str(n) for n in c)) in sim
              for lvl, c in LADDER))
nrj = text("rules/nrj.html")
check("nrj.html prints the same four rows",
      "Four difficulties" in nrj
      and all("".join("<td>%d</td>" % n for n in c) in
              nrj.replace("\n", "").replace("      ", "")
              for lvl, c in LADDER))
check("finale.py carries the Health row beside the dice",
      "LADDER_HEALTH = {%s}"
      % ", ".join('"%s": %d' % r for r in LADDER_HP) in sim
      and "HEALTH=LADDER_HEALTH[lab]" in sim)
check("nrj.html prints the Health column",
      all("".join("<td>%d</td>" % n for n in c + (hp,)) in
          nrj.replace("\n", "").replace("      ", "")
          for (lvl, c), (_l2, hp) in zip(LADDER, LADDER_HP))
      # WHITESPACE-INSENSITIVE since 2026-11-25: the sentence survived the
      # editorial pass but its line break did not, and a check that fails
      # on a reflowed paragraph reports a rule change that did not happen.
      and "Hard and Nobulous lower your Health instead"
      in " ".join(nrj.split()))
# AND NO RUNG OPENS WITH NOTHING IT MAY APPLY. The attention starts on
# Yellow with a Yellow+Green window, so a rung that exhausts all four
# yellow AND all four green begins holding only the red die and session 1
# is skipped rather than hard. This is the same argument the rulebook
# already makes for the red die one session further on, and it is what
# caps the dice at fourteen and pushes the last two rungs onto Health.
#   WHAT THIS ENFORCES IS STRICTER THAN WHAT THAT PARAGRAPH ARGUES, and
# the difference is a live rules question raised on 2026-12-01 - see
# simulation/nrjshape.txt. The harm described needs BOTH colours gone;
# the test below rejects EITHER being gone, which is the stronger rule
# "every rung keeps a yellow and a green". The stronger rule is what the
# ladder was cut under and what ships, so it stands here unchanged until
# Jon says otherwise - but it is not a free choice: it caps the dice at
# FOURTEEN, which makes (3,3,4,4) the only 14-dice spread there is, which
# leaves Hard nothing but Health, whose step there is 10.9. Under the
# looser reading four 14-dice spreads land inside the window that would
# put the finale on its own shape floor. The rule decides the answer.
#   AND THE MESSAGE USED TO CONTRADICT THE TEST: it listed only rungs
# with BOTH colours gone, so a rung at (4,3,4,3) failed this check and
# reported an EMPTY list, naming nothing. The predicate below is now the
# negation of the assertion, which is what a diagnostic has to be.
check("no rung starts with nothing the opening window can apply",
      all(c[0] < 4 and c[1] < 4 for _lvl, c in LADDER),
      "every rung must keep a yellow AND a green; exhausted at: %r"
      % ([(l, c) for l, c in LADDER if not (c[0] < 4 and c[1] < 4)],))
check("and nobody exhausts the single red die",
      "red" not in sim[sim.index("TIRED_COLOURS"):
                       sim.index("START_TIRED = ")])

# THE EXHIBIT FACE. Target and Damage are printed now, so the rulebook must
# NOT still be telling the player to subtract 5.
nrjgen = text("generator/build_nrj.py")
check("the Exhibit face prints Target and Damage",
      "def exhibit_body" in nrjgen and "EXHIBIT_OFFSET = 5" in nrjgen
      and "BIG_TARGET = 5" in nrjgen
      and '<div class="biglbl">Damage</div>' in nrjgen)
check("and the rulebook no longer asks for the subtraction",
      "minus 5" not in nrj
      and "Each Exhibit prints its <b>Target</b>, its <b>Damage</b>" in nrj)
# The five Rewards being reworded for the finale is checked further down,
# against EXHIBIT_REWARD itself. It used to be counted by grepping the
# generator for the cue phrase, which also counted the comments that
# explain the phrase.

# THE FIVE IMPOSTERS, AND THEIR ABILITIES ARE NOT IN THE BOOK.
#
# Jon, 2026-11-13: take them out. They were a ten-row table of the card
# text - a full column of the supplement and two of its six pages - and
# the cards print every word of it, so the book names the five
# Imposters, says the ability is printed on the card, and stops.
#
# INVERTED, NOT DELETED. It used to fail when an ability name was
# MISSING from the rulebook; it fails now when one is back in it, which
# is the thing that would quietly undo the change. The five Imposter
# NAMES are still required, because you have to be able to look up
# which five there are.
imp = py_tables("generator/build_nrj.py").get("IMPOSTERS", [])
# The rulebook wraps its lines and hyphenates with &#8209; so that a card
# name does not break across a column. Compare against a flattened copy
# rather than making the rules uglier to suit the checker.
nrj_flat = " ".join(nrj.replace("&#8209;", "-").split())
check("five Imposters, two sides each", len(imp) == 10
      and len(set(r[0] for r in imp)) == 5
      and sorted(r[2] for r in imp) == ['A'] * 5 + ['B'] * 5)
check("every Imposter prints the finale's own 5 HP / 2 STR / 3 REC",
      "IMP_STATS = (5, 2, 3)" in nrjgen
      and "The Imposter begins at <b>5 HP / 2 STR / 3 REC</b>" in nrj_flat)
# finale.py prices a point of STR at 30 points of win rate and REC 5 inverts
# the commit decision, so no ability may hand out either.
check("no Imposter ability touches STR or REC",
      not any("STR" in r[5] or "REC" in r[5] for r in imp))
check("the five Imposters are named in rules/nrj.html",
      all(n in nrj_flat for n in sorted(set(r[0] for r in imp))),
      "%r" % ([n for n in sorted(set(r[0] for r in imp))
               if n not in nrj_flat],))
check("...and not one of their ten abilities is duplicated in it",
      not [n for n in sorted(set(r[4] for r in imp)) if n in nrj_flat],
      "%r" % ([n for n in sorted(set(r[4] for r in imp))
               if n in nrj_flat],))
check("...and the book says where to read them instead",
      "the ability is printed on the card" in nrj_flat
      and "differ only in the ability printed on the card" in nrj_flat)
check("the Imposter deck is registered for PnP, TTS and the lab",
      "'NRJ_Imposters'" in text("generator/pack.py")
      and "key='NRJ_Imposters'" in text("tts/decks.py")
      and "'NRJ_Imposters_TTS.png'" in text("generator/build_catalog.py"))

# THE DICE, BY COLOR, IN THE COMPONENTS LIST (Jon, 2026-11-13). The
# supplement asked for "the 17 unit dice" and left the player to find
# out from the difficulty table that there is exactly one Red. The
# counts are the set's own 4/4/4/4/1, and they are written with the
# stylesheet's colored pip so the list shows the colors rather than
# naming them.
_comp = nrj_flat[nrj_flat.index("<h2>Components</h2>"):
                 nrj_flat.index("<h2>What NRJ adds</h2>")]
check("the components list breaks the 17 dice down by color",
      all(('class="sw %s"></span>%d %s' % (_k, _n, _c)) in _comp
          for _k, _n, _c in (("Y", 4, "Yellow"), ("G", 4, "Green"),
                             ("B", 4, "Blue"), ("P", 4, "Purple"),
                             ("R", 1, "Red"))),
      _comp[_comp.index("From 20 Strong"):][:220])

# ONE FACE-DOWN CANDIDATE DECK, NOT THREE FACE-UP STACKS (Jon,
# 2026-11-13: "it makes more sense to just mix all 11 together, create
# a draw deck and a discard space for them"). Nothing in the finale
# asks which candidate a candidate is, so the book says shuffle them
# together and the mod does it - and the check is on BOTH ends,
# because a rulebook that says deck while the table deals three stacks
# is worse than either.
_nrjtext = " ".join(re.sub(r"<[^>]+>", " ", text("rules/nrj.html")).split())
_nrjtext = _nrjtext.replace("&#8209;", "-").replace("&mdash;", "--")
check("rules/nrj.html shuffles the candidates into one face-down deck",
      "Shuffle them into one face-down Candidate deck" in _nrjtext)
check("...and counts a card you could not carry among them",
      "a card you claimed and could not carry among them" in _nrjtext)

# AND THE SECTION OPENS ON THE CAPS (Jon, 2026-11-13: "I don't care how
# many cards can potentially go into the pool. I want to know how many
# cards I can retain from each game"). It used to open on the 18, with
# a four-column table about the 18, and put the caps in a SECOND table
# below a paragraph of definitions - so the one number a player needs
# was third in reading order behind two pieces of bookkeeping.
#
# THE ORDER IS THE CLAIM, which is why this measures a distance rather
# than looking for the words somewhere in the file. The caps have to
# come before the first mention of six-of-anything.
_pool = _nrjtext[_nrjtext.index("The Research Pool --"):]
_caps = _pool.index("At most 3 out of NAP, 2 out of BAT and 2 out of AoS")
check("...and the Pool section opens on how many you carry out of each game",
      _caps < 90, "%d characters in" % _caps)
check("...before it mentions how many each game lays out",
      _caps < _pool.index("6 Research Notes"),
      "caps at %d, the six at %d"
      % (_caps, _pool.index("6 Research Notes")))
check("the Research Pool is the Tier III cards, not the games' own decks",
      "the Tier III cards you claimed" in text("rules/nrj.html")
      and "6 Research Notes" in text("rules/nrj.html")
      and "6 Devious Opportunities" in text("rules/nrj.html")
      and "6 Backdoor Routines" in text("rules/nrj.html"))

# The finale restores five printed Rewards by NAME, in four places: the
# card (build_nrj.EXHIBIT_REWARD), the rulebook, suite.js's NRJ_REWARDS and
# finale.py's REWARDS. A renamed card would silently stop paying, so the
# names are checked against the deck.
#
# ALL 24 EXHIBITS PRINT A REWARD BAND and only those five do anything.
# Those five are bold; the other nineteen carry a courtesy, which is
# flavour set in italics. The
# danger is a courtesy that reads like a rule, so the wording is checked
# too: it may not borrow the five's cue phrase, and it may not name a
# thing the game has. Mood is not the test - "Help yourself to anything
# that isn't smoking" is imperative and plainly flavour. Having nothing
# in it that can be acted on is the test, and build_nrj's
# COURTESY_FORBIDDEN is the list this reads.
print()
print("NRJ - the Reward band, and the five that pay")
scen = gr["SCEN"]
printed_rewards = set(r[0] for r in scen if r[2].endswith("Reward"))
paying = gr["EXHIBIT_REWARD"]
courtesy = gr["EXHIBIT_COURTESY"]
js_rewards = set(js_literal("playtest/dist/suite.js", "NRJ_REWARDS"))
sim = text("simulation/finale.py")
rules = text("rules/nrj.html")
names = [r[0] for r in scen]
check("every Exhibit prints a Reward band",
      all(n in paying or n in courtesy for n in names),
      "%s" % sorted(n for n in names if n not in paying and n not in courtesy))
check("exactly 5 of the %d pay" % len(names), len(paying) == 5,
      "%d: %s" % (len(paying), sorted(paying)))
check("no Exhibit carries both a Reward and a courtesy",
      not (set(paying) & set(courtesy)), "%s" % sorted(set(paying) & set(courtesy)))
CUE = "When this Exhibit falls"
check("all 5 paying Rewards open with the cue phrase",
      all(t.startswith(CUE) for t in paying.values()),
      "%s" % sorted(n for n, t in paying.items() if not t.startswith(CUE)))
check("no courtesy borrows the cue phrase",
      not any(CUE in t for t in courtesy.values()),
      "%s" % sorted(n for n, t in courtesy.items() if CUE in t))
_banned = re.compile(r"(%s)" % "|".join(gr["COURTESY_FORBIDDEN"]), re.I)
_leaks = sorted(n for n, t in courtesy.items() if _banned.search(t))
check("no courtesy names a thing the game has", not _leaks, "%s" % _leaks)
check("the rulebook says every Exhibit prints one and five pay",
      "Every Exhibit prints a Reward and <b>five of them pay</b>" in rules)
# THE SUPPLEMENT NO LONGER LISTS THEM BY NAME, 2026-11-25: five cards and
# what each one does is card text, and the cards print it. So each is held
# against finale.py alone - the model still has to implement the five the
# generator prints, which is the half that was ever load-bearing.
missing = sorted(js_rewards - printed_rewards)
for name in sorted(js_rewards):
    check("  %s in finale.py" % name, name in sim)

print()
print("FLAVOUR TEXT THE LAB KEEPS ITS OWN COPY OF")
# The lab does not read flavour out of the generators: app.js carries all
# 32 AoS programs (both sides) and the 6 Limitations, and
# bat_experiments.js carries all 20 Experiments. On 2026-11-02 a 57-line
# flavour revision landed in the generators and those two files had to be
# walked by hand, which is the moment a copy goes stale. These checks are
# cheap and would have caught it.
_lab = "".join(text("playtest/dist/%s" % f)
               for f in ("app.js", "bat_experiments.js", "suite.js", "bat.js",
                         "aos_assemblies.js"))
_gb, _ga = py_tables("generator/build_bat.py"), py_tables("generator/aos.py")
for _label, _lines in (
        ("BAT Experiments", [r[3] for r in _gb["EXPERIMENTS"]]),
        ("AoS Regulated sides", [v[0] for v in _ga["FLAVOR"].values()]),
        ("AoS Overheated sides", [v[1] for v in _ga["FLAVOR"].values()]),
        ("AoS Limitations", [r[2] for r in _ga["LIMITATIONS"]]),
        # Both faces of every Assembly: the design's flavour and the
        # Advanced Program's. These reach the lab through the generated
        # aos_assemblies.js rather than a transcription, so what this
        # catches is an export that was not re-run.
        ("AoS Assembly fronts", [v[0] for v in _ga["ASSEMBLY_FLAVOR"].values()]),
        ("AoS Assembly backs", [v[1] for v in _ga["ASSEMBLY_FLAVOR"].values()])):
    _stale = [t for t in _lines if t and t not in _lab]
    check("  the lab's %d %s lines match the generator" % (len(_lines), _label),
          not _stale, "%d stale, e.g. %r" % (len(_stale), _stale[:1]))

print()
print("THE DECK REGISTRIES - sheet, manifest, TTS and the lab")
# EVERY DECK IS REGISTERED IN FIVE PLACES and until 2026-10-31 nothing
# compared them. NAP_SlotsFINF had been 3 Time Slots + 1 FINF card; when
# FINF went to one card per Slot the sheet grew to six 1050x750 cells and
# CARD_MANIFEST.txt and tts/decks.py were left saying four. tts/build_mod.py
# writes NumWidth straight into the saved object, so TTS sliced the 6300px
# sheet into four 1575px columns - every face mis-cut, two cards missing.
# The lab was right because build_catalog.py counts the generator's tables.
cat = json.loads(text("playtest/dist/catalog.json"))
tts_src = text("tts/decks.py")
man = text("CARD_MANIFEST.txt")
man = man[man.index("DECK SHEETS AND BACKS"):man.index("CARD BACKS")]
# AND pack.py IS THE SIXTH PLACE, from 2026-12-10. It was not in this
# comparison before, and that is how BAT came to ship a 58-card game as
# 57 printed cards: BAT_WakeUp was in the generator, CARD_MANIFEST.txt,
# tts/decks.py and the catalog, so every registry above agreed, and the
# one list that decides what a player can PRINT was not a registry. It
# had already happened to the Prototyrant Systems cards, which got a
# commit of their own to add them here, and nothing caught either.
# LITERAL_EVAL, NOT A SUBSTRING. `key in text("generator/pack.py")`
# would be satisfied by a stem named in a comment there - and this file
# now holds such a comment, so that predicate would pass for a deck
# pack.py prints nothing of. The list itself is read.
_pg = next(n.value for n in ast.parse(text("generator/pack.py")).body
           if isinstance(n, ast.Assign)
           and getattr(n.targets[0], "id", None) == "GAMES")
_packed = {stem for decks in ast.literal_eval(_pg).values()
           for stem, _label in decks}

# PRINTED, BUT IN NO BAG. A sheet the generator renders is normally a deck
# in the mod as well, and a key missing from tts/decks.py is the
# half-removal this file exists to catch. These are the exceptions, each
# one by name with the reason attached - which is the shape AGENTS.md asks
# for when something has to be kept or skipped, rather than a loosened
# check nobody can read afterwards.
#
#   AoS_ElementMats   a mat is not a deck. The mod spawns the four as
#                     separate objects.
#
#   AoS_Assemblies    THE DOUBLE-SIDED ASSEMBLIES, retired from the table
#   NRJ_AoS_          on 2026-12-27. Design on the front, finale STAGE on
#   CovertAssembly    the back - and the table stopped playing the stages
#                     ending on 2026-12-26, when the attrition finale took
#                     its place. Jon: "the one-sided assembly cards are the
#                     cards that should be used during the construction
#                     phase... the old double-sided cards are not of use
#                     for anything anymore."
#                       THE PRINT HAS NOT CAUGHT UP, deliberately.
#                     build_aos.py still renders both sheets, pack.py still
#                     puts them in the AoS and NRJ booklets, and
#                     rules/aos.html still describes the double-sided cards
#                     and the ending that reads their backs. That book and
#                     these cards are consistent with each other; what is
#                     out of step is the TABLE, which plays an ending
#                     aos.html does not describe. Retiring the print is the
#                     same change as rewriting that book, and it is not
#                     this one.
#                       SO THE EXEMPTION IS NARROW: these keys may be
#                     absent from tts/decks.py and from nothing else. They
#                     are still held to CARD_MANIFEST, still required in a
#                     print-and-play, and still audited cell by cell.
OFF_THE_TABLE = ("AoS_ElementMats", "AoS_Assemblies", "NRJ_AoS_CovertAssembly")
for game in sorted(cat):
    for d in cat[game]["decks"]:
        key = d["sheet"].replace("_TTS.png", "")
        n, cols, rows = len(d["cards"]), d["cols"], d["rows"]
        # One SHEET may be served by more than one TTS deck, because a
        # TTS deck carries exactly one back. NAP_SlotsFINF needed two
        # until 2026-12-10 and is now a single deck over half its own
        # sheet. The entries are gathered by sheet, their counts summed,
        # and the grid required to be the whole image in every one of
        # them - NumWidth slices the file, so a deck taking half of it
        # still says 6x1.
        ents = [m.group(1) for m in
                re.finditer(r"dict\(([^)]*)\)", tts_src)
                if re.search(r"sheet='%s'" % re.escape(key), m.group(1))
                or re.search(r"key='%s'" % re.escape(key), m.group(1))
                and "sheet=" not in m.group(1)]
        if ents:
            got = [dict(re.findall(r"(count|w|h|first)=(\d+)", b)) for b in ents]
            # THE EXCEPTION IS GONE AGAIN, and it lasted about an hour.
            # NAP_SlotsFINF was under-addressed on 2026-12-10 - the mod
            # had stopped dealing FINF while the generator still printed
            # all six cells - and the sheet was repacked to NAP_Slots 3x1
            # later the same day, so every sheet is fully addressed once
            # more and the count is exact with nothing subtracted.
            check("  %s is %dx%d in TTS and the lab%s"
                  % (key, cols, rows,
                     " (%d decks)" % len(ents) if len(ents) > 1 else ""),
                  all(g.get("w") == str(cols) and g.get("h") == str(rows)
                      for g in got)
                  and sum(int(g["count"]) for g in got) == n)
            if len(ents) > 1:
                # The only reason to split a sheet is two different backs,
                # and the slices must tile it exactly once.
                backs = [re.search(r"back='([^']*)'", b).group(1) for b in ents]
                spans = sorted((int(g.get("first", 0)), int(g["count"]))
                               for g in got)
                at = 0
                tiled = True
                for f, c in spans:
                    tiled = tiled and f == at
                    at += c
                check("  %s's %d decks have distinct backs and tile it once"
                      % (key, len(ents)),
                      len(set(backs)) == len(backs) and tiled and at == n,
                      "%r %r" % (backs, spans))
        elif key not in OFF_THE_TABLE:
            check("  %s is in tts/decks.py" % key, False)
        row = re.search(r"\n  %s\s+(\d+)x(\d+)\s+(portrait|landscape)"
                        % re.escape(key), man)
        check("  %s matches CARD_MANIFEST" % key,
              bool(row) and (int(row.group(1)), int(row.group(2)),
                             row.group(3) == "landscape")
              == (cols, rows, d["landscape"]))
        check("  %s is printed in a print-and-play" % key, key in _packed)

# AND THE OTHER WAY ROUND: a stem in pack.GAMES that is not a deck
# prints nothing and says so only in PNP_CONTENTS.txt, as a MISSING
# line nobody reads. A rename on one side alone fails here instead.
_cat_keys = {d["sheet"].replace("_TTS.png", "")
             for _g in cat for d in cat[_g]["decks"]}
check("  every deck pack.py prints is a deck that exists",
      not (_packed - _cat_keys), "not decks: %r" % sorted(_packed - _cat_keys))

# HOW MANY CARDS THE SET SAYS IT HAS, in the two places it says it out
# loud: each rulebook's Components list and the README's table. Both
# were wrong on 2026-12-10 and nothing had ever compared them. README
# advertised 60 / 57 / 51 / 74 against a real 58 / 56 / 54 / 80, stale
# from four different dates; aos.html called the Technicians "6
# Experimental Technician cards" when there are three double-sided
# cards carrying six Technicians, so a player counting what came out of
# the printer was three short; and nrj.html's list simply had no line
# for the five Imposter cards, which is the deck its own finale is
# named after.
#
# THE NUMBERS ARE SUMMED FROM THE PROSE, not from a total written
# alongside it. A "<!-- CARDS 58 -->" marker would be a second place to
# keep current and could agree with the catalog while the sentence a
# player reads said something else. Every integer in a Components <li>
# counts if a card noun follows it before the next integer does, which
# is what makes "20 Experiment cards and 1 Wake-Up card" 21 while "16
# Splice cards (4 each of ...)" stays 16 and "the 3 stat dice" is not a
# card at all. Reword a line past that and this fails rather than
# drifting, which is the safe direction.
_CARD_NOUN = re.compile(r"\b(cards?|mats?)\b", re.I)


def _components_total(path):
    s = text(path)
    i = s.index("<h2>Components</h2>")
    block = s[i:s.index("</ul>", i)]
    total = 0
    for li in re.findall(r"<li>(.*?)</li>", block, re.S):
        t = _unescape(re.sub(r"<[^>]*>", " ", li))
        t = " ".join(t.replace("\u2011", "-").split())
        nums = list(re.finditer(r"\b(\d+)\b", t))
        for k, m in enumerate(nums):
            end = nums[k + 1].start() if k + 1 < len(nums) else len(t)
            if _CARD_NOUN.search(t[m.end():end]):
                total += int(m.group(1))
    return total

_real = {g: sum(len(d["cards"]) for d in cat[g]["decks"]) for g in cat}
for _g, _f in (("bat", "rules/bat.html"), ("nap", "rules/nap.html"),
               ("aos", "rules/aos.html"), ("nrj", "rules/nrj.html")):
    _t = _components_total(_f)
    check("  %s's Components list adds up to its %d cards" % (_g.upper(), _real[_g]),
          _t == _real[_g], "the list adds up to %d" % _t)

_adv = dict((m.group(1).lower(), int(m.group(2))) for m in
            re.finditer(r"\*\*(BAT|NAP|AoS|NRJ)\*\*[^|]*\|\s*(\d+) cards",
                        text("README.md")))
check("  the README advertises the card counts the set really has",
      _adv == _real, "README %r, real %r" % (_adv, _real))

print()
print("BAT - rules and app")
jb = text("playtest/dist/bat.js")
jr = text("playtest/dist/bat_rules.js")
hb = text("rules/bat.html")
_ORDER = ("Easy", "Standard", "Hard", "Nobulous")

check("...and the node harness exists and names what it is for",
      "test_bat_rules" in text("playtest/test_bat_rules.js")[:400]
      or "rules checks pass" in text("playtest/test_bat_rules.js"),
      "playtest/test_bat_rules.js is missing or says nothing")

for _name, _want in (("PARTS_DECK", sorted(set(
                          _brev["PARTS_AT_SETUP"].values()))[0]),
                     ("EXPERIMENTS_DEALT", _brev["EXPERIMENTS_DEALT"]),
                     ("WAKEUP_PACKET", _brev["WAKEUP_PACKET"]),
                     ("PROTO_HP", _brev["SHARED_HP_START"]),
                     ("NO_GRAFT_CAP", _brev["NO_GRAFT_CAP"]),
                     ("GRAFT_REVEAL", _brev["GRAFT_REVEAL"]),
                     ("TARGET_FLOOR", _brev["TARGET_FLOOR"]),
                     ("PASS_RECOVERY_BONUS",
                      _brev["PASS_RECOVERY_BONUS"])):
    _m = re.search(r"var %s = (\d+);" % _name, jr)
    check("  bat_rules.%s is batrev's %r" % (_name, _want),
          bool(_m) and int(_m.group(1)) == _want,
          "lab %s" % (_m and _m.group(1),))


# OPENING_RECOVERY LEFT THAT LOOP ON 2026-12-03, and this is where it went.
# The hero moved it - 2 dice at the Wake-Up became 3 - and playtest/dist is
# FROZEN at 2026-11-25, so the lab's 2 is right for the game the lab plays
# and wrong for the one that ships. A rule with live owners is pinned to the
# live owners, which is what AGENTS.md says and what the lab's freeze means.
#   THE EIGHT STILL IN THAT LOOP ARE A TRAP WITH A DATE ON IT. They agree
# with the lab only because the hero did not move them; the next dial it
# moves fails there as a LAB mismatch, which reads as the lab being wrong
# rather than as the loop asking a file that stopped being an owner.
_bat_src = text("rules/bat.html")
check("rules/bat.html recovers batrev's dice at the Wake-Up transition",
      "Recover <b>%d</b> exhausted dice" % _shipped("OPENING_RECOVERY")
      in _bat_src,
      "the book does not say Recover %d" % _shipped("OPENING_RECOVERY"))
check("...and the mod's battle overlay says the same number",
      "then recover %d." % _shipped("OPENING_RECOVERY") in text("tts/lua.lua"),
      "the overlay does not say recover %d" % _shipped("OPENING_RECOVERY"))

# THE ROUNDS ARE PER RUNG NOW, so the book cannot print one number. It has
# to print the sentence that makes the clock a loss condition, and the
# table above is what holds the four values.
check("rules/bat.html: the clock is a loss condition",
      "rounds are used up" in _RULES["bat"]
      and "the Rats lose" in _RULES["bat"]
      and "8 rounds" not in hb and "eight rounds" not in hb)
check("rules/bat.html: Splice met in one attack",
      "one attack" in hb.lower())
check("rules/bat.html: no commit cap left",
      "up to 6 dice" not in hb.lower())
# HEALTH IS WHAT A BLOW STRIPS FIRST, and the book has to say the ORDER.
#
# It said "optional, hold part of the Health on it and spend that first",
# which with a track of Splices THEN Health put it last but one - and its
# whole purpose is that the Splices shelter behind it. Jon's framing,
# 2026-11-12: Health and a core Health are two independent stats, and
# damage has to get past the Health AND every Splice to reach the core.
# Three things have to hold together, so three things are checked.
#
# AND THE STAT IS CALLED HEALTH, after the card it stands on. It was "the
# Tyrant's outer layer" until 2026-11-18; the term is retired, and the
# retirement is an invariant here rather than a tidy-up somebody has to
# remember - two glosses on one stat is how the Encounters/Experiment
# split started.
# HEALTH AND THE CORE HEALTH ARE BOTH RETIRED. The old Tyrant has no
# Health at all now - its bulk IS its wall of Splices - and the one Health
# track in the game is the PROTOTYRANT's, shared by all four Rats. The
# retirement is an invariant rather than a tidy-up, for the same reason the
# "outer layer" wording was: two glosses on one stat is how the
# Encounters/Experiment split started.
# AND THE TRACK CARD IS OUT OF THE BOOK, 2026-11-22. The component, the
# Wake-Up step that stood a die on it and the Fine-tuning sentence that
# offered its fifteenth space all went; what is left is a number you
# keep, which is what every other count in the set already is.
check("rules/bat.html: one shared Health, and the Tyrant's own Health is retired",
      # EITHER PREPOSITION, AND THE NUMBER IS DERIVED, 2026-12-01.
      # "at 12" became "to 12" when the sentence moved to the chip
      # dial - and tts/build_mod.py's notebook has said "Health to 12"
      # all along, so the book now matches the mod rather than
      # disagreeing with it. The 12 used to be typed right here while
      # the rulenum below read it out of batrev; it is derived now, so
      # there is one fewer copy of a number this file exists to own.
      re.search(r"Prototyrant&rsquo;s <b>Health</b> (?:at|to) <b>%d</b>"
                % _brev["SHARED_HP_START"], hb)
      and "Health track card" not in hb
      and "Health track has 15 spaces" not in hb
      # THE RETIRED NAMES, not the live one. A blind rename turned this
      # into "Health" not in hb, which can never pass in a book whose
      # subject is a Health track - and a check that cannot pass is worse
      # than none, because it hides the ones that can.
      #   "Buff HP" CAME OFF THIS LIST ON 2026-12-01, Jon's call: the
      # book may call the dial Buff HP, and the simulation may call it
      # whatever it likes, because those are two different layers and
      # banning the string conflated them. WHAT THIS CHECK IS ACTUALLY
      # FOR SURVIVES: the confusion of 2026-11-12 was between TWO STATS,
      # the printed game's core Health and the Tyrant's Buff HP, not
      # between two names for one stat - and the arms around this one
      # still pin that there is exactly one. The single derived number,
      # the absent track card, the absent 15-space track, "core Health",
      # the Tyrant Health column and "layers" are all still refused.
      #   WHAT IS NOT PINNED YET is the rename itself, because it has
      # nothing to rename: the book still says Health and the dial only
      # BECOMES Buff HP alongside the Prototyrant ability cards, which
      # are not built. When they are, this check wants a new arm saying
      # the book names that number ONCE - and that arm cannot be written
      # against a mechanism that does not exist, so it is not guessed at
      # here.
      and "core Health" not in hb
      and "Tyrant Health</th>" not in hb
      and not re.search(r"\blayers?\b", hb, re.I))
# ...AND IT IS THE NUMBER batrev STARTS IT AT. Read out of the Wake-Up
# step, which is the one sentence in the book that sets it.
rulenum("bat", r"Prototyrant.s Health (?:at|to) (\d+)",
        _brev["SHARED_HP_START"], "the Prototyrant's starting Health")
check("...and batrev pools it rather than tracking a Health per Rat",
      _brev["SHARED_HP"] is True, "SHARED_HP=%r" % (_brev.get("SHARED_HP"),))
# AND THE ORDER IS PRINTED, in the sentence that lists the track. Read out of
# the sentence rather than matched as a phrase, so saying it differently
# still passes and saying it backwards does not.
# BY POSITION IN THE SENTENCE, NOT BY MEMBERSHIP. The first version of
# this read `[w for w in ("Health", "Splices", "core Health") if w in
# sentence]`, which sorts by the TUPLE's order and not the text's - so it
# passed with the sentence printed backwards. Mutation-tested both ways now.
# THERE IS NO DAMAGE ORDER LEFT TO PRINT. The Tyrant track - Health, then
# five Splices, then a core dial - is gone with the printed game. One
# Splice faces the Rats at a time, and the only thing damage can reach is
# that Splice. What the book has to say instead is that nothing carries:
# the old order let a blow run on through the wall.
check("...and no damage order survives, because only one Splice is exposed",
      "the top Splice" in _RULES["bat"]
      and "Nothing carries over to the next" in _RULES["bat"]
      and "Tyrant track" not in hb)
# AND THE MODEL RUNS THAT ORDER. The book could say it while damage_tyrant
# went straight to the Splices; this is the call site, not a table entry.


def _method(rel, name):
    """One method's source, from its def to the next def at that indent.

    A CALL SITE, NOT A TABLE ENTRY. AGENTS.md is explicit about this trap:
    three coverage claims have passed while the card did nothing because the
    predicate counted entries in a table. A layer value in DIFFICULTY proves
    nothing about whether damage ever touches it, so the claim below is
    about the inside of the function that would have to.
    """
    src = text(rel)
    m = re.search(r"^(\s*)def %s\(" % re.escape(name), src, re.M)
    if not m:
        return ""
    indent = m.group(1)
    rest = src[m.end():]
    nxt = re.search(r"^%sdef " % re.escape(indent), rest, re.M)
    return rest[:nxt.start()] if nxt else rest


_dmg = _method("simulation/bat.py", "damage_tyrant")
check("...and simulation/bat.py damages the layer before any Splice",
      "self.buff -= take" in _dmg
      and "if self.buff > 0 or dmg <= 0:" in _dmg
      and _dmg.index("self.buff") < _dmg.index("for s in self.track()"),
      "damage_tyrant does not strip the layer before the Splices")

print()
print("NRJ - the five Imposters")
# The lab enforces the ten abilities as of 2026-10-31, so the ability TEXT is
# now live data and not decoration: suite.js renders it as innerHTML, which
# is why NRJ_IMPOSTERS carries build_nrj.py's strings verbatim - <i> tags,
# entities and all - and why this compares them character for character.
# Before this, the lab had no Imposter picker at all.
js_imp = js_literal("playtest/dist/suite.js", "NRJ_IMPOSTERS")
gen_rows = gr["IMPOSTERS"]
bad = []
for k, (name, _role, side, when, ability, at, _fl) in enumerate(gen_rows):
    if k >= len(js_imp):
        break
    a = js_imp[k]
    for field, want, got in (("name", name, a["name"]), ("side", side, a["side"]),
                             ("when", when, a["when"]),
                             ("ability", ability, a["ability"]),
                             ("text", at, a["text"]),
                             ("sprite column", k // 2, a["i"]),
                             ("id", "%d%s" % (k // 2, side), a["id"])):
        if want != got:
            bad.append("%s %s: card %r, lab %r" % (ability, field, want, got))
# All five print the finale's own statline. A per-Imposter statline would
# make the choice a difficulty dial, which is the one thing it may not be.
check("the cards print one statline, 5 HP / 2 STR / 3 REC",
      tuple(gr["IMP_STATS"]) == (5, 2, 3), "%r" % (gr["IMP_STATS"],))
# The lab keys every ability off `key`, and `per`/`uses` is how it counts
# them, so a duplicate key or a zero-use active side would silently disable
# one of the ten.
keys = [a["key"] for a in js_imp]
bad = [a["ability"] for a in js_imp
       if (a["per"] == "passive") != (a["when"] == "Passive")
       or a["per"] != "passive" and a["uses"] < 1
       or a["when"].startswith("Twice") and a["uses"] != 2
       or a["when"] == "Once per Session" and a["per"] != "session"]
# The Understudy is the only one who spends Candidates, in the cards, the
# rules and now the lab.
cost = [a["ability"] for a in js_imp if a.get("cost")]
# THE SAME DEMAND, THE OTHER WAY ROUND, and from the lab's own table
# rather than the generator's - see THE FIVE IMPOSTERS above. The
# hyphen normalisation stays: the cards set an ability name with a
# plain hyphen and the book used a non-breaking one, so a check that
# did not normalise would pass on a name that really was still there.
nrjh = text("rules/nrj.html").replace("&#8209;", "-").replace(u"‑", "-")
back = [a for (_n, _r, _s, _w, a, _t, _f) in gen_rows if a in nrjh]
check("rules/nrj.html carries no ability text of its own", not back,
      "%r" % (back,))

print()
print("Card geometry - gen.py vs catalog.json vs the lab")
# The lab has to know a sheet's cell size and the cream margin inside it to
# place a preview. It used to assume them, as 200 DPI pixel literals, and
# went on assuming them through the move to 300 DPI on 2026-10-30 - the
# ratios are close enough that the preview merely cropped the card's whole
# margin away instead of breaking outright. gen.py owns the numbers now and
# build_catalog.py publishes them per deck; this is what keeps that true.
gen_src = text("generator/gen.py")
check("gen.py's CSS insets the card by CARD_INSET_MM, not a literal",
      "inset:%fmm" in gen_src and "CARD_INSET_MM = " in gen_src)
_g = {}
for _line in gen_src.splitlines():
    for _k in ("PORTRAIT", "LANDSCAPE", "DPI", "CARD_INSET_MM"):
        if _line.startswith(_k + " = "):
            _g[_k] = ast.literal_eval(_line.split(" = ", 1)[1].strip())
with io.open(os.path.join(ROOT, "playtest", "dist", "catalog.json"),
             encoding="utf-8") as _fh:
    _cat = json.load(_fh)
_decks = [d for _game in _cat.values() for d in _game["decks"]]
_have = [d for d in _decks if "cell" in d and "gutter" in d]
check("every catalog deck publishes its cell size and gutter",
      len(_have) == len(_decks), "%d of %d" % (len(_have), len(_decks)))


def _want_gutter(d):
    """The 2mm inset is physical, so at a cell's own scale it is that
    fraction of the card's width - which survives fit_tts shrinking a sheet
    (NAP Assignments are 1000x714 where every other portrait deck is
    750x1050, and its gutter is 22px rather than 24)."""
    mm = (_g["LANDSCAPE"] if d["landscape"] else _g["PORTRAIT"])[0]
    return int(round(d["cell"][0] * _g["CARD_INSET_MM"] / mm))


_off = ["%s %s vs %s" % (d["sheet"], d["gutter"], _want_gutter(d))
        for d in _have if abs(d["gutter"] - _want_gutter(d)) > 1]
check("each gutter is gen.py's %.1fmm inset at that cell size"
      % _g["CARD_INSET_MM"], not _off, "; ".join(_off[:3]))
_square = [d["sheet"] for d in _have
           if (d["cell"][0] > d["cell"][1]) != bool(d["landscape"])]
check("every cell's shape agrees with the deck's orientation", not _square,
      "%r" % (_square,))
_sj = text("playtest/dist/suite.js")

print()
print("Card titles - the gap between measuring and rendering")
# hdr_fit reserves a second line of header when a title wraps, because
# WeasyPrint sizes the flex header from one line and the body then covers
# the subtitle. It measures with PIL; WeasyPrint lays out with Pango, and
# PIL runs short. "Undocumented Dependencies" measured 99.86% of the
# available width on 2026-11-02, so nothing was reserved and Pango wrapped
# it anyway - the subtitle was cut in half on the printed card.
#
# TITLE_SAFETY is the margin that covers that gap, and gen.py records the
# measured size of the gap next to it. These checks hold the margin
# against the measurement and every printed title against the margin.
_FT_FONT = os.path.join(ROOT, "fonts", "DejaVuSans-Bold.ttf")
try:
    from PIL import ImageFont
    # EXERCISED, NOT MERELY IMPORTED. Pillow loads its FreeType binding
    # lazily, so `from PIL import ImageFont` succeeds and the first
    # truetype() call is where it dies - which is what happened on this
    # machine on 2026-11-09, when Windows Smart App Control started
    # blocking _imagingft.pyd for being unsigned. The suite died there
    # with a traceback, taking the summary and the 40 checks after it
    # with it, and read like a failure rather than a missing tool.
    ImageFont.truetype(_FT_FONT, 20).getlength("x")
except Exception as _ft_err:
    skip("card titles are clear of the measure/render gap",
         "no PIL text engine here (%s). Card art is rendered by "
         "WeasyPrint, not by this, so a rebuild is unaffected; only "
         "the title-width measurement is." % _ft_err.__class__.__name__)
else:
    _gs = text("generator/gen.py")
    # gen.py renders on import, so its constants are read out of the source
    # rather than imported. HDR_STYLES is spelled out as a literal there so
    # this can read it; if that stops being true, this check stops running
    # rather than quietly measuring the default style for every deck.
    _gv = {}
    for _n in ast.parse(_gs).body:
        if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) \
                and _n.targets[0].id in ("PORTRAIT", "LANDSCAPE", "DPI",
                                         "CARD_INSET_MM", "TITLE_SAFETY",
                                         "TITLE_PANGO_RATIO", "HDR_PAD",
                                         "HDR_STYLES"):
            try:
                _gv[_n.targets[0].id] = ast.literal_eval(_n.value)
            except ValueError:
                pass
    _pt_mm = 25.4 / 72.0
    _border = 0.5 * _pt_mm
    _fdir = os.path.join(ROOT, "fonts", "DejaVuSans-Bold.ttf")

    _missing = [_k for _k in ("HDR_STYLES", "HDR_PAD", "TITLE_SAFETY")
                if _k not in _gv]
    check("gen.py still declares the header styles this check reads",
          not _missing, "cannot literal_eval: %r" % (_missing,))

    def _limit(deck):
        """The title's room in px, in the style this deck really prints."""
        _size = _gv["LANDSCAPE"] if deck["landscape"] else _gv["PORTRAIT"]
        _extra = _gv["HDR_STYLES"][deck.get("hdr", "")][2]
        return ((_size[0] - 2 * _gv["CARD_INSET_MM"] - 2 * _border
                 - 2 * _gv["HDR_PAD"][2] - _extra) * _gv["DPI"] / 25.4)

    def _width(name, pt):
        _px = max(8, int(round(pt * _pt_mm * _gv["DPI"] / 25.4)))
        return ImageFont.truetype(_fdir, _px).getlength(name)

    def _printed_pt(name, deck):
        """Mirror of gen.title_cls: the largest rung that keeps one line."""
        _ladder = _gv["HDR_STYLES"][deck.get("hdr", "")][0]
        for _pt, _c in _ladder[:-1]:
            if _width(name, _pt) <= _limit(deck) * _gv["TITLE_SAFETY"]:
                return _pt
        return _ladder[-1][0]

    # A deck whose build script overrides the header sizes or padding
    # without declaring a style here is a deck measured as something it is
    # not - which is how AoS shipped 3px deeper than the rest of the set.
    _styles = set()
    for _game in _cat.values():
        for _d in _game["decks"]:
            _styles.add(_d.get("hdr", "\u2014 not published"))
    _unknown = sorted(_styles - set(_gv["HDR_STYLES"]))
    check("every deck names a header style gen.py defines",
          not _unknown, "unknown: %r" % (_unknown,))

    # Titles are sized by measurement now, so they sit wherever they fit
    # rather than in a tidy band well clear of the cut. What keeps them
    # safe is no longer distance from the edge - it is that TITLE_SAFETY
    # is below the reciprocal of the worst Pango-over-PIL ratio actually
    # measured across the set. Re-measure (gen.py says how) and update
    # TITLE_PANGO_RATIO if the fonts or the sizes change.
    _ratio = _gv.get("TITLE_PANGO_RATIO")
    check("TITLE_SAFETY %.3f covers the measured Pango gap of %sx"
          % (_gv["TITLE_SAFETY"], _ratio),
          _ratio is not None and _gv["TITLE_SAFETY"] <= 1.0 / _ratio,
          "needs <= %.4f" % (1.0 / _ratio) if _ratio else "gen.py has no ratio")

    _worst = (0.0, "")
    for _game in _cat.values():
        for _d in _game["decks"]:
            if _d.get("hdr", "") not in _gv["HDR_STYLES"]:
                continue
            _lim = _limit(_d)
            for _c in _d["cards"]:
                _nm = _c["name"]
                _r = _width(_nm, _printed_pt(_nm, _d)) / _lim
                if _r > _worst[0] and _r <= _gv["TITLE_SAFETY"]:
                    _worst = (_r, _nm)
    check("widest safe title is %.1f%% of the line, margin %.1f%% to the %d%% cut"
          % (_worst[0] * 100, (_gv["TITLE_SAFETY"] - _worst[0]) * 100,
             _gv["TITLE_SAFETY"] * 100), True, _worst[1])

    # Every header in the set is one depth, so a row of face-up cards lines
    # up. Two things have to hold for that. Every title must fit on ONE
    # line, because hdr_fit returns gen.HDR_H_MM for one line and a deeper
    # header for two - a title that wraps is a title that breaks the row.
    # And HDR_H_MM must be the DEEPEST style's one-line header, since
    # min-height is a floor: a header whose content does not fit grows past
    # it, which is what AoS's 11.6pt titles did.
    check("gen.py gives every header one depth (HDR_H_MM)",
          "HDR_H_MM = " in _gs and "min-height:%.2fmm' % HDR_H_MM" in _gs)
    _deepest = max((_l[0][0], _s, _k) for _k, (_l, _s, _p) in _gv["HDR_STYLES"].items())
    check("HDR_H_MM is taken from the deepest style (%r, %.1fpt/%.1fpt)"
          % (_deepest[2], _deepest[0], _deepest[1]),
          "HDR_H_MM = max(" in _gs and "HDR_STYLES.values()" in _gs)
    _wrap = []
    for _game in _cat.values():
        for _d in _game["decks"]:
            if _d.get("hdr", "") not in _gv["HDR_STYLES"]:
                continue
            _lim = _limit(_d)
            for _c in _d["cards"]:
                _nm = _c["name"]
                if _width(_nm, _printed_pt(_nm, _d)) > _lim * _gv["TITLE_SAFETY"]:
                    _wrap.append(_nm)
    check("every card title fits on one line at its printed size",
          not _wrap, "%d wrap: %r" % (len(_wrap), _wrap[:3]))

print()
print("BODY TEXT, FOOTERS AND FLAVOUR - ONE OWNER")
# build_aos.py used to set its own body, subhead, footer and flavour sizes
# in its BIG stylesheet while the other three families printed gen.py's
# smaller base set, so a row of face-up cards from different families did
# not read as one game. On 2026-11-03 AoS's sizes became the base ones for
# everybody. The way that comes undone is quiet: a build script setting one
# of these sizes for itself again, or a card hand-rolling an italic flavour
# div instead of using the class. Both are caught here.
_genss = text("generator/gen.py")
_BODY = (('.txt', '9.4pt'), ('.sub', '7.2pt'), ('.ftr', '6.8pt'),
         ('.flavor', '7.1pt'))
_FAMILIES = ("generator/build_bat.py", "generator/build_nap.py",
             "generator/build_aos.py", "generator/build_nrj.py")

for _sel, _pt in _BODY:
    check("gen.py sets %-8s at %s" % (_sel, _pt),
          re.search(re.escape(_sel) + r"\s*\{[^}]*font-size:" + re.escape(_pt),
                    _genss) is not None)
check("flavour is italic and grey, not near-black",
      bool(re.search(r"\.flavor\s*\{[^}]*font-style:italic", _genss)) and
      bool(re.search(r"\.flavor\s*\{[^}]*color:#6f675a", _genss)))

# `.txt.sm` is deliberately NOT scaled with `.txt`: it is the reduced size
# for a secondary line (the NAP Credit note, the NRJ Exhibit Reward), and
# leaving it at 7.4pt is what keeps the Exhibit Reward the same size it was
# signed off at. Asserted so that scaling it becomes a decision rather than
# a tidy-up.
check("gen.py keeps .txt.sm at 7.4pt",
      re.search(r"\.txt\.sm\s*\{[^}]*font-size:7\.4pt", _genss) is not None)

_reowned = []
for _rel in _FAMILIES:
    _src = text(_rel)
    for _sel, _pt in _BODY:
        # `.txt.sm`/`.txt.c` would match `.txt`, so require the brace.
        if re.search(re.escape(_sel) + r"\s*\{[^}]*font-size", _src):
            _reowned.append("%s sets %s" % (_rel.split("/")[-1], _sel))
check("no build script sets a body size for itself",
      not _reowned, repr(_reowned))

_inline = [_r.split("/")[-1] for _r in _FAMILIES
           if "font-style:italic" in text(_r)]
check("no card hand-rolls an italic flavour div",
      not _inline, "still inline in %r" % (_inline,))

_noclass = [_r.split("/")[-1] for _r in _FAMILIES
            if 'class="flavor' not in text(_r)]
check("all four families print flavour through the class",
      not _noclass, "not using it: %r" % (_noclass,))

print()
print("THE RULEBOOKS THE APP SERVES, AND THE RULES IT RESTATES")
# THE RULEBOOK NAMES, kept because two checks further down read them: the
# PDF ladder check just below and the lab's index.html link list.
#
# WHAT USED TO BE HERE was the lab's deployment copies of these PDFs held
# against rules/*.pdf, and it was dropped on 2026-11-25 with the other 70
# lab checks. It outlived them by a few hours for a reason worth writing
# down: IT CAN ONLY FAIL ONCE A RULEBOOK IS REBUILT, and none had been
# rebuilt that day, so it passed the cull by being quiet rather than by
# being live. The first `cd rules && python build.py` after the freeze
# failed it on three books at once.
#
# It cannot come back while the lab is frozen: it asks the frozen
# interface to track every rules edit, which is the one thing the freeze
# says not to do. The ?v= content-hash check near the end of this file is
# NOT the same check - its _books comes out of the mod's save JSON and
# holds the TTS notebook's URLs against the bytes on disk, which is live
# and stays.
#
# AND IT CAUGHT ONE REAL THING ON ITS WAY OUT. rules/AoS_Rulebook.pdf was
# 907 bytes short of its own HTML: the AoS install rule went into
# rules/aos.html earlier on 2026-11-25 and `rules/build.py` was never run
# after it, so the shipped AoS PDF - and the copy the mod serves - printed
# the old "no failed elements" rule. Nothing else checks a PDF against its
# HTML; the comment that used to sit here said so, and said the test is to
# run the build and see whether it rewrites anything. It is still the test.
_books = ("BAT_Rulebook.pdf", "NAP_Rulebook.pdf", "AoS_Rulebook.pdf",
          "NRJ_Campaign_Supplement.pdf")
# THE TWO REROLLS THAT ARE NOT THE BASE GAME'S, AND ARE MEANT.
#
# 20 Strong rerolls MISSES. BAT printed a sentence saying otherwise and
# it was deleted on 2026-11-10; AoS and NRJ print the same shape of
# sentence and Jon kept both, because in those two it is deliberate and
# the models run it. Which makes the sentences load-bearing: a later
# tidy-up pass that removes them for the reason BAT's went would leave
# the books describing a game nothing plays. This is what notices.
_aos_rules = text("rules/aos.html")
_aos_sim = text("simulation/aos.py")
_mode = re.search(r'^REROLL_MODE = "(\w+)"', _aos_sim, re.M)
check("AoS prints the full-element reroll, and aos.py runs it",
      "full reroll of that element" in _aos_rules
      and "roll all of them again" in _aos_rules
      and _mode and _mode.group(1) == "element",
      "rulebook %r, REROLL_MODE %r"
      % ("full reroll of that element" in _aos_rules,
         _mode and _mode.group(1)))
# THE FINALE TAKES UP THE MISSES, which is 20 Strong's rule and is
# what it always did. It used to SAY "any dice you have not applied",
# which is broader than both: a hit that found no Exhibit joins
# `unapplied` but is never thrown again, because the phase loop breaks
# the moment nothing is standing. Measured over 4000 finales, 15,812
# such hits and not one rethrow - so the book was reworded to the
# model rather than the model changed to the book.
#
# The old phrasing must not come back, in either place.
_nrj_rules = text("rules/nrj.html")
_fin_sim = text("simulation/finale.py")
# "ADD MORE IF YOU WANT" IS GONE TOO - 20 Strong already allows it, so
# the page does not restate it. The model still does it, and one line
# says both halves: `rolling = unapplied + take` is the misses rejoined
# PLUS whatever this phase just committed.
#
# WHAT THIS CHECK CANNOT DO is prove the model still commits in the
# second phase. That is behaviour, and this is a text match: a guard
# put on want_dice would leave every string here intact, and a
# mutation that did exactly that went through. The claim is therefore
# limited to what can fail - the two sentences, and the model line
# that answers them - and audit.py is where a behavioural version of
# it would belong.
check("the finale takes up the misses, as nrj.html now says",
      "take up the dice that missed" in _nrj_rules
      and "any dice you have not applied" not in _nrj_rules
      and "add more if you" not in _nrj_rules
      and "rolling = unapplied + take" in _fin_sim,
      "rulebook %r, model %r"
      % ("take up the dice that missed" in _nrj_rules,
         "rolling = unapplied + take" in _fin_sim))
# ...AND BAT NO LONGER PRINTS ONE, which is the other half of the same
# decision: its sentence went because nothing about BAT needed it.
check("...and BAT no longer prints a reroll rule of its own",
      "misses, hits or both" not in text("rules/bat.html"))

# AND EACH ONE IS THE LENGTH IT IS MEANT TO BE.
#
# BAT ran to four pages, the fourth holding eight lines and a footer.
# It is three now, and the thing that got it there is four lines of
# CSS in bat.html's own style block - so the next paragraph anybody
# adds puts it back, silently, in a PDF nobody re-opens. A page count
# is cheap to read and it is the only thing that notices.
#
# A BUDGET, NOT A MEASUREMENT. These are what each book SHOULD be, so
# a book that grows fails and a book that shrinks fails too - the
# second because a page that disappeared is a section that went
# missing, which is worth hearing about.
# NAP WENT TO FOUR ON 2026-11-12 and that is a budget rise, not a leak.
# The Assignment revision added a Demand-reward rule, a reward-timing box, a
# Setback box, an added-die box, a six-row rulings table and a rewritten
# coupon table to a book with about 10mm of blank paper left. Its style block
# is unchanged and still earns its keep - it is buying the fourth page now
# instead of the third, and loosening it costs a fifth.
# AOS WENT TO FOUR ON 2026-11-24, and that is a budget rise too. The
# Assembly redesign replaced the eight standalone Advanced Programs with
# eight double-sided Assemblies and brought three sections the book did not
# have: installing a Program in a Build slot, abandoning an unfinished
# Assembly, and a finale scored on one failed element across three concealed
# stages. It also rewrote setup and the whole endgame. Page 4 comes out about
# three-fifths full of rules the game now has, not of slack: the alternative
# to the fourth page was cutting a rule, not tightening a paragraph.
# AoS AND NRJ CAME DOWN A PAGE EACH on 2026-11-25, which is a budget CUT
# and the first one this file has recorded. Stripping design rationale,
# strategy and card-by-card text took about a page out of each of those two;
# BAT and NAP stayed where they were, NAP because its last column was full
# to the line either way. A shrink still fails here, so the next section
# that goes missing by accident is still caught.
# AND NAP CAME DOWN TO THREE ON 2026-12-10, which is the sentence above
# coming good: that last column was full to the line because of FINF, and
# taking FINF out of the rules emptied it. This check did its job twice
# over - it failed on the shrink, as designed, and the shrink was real.
#
# BUT IT DID NOT CATCH WHAT SHIPPED IN BETWEEN. For a few hours NAP was
# four pages where page 4 held NOTHING BUT THE FOOTER: the body ended on
# page 3 and .foot, a column-span:all block with a 5mm top margin, broke
# to a page of its own. The budget was 4 and the book was 4, so this
# passed, and so did everything else - a page blank but for one line is a
# valid PDF. Only a reader turning the page could tell, and that is how
# it was found. A PAGE COUNT CANNOT SEE THIS, which is the lesson: the
# number was right and the page was empty. rules/build.py now asks the
# question this cannot, by rendering each book again with the footer cut
# out and failing if that drops a page.
# AoS IS FIVE AND ITS NEIGHBOURS ARE THREE, and that is a budget raised
# deliberately rather than a book that grew. The attrition finale was a
# second book - four pages of its own - for as long as it was a DRAFT
# ending beside the shipped stages one, and for that whole time the book in
# the AoS bag described an ending no button had started. Folding it in on
# 2026-12-27 cost three pages here and saved a whole book; AoS is also the
# one game in the set with two reference tables to print, the eight
# missions and the nine Assembly effects.
# IT WAS SIX UNTIL 2026-12-30, when the finale section was cut from 1,650
# words to 1,306 - a four-paragraph framing passage that restated the
# numbered steps below it, two sidebars' worth of why-it-is-shaped-this-way,
# and the hand-worked derivation of a row this file's neighbour derives. NO
# RULE WENT: both book checks (build_aosfinale._book_check and
# aosatt.check) passed untouched across the cut, which is what licensed it -
# every sentence either of them pins is a sentence the trim could not
# reach. A PAGE BUDGET IS A CEILING ON PROSE AND NOT ON RULES, so lower it
# when the prose goes or it stops being a budget.
# AND NAP IS FIVE SINCE 2026-12-30, when the Master Adept was folded
# into rules/nap.html and the second book went. Two pages of that is
# a whole third phase - setup, turn, knowledge economy, a rotating
# clock and a second loss condition - and the finale section was
# trimmed on the way in, from 1,985 words standing alone to 1,579.
_PAGES = {"BAT_Rulebook.pdf": 3, "NAP_Rulebook.pdf": 5,
          "AoS_Rulebook.pdf": 5, "NRJ_Campaign_Supplement.pdf": 3}
try:
    import pypdf
except ImportError:
    skip("every rulebook is the length it is meant to be",
         "pypdf is not installed")
else:
    _long = []
    for _b, _want in sorted(_PAGES.items()):
        _f = os.path.join(ROOT, "rules", _b)
        if not os.path.exists(_f):
            _long.append((_b, "missing", _want))
            continue
        _got = len(pypdf.PdfReader(_f).pages)
        if _got != _want:
            _long.append((_b, _got, _want))
    check("every rulebook is the length it is meant to be",
          not _long, "%r" % (_long,))
    # BOTH FITS ARE RECORDED WHERE THEY LIVE, because each is a few
    # lines of CSS in one book's own style block and nothing else
    # says why the book is set differently from its neighbours.
    check("...and each squeezed fit is recorded where it lives",
          # BAT's marker changed with the 2026-11-20 rewrite, which is
          # itself the thing worth recording: the book is longer now and
          # the leading came down 1.31 -> 1.25 to hold three pages, with
          # 1.26 measured at four. The phrasing is free; what is checked
          # is that the measurement and the value it produced are both in
          # the book's own style block, where the CSS is.
          "PAGE COUNT IS MEASURED, NOT GUESSED" in text("rules/bat.html")
          and "1.26 with the spacing it had is four pages"
              in text("rules/bat.html")
          and "THREE PAGES, NOT FOUR" in text("rules/nap.html")
          and "FOUR PAGES, NOT SIX" in text("rules/nrj.html")
          and "line-height: 1.25" in text("rules/bat.html")
          and "line-height: 1.30" in text("rules/nap.html")
          and "line-height: 1.24" in text("rules/nrj.html"))
    # AND THE CREDIT LINE IS IN THE BOOK ITSELF, which nothing had ever
    # asked. .foot spans both columns, and a full-width band needs room
    # under BOTH of them - so when NRJ was squeezed to four pages
    # WeasyPrint had nowhere to put it and dropped it, silently. The
    # page count passed. The HTML still had the line in it, so every
    # check that reads the HTML passed too. What shipped was a rulebook
    # with "not affiliated with Chip Theory Games" nowhere on it.
    _nocredit = []
    for _b in sorted(_PAGES):
        _f = os.path.join(ROOT, "rules", _b)
        if not os.path.exists(_f):
            continue
        _txt = " ".join(" ".join(_p.extract_text()
                                 for _p in pypdf.PdfReader(_f).pages).split())
        if "not affiliated with Chip Theory Games" not in _txt:
            _nocredit.append(_b)
    check("every rulebook PDF carries the Chip Theory credit line",
          not _nocredit, "%r" % (_nocredit,))
    # ...AND NAP KEEPS THE SET'S TYPE SIZE. It fits at 8.3pt too, with
    # the same room to spare, which would have made it the one book
    # set smaller than the other three. The margin does the work
    # instead, and this is what stops a later tidy-up swapping them
    # back the other way.
    #
    # THE MARGIN WENT 11mm -> 9.5mm ON 2026-12-10 and the pin moved with
    # it. That is the same mechanism one step further, not a new one:
    # style.css starts at 14mm/13mm, so this book has always bought its
    # page here. It bought 20mm of slack where it had 1mm, after FINF
    # left the rules and the book shrank onto a page it did not quite
    # fit.
    #
    # AND THIS CHECK EARNED ITS KEEP THAT DAY. Leading was tried first -
    # 1.30 -> 1.29 buys 18mm on its own - and this is what refused it.
    # The type is what NAP has agreed not to trade, and "font-size" not
    # in the file does not cover leading, so the pinned line-height in
    # the squeezed-fit check above is the half that caught it. Both
    # halves are load-bearing; neither alone would have.
    check("...and NAP buys its page with margin, not with smaller type",
          "font-size" not in text("rules/nap.html")
          and "margin: 9.5mm" in text("rules/nap.html"))

    # AND THE SHIPPED PDF IS THE ONE ITS HTML BUILDS. Every check above
    # this one reads the HTML; the PDF is what a player opens, and
    # nothing compared the two. NRJ_Campaign_Supplement.pdf was
    # committed stale on 2026-11-12 - the Tier I split sentence had been
    # corrected in rules/nrj.html the same day and the book in the tree
    # still printed the wrong four numbers. The page count passed,
    # because a stale book is exactly as long as a fresh one.
    #
    # DERIVED FROM nap.LEVELS, both of them, so this cannot be satisfied
    # by a book that prints any ladder but the current one. The strings
    # are what pypdf really extracts from the two places the ladder is
    # printed: NAP's difficulty table, and the Tier I row of the
    # supplement that says what each rung ends up holding.
    # ITS OWN NAME, NOT _stale: the copy check 60 lines below reads a
    # _stale built at line 1894, and a second list by that name here
    # emptied it and made that check pass with the lab's copies really
    # out of date. A check that cannot fail is worse than no check.
    _pdf_stale = []
    _want_pdf = {
        # ONE CLAIM SINCE 2026-12-10, NOT TWO. The second was the Setup
        # step's prose copy of the Setback counts - "2, 3, 3 or 5 of the
        # 6" - which Jon removed from the book that day; see the note at
        # the retired check beside the ladder comparisons. The claim that
        # remains is the DIFFICULTY TABLE, all four Credit/Setback pairs
        # derived from nap.LEVELS, so the shipped PDF is still pinned to
        # the ladder the model plays and a stepped count still fails here.
        "NAP_Rulebook.pdf": [
            " ".join("%s %d Credits %d" % (l, sn["LEVELS"][l][0],
                                           sn["LEVELS"][l][1])
                     for l in ("Easy", "Standard", "Hard", "Nobulous")),
        ],
        "NRJ_Campaign_Supplement.pdf": [
            "Easy 3 Following and %d base, Standard 3 and %d, Hard 3 and "
            "%d, Nobulous 3 and %d" % tuple(
                max(0, sn["LEVELS"][l][1] - 3)
                for l in ("Easy", "Standard", "Hard", "Nobulous")),
        ],
        # ADDED 2026-11-25, because this book had been stale for hours and
        # nothing here could see it. Only NAP's ladder and NRJ's split were
        # ever extracted from a shipped PDF, so AoS's book was checked for
        # its page count and its fonts and for nothing it says. The install
        # rule had changed in rules/aos.html that morning and the PDF - and
        # the copy the mod serves - still printed the old one.
        #
        # TWO CLAIMS, both derived rather than typed: the deck mix out of
        # simulation/aos.py's LEVELS, which is the four-column table the
        # rules print, and the finale's threshold out of FINALE_ALLOWED.
        #
        # THE CLAIM QUOTES THE WIN SENTENCE, not the phrase on its own, and
        # that is the whole point of its shape. "no failed elements" is not
        # a wording this rule ever had to itself - the Program REWARD
        # genuinely requires a clean run and says so in three places - so a
        # predicate looking for that phrase alone would pass on prose about
        # a different rule, in the book that had just gone stale. AGENTS.md
        # says to write a claim a NAME cannot satisfy; this is the same
        # trap one step along.
        #
        # AND IT WAS KEYED ON THE WRONG DIAL UNTIL 2026-12-09. The sentence
        # is the FINALE's, and it was built from INSTALL_REQUIRES, which is
        # the install bar - a different rule that happened to read "at most
        # one failed element" while the finale also forgave one. Two
        # independent numbers sharing a phrase by coincidence, and the
        # moment the finale went to two the check asked this book to print
        # the install rule's wording in the win sentence. The install bar
        # has its own checks; this one belongs to FINALE_ALLOWED.
        "AoS_Rulebook.pdf": [
            " ".join(
                ("%s " % l) + " ".join(str(n) for n in sa["LEVELS"][l])
                for l in ("Easy", "Standard", "Hard", "Nobulous")),
            # THE WIN SENTENCE MOVED OFF FINALE_ALLOWED on 2026-12-27.
            # It was "Come out of the finale with at most two failed
            # elements and at least 1 Health", derived from that dial -
            # which still scores the STAGES ending the model carries, and
            # which this book no longer describes. What the printed book
            # owes a reader now is the attrition win condition, and the
            # loss a player is most likely to assume backwards.
            "Complete every mission the difficulty demands and you have won",
            "an empty pool is not a loss",
        ],
    }
    for _b, _wants in sorted(_want_pdf.items()):
        _f = os.path.join(ROOT, "rules", _b)
        if not os.path.exists(_f):
            _pdf_stale.append("%s is missing" % _b)
            continue
        _txt = re.sub(r"\s+", " ",
                      " ".join(_p.extract_text()
                               for _p in pypdf.PdfReader(_f).pages))
        for _w in _wants:
            if _w not in _txt:
                _pdf_stale.append("%s does not print %r" % (_b, _w))
    check("every shipped rulebook PDF prints the current ladder",
          not _pdf_stale, "; ".join(_pdf_stale[:3]))

# THE RULEBOOKS ARE WELL-FORMED WHERE IT SHOWS. Lists only: a nested
# <li> or text loose inside a list silently renumbers a sequence, and
# tag counts do not catch it because the nesting is balanced.
class _ListShape(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag == "li" and self.stack and self.stack[-1] == "li":
            self.bad.append("<li> inside <li> at line %d" % self.getpos()[0])
        if tag in ("ol", "ul", "li"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("ol", "ul", "li") and tag in self.stack:
            while self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if (data.strip() and self.stack
                and self.stack[-1] in ("ol", "ul")):
            self.bad.append("loose text in <%s> at line %d: %r"
                            % (self.stack[-1], self.getpos()[0],
                               data.strip()[:40]))


_shape = []
for _g in ("bat", "nap", "aos", "nrj"):
    _lp = _ListShape()
    _lp.feed(text("rules/%s.html" % _g))
    _shape += ["%s.html: %s" % (_g, b) for b in _lp.bad]
check("no rulebook nests a list item or strands text in a list",
      not _shape, "; ".join(_shape[:3]))

_idx = text("playtest/dist/index.html")
_linked = [_b for _b in _books if _b in _idx]

# BAT's two armors are not mirror images of each other, and a HANDOFF
# paragraph claimed they were for three days because nothing held the claim
# against the book. These pin the four facts that distinguish them. If a
# rewording trips one, read rules/bat.html and HANDOFF 9a0000000 before
# "fixing" the check - the rule is the thing being protected, not the
# phrasing.
_bat = text("rules/bat.html")
# TWO NEEDLES MOVED 2026-12-16, to Jon's rewording of the same two rules,
# and the comment above is why they moved rather than the book moving
# back. "A Splice does not chip" is now "A Splice cannot take partial
# damage" - the same rule in plainer words - and the Armor box that
# damage" - the same rule in plainer words. THE OTHER TWO DID NOT MOVE,
# and the book came back to them instead, because both rules had been
# deleted and restated NOWHERE: "Nothing carries over" (a blow short of
# the exposed Splice is wasted, which a player not told so will assume
# otherwise) and "whatever the blow was worth" (a graft absorbs any blow
# that does not destroy it - the book had kept the destroy half and lost
# the absorb half). Each went back as one sentence in Jon's own register
# rather than by reinstating the Armor box he deleted.

for _label, _needle in (
        ("a Splice does not chip", "A Splice cannot take partial damage"),
        ("a graft has no threshold to meet", "whatever the blow was worth"),

        ("nothing carries past the exposed Splice", "Nothing carries over")):

    check("rules/bat.html still says %s" % _label, _needle in _bat)
# AND IT NO LONGER SAYS THE OPPOSITE. A broken Splice's remainder used to
# run on into the next one and into the core Health behind it; in this
# design a blow either meets the exposed Splice or is wasted, and there is
# nothing behind it to reach.
check("rules/bat.html: no remainder carries on any more",
      "the remainder carries on" not in _bat
      and "whatever survives all five" not in _bat)

# THE TRACK HINT NAMES EVERY CARD THE LAB DRAWS. It stopped naming Health
# on 2026-11-03, when the lab stopped modelling it - which was right then,
# because the wall was 0 on every rung. Both came back on 2026-11-18, so
# the hint has to name it again and has to say the thing that makes it
# different from a Splice: it CHIPS, where a Splice must be met in one blow.
# THE HINT DESCRIBES THE TRACK THE LAB NOW DRAWS: one exposed Splice, met
# in one blow or not at all, with the exposed graft defending and the
# Prototyrant's shared Health behind it. The old hint walked a left-to-
# right track of Health, five Splices and a core dial, none of which
# exists. Both halves are checked, because a hint that says only the first
# is the half-truth that sent a playtester looking for a wall to chip.
_hint = re.search(r'<p class="hint bat-track-hint">([^<]*one blow[^<]*)</p>',
                  _idx)
_js = text("playtest/dist/bat.js")
# ...AND THE SCRIPT THE HINT DESCRIBES IS CACHE-BUSTED. index.html names
# every ?v= token in the lab, so a changed bat.js that keeps its old token
# is a feature that is simply absent in a browser that has been here
# before - which reads exactly like code nobody wrote. AGENTS.md says so.
# ...SO EVERY TOKEN IN THE PAGE MOVES TOGETHER. Pinning one literal here
# meant editing this check on every bump, and it never checked the thing
# that actually bites: index.html names every ?v= in the lab, so a page a
# browser already has pins EVERY asset behind it, however many tokens were
# bumped. One token for the whole page is the rule, and the old value
# cannot survive anywhere in it.
_tokens = set(re.findall(r"\?v=([A-Za-z0-9_.-]+)", _idx))
# AND THE RULES ENGINE LOADS BEFORE THE TABLE THAT READS IT. bat.js reads
# window.BAT_RULES at parse time, so the order is not a style question.

# An Assignment Task prints its Demand half upside down, to be read by
# turning the card over. In a Time Slot the lab turns it for you; in the
# Choose-the-Primary panel you are comparing two cards you have not taken,
# so there is a turn button per card. Three things have to stay true or it
# silently stops working.
_suite = text("playtest/dist/suite.js")
# Only Tasks are two-sided. Opportunities, Setbacks and Final Exams are
# single-faced cards that happen to be landscape too, and turning one would
# just show it upside down.
# Same rule in the Time Slots, where the lab turns a card for you. It used
# to turn ANY card carrying `demandSide`, and that flag means something
# different on an Opportunity - see HANDOFF.

print()
print("NAVIGATION PROMPTS - THE SHARED STEP STRIP")
# BAT had numbered step prompts and the other three screens had nothing.
# steps.js is that strip generalised; each screen passes its own step list.
# A chip's button is a PROXY for a control that already exists on the page,
# so the thing that silently breaks a step is renaming that control.
# The strip's CSS is shared, so no screen may keep a private copy and BAT
# must not still be emitting the old names.
# Every control a step points at by id has to exist, or that step is a
# chip that can never light.
_missing = sorted({_m for _src in (_suite, _app)
                   for _m in re.findall(r'ctrl: ?"#([A-Za-z][\w-]*)"', _src)
                   if ('id="%s"' % _m) not in _idx})

# ---------------------------------------------------------------------------
# THE TTS MOD, which had no checks at all until 2026-11-08 and had drifted
# a whole design generation: lua.lua still dealt a flat-20-Health Tyrant with
# per-difficulty Health, a 12-card Imposter Dossier with a Suspicion row,
# and one AoS Program deck chosen by difficulty instead of a mix of three.
# Two findDeck labels matched nothing in decks.py, so NAP's Time Slots were
# never dealt and Tier II dealt nothing. The notebook is a FOURTH copy of
# the rules after rules/*.html, the lab and the models.
_lua = text("tts/lua.lua")
# CODE ONLY, for the checks that say a thing is NOT in the script. Every
# such check has a comment next to it explaining what used to be there,
# and three of them have failed on their own explanation: the deck-name
# check quoted the literal it forbids, the rulebook check named
# setCustomObject, and the no-labels check wrote "lbl() has gone". A
# comment is not code. This was computed twice further down, both times
# below the checks that needed it first.
_lua_code = chr(10).join(l.split("--")[0] for l in _lua.splitlines())
_mod = text("tts/build_mod.py")
_decks = text("tts/decks.py")
sb_ = py_tables("simulation/bat.py")

# Every deck the script reaches for has to exist, by label, in decks.py.
# COUNTED, not merely compared: this matched findDeck('...') until the
# setups started calling deckOut('...'), and an empty set is a subset of
# anything. A check a RENAME can satisfy is not a check - AGENTS.md says
# so, and this is the fourth time in this repo.
_labels = set(re.findall(r"label='([^']+)'", _decks))
# THREE WAYS A SETUP REACHES A DECK, and this knew one: deckOut takes the
# whole deck, drawOne deals a single card from it, and a tier can pick
# between two with "and 'A' or 'B'". Counting only deckOut made four live
# decks look abandoned.
_want = set(re.findall(r"(?:deckOut|drawOne|takeWhole)\('([^']+)'", _lua))
# A TIER CAN PICK BETWEEN TWO DECKS - "local opps = ... and 'A' or 'B'"
# - and the name only reaches a deck through the variable. Matching the
# and/or on its own read every ternary in the file as a pair of deck
# names, including 'back' or 'front' on the Apprentice button; the
# variable has to actually be handed to one of the three.
for _v, _a, _b in re.findall(
        r"local (\w+) = [^\n]*?and '([^']+)' or '([^']+)'", _lua):
    if re.search(r"(?:deckOut|drawOne|takeWhole)\(%s\b" % _v, _lua):
        _want |= set([_a, _b])
check("tts/lua.lua still asks for its decks by label",
      len(_want) >= 20, "found only %d deckOut labels" % len(_want))
# A bag can hold something that is not a deck - the NAP table overlay
# is a tile - so a name the Lua deals is good if decks.py has it OR
# build_mod.py builds an object with that nickname.
# NICKNAMES FROM THE SAVE, not from build_mod's source. The two
# table overlays are built by one function now - the nickname is
# '%s Table' % game - so a regex over the builder finds neither of
# them, and this went looking for a deck called NAP Table that has
# been shipping for weeks. What matters is what is IN the save.
_objs = set()


def _nicknames(objs):
    for o in objs:
        if o.get('Nickname'):
            _objs.add(o['Nickname'])
        _nicknames(o.get('ContainedObjects', []))


_nicknames(json.load(io.open(os.path.join(ROOT, 'tts',
                                          'NobulousSet.json'),
                             encoding='utf-8'))['ObjectStates'])
check("every deck label in tts/lua.lua exists in tts/decks.py",
      _want <= (_labels | _objs),
      "no such deck or object: %r" % (sorted(_want - _labels - _objs),))
# ...and the other direction, which is the one with teeth now that the
# cards live in boxes: a deck no setup ever names is dead cardboard that
# a player can only reach by opening a box and guessing.
# A deck no setup deals is cardboard a player can only reach by opening
# a bag and guessing - unless it is MEANT to stay there, which lua.lua
# has to say out loud in IN_THE_BAG. The Final Exams are the first: you
# reach them rather than set them up.
_bagged = set()
_inbag = re.search(r"IN_THE_BAG = \{([^}]*)\}", _lua)
if _inbag:
    _bagged = set(re.findall(r"'([^']+)'", _inbag.group(1)))
check("every deck is dealt by a setup, or declared as staying in the bag",
      (_labels - _want) <= _bagged,
      "neither dealt nor declared: %r" % (sorted(_labels - _want - _bagged),))


def _elts(rel, name):
    """Elements of a top-level list literal, unevaluated."""
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and \
                getattr(node.targets[0], "id", "") == name:
            return node.value.elts
    return []


# ---------------------------------------------------------------------
# THE FOUR BOXES. Every card starts in its game's box and a setup button
# takes out what the printed setup asks for, so a deck in no box is a deck
# no button can reach.
_games = set(re.findall(r"game='([^']+)'", _decks))
_ord = re.search(r"BOX_ORDER = \[([^\]]*)\]", _mod)
_boxes = set(re.findall(r"'([^']+)'", _ord.group(1))) if _ord else set()
check("tts/build_mod.py ships one box per game",
      _boxes == set(["BAT", "NAP", "AoS", "NRJ"]),
      "boxes: %r" % (sorted(_boxes),))
check("every deck in tts/decks.py lands in one of those boxes",
      _games - set(["IMP"]) <= _boxes
      and "grouped['NRJ' if d['game'] == 'IMP' else d['game']].append(" in _mod,
      "homeless: %r" % (sorted(_games - set(["IMP"]) - _boxes),))
check("nothing is parked in the old row that ran off the table",
      "x, z = -34.0, -22.0" not in _mod)

# The two card-index tables are DERIVED from the generators at build time:
# a hand-typed index is the same bug as a hand-typed difficulty number, and
# the finale would deal the wrong domains in silence.
check("tts/build_mod.py reads the Credit Tasks out of build_nap.py",
      "def nap_credit_tasks" in _mod and "'build_nap.py', 'TASKS'" in _mod)
check("tts/build_mod.py reads the Exhibit domains out of build_nrj.py",
      "def exhibit_blocks" in _mod and "'build_nrj.py', 'SCEN'" in _mod
      and "is not contiguous" in _mod)
check("tts/lua.lua uses those tables instead of typing the indices",
      "NAP_CREDIT" in _lua and "EXHIBIT_BLOCK" in _lua
      and "keep[one .. ' ' .. idx[i]]" in _lua
      and not re.search(r"\{\s*17\s*,\s*24\s*\}", _lua))

# ... and the derivation has to agree with the card tables as they stand.
_credit = {}
for _i, _e in enumerate(_elts("generator/build_nap.py", "TASKS"), 1):
    _s = getattr(_e.elts[1], "id", None)
    if _s:
        _credit.setdefault(_s, []).append(_i)
check("build_nap.py carries 4 Task subjects for the 4 Imposter Tasks",
      len(_credit) == 4 and min([len(v) for v in _credit.values()] or [0]) >= 1,
      "subjects: %r" % (sorted(_credit),))
_dom = {}
for _i, _e in enumerate(_elts("generator/build_nrj.py", "SCEN"), 1):
    _dom.setdefault(_e.elts[1].value, []).append(_i)
check("every Exhibit domain is one contiguous block of at least 5",
      len(_dom) == 3 and all(v == list(range(v[0], v[-1] + 1)) and len(v) >= 5
                             for v in _dom.values()),
      "domains: %r" % (dict((k, (v[0], v[-1])) for k, v in _dom.items()),))

# THE FINAL EXAM POOL, which the script now builds instead of asking
# for it by hand - so the book's table and the script's thresholds are
# two copies of one rule and will drift the first time either moves.
#
# The bands are READ OUT OF THE BOOK and the Lua is checked against
# what they say, rather than both being typed here: a check that
# names "4" on both sides of itself cannot tell you the book still
# says 4.
# THE THREE CREDIT BANDS ARE GONE, 2026-11-12, and their absence is
# what this checks now. The pool was 1 card of a subject at 0-1
# Credits in it, 2 at 2-3 and 3 at 4+; it is 1 card from every
# subject, whatever the transcript says. A book that still prints a
# band table, or a script that still has a threshold in it, is an
# owner left behind - and a leftover band in lua.lua would be
# invisible, because examPoolSize would still answer 1 for most
# transcripts and only diverge for a player who had studied.
_pool_tbl = _nap_rules[_nap_rules.find("Building the Final Exam pool"):]
_pool_tbl = _pool_tbl[:_pool_tbl.find("<h3>Resolving")]
_bands = re.findall(r"<tr><td>([^<]+)</td><td>(\d+)</td></tr>", _pool_tbl)
check("rules/nap.html prints no Credit bands for the exam pool",
      not _bands, "bands: %r" % (_bands,))
check("tts/lua.lua's examPoolSize answers 1 at every Credit count",
      "if credits >=" not in _lua
      and "function examPoolSize" in _lua
      and re.search(r"function examPoolSize\(_?\w*\)\n"
                    r"  return EXAM_POOL_PER_SUBJECT\nend", _lua),
      "examPoolSize still reads the Credit count")
# \s+ because this sentence wraps, and a rewrap is not a rules change -
# the lesson the _napflat block further up already paid for twice.
# THE MODEL'S DRAW IS A SLICE AND NOT A CONSTANT - `pool[:3]` in
# simulation/nap.py's final_exam - so it is read out of the source rather
# than typed here a third time. DERIVE, NEVER TYPE is this file's own rule
# and it bites hardest where the other owner has no name to offer.
_m = re.search(r"for subject, dot, base, printed in pool\[:(\d+)\]",
               text("simulation/nap.py"))
_EXAM_DRAW = int(_m.group(1)) if _m else None
check("simulation/nap.py still says how many exams it draws",
      _EXAM_DRAW is not None,
      "final_exam's pool slice is not where this check expects it")
# THE BOOK WAS THIS NUMBER'S SECOND OWNER UNTIL 2026-12-30. It stopped
# describing the shipped exam, so the mod's EXAM_DRAW is held to the model
# that still plays it rather than to prose that is no longer there.
check("...and startExam draws as many Final Exams as the model does",
      ("EXAM_DRAW = %d" % _EXAM_DRAW) in _lua,
      "model %r" % (_EXAM_DRAW,))
# ...AND YOU DO NOT SEE THEM COMING, 2026-11-24. The mod dealt the
# three drawn exams FACE-UP in a row, so the whole exam was on the
# table before the first roll and a player could plan three exams'
# worth of coupons and colours against it. simulation/nap.py never
# could - final_exam resolves the drawn exams in order and spends
# every coupon inside the exam it is sitting - so the face-up row
# was an easier game than the one every published NAP figure was
# measured through, and nothing compared the two. The lab already
# rendered one exam at a time; what this holds together is the book
# and the mod, each read for what it does rather than for a word.
# THE BOOK'S ARM WENT ON 2026-12-30 with the rest of the shipped exam;
# what is left is the mod read for what it DOES, which was always the half
# that could go wrong - the face-up row of 2026-11-24 was a different game
# from the one every published NAP figure was measured through.
check("the exams are turned over one at a time in the mod",
      "are dealt FACE-DOWN, one" in _lua
      and "rotation = FACEDOWN, smooth = false" in _lua
      and "snapFirst(CARD_NAME['Final Exams'] or 'Final Exam', ex,"
          " napRowZ(1)," in _lua
      # ONE TO A TIME SLOT, 2026-11-30: face-down in the first
      # Assignment space of each row, with the session cards left
      # out beside them. They lay in a row of their own above
      # until then, and the sessions went back in the box.
      and "for r = rows, 2, -1 do" in _lua
      and "box(ASSIGN_X, NAP_ROW_Z - r * NAP_GAP)" not in _lua)
# AND THE POOL IS BUILT FROM THE PILE, not from a count the script
# kept for itself. STATE.credits is a total and the pool is per
# subject, so reading it would quietly build the same pool for a
# transcript of four Anatomy Credits and one of four different ones.
check("examDraw builds the pool from the Credit pile, by subject",
      "function examDraw" in _lua
      and "creditTally(" in _lua[_lua.find("function examDraw"):
                                 _lua.find("function startExam")]
      and "NAP_EXAM[s]" in _lua)
# ---------------------------------------------------------------------
# THE CONTROL PANEL HAS TO FIT ON THE CONTROL PANEL. ControlPanel.png is
# 1473x520 and the tile is "Stretch": true, so the tile's local space is
# about z +/-1 and x +/- that times the image aspect. The layout used to
# run from z -4.3 to -0.6 in rows 0.9 apart: four of its five rows hung in
# the air off the top edge of the tile, which is what the mod looked like
# on the table. Width is in thousandths of a local unit.
_png = io.open(os.path.join(ROOT, "images", "ControlPanel.png"), "rb").read(24)
_pw = int.from_bytes(_png[16:20], "big")
_ph = int.from_bytes(_png[20:24], "big")
_half_z = 1.0
_half_x = _half_z * (float(_pw) / _ph)
# find(), not index(): a renamed function should FAIL this check, not
# crash the whole script on a ValueError before the rest of it runs.
_pi = _lua.find("function refreshPanel")
_pan = _lua[_pi:] if _pi >= 0 else ""
_pj = _pan.find("\nfunction nop")
_pan = _pan[:_pj] if _pj >= 0 else _pan
_pan_code = chr(10).join(l.split("--")[0] for l in _pan.splitlines())
# Every row is btn(label, fn, x, z, width), so the triple to check is two
# decimals followed by an integer width. The {r, g, b} colours cannot
# match it: their third number is not an integer.
_rows = re.findall(r"(-?\d+\.\d+),\s*(-?\d+\.\d+),\s*(\d{3,4})", _pan)
# AS MANY POSITIONS AS THERE ARE ROWS. This was `>= 10`, which is the
# count the panel happened to have the day it was written: removing the
# one row that was a label and not a button left nine, and a check that
# the layout had been READ failed because the layout had got smaller.
# Counting what exists is not a claim about anything. What has to be
# true is that the regex found EVERY row - miss one and the bounds
# check below never looks at it, which is how four rows came to hang
# off the top edge of the tile with this check passing.
_sites = re.findall(r"(?m)^[ \t]*btn\(", _pan_code)
check("every button on the panel was read out of tts/lua.lua",
      len(_rows) == len(_sites) and _sites,
      "%d positions for %d btn() calls" % (len(_rows), len(_sites)))
# width is a HALF-extent in thousandths of a local unit, so a button of
# width 1000 is TWO units across. This divided by 2000 and so believed
# every button was half its real size: it passed a panel whose rows
# overlapped on screen. Bounds alone cannot see that anyway - the
# overlapping buttons were all inside the tile - so the overlap itself is
# asserted in tts/test_setup.py, which draws every panel state.
_off = [(x, z, w) for x, z, w in _rows
        if abs(float(z)) > _half_z
        or abs(float(x)) + int(w) / 1000.0 > _half_x]
check("every control-panel button sits on the control panel",
      not _off, "off the tile: %r" % (_off,))
check("tts/lua.lua records what a button width actually means",
      "PANEL_UNIT = 500" in _lua and "HALF-EXTENT" in _lua)
check("tts/test_setup.py asserts the buttons do not overlap each other",
      "def overlaps" in text("tts/test_setup.py")
      and "nothing overlaps" in text("tts/test_setup.py"))
# NOTHING ON THE PANEL IS A LABEL. Jon asked for no labels on it, and
# the reason holds on its own: every other row is a button, so a pale
# unpressable strip in the same grid is a button that is broken. The
# harness draws all eighty states and fails on any row whose click
# function does nothing; this is the source side of it - lbl() is gone,
# and 'nop' is left only on the BAT readout's number, which is not on
# the panel.
# AND THE NOTEBOOK NAMES BUTTONS THAT EXIST. It went on describing
# "Keep 1 / 2 / 3" for a row deleted from the panel, and nothing
# noticed, because the notebook is prose in build_mod.py while the
# panel is code in lua.lua. It matters more now that the panel carries
# no labels: the notebook is the only place the controls are explained,
# so a control it names has to be one you can press.
#
# Every entry in that list is "<name> -- what it does", and the first
# word of the name has to be a word the panel prints on a button. The
# character row's label is built from CHAR_WORD, so those three words
# come from the table rather than from the btn() call.
_told = re.findall(r'(?m)^\s*"(?:\s*\d+\.\s+)?([A-Z][\w /]*?) -- ',
                   text("tts/build_mod.py"))
_words = set()
for _l in (re.findall(r"btn\('([^']*)'", _pan_code)
           + re.findall(r"'([^']+)'",
                        re.search(r"CHAR_WORD = \{([^}]*)\}",
                                  _lua).group(1))):
    _words.update(_l.split())
_ghost = sorted(set(t for t in _told if t.split()[0] not in _words))
check("the notebook explains no button the panel does not draw",
      _told and not _ghost,
      "%d entries, named but not on the panel: %r" % (len(_told), _ghost))
check("the panel draws no labels, only buttons",
      "lbl(" not in _lua_code and "'nop'" not in _pan_code
      and "every row is pressable" in text("tts/test_setup.py"))

# ---------------------------------------------------------------------
# THE TABLE, THE CARD SIZE AND PACK-UP, all reported from the table on
# 2026-11-09.
# A TABLE TTS ACTUALLY HAS. "Table_Rectangle" is not one of them - the
# rectangle table is Table_RPG - and an unknown name does not fall back
# to a default: the load dies on a null reference that says nothing about
# tables. So this checks membership rather than checking that one wrong
# value is absent.
_TABLES = ("Table_RPG", "Table_Square", "Table_Hexagon", "Table_Octagon",
           "Table_Round", "Table_Poker", "Table_Glass", "Table_None",
           "Table_Custom", "Table_Custom_Square")
_table = re.search(r'"Table": "([^"]+)"', _mod)
check("the mod names a table TTS has",
      _table and _table.group(1) in _TABLES and _table.group(1) != "Table_Custom",
      "table is %r" % (_table and _table.group(1),))
# One constant owns how big a card is, and the Lua spaces the rows in
# multiples of it. Thirty position literals is how a layout stops being
# changeable at all.
check("one constant owns how big a card is",
      "CARD_SCALE = " in _mod and "'CARD_W = %.3f' % CARD_W" in _mod)
# A landscape deck carries a SMALLER number for the same physical card,
# because TTS sizes a SidewaysCard by its own aspect: one scale for both
# orientations enlarges the landscape ones by LONG/SHORT rather than
# turning them.
check("landscape decks are scaled to the same card, turned",
      "LAND_SCALE = CARD_SCALE * CARD_SHORT / CARD_LONG" in _mod
      and "LAND_SCALE if d['land'] else CARD_SCALE" in _mod)
check("tts/lua.lua spaces the table in card widths, not literals",
      all(k in _lua for k in ("ROW_CHAR", "ROW_MAIN", "ROW_SIDE",
                              "function col(i)", "CARD_L", "CARD_W")))
# EVERY SPREAD IS SPACED IN CARDS, not in numbers someone liked. These
# three checks matched implementation strings and all three went stale
# the first time the implementation moved, so they are properties now.
# A spread() call spans two lines and contains parentheses of its own,
# so a [^)]*? regex stops at the first one: the first version of this
# inspected ONE of the eight call sites and passed. Take a window after
# each call instead, and count them.
# CODE ONLY. A comment that says "spread() does not know which card it
# will be left holding" is not a call site, and counting it failed this
# check on prose - the same trap the deck-name check fell into, two
# checks down, which is why the stripped copy exists at all.
_code_only = chr(10).join(l.split("--")[0] for l in _lua.splitlines())
_calls = [m.start() for m in re.finditer(r"spread\(", _code_only)]
# A NAMED PITCH COUNTS TOO. What this is against is a bare number
# for the gap between cards in a row; CARD_W + 0.6 is one way to
# say it and AOS_COL - itself CARD_W less a hair - is another. A
# literal is still a literal.
_bare = [_code_only[i:i + 60].split(chr(10))[0]
         for i in _calls
         if not re.search(r"CARD_|_COL|_PITCH|_GAP",
                          _code_only[i:i + 220])]
# THE FLOOR IS AGAINST A REGEX THAT HAS STOPPED MATCHING, and
# nothing else. It was 6, then 5, then 4, and each time a layout
# got better by spreading one row fewer - the Technicians became a
# stack, then the Research Notes did - the number here was wrong
# and the code was right. Counting what happens to exist is not a
# claim about anything; one call proves the regex still finds them.
check("every row is spaced in card widths",
      len(_calls) >= 1 and not _bare,
      "%d call(s), bare: %r" % (len(_calls), _bare))
# TTS drops objects fed to a bag faster than it animates them, which left
# exactly one card on the table after every setup. tts/test_setup.py
# refuses one bag put in N and proves a single pass fails.
_passes = re.search(r"for _ = 1, (\d+) do step\(post\) end", _lua)
check("pack up takes several passes and reports what is left",
      _passes and int(_passes.group(1)) >= 4
      and "Still on the table: " in _lua,
      "passes: %r" % (_passes and _passes.group(1),))
check("tts/test_setup.py models a bag that drops what it is handed",
      "self.lossy" in text("tts/test_setup.py")
      and "dropping 1 in" in text("tts/test_setup.py"))
# The dice are a pool, not a heap: one block per colour, blocks apart.
check("the dice are a 2x2 block per colour in a row under the cards",
      "DICE_Z = " in _mod and "BLOCK_PITCH" in _mod and "OFFS = (" in _mod
      and "ORDER = ('Pink', 'Purple', 'Blue', 'Green', 'Yellow')" in _mod)
# The lower right corner is left empty for exhausted dice, and the
# template draws it, so the two have to agree about where it is.
_tmpl = text("tts/make_template.py")
# A PROPERTY, NOT A SPELLING. This matched the exact import line and
# failed the moment that line grew a second name - which is the trap
# this file keeps relearning: it was testing how the import was
# written, not that the template has no copy of its own.
check("the exhausted corner is declared where the template reads it",
      "EXHAUSTED = (" in _mod
      and re.search("from build_mod import " + chr(92) + "(?[^)]*EXHAUSTED",
                    _tmpl)
      and "EXHAUSTED = " not in _tmpl)
# DRAWN FROM THE SETUPS, not from a second copy of the layout: the
# template presses each setup button through test_setup.py and outlines
# what the script actually dealt. A template typed out separately would
# be wrong the first time a row moved, and wrong silently.
check("the table template runs the mod rather than repeating it",
      "import test_setup" in _tmpl and "T.footprints" in _tmpl
      and "T.start(" in _tmpl)
# The rail's height is not in the save, and four attempts to name it
# failed, so the mat and the boxes are dropped onto it and locked where
# they land.
# The three games with a character to choose can choose it from the
# mat, and there is ONE way to do it. Keep 1/2/3 used to stand beside
# the character button for AoS and the Imposter scenario: it took a
# card out of the stack and left the side to you, which is a second
# chooser that knows nothing about the first, so the panel went on
# naming a character who was no longer on the table. NAP dropped it
# first and the other two have followed it.
check("the mat picks a character for the games that have one",
      "CHAR_DECK = {" in _lua and "CHAR_LIST = {" in _lua
      and "function btnChar" in _lua and "function showChar" in _lua)
check("...and there is only one way to pick one",
      "function keepChar" not in _lua
      and not any(("function keep%d()" % i) in _lua for i in (1, 2, 3, 4, 5)))
# THE TTS CARD AND THE PRINTED CARD ARE THE SAME IMAGE. render_deck
# renders the deck ONCE, turns that one PDF into per-card PNGs, and then
# builds the TTS sheet and the PnP pages from that same list - so the two
# cannot show different cards, only the same cards arranged differently.
# Verified end to end on 2026-11-09 by re-rendering every family into a
# scratch directory: all 52 sheets and all 4 PnP PDFs came back byte for
# byte identical to what ships.
_rd = _gen_src = text("generator/gen.py")
_rd = _gen_src[_gen_src.index("def render_deck"):_gen_src.index("def render_duplex")]
check("the TTS sheet and the PnP are built from the same card renders",
      _rd.count("HTML(string=page(") == 1
      and "sheet.paste(im" in _rd and "paginate(ims" in _rd,
      "render_deck renders %d times" % _rd.count("HTML(string=page("))
# lupa 2.8's Lua 5.5 binding intermittently hands the script an unbound
# function where a bound method belongs, which kills every pack-up step
# and reads exactly like a mod bug. 5.4 is clean; the harness must name
# it rather than take lupa's default.
_ts = text("tts/test_setup.py")
# A CARD IS NOT ITS DECK, and matching one by the other's name fails
# silently. BAT Tier II looked for cards starting "Upgrades " when they
# were called "Upgrade N": it removed nothing and added six
# Modifications to a full deck. Any card prefix must come from
# CARD_NAME, so a literal "<label> " in the Lua is the bug itself.
_cards = dict(re.findall(r"label='([^']+)', card='([^']+)'", _decks))
# CODE ONLY (_lua_code, at the top): the comment explaining this bug
# quotes the very string it warns about, and the first version of the
# check failed on itself.
_lit = [l for l in _cards if (chr(39) + l + " ") in _lua_code]
check("no card is matched by its deck's name",
      not _lit, "literal card prefixes: %r" % (_lit,))
check("tts/decks.py gives nearly every deck a singular card name",
      len(_cards) >= 25, "only %d" % len(_cards))

# AND BAT'S POOL IS CALLED ONE THING IN EVERY PLACE A PLAYER MEETS IT.
# The 16 ordinary cards were UPGRADES until 2026-11-23 and are SPLICES
# now: they come out of the carcass like everything else, and a second
# type name in front of that bought nothing.
#
# FIVE PLACES, because a type name is not one string - it is the card
# BACK a player turns over, the DECK they pick up in TTS, the CATALOG
# the lab reads, the COMPONENT LIST in the book and NRJ's Tier II swap.
# A rename that reaches four of those is the failure worth catching: a
# back printing UPGRADE over a deck called Splices is a table arguing
# with itself, and nothing else here would notice.
_bbat = text("generator/build_bat.py")
check("BAT's ordinary cards are called Splices wherever a player looks",
      "make_back('CardBack_BAT_Upgrade', 'BAT', 'Splice'" in _bbat
      and "label='Splices', card='Splice'" in _decks
      and "deck('Splices', 'BAT_Upgrades_TTS.png'"
      in text("generator/build_catalog.py")
      and "Splice cards (4 each of" in _RULES["bat"]
      # reworded 2026-12-14 - see the "Splice deck" check above - but it
      # is still NRJ calling the sixteen Splices, which is what this asks
      and "16 ordinary Splices" in _RULES["nrj"]
      # ...AND THE SHEET STEM DID NOT FOLLOW, which is the decision
      # this records rather than an omission: BAT_Upgrades is a
      # filename, and renaming it would re-point every baked art URL
      # in the mod - this back's among them, which NRJ's Modifications
      # deck prints too.
      and "'BAT_Upgrades'" in _bbat
      and "key='BAT_Upgrades'" in _decks,
      "the type is half-renamed, or the sheet stem moved with it")

# AND NOTHING A BAT PLAYER READS MENTIONS TAPPING, because nothing in
# this design taps. Until 2026-11-23 all 16 Splices printed 'Tap to
# use. A tapped Upgrade cannot absorb damage.' - a rule carried over
# from the PRINTED game, where a Rat held its own Upgrades and the
# battle attacked Rats. Here the Prototyrant holds grafts and the
# exposed one blocks an attack whether or not its effect was used, so
# the footer told every player to do something the rulebook does not
# define. Nothing caught it: a phantom rule is spelled correctly, it
# renders, it fits the card, and no other check reads a footer.
#
# THE PREDICATE IS THE WORD, not the constant. 'TAP_FTR not in' is
# satisfied by a rename, and renaming it to 'a tapped Splice' was the
# tempting half-fix - same phantom rule, now reading as live text. So
# this asks the three places a BAT player actually reads: the
# generator's printed strings, the book's body, and the lab's BAT
# modules. \btap\b, so the Tyrant Attack flavor line about holding
# the TAPE while it grows still passes.
#
# THE BOOK'S BODY, not _RULES['bat']: _plain() strips tags but leaves
# what is INSIDE <style>, and the changelog comment up at the top of
# bat.html is where this decision is written down - in the words
# 'nothing taps'. Reading that would make the check fail on its own
# explanation.
_tap = re.compile(r"\btap(s|ped|ping)?\b", re.I)
_bat_body = re.sub(r"<[^>]+>", " ",
                   re.sub(r"<style.*?</style>", " ",
                          text("rules/bat.html"), flags=re.S))
_tap_src = chr(10).join(l.split("#")[0]
                        for l in text("generator/build_bat.py").splitlines())
_taps = sorted(f for f, body in
               (("generator/build_bat.py", _tap_src),
                ("rules/bat.html", _bat_body),
                ("playtest/dist/bat.js", text("playtest/dist/bat.js")),
                ("playtest/dist/bat_rules.js",
                 text("playtest/dist/bat_rules.js")),
                ("playtest/dist/bat_experiments.js",
                 text("playtest/dist/bat_experiments.js")))
               if _tap.search(body))
# ONE SET OF ANGLES FOR ONE DIAL. The save's rotation values and the
# angles the script turns the Chip to were two separate tables that
# could only agree by accident, and did not. build_mod.py owns them and
# generates the Lua copy, so this checks the generator rather than the
# script - where CHIP_FACE no longer appears at all.
check("typing a number over the Chip turns it to that colour",
      "function onObjectNumberTyped" in _lua
      and "CHIP_ANGLE = dict(" in _mod
      and "'CHIP_FACE = { %s }'" in _mod
      and "'CHIP_FACE_Z = %d' % CHIP_FACE_Z" in _mod)
check("tts/test_setup.py pins the Lua version it runs on",
      "from lupa import lua54 as lupa" in _ts
      and "lupa.LuaRuntime(" in _ts and "import lupa" + chr(10) not in _ts)
# NAP'S SECOND DIAL IS GONE, 2026-12-10, and three checks went with it:
# that the panel offered every setting rules/nap.html printed, that it
# started on the one the book called Standard, and that Increase hid the
# cards in the Assignment deck while Reduce laid them out. There is no
# dial, no button and no FINF deck to hold to anything.
#
# NOTHING REPLACES THEM, deliberately. They pinned a feature to its own
# rules section; with both gone there is no claim left to check, and a
# check that asserts FINF is absent would pass for ever without reading
# anything. What guards the removal instead is the pair below - the
# rulebook-quote check, which fails the moment a comment quotes a
# sentence the book no longer has, and the deck registry, which fails if
# the mod starts dealing cells of the sheet again.

# getObjects() EXISTS ON EVERY TTS OBJECT and throws on anything with
# no inside, so `o.getObjects and o.getObjects()` is not a guard in
# front of the call - it IS the call, and the test always passes. It
# was written that way twice and shipped twice: every die threw it on
# load, and the pile counter died on the first die it walked past.
# Asking an unknown object what is inside it goes through contents().
check("nothing tests for getObjects() by calling it",
      "function contents(obj)" in _lua
      and "pcall(function() return obj.getObjects() end)" in _lua
      and "getObjects and " not in _lua.replace(
          chr(96) + 'o.getObjects and o.getObjects()' + chr(96), ''),
      "the not-a-guard is back in tts/lua.lua")
check("the two that walk unknown objects use it",
      bool(re.search(r"function firstCard.*?contents\(obj\)", _lua, re.S))
      and bool(re.search(r"function cardsAt.*?contents\(o\)", _lua, re.S)),
      "firstCard or cardsAt looks inside an object without asking")

# THE NUMBER, NOT THE SENTENCE. This matched "never exceed 4
# Assignments in a row" literally, so changing "a row" to "one row" -
# which says the same thing about the same cap - failed a check about
# how many spaces the lab draws. What has to agree is the CAP: the
# rulebook prints it and ASSIGN_SLOTS is how many spaces that buys.
_cap = re.search(r"while the Time Slot already holds (\d+)", _nap_rules)
_slots = re.search(r"^ASSIGN_SLOTS = (\d+)", _lua, re.M)
check("NAP lays as many Assignment spaces as the rulebook allows",
      _cap and _slots and _cap.group(1) == _slots.group(1)
      and "function napSnaps" in _lua and "Global.setSnapPoints" in _lua,
      "rulebook caps at %r, the lab draws %r"
      % (_cap and _cap.group(1), _slots and _slots.group(1)))
check("tts/test_setup.py refuses a save older than lua.lua",
      "older than lua.lua" in text("tts/test_setup.py"))
check("the mat and the bags are settled onto the rail, not placed on it",
      "function settle()" in _lua and "settle()" in _lua.split("function onLoad")[1]
      and "o.setLock(true)" in _lua)
# The panel art is generated now, so the shape the layout depends on has
# a source rather than being a hand-drawn PNG nobody can regenerate.
_panel = text("generator/make_panel.py")
check("the control-panel mat has a source",
      re.search(r"W, H = \d+, \d+", _panel) and "ControlPanel.png" in _panel)
# The size the script draws and the size of the file it drew have to be
# the same, and the layout is measured against the file. Both were
# written as 1473 here and went stale the moment the mat was widened.
_mw, _mh = re.search(r"W, H = (\d+), (\d+)", _panel).groups()
check("the panel mat on disk is the one make_panel.py draws",
      (int(_mw), int(_mh)) == (_pw, _ph),
      "script %sx%s, file %dx%d" % (_mw, _mh, _pw, _ph))


def _lua_rows(name, levels):
    """The named Lua table, level -> tuple of its numbers."""
    win = _lua[_lua.index(name + " = {"):][:500]
    out = {}
    for lv in levels:
        m = re.search(r"%s = \{([^}]*)\}" % lv, win)
        out[lv] = tuple(int(x) for x in re.findall(r"-?\d+", m.group(1))) \
            if m else None
    return out


_lvl = sa["LEVEL_NAMES"]
check("tts/lua.lua offers all four difficulties",
      re.search(r"LEVELS = \{([^}]*)\}", _lua)
      and [s for s in re.findall(r"'([A-Za-z]+)'",
                                 re.search(r"LEVELS = \{([^}]*)\}",
                                           _lua).group(1))] == _lvl)
# BAT_DIFF IS {SPECIMENS, ROUNDS} NOW, and held against batrev - the
# model of record - rather than the retired printed game's three-column
# DIFFICULTY. The old table carried a core Health and a Health, and
# neither exists: the old Tyrant's bulk is its wall and the one Health
# track belongs to the Prototyrant.
check("tts/lua.lua BAT_DIFF is batrev's Specimens and rounds",
      _lua_rows("BAT_DIFF", _lvl) == dict(
          (k, (_shipped("SPECIMENS_IN_POOL")[k], _brev["ROUND_LIMITS"][k]))
          for k in _lvl),
      "%r" % (_lua_rows("BAT_DIFF", _lvl),))
# ...AND THE HEALTH LADDER IS THE ONE SOMEBODY MEASURED. It was 0 on every
# rung until 2026-11-18 and this check held it there, because an unmeasured
# non-zero value would have moved every published figure. The four values
# below were chosen against a core x Health grid and confirmed at 20,000
# games a rung - simulation/price_buff_ladder.py - so they are pinned here
# by VALUE: a point of Health is worth two to three of core, and a number
# a test left behind would show up as a win rate nobody published.
_lay = dict((k, v[2]) for k, v in sb_["DIFFICULTY"].items())
check("...and the Tyrant's Health is 1/1/2/2",
      [_lay[k] for k in _lvl] == [1, 1, 2, 2], "%r" % (_lay,))
# ...AND NO RUNG SHIPS A 0, which is the thing Jon asked for: a column of
# four zeros reads as a table nobody filled in, and the card did nothing in
# any game anyone played.
check("...and no rung leaves the Health track card doing nothing",
      0 not in set(_lay.values()), "%r" % (_lay,))
# ...AND THE CORE LADDER STILL LADDERS. This is the real constraint on how
# steep the Health column can get: holding the win rates at Health 3 wants
# a Hard core near 7 and a Nobulous core near 9, and at Health 2 it wants a
# Standard core of 6 - LOWER than Easy's 8. A table whose core column goes
# down as the difficulty goes up is wrong on its face, so the column stops
# at 2 until somebody decides to re-pitch the set.
_core = [sb_["DIFFICULTY"][k][1] for k in _lvl]
check("...and the core Health still rises with the difficulty",
      _core == sorted(_core), "%r" % (list(zip(_lvl, _core)),))
# ...AND THE BOOK'S OWN TABLE IS THE SAME FOUR ROWS. The rulebook is the
# player-facing copy of this ladder and had no check at all: the zeros it
# printed were right by accident of never having been touched.
# BAT'S SETUP TABLE IS TWO COLUMNS NOW - Specimens and rounds - and it is
# held against batrev where the table is read, further up this file. What
# is checked here is that the THREE-column printed table is gone, so the
# retired bat.DIFFICULTY cannot drift back into the book.
_hrows = re.findall(
    r"<tr><td>(?:<b>)?(Easy|Standard|Hard|Nobulous)(?:</b>)?</td>"
    r"<td>(\d+)</td><td>(\d+)</td><td>(\d+)</td></tr>", hb)
check("rules/bat.html no longer prints the retired three-column table",
      not _hrows, "book says %r" % (_hrows,))
check("tts/lua.lua NAP_DIFF matches nap.LEVELS",
      _lua_rows("NAP_DIFF", _lvl) == dict(
          (k, tuple(v)) for k, v in sn["LEVELS"].items()))
check("tts/lua.lua AOS_MIX matches aos.LEVELS",
      _lua_rows("AOS_MIX", _lvl) == dict(
          (k, tuple(v)) for k, v in sa["LEVELS"].items()))

# The finale's starting-exhausted dice are printed in rules/nrj.html and
# nowhere in a model, so the rulebook's own table is the owner.
_tired = {}
for _m in re.finditer(r"<tr><td>(Easy|Standard|Hard|Nobulous)</td>(.*?)</tr>",
                      _nrules, re.S):
    _cells = re.findall(r"<td>(?:&mdash;|(\d+))</td>", _m.group(2))
    if len(_cells) >= 4:
        _tired[_m.group(1)] = tuple(int(x) if x else 0 for x in _cells[:4])
check("tts/lua.lua IMP_TIRED matches the table in rules/nrj.html",
      _tired and _lua_rows("IMP_TIRED", _lvl) == _tired,
      "rulebook says %r" % (_tired,))
# THE HEALTH COLUMN IS THE FIFTH NUMBER IN THE SAME ROWS, so it is read
# from the same table rather than from a second source of truth. The mod
# sets the Health die from it; before 2026-11-16 that die was a literal 5
# and every rung started on it.
_imp_hp = {}
for _m in re.finditer(r"<tr><td>(Easy|Standard|Hard|Nobulous)</td>(.*?)</tr>",
                      _nrules, re.S):
    _cells = re.findall(r"<td>(?:&mdash;|(\d+))</td>", _m.group(2))
    if len(_cells) >= 5:
        _imp_hp[_m.group(1)] = int(_cells[4])
check("tts/lua.lua IMP_HEALTH matches the same table",
      _imp_hp and all(
          re.search(r"IMP_HEALTH = \{[^}]*%s = %d\b" % (_l, _imp_hp[_l]),
                    _lua, re.S) for _l in _lvl),
      "rulebook says %r" % (_imp_hp,))
check("...and the mod sets the Health die from it rather than from a 5",
      "setMarker('Health', sx[1], sz, IMP_HEALTH[STATE.difficulty] or 5)"
      in _lua)

# The notebook quotes the same dials in words, so derive the words. BAT's
# ladder is batrev's Specimens and ROUNDS now - there is no Tyrant Health
# and no third column - so the quoted line is built from those two.
_bat_line = "   ".join("%s %d and %d" % (l, _shipped("SPECIMENS_IN_POOL")[l],
                                         _brev["ROUND_LIMITS"][l])
                       for l in _lvl)
check("the TTS notebook prints BAT's Specimens and rounds",
      _bat_line in _mod, "wanted %r" % _bat_line)
# ...AND THE ONE HEALTH IN THE GAME IS THE PROTOTYRANT'S, at the one
# number every rung uses. The notebook used to print a PER-DIFFICULTY
# Buff HP here and called the card optional; both are retired, and a
# notebook still saying either would teach a rule no card has.
#   THE NAME BAN CAME OFF ON 2026-12-01 with the book's, same call and
# same reason - see the shared-Health check far above. It had to come off
# HERE TOO rather than in the book alone: this file pins the book and the
# notebook against each other, so a name the book may print and the
# notebook may not is a contradiction waiting to be tripped over. What
# still holds is the part that matters - ONE number, not per-difficulty:
# "Health to 12" is read literally, so a notebook that went back to a
# Buff HP ladder could not also satisfy it.
check("...and the Prototyrant's Health, which no rung varies",
      "Health to 12" in _mod
      and "core Health" not in _mod
      and "Health track at" not in _mod
      and "Health track card is optional" not in _mod
      # ...AND IT DOES NOT TELL THEM TO COUNT ROUNDS ON THE DIAL. The
      # dial is the Health as of 2026-11-21 and the plate beside it
      # stopped being the round count on 2026-11-22, so a notebook
      # saying either is teaching a table that is not there.
      and "Turn the DIAL to your round" not in _mod
      and "Nothing on the table counts" in _mod,
      "the notebook still prints a retired Health stat, or stopped "
      "printing the live one")
_nap_line = "   ".join("%s %d and %d" % (l, sn["LEVELS"][l][0],
                                         sn["LEVELS"][l][1])
                       for l in _lvl)
check("the TTS notebook prints NAP's Credit goal per difficulty",
      _nap_line in _mod, "wanted %r" % _nap_line)
check("the TTS notebook prints AoS's Program mix",
      ", ".join("%s %s" % (l, "-".join(str(n) for n in sa["LEVELS"][l]))
                for l in _lvl) in _mod.replace("\\n\"\n         \"", " "))
# The superseded finale's vocabulary must not come back anywhere in tts/.
check("no tts/ file still describes the superseded finale",
      not any(w in _lua + _mod for w in
              ("Suspicion", "Impostor", "shuffle those 12", "4 HP / 2 STR")))
check("the TTS notebook prints the AoS allocation floor and the Reward brake",
      "MUST RECEIVE AT LEAST ONE" in _mod
      and "ONLY HEALING IN THE GAME" in _mod)

# ------------------------------------------------------------------ the save
# THE BUILT SAVE, NOT THE SCRIPT THAT WRITES IT. Everything above reads
# build_mod.py; these read what it produced, because the bugs they are
# here for were in the output of code that looked right.
_sv = json.loads(text("tts/NobulousSet.json"))

# THE INDEX TABLE, derived here a second time and independently of
# build_mod's own function. An off-by-one in it would hand Theory an
# Engineering exam, and every count on either side would still come
# out right - the harness checks the pool against the same NAP_EXAM
# the script built it from, so it cannot see this at all.
_exsub = {}
for _i, _e in enumerate(_elts("generator/build_nap.py", "EXAMS"), 1):
    _exsub.setdefault(getattr(_e.elts[1], "id", "?"), []).append(_i)
# The whole header line: [^}] cannot cross the nested braces, and
# stopping at the first one read Anatomy and called it the table.
_navx = re.search(r"^NAP_EXAM = \{(.*)\}\s*$", _sv["LuaScript"],
                  re.M)
_lua_ex = dict((k, [int(i) for i in v.split(",")]) for k, v in
               re.findall(r"(\w+) = \{([^}]*)\}",
                          _navx.group(1) if _navx else ""))
check("NAP_EXAM in the save is build_nap.py's own EXAMS table",
      _lua_ex == _exsub and len(_exsub) == 4,
      "save %r vs build_nap.py %r" % (_lua_ex, _exsub))


def _decks_in(objs):
    for o in objs:
        if o["Name"] in ("Deck", "DeckCustom"):
            yield o
        for k in o.get("ContainedObjects") or []:
            for d in _decks_in([k]):
                yield d


def _rsx(t):
    return (round(t["rotX"]), round(t["rotY"]), round(t["rotZ"]),
            round(t["scaleX"], 4))


# A CARD INSIDE A DECK CARRIES ITS OWN ROTATION, AND TTS HONOURS IT.
# Every one of the 30 decks was stored face down with every card inside
# it face up - which is how TTS records a card someone flipped over
# inside a deck - so the first card you dragged off the Assignment deck
# arrived upside down, and only the first, because after that the card
# was already turned. Scale and SidewaysCard were inconsistent the same
# way.
_mix = []
for _d in _decks_in(_sv["ObjectStates"]):
    _kids = _d.get("ContainedObjects") or []
    if not _kids:
        continue
    _want_rsx = _rsx(_d["Transform"])
    for _k in _kids:
        if (_rsx(_k["Transform"]) != _want_rsx
                or _k.get("SidewaysCard") != _d.get("SidewaysCard")):
            _mix.append((_d.get("Nickname"), _k.get("Nickname")))
            break
check("a card drawn off a deck comes out the way the deck looked",
      not _mix, "deck and contents disagree: %r" % (_mix[:4],))

# AND IT SAYS WHICH DECK IT IS FROM AND HOW MANY ARE IN IT. Until
# 2026-11-23 the DECK object's hover read 'BAT  |  16 cards' and every
# card inside it had an empty Description - so the count was there
# while the pile was on the table and gone the moment you picked a
# card up, which is when you want it. Jon's call to put it on the
# card.
#
# COUNTED, NOT MATCHED. The predicate is arithmetic against the save's
# OWN ContainedObjects, so no string satisfies it: a deck that gains
# or loses a card and keeps its old hover fails, and so does a card
# carrying a sibling deck's number. A check that looked for
# "16 cards" would have passed all three.
#
# 'cards?' because BAT's Wake-Up is one card, and its hover said
# '1 cards' from the day the mod was first built until this went in.
_hov_n = re.compile(r"\|\s+(\d+) (cards?)$")


def _hov_says(desc, want):
    """The number AND the plural this hover owes, or None if it owes neither.

    'cards?' alone would read '1 cards' as a one, agree with the pile and
    pass - which is the string that was actually shipping. The plural is
    half of what a player reads, so it is checked, not tolerated.
    """
    m = _hov_n.search(desc or "")
    if not m or int(m.group(1)) != want:
        return False
    return m.group(2) == ("card" if want == 1 else "cards")


def _hov_objs(objs):
    for o in objs:
        yield o
        for k in o.get("ContainedObjects") or []:
            for x in _hov_objs([k]):
                yield x


_hov = []
for _o in _hov_objs(_sv["ObjectStates"]):
    _cards = [k for k in (_o.get("ContainedObjects") or [])
              if k.get("Name") == "Card"]
    # A ONE-CARD DECK IS NOT A PILE. build_mod ships BAT's Wake-Up as a
    # bare CardCustom with nothing inside it, so counting its children
    # gives 0 and this check would have skipped the only object whose
    # hover was WRONG - '1 cards' since the mod was first built. It is
    # its own deck, so the number it owes is 1.
    #
    # CardCustom AND NOT Card: _hov_objs walks INTO the piles, so every
    # card in the set comes round again as _o with no children of its
    # own. Counting those as one-card decks asked all 240 of them to
    # claim '1 card' when what they correctly say is 16.
    _want = len(_cards) if _cards else (
        1 if _o.get("Name") == "CardCustom" else None)
    if _want is None:
        continue
    _nick = _o.get("Nickname") or ""
    if not _hov_says(_o.get("Description"), _want):
        _hov.append((_nick, _o.get("Description"),
                     "holds %d" % _want))
        continue
    for _k in _cards:
        _kd = _k.get("Description") or ""
        # The card has to NAME the deck as well as count it: its own
        # nickname is 'Splice 7' and the label is written nowhere else
        # on the object it hands you.
        if not _hov_says(_kd, _want) or _nick not in _kd:
            _hov.append((_nick, _k.get("Nickname"), _kd))
            break
check("every card says which deck it is from and how many are in it",
      not _hov, "hover disagrees with the pile: %r" % (_hov[:4],))

# A HAND ZONE TAKES A CARD DROPPED IN IT, flips it and carries it to the
# edge of the table. The Assignment spaces nearest the back rail were
# inside one, and a card snapped there vanished to the rail. This is a
# solitaire game; every seat but one is scenery.
check("no seat can take a card off the table",
      _sv.get("Hands", {}).get("Enable") is False,
      "Hands = %r" % (_sv.get("Hands"),))

_tile = [o for o in _sv["ObjectStates"]
         if o["Name"] == "Custom_Tile" and o.get("Nickname") == "NAP Table"]
_tile += [k for o in _sv["ObjectStates"] for k in (o.get("ContainedObjects") or [])
          if k["Name"] == "Custom_Tile" and k.get("Nickname") == "NAP Table"]
check("the NAP overlay is in the save exactly once", len(_tile) == 1,
      "found %d" % len(_tile))
if _tile:
    _t = _tile[0]
    # Type 3 is the rounded tile, and it cut the background away from
    # the four corners of the table. Type 0 is square.
    check("the NAP overlay covers the corners of the table",
          _t["CustomImage"]["CustomTile"]["Type"] == 0,
          "tile type %r" % (_t["CustomImage"]["CustomTile"]["Type"],))
    # It is 56 units wide: hover text on it is in the way of every card.
    check("the NAP overlay has no hover text of its own",
          _t.get("Tooltip") is False, "Tooltip = %r" % (_t.get("Tooltip"),))

# ONE DIAL, ONE SET OF ANGLES, MEASURED. The save's RotationValues and
# the CHIP_FACE the Lua header generates are two consumers of
# CHIP_SEGMENT + CHIP_TRIM; this compares the two consumers, so a trim
# applied to one and not the other fails here rather than at the table.
_chip = [o for o in _sv["ObjectStates"] if o.get("Nickname") == "Chip"]
check("the Chip is in the save exactly once", len(_chip) == 1,
      "found %d" % len(_chip))
check("the Chip's angles are measured off the dial, not written twice",
      "CHIP_SEGMENT = {" in _mod and "CHIP_TRIM = " in _mod
      and "CHIP_ANGLE = dict((c, (360 - a + CHIP_TRIM) % 360)" in _mod)
if _chip:
    _rv = dict((v["Value"], round(v["Rotation"]["y"]))
               for v in _chip[0].get("RotationValues") or [])
    _att = re.search(r"ATTENTION = \(([^)]*)\)", _mod)
    _cols = re.findall(r"'([^']+)'", _att.group(1)) if _att else []
    _face = re.search(r"CHIP_FACE = \{([^}]*)\}", _sv["LuaScript"])
    _lf = dict((m[0], int(m[1])) for m in
               re.findall(r"(\w+) = (-?\d+)", _face.group(1))) if _face else {}
    check("typing a number over the Chip turns it to the same angle the"
          " save would",
          len(_rv) == 5 and len(_cols) == 5
          and all(_rv.get(i + 1) == _lf.get(c)
                  for i, c in enumerate(_cols)),
          "save %r vs script %r" % (_rv, _lf))
    # AND THE SAME WAY UP. Typing a number uses the save's z; the setup
    # uses the script's. They were 180 and 180 and both wrong; they
    # could as easily be 0 and 180 and only one wrong, which is a dial
    # that reads correctly until you press Set up NAP.
    _rz = set(round(v["Rotation"]["z"])
              for v in _chip[0].get("RotationValues") or [])
    # WHICH SIDE OF THE TOKEN, not only which angle. A Custom_Token with one
    # image is an extruded disc with that art on top and the same art
    # MIRRORED underneath, so rotZ 180 shows a dial whose colours run the
    # other way round - it still looks like a dial, which is why it read as
    # a trim that had drifted rather than as the wrong face. The face has
    # one owner in build_mod.py and the Lua copy is generated from it;
    # nothing may write the number down a second time.
    check("the dial's face has one owner",
          bool(re.search(r"^CHIP_FACE_Z = \d+$", _mod, re.M))
          and not re.search(r"^CHIP_FACE_Z = ", _lua, re.M)
          and bool(re.search(r"^CHIP_FACE_Z = \d+$",
                             _sv["LuaScript"], re.M)),
          "tts/lua.lua writes CHIP_FACE_Z down itself, or the header does not")
    _lz = re.search(r"^CHIP_FACE_Z = (\d+)$", _sv["LuaScript"], re.M)
    check("the Chip's numbers and the setup agree which way up it is",
          len(_rz) == 1 and _lz and int(_lz.group(1)) in _rz,
          "save z %r vs script %r" % (sorted(_rz),
                                      _lz and _lz.group(1)))

# EVERY CHOOSABLE CHARACTER COMES FROM THE SCRIPT THAT PRINTS IT.
# All three decks are duplex, fronts over backs, so a hand-typed list
# in the mod is a list that can name the wrong character on the wrong
# side of the right card - and nothing at the table would say so,
# because every card of a deck looks like every other until you read
# it.
#
# THE IMPOSTERS CARRY THEIR SIDE LETTER. The other two decks are six
# and six people on three cards; the five Imposters print two
# abilities each under one name, so without the A or the B the panel
# would offer "The Archivist" twice.
_chars = [("APPRENTICE", "build_nap.py", "APPS", None),
          ("TECHNICIAN", "build_aos.py", "TECHS", None),
          ("IMPOSTER", "build_nrj.py", "IMPOSTERS", 2)]
for _var, _script, _tab, _sfx in _chars:
    _src = [e for e in _elts("generator/" + _script, _tab)]
    _names = [e.elts[0].value if _sfx is None
              else "%s %s" % (e.elts[0].value, e.elts[_sfx].value)
              for e in _src]
    _paired = [x for p in zip(_names[0::2], _names[1::2]) for x in p]
    _row = re.search(r"^%s = \{(.*)\}$" % _var, _sv["LuaScript"], re.M)
    _latable = re.findall(r"\{card = (\d+), back = (\w+), name = '([^']+)'\}",
                          _row.group(1) if _row else "")
    check("the panel's %s are %s's, in card and side order"
          % (_var.title() + "s", _script),
          [(int(k), b == "true", n) for k, b, n in _latable] ==
          [(i // 2 + 1, bool(i % 2), n) for i, n in enumerate(_paired)],
          "script %r vs %s %r" % (_latable, _script, _paired))
    check("...and the mod does not write the %s list down a second time"
          % _var.title(),
          ("%s = {" % _var) not in _lua)
check("one function reads all three of them out of the generators",
      "def duplex_characters" in _mod and "CHARACTERS = [" in _mod
      and _mod.count("duplex_characters(") == 2)

# THE STAGING BAND IS BELOW EVERY ROW. A deck being built is held in
# the air over it, and a card the bag will not take falls out of that
# air. It used to be held over ROW_TIER, which is where AoS spreads the
# Research Notes, so the card landed in the middle of a row and read as
# one the setup had dealt - that is what Jon found. putHome keeps
# trying, so this is the margin rather than the mechanism, but a margin
# that overlaps the thing it is protecting is not one.
_hdr = _sv["LuaScript"]
_num = lambda k, s=None: float(re.search(
    r"^%s = (-?[\d.]+)" % k, s or _hdr, re.M).group(1))
_feltz0 = float(re.search(r"FELT = \{[^}]*z0 = (-?[\d.]+)", _hdr).group(1))
_offz = _feltz0 + 2.0
check("the staging band is below every row a setup deals on",
      "OFF_Z = FELT.z0 + 2.0" in _lua and "14, OFF_Z}" in _lua
      and _offz + 1.0 < _num("ROW_TIER") - _num("CARD_L") / 2.0,
      "staging at z %.2f, the lowest row reaches %.2f"
      % (_offz, _num("ROW_TIER") - _num("CARD_L") / 2.0))

# AND NO PARKING SPOT IS THE DROP POINT. Every takeObject in the script
# puts its card down at OFF on the way to wherever it is going, so a
# deck parked there collects them: OFF was pad(3) exactly, and AoS
# parked the Specialized Programs on it. This check used to assert the
# string "OFF = {0, 14, OFF_Z}", which is to say it held the bug in
# place and called it a check.
_pitch = _num("CARD_W") + 1.0
_pads = int(re.search(r"^BAND_PADS = (\d+)", _lua, re.M).group(1))
_offx = -(_pads / 2.0) * _pitch
_padx = [(i - _pads / 2.0) * _pitch for i in range(1, _pads + 1)]
check("pad() is called with every slot it has and no more",
      sorted(set(int(i) for i in re.findall(r"\bpad\((\d)\)", _lua)))
      == list(range(1, _pads + 1)),
      "pad() called with %r for %d slots"
      % (sorted(set(re.findall(r"\bpad\((\d)\)", _lua))), _pads))
check("no staging pad is within a card of the point cards are taken to",
      all(abs(x - _offx) >= _num("CARD_W") for x in _padx),
      "OFF at x %.2f, pads at %s" % (_offx, [round(x, 2) for x in _padx]))

# AND EACH RAT'S FOUR DICE FIT BESIDE IT.
#
# A slot is 13.88 wide, a Lab Rat is a landscape card 8.21 across and a
# die is 1.62 at DIE_SCALE, so the 2x2 block has 5.67 of felt to live
# in and two tenths of clearance against the card. That is the whole
# budget: a change to the pitch, or one more press of the scale key,
# puts dice on the cards - and a die ON a Rat is how a BANISHED die is
# recorded, so an overlap here is not untidiness, it is a die the
# battle will refuse to sweep.
#
# THE BLOCK MOVED BESIDE THE CARD on 2026-11-21, when the Rats became a
# row. There are 1.26 units between a Rat's bottom edge and the top of
# the row below, and a die is 1.62 across; under the card there is no
# longer anywhere to put one.
#
# EVALUATE THE SCRIPT'S OWN PLACING. An earlier version matched
# "batRatZ(r) - <rest of line>" and evaluated the rest as the drop,
# which reads `- CARD_W / 2 - 0.9` as 2.04 where the Lua means 3.84 -
# so it failed a mutation for the wrong reason and would have passed
# the next one. The functions are run here instead.
_die_half = 0.45 * _num("DIE_SCALE", _mod)
_cols = re.search(r"^BAT_RAT_DICE = \{([^}]*)\}", _lua, re.M)
_colours = re.findall(r"'([^']+)'", _cols.group(1) if _cols else "")
_nrats = int(re.search(r"^BAT_ROWS = (\d+)", _lua, re.M).group(1))


def _lua_fn(name, arg, **env):
    """One of lua.lua's one-line geometry functions, as a Python one."""
    m = re.search(r"function %s\(%s\)\s+return (.+?)\s+end"
                  % (name, arg), _lua, re.S)
    if not m:
        return None
    env.update({"__builtins__": {}})
    body = m.group(1).replace("#BAT_RAT_DICE", str(len(_colours)))
    return lambda v: eval(body, env, {arg: v})            # noqa: S307


def _lua_fn2(name, **env):
    """...and one of the two-argument ones, which have a body.

    STILL THE SCRIPT'S OWN ARITHMETIC, not a copy of it here. The
    bodies are a `local` or two and a `return`, and nothing else; a
    function that grows a branch stops matching and comes back None,
    which the check below fails on rather than quietly skipping.
    """
    m = re.search(r"function %s\((\w+), (\w+)\)\n(.*?)\nend"
                  % name, _lua, re.S)
    if not m:
        return None
    a1, a2, body = m.group(1), m.group(2), m.group(3)
    lines = [ln.strip() for ln in body.split("\n") if ln.strip()]
    if not lines[-1].startswith("return ") or not all(
            ln.startswith("local ") for ln in lines[:-1]):
        return None
    env.update({"__builtins__": {}, "math": math})

    def call(v1, v2):
        loc = {a1: v1, a2: v2}
        for ln in lines[:-1]:
            nm, expr = ln[len("local "):].split("=", 1)
            loc[nm.strip()] = eval(expr.strip(), env, loc)   # noqa: S307
        return eval(lines[-1][len("return "):], env, loc)    # noqa: S307
    return call


# THE SCRIPT'S OWN CONSTANTS, then its own functions on top of them.
# BAT_DIE_OUT and BAT_RAT_PITCH are expressions rather than literals, so
# they are evaluated here too: a check that re-derived either of them
# would pass whatever lua.lua said.
_dieout = re.search(r"^BAT_DIE_OUT = (.+)$", _lua, re.M)
_env = dict(CARD_L=_num("CARD_L"), CARD_W=_num("CARD_W"),
            DIE_SCALE=_num("DIE_SCALE"),
            BAT_RAT_IN=_num("BAT_RAT_IN", _lua),
            BAT_RAT_PITCH=None, BAT_DIE_PITCH=_num("BAT_DIE_PITCH", _lua),
            BAT_DIE_COLS=_num("BAT_DIE_COLS", _lua), ROW_CHAR=_num("ROW_CHAR"))
_env["BAT_DIE_OUT"] = (eval(_dieout.group(1), dict(_env, __builtins__={}))
                       if _dieout else None)
_pitchm = re.search(r"^BAT_RAT_PITCH = (.+)$", _lua, re.M)
_feltx1 = float(re.search(r"FELT = \{[^}]*x1 = (-?[\d.]+)", _hdr).group(1))
_feltx0 = float(re.search(r"FELT = \{[^}]*x0 = (-?[\d.]+)", _hdr).group(1))
_env["FELT"] = type("F", (), {"x0": _feltx0, "x1": _feltx1})
_env["BAT_RAT_PITCH"] = (eval(_pitchm.group(1), dict(_env, __builtins__={}))
                         if _pitchm else None)
_mid = _lua_fn("batRatMid", "", **_env)
_env["batRatMid"] = (lambda: _mid(None)) if _mid else None
_slot = _lua_fn("batRatSlot", "i", **_env)
_env["batRatSlot"] = _slot
_ratX = _lua_fn("batRatX", "i", **_env)
_ratZ = _lua_fn("batRatZ", "_", **_env)
_dieX = _lua_fn2("batDieX", **_env)
_dieZ = _lua_fn2("batDieZ", **_env)
check("the script's dice-block geometry could be read at all",
      None not in (_mid, _slot, _ratX, _ratZ, _dieX, _dieZ) and _colours,
      "mid %s slot %s ratX %s ratZ %s dieX %s dieZ %s colours %r"
      % (_mid is not None, _slot is not None, _ratX is not None,
         _ratZ is not None, _dieX is not None, _dieZ is not None, _colours))
if None not in (_mid, _slot, _ratX, _ratZ, _dieX, _dieZ) and _colours:
    _n = len(_colours)
    _rats = range(1, _nrats + 1)
    _dice = [(r, i, _dieX(r, i), _dieZ(r, i)) for r in _rats
             for i in range(1, _n + 1)]
    # ON A CARD IS WHAT BANISHED MEANS, so a die that overlaps ANY Rat
    # - its own or its neighbour's - is a die the sweep leaves behind.
    _hit = [(r, i, q) for r, i, x, z in _dice for q in _rats
            if abs(x - _ratX(q)) < _num("CARD_L") / 2.0 + _die_half
            and abs(z - _ratZ(q)) < _num("CARD_W") / 2.0 + _die_half]
    check("every die in a Rat's block clears every Rat card on the table",
          not _hit, "overlaps: %r" % (_hit[:3],))
    # ...AND SITS WITHIN ITS RAT'S OWN SLOT, so a block reads as
    # belonging to the card beside it rather than to the next one.
    _stray = [(r, i, round(x - _slot(r), 2)) for r, i, x, _z in _dice
              if abs(x - _slot(r)) > _env["BAT_RAT_PITCH"] / 2.0]
    check("...and inside its own Rat's slot",
          not _stray, "strays: %r" % (_stray[:3],))
    # ...AND ON THE CARD'S OWN DEPTH, which is what makes the block read
    # as that Rat's: a block floated above or below the row would clear
    # every card and belong to none of them.
    _zs = sorted(set(round(z, 3) for _r, _i, _x, z in _dice))
    check("...on the Rat row's own depth, not above or below it",
          all(abs(z - _num("ROW_CHAR")) + _die_half
              <= _num("CARD_W") / 2.0 for z in _zs),
          "dice at z %r on a row at %.2f" % (_zs, _num("ROW_CHAR")))
    # ...AND NO TWO DICE TOUCH.
    _close = [(a[:2], b[:2]) for n, a in enumerate(_dice) for b in _dice[n + 1:]
              if abs(a[2] - b[2]) < 2 * _die_half
              and abs(a[3] - b[3]) < 2 * _die_half]
    check("...and no two dice in a block touch each other",
          not _close, "touching: %r" % (_close[:3],))
    # AND THE WHOLE ROW IS ON THE FELT, at both ends. The row is four
    # slots of card-and-block and the felt is 56.5: the margin is 1.5 at
    # each end, which is what batRatMid buys by centring the row on what
    # a slot actually holds rather than on the slot.
    _edges = (min(_ratX(r) - _num("CARD_L") / 2.0 for r in _rats),
              max(x + _die_half for _r, _i, x, _z in _dice))
    check("...and the row of Rats and their dice is on the felt",
          _edges[0] > _feltx0 and _edges[1] < _feltx1,
          "row runs %.2f..%.2f, felt %.2f..%.2f"
          % (_edges[0], _edges[1], _feltx0, _feltx1))
    check("...with the same margin at each end, which is what centres it",
          abs((_edges[0] - _feltx0) - (_feltx1 - _edges[1])) < 0.02,
          "margins %.2f and %.2f"
          % (_edges[0] - _feltx0, _feltx1 - _edges[1]))

# THE COLOURS ARE THE DICE THAT EXIST, one row's worth of each. The
# pool is four Purple, four Blue, four Green and four Yellow and there
# are four Rats, so the row is the whole supply dealt out - name a
# fifth colour, drop one, or rename a die in dice_objects.json and the
# setup moves nothing while the message still promises a full row.
_pool = {}
for _o in _sv["ObjectStates"]:
    if _o["Name"] == "Custom_Dice":
        _pool[_o["Nickname"]] = _pool.get(_o["Nickname"], 0) + 1
_supply = sorted(n for n, k in _pool.items() if k == _nrats)
check("a Rat's dice are the colours the mod really has, one per Rat",
      sorted(_colours) == _supply and len(_colours) == 4,
      "row %r, dice with %d copies %r" % (_colours, _nrats, _supply))

# THE TWO NUMBERS SHARE A ROW, and it is a tight one. The dial is the
# Prototyrant's Health and the plate beside it is the rounds left, and
# they stand between the Prototyrant's discard on their left and the
# middle's first column on their right - with the dice tray above them
# and the exhausted band below. Six things in one strip is exactly the
# sort of arithmetic that silently stops being true.
#
# READ THE SCRIPT'S OWN PLACING, not a copy of it. Recomputing the
# right answer here and comparing it with itself is a check that passes
# whatever lua.lua says - which is what the first draft of this did,
# and moving the plate onto the staging band did not trouble it.
_rhw = _num("BAT_READOUT_HW")
_col = _num("CARD_W") - 0.02
_boxhw = (_col - 0.25) / 2.0
_rx = _num("BAT_READOUT_X", _lua)
_dialx = _num("BAT_CHIP_X", _lua)
_deckx = _num("BAT_DECK_X", _lua)
_midx = -_col + (3 - 1) * _col          # batRightX(3) is not what bounds it
_mid1 = -_col                            # ...batRightX(1) is
check("the round counter clears the Prototyrant's discard on its left",
      _rx - _rhw >= -_deckx + _boxhw + 0.2,
      "plate starts %.2f, the discard ends %.2f"
      % (_rx - _rhw, -_deckx + _boxhw))
check("...and the dial clears the plate and the middle column",
      _dialx - 1.1 >= _rx + _rhw + 0.5 and _dialx + 1.1 <= _mid1 - _boxhw,
      "plate ends %.2f, dial %.2f..%.2f, the middle starts %.2f"
      % (_rx + _rhw, _dialx - 1.1, _dialx + 1.1, _mid1 - _boxhw))
# AND BOTH ARE ON THE BOTTOM CARD ROW, not in the dice band under it.
# They stood in that band until 2026-11-21, because BAT had four rows
# of cards above it and nothing else was clear; the band is the
# exhausted corner's now, and a disc parked in it reads as a die.
# BY NAME, NOT BY NUMBER. BAT's three card rows ARE the shared ones
# now - ROW_MAIN, ROW_SIDE and ROW_TIER, which build_mod.py derives
# from the felt - so the table holds three names and no literals, and
# the thing worth checking is that it still does.
_rowz = re.search(r"^BAT_ROW_Z = \{([^}]*)\}", _lua, re.M)
_rows = [v.strip() for v in (_rowz.group(1).split(",") if _rowz else [])]
check("...and both stand on the bottom card row, clear of the dice band",
      _rows == ["ROW_MAIN", "ROW_SIDE", "ROW_TIER"]
      and "BAT_CHIP_Z = ROW_TIER" in _lua
      and "BAT_READOUT_Z = BAT_CHIP_Z" in _lua
      and _num("ROW_TIER") - _num("CARD_L") / 2.0
      >= float(re.search(r"^EXHAUST_Z = \{(-?[\d.]+)",
                         _sv["LuaScript"], re.M).group(1)) - 0.01,
      "BAT rows %r, ROW_TIER %.2f" % (_rows, _num("ROW_TIER")))
check("...and the exhausted corner's ends are measured, not typed",
      "BAT_EXHAUST_X0 = batGraftShowX() - BAT_SHOW_HW" in _lua
      # ITS RIGHT-HAND END IS THE BANISHED CORNER NOW, 2026-11-30,
      # and that is the whole reason to check it: the two share one
      # band, so a typed end is a sweep that takes dice out of the
      # game or a corner the sweep reaches into.
      and "BAT_EXHAUST_X1 = BAT_BANISH_X0 - 0.6" in _lua
      and "BAT_BANISH_X1 = FELT.x1 - 0.75" in _lua
      and "BAT_BANISH_X0 = BAT_BANISH_X1 - 6.5" in _lua)
check("the readout's width has one owner",
      bool(re.search(r"^READOUT_HW = ", _mod, re.M))
      and not re.search(r"^BAT_READOUT_HW = [\d.]", _lua, re.M)
      and bool(re.search(r"^BAT_READOUT_HW = [\d.]+$",
                         _sv["LuaScript"], re.M)))
# AND THE PLATE IS THE DIAL'S OTHER FACE, 2026-11-22. They were two
# numbers for a day - the Health and the rounds left - and Jon took the
# round count off the table, so the plate shows what the disc reads.
#
# TWO OBJECTS SHOWING ONE NUMBER IS ONLY SAFE WHILE THERE IS NO PATH
# THAT WRITES ONE ALONE, which is the invariant here and the reason the
# old arrangement was worth a check of its own in the other direction.
# So: dialSet draws the plate, drawReadout reads STATE.dial and nothing
# else, the plate's buttons go through dialSet, and no clock survives.
_dialset = re.search(r"function dialSet\(.*?\nend", _lua, re.S).group(0)
_drawro = re.search(r"function drawReadout\(\).*?\nend\n",
                    _lua, re.S).group(0)
check("the plate is a face of the dial, not a number of its own",
      "drawReadout()" in _dialset
      and "STATE.dial" in _drawro
      and "STATE.clock" not in _drawro
      and "function dialPlus() dialSet(" in _lua
      and "function dialMinus() dialSet(" in _lua
      and "btn('-', 'dialMinus'" in _lua
      and "btn('+', 'dialPlus'" in _lua
      # ...AND THE CLOCK IS GONE FROM THE CODE, not merely unused: a
      # clockSet still sitting there is a second writer waiting to be
      # called. The comments that explain the removal are allowed to
      # name it, which is why this reads the stripped source.
      and not any(n in _lua_code for n in
                  ("STATE.clock", "clockSet", "clockPlus", "clockMinus",
                   "CLOCK_MAX")),
      "the plate and the dial can still disagree")
# ...AND NOTHING COUNTS THE ROUNDS, so both the setup and the battle
# have to SAY that in so many words. The rule did not go away with the
# counter - "if its last Splice is still standing when your difficulty's
# rounds are used up, it finishes the job and the Rats lose" - so a table
# that shows no count and says nothing about one is a table that has
# quietly dropped a losing condition.
check("...and the table says out loud that nothing counts the rounds",
      _lua_code.count("keep the count yourselves") == 2
      and "rounds are used up" in _RULES["bat"]
      and "the Rats lose" in _RULES["bat"],
      "the round count vanished without the table admitting it")
check("...and the plate is named for the number it carries",
      "READOUT_NAME = 'Health Readout'" in _lua
      and '"Nickname": "Health Readout"' in _mod
      and "Round Counter" not in _lua and "Round Counter" not in _mod)

# THE DIE THAT MARKS THE ACTIVE RAT IS THE ONE THE RULEBOOK NAMES.
#
# setupBAT laid the Health die on the Rat's corner and nothing compared
# it with the book, because the harness only asked whether that corner
# was a snap point and the rulebook checks are all about numbers. This
# reads the die out of the sentence that defines it.
#
# RE-ANCHORED 2026-11-16, from the components list to the Splice Phase.
# The components bullet used to name the die and say what it was for;
# all four books now print one shared From-20-Strong wording that lists
# the stat dice and the Chip and says nothing about what each game does
# with them, because a future revision may use the ones a game does not.
# The die is still named twice in bat.html - when it is placed and when
# it moves - and the second check holds those two against each other, so
# the cross-check this had before the move survives the move.
_bat_html = text("rules/bat.html")
# THE VERB IS NOT THE RULE (2026-11-24). This read 'put the <b>X die</b>
# on it' and went None the moment the Splice Phase step was reworded to
# 'place', which took both checks below down with it and reported the
# rulebook as naming no die at all - a scary failure for a line that still
# names the Recovery die as plainly as before. Only the die name is the
# claim, so either verb is accepted; the battle's own sentence (checked
# just below) is what holds the two halves of the book together.
_marks = re.search(r"(?:put|place) the <b>(\w+) die</b> on it", _bat_html)
_mark_src = re.search(r"setMarker\('(\w+)', batMarkX\(1\), batMarkZ\(\)[,)]",
                      _lua)
check("the mod marks the active Rat with the die rules/bat.html names",
      _marks and _mark_src and _marks.group(1) == _mark_src.group(1),
      "rulebook %r, setup %r"
      % (_marks and _marks.group(1), _mark_src and _mark_src.group(1)))
# INVERTED ON 2026-12-03, when the hero shipped. The battle used to move
# this die to an active Rat each round; there is no active Rat now, so the
# book has to say the die is NOT used - and say it of the die the Splice
# Phase placed, which is what still ties the two halves of the book
# together. A battle that silently stopped naming it would pass a check
# that only asked for the move to be absent.
check("...and the battle says that same die is not used",
      _marks and ("the <b>%s die</b> is not used" % _marks.group(1))
      in _bat_html,
      "the Splice Phase places %r" % (_marks and _marks.group(1),))
check("...and the harness checks which die is really on the card",
      "and the Recovery die is the one on the first Rat" in _ts
      and "and no Health die is sitting on any Rat" in _ts)

# AND EVERY RULEBOOK SENTENCE THE MOD QUOTES IS STILL IN THE RULEBOOK
# (2026-12-04). tts/lua.lua explains itself by quoting the book, which is
# the right way round - the book owns the rule and the mod should defer to
# it - but a quotation is a CLAIM ABOUT ANOTHER FILE and nothing here was
# checking it. Four had drifted, all found by reading rather than by
# running anything:
#   * the reveal step named the wrong deck AND the word 'part', which Jon
#     retired on 2026-11-23 - two drifts in six words.
#   * the active-Rat sentence was wrong in four places at once, and this
#     file reads the die's NAME out of that sentence a few lines above.
#   * the Red paragraph still said Red "is available to the attacking Rat
#     every round, so it stays on whichever Rat holds it", which the hero
#     of 2026-12-03 made false twice: no attacking Rat, and no holder.
#   SHORT, DISTINCTIVE FRAGMENTS ON PURPOSE. A whole sentence fails on any
# rewording at all, which is how an invariant turns into noise - the
# lesson the 'THE VERB IS NOT THE RULE' note above records. Each of these
# carries the rule itself, so a rewrite that keeps the rule passes and one
# that drops it fails. Re-anchor one rather than delete it.
#   AND THE MOD SIDE IS NORMALISED LIKE THE BOOK SIDE. A comment wraps,
# so the quote arrives split across '--' prefixes; stripping the prefix
# and flattening the whitespace is the same thing _plain does to the HTML,
# for the same reason. Matching the raw lines instead would fail on a
# reflow, which is formatting and not an error.
#   ALL FOUR BOOKS, AND NOT ONLY THE MOD, SINCE 2026-12-04. The first
# pass pinned five BAT sentences in tts/lua.lua, and sweeping the other
# three books the same day found eight more quotes that had rotted, in
# four files - so the quoting file is a column here rather than a
# constant. One of the eight was a RULE ERROR and not a wording drift:
# lua.lua had the battle pool arrive "all available", which leaves the
# book's own next step, recover 4 exhausted dice, nothing to recover.
#   AND SPELLING IS NORMALISED, which cost a false alarm on the way in.
# lua.lua writes COLOUR and every book prints COLOR, so the sweep read
# a correctly quoted sentence about the commit colour as missing. The
# books are American and the mod is British, deliberately and
# throughout; a check that cannot tell that apart from a drift would be
# retired inside a week.
def _qprose(rel):
    """A source file's comments, flattened and spelled like the books."""
    mark = "--" if rel.endswith(".lua") else "#"
    out = " ".join(
        re.sub(r"^\s*%s+\s?" % re.escape(mark), "", _l)
        for _l in text(rel).splitlines()
        if _l.strip().startswith(mark))
    return _despell(re.sub(r"\s+", " ", out))


def _despell(s):
    return s.replace("colour", "color").replace("Colour", "Color")


# game, fragment, and the file whose comments quote it.
_quoted_rules = (
    # -- BAT ---------------------------------------------------------
    ("bat", "Reveal 2 Splices from the Carcass deck", "tts/lua.lua"),
    ("bat", "place the Recovery die on it", "tts/lua.lua"),
    ("bat", "Do this after revealing the Experiment and the two Splices",
     "tts/lua.lua"),
    # RED'S TWO SENTENCES CAME OUT 2026-12-16. They pinned the book's
    # denial that Red was in the pool and its instruction to park it
    # alongside; Jon's revision says "Red becomes part of the shared
    # battle pool" and adds it to the available pool in setup step 6,
    # which is what batrev had done all along - startBattle sets
    # self.red.zone = "available" - so the BOOK was the owner that
    # disagreed and nothing measured moves.
    #   NOTHING REPLACED THEM, and that is the honest outcome rather
    # than a gap. What the mod does with Red is now a LAYOUT choice
    # (batRedPoolX seats it past the grid's last column, because the
    # grid has no column for a seventeenth die) and a layout choice has
    # no book sentence to quote. Red's rules are pinned elsewhere: the
    # either/or with the exposed graft's effect, and its place in the
    # dice cap, are checked against the battle step, not here.
    # MOVED 2026-12-09 BEFORE THAT: Red used to sit on the Prototyrant
    # Systems card, and the pin followed the book then too.

    # the Health sentence Jon rewrote on 2026-12-01. The clause is the
    # one that INVERTED - the book named four sharers and now names one
    # owner - so a quote of the old one is a wrong rule and not a
    # wrong word, which is why this is pinned and the 12 is not.
    ("bat", "there is no Health per Rat", "tts/lua.lua"),
    # the opening sweep. Each die KEEPS ITS STATE, which is the whole
    # reason the step after it has anything to do.
    ("bat", "those that were exhausted stay exhausted", "tts/lua.lua"),
    ("bat", "Place the Red die on a randomly selected Lab Rat",
     "tts/lua.lua"),
    ("bat", "give 2 Purple, 2 Blue, 1 Green and 1 Yellow to the old Tyrant",
     "tts/lua.lua"),
    # BOTH HALVES OF THE PARENTHESIS JON FIXED ON 2026-12-04. It used
    # to exclude exhausted dice as well, which contradicted the two
    # steps under it; what is pinned is that the sweep still TAKES the
    # exhausted ones and still LEAVES the banished ones, because a
    # reversal of either is a different game and not a reword.
    ("bat", "two piles (available dice and exhausted dice)",
     "tts/test_setup.py"),

    ("bat", "excluding banished dice", "tts/test_setup.py"),
    # -- NAP ---------------------------------------------------------
    ("nap", "place one into the row as your Primary assignment",
     "tts/lua.lua"),
    # examDraw()'S COMMENT QUOTED rules/nap.html UNTIL 2026-12-30, when
    # the book stopped describing the shipped Final Exam. startExam is
    # kept and reached by nothing, exactly as AoS's startAdvanced is, so
    # the sentence it implements now has only one owner that prints it -
    # simulation/nap.py - and the check two blocks up holds the two of
    # them together on the draw instead. A quote tuple needs a book.
    # THE ROW CAP, RE-QUOTED 2026-12-10. This was FINF Increase's
    # sentence and it left the book when FINF did. The Skulls box is
    # the only place nap.html prints the number now, and a Skull is
    # the only way left to overfill a row, so ASSIGN_SLOTS is held to
    # that sentence instead.
    ("nap", "while the Time Slot already holds 4", "tts/lua.lua"),
    # -- AoS ---------------------------------------------------------
    # no comment in the mod quotes aos.html - the AoS felt carries no
    # rule the script reads - so these two are held in the model,
    # which is where AoS's printed rules are quoted instead. An empty
    # row here would be a check that cannot fail.
    ("aos", "requires one available die of that color to be placed on "
            "that element", "simulation/aos.py"),
    ("aos", "the new result replaces the old one", "simulation/aos.py"),
    # -- NRJ ---------------------------------------------------------
    ("nrj", "Draw at random 3 Opportunities, 2 Notes and 2 Routines as "
            "retained", "tts/lua.lua"),
    # the pile's whole sentence, because "face-up near the table" is
    # printed three times in nrj.html - the Notes, the Routines and
    # the retained cards - and a fragment three rules share cannot
    # fail for any one of them.
    ("nrj", "Lay the 6 Research Notes face-up near the table",
     "tts/lua.lua"),
)
_qfiles = dict((_f, _qprose(_f))
               for _f in set(_r[2] for _r in _quoted_rules))
_drift = [(_g, _q, _f, _despell(_q) in _despell(_RULES[_g]),
           _despell(_q) in _qfiles[_f])
          for _g, _q, _f in _quoted_rules
          if _despell(_q) not in _despell(_RULES[_g])
          or _despell(_q) not in _qfiles[_f]]
check("every rulebook sentence a comment quotes is still in that rulebook "
      "(%d across 4 books)" % len(_quoted_rules), not _drift,
      "; ".join("%s.html %r: in book %s, in %s %s"
                % (_d[0], _d[1], _d[3], _d[2], _d[4]) for _d in _drift))

# AND THE NOTEBOOK ON THE TABLE IS A FIFTH OWNER OF BAT'S RULES.
# tts/build_mod.py writes a quick reference into the mod's notebook, and
# it is the only one of the five that a player READS AT THE TABLE while
# the rulebook sits in a PDF. It was a design generation behind on
# 2026-12-09, six days after the Prototyrant took over the battle, and
# the drift was not prose: it told the table to choose an active Rat and
# move the Recovery die to it (retired outright - there is no active Rat
# and that die is not used), to recover REC + 2 on a pass (it is 3), and
# to step the dial down each round (the dial has been HEALTH since
# 2026-11-21, so a table following it would have burnt the Prototyrant
# down a point a round). It also never mentioned the Systems card, a
# component the hero added and the setup deals.
#
# THE COMMENT PINS ABOVE CANNOT HOLD IT: _qprose reads a file's COMMENTS,
# and the notebook is a string the mod ships. So the same discipline is
# applied to the body text - each claim below is a phrase the notebook
# and bat.html BOTH carry, so it fails from either side and says which,
# and the retired wordings are named so that putting one back fails too.
#
# CASE IS IGNORED on purpose: the notebook SHOUTS its headings where the
# book bolds them, and the colour spelling is normalised as everywhere
# else here. What is compared is the rule, not the typography.
_nbsrc = text("tts/build_mod.py")
_nbsrc = _nbsrc[_nbsrc.index('("BAT quick reference"'):
                _nbsrc.index('("NAP quick reference"')]
_nbbat = _despell(re.sub(
    r"\s+", " ",
    " ".join(re.findall(r'"((?:[^"\\]|\\.)*)"', _nbsrc))
    .replace("\\n", " "))).lower()
_nb_bookside = _despell(_RULES["bat"]).lower()
_nb_says = (
    # the hero: who fights, with what, and what no longer applies.
    #   "THE PROTOTYRANT FIGHTS ALONE" AND "THE LAB RATS LEAVE THE TABLE"
    # until 2026-12-16, when Jon's revision had the Rat cards REMOVED FROM
    # THE GAME instead. Same rule - no active Rat, no Rat abilities - but
    # a stronger instruction, and the notebook now gives the instruction
    # rather than the consequence. The claim moved with it; "there is no
    # active rat" below is the half that says what it means in play.
    "remove the lab rat cards from the game",
    "there is no active rat",

    "the recovery die is not used",
    "lab rat abilities do not apply during the battle",
    "matching sides same and mixed split",
    # the three numbers the hero moved
    # "the cap" until 2026-12-16; Jon's revision says "the dice cap"
    # throughout the battle step, which is the clearer word for it.
    "the dice cap is never below 4",

    "recover 3 dice from the exhausted pool",
    "recover 4 exhausted dice",
    # the opening sweep, both halves of its parenthesis. TWO PILES since
    # 2026-12-16, where it was one combined pool "available and exhausted
    # alike" - the Tyrant's six come out of the available pile now.
    "two piles (available dice and exhausted dice)",
    "excluding banished dice",

    "those that were exhausted stay exhausted",
    "2 purple, 2 blue, 1 green and 1 yellow",
    # Health, after the clause that inverted
    "there is no health per rat",
    "no rat is ever knocked out",
    # the pass, which may be taken with a graft out
    "you may pass with a graft revealed",
)
_nb_gone = (
    "rec + 2",                    # the pass recovered REC + 2 pre-hero
    "move the recovery die to it",  # ...to the active Rat, in the battle
    "active rat may pass",        # the Prototyrant passes now
    "all four rats share it",     # Health inverted to one owner
    "step the dial down",         # the dial is Health, not the clock
    "rat abilities are silent",   # they do not apply at all
)
_nb_bad = (["%r is not in the notebook" % _q
            for _q in _nb_says if _q not in _nbbat]
           + ["%r is no longer in bat.html" % _q
              for _q in _nb_says if _q not in _nb_bookside]
           + ["%r is back in the notebook" % _q
              for _q in _nb_gone if _q in _nbbat])
check("the mod's BAT notebook says what bat.html says about the hero "
      "(%d claims, %d retired wordings)" % (len(_nb_says), len(_nb_gone)),
      not _nb_bad, "; ".join(_nb_bad))

# AND THE SAME DISCIPLINE FOR THE AoS TAB, which carries the finale's
# threshold - the one number that moved on 2026-12-09, and one a table
# reads off the notebook rather than out of a PDF. A tab still saying ONE
# forgiven failure would end games the rules have decided are won, and
# nothing held this sentence to aos.html before today. The BAT tab was a
# design generation behind for six days for exactly this reason.
_nbaos = text("tts/build_mod.py")
_nbaos = _nbaos[_nbaos.index('("AoS quick reference"'):]
_nbaos = _nbaos[:_nbaos.index('("NRJ campaign"')]
_nbaos = _despell(re.sub(
    r"\s+", " ",
    " ".join(re.findall(r'"((?:[^"\\]|\\.)*)"', _nbaos))
    .replace("\\n", " "))).lower()
_aos_bookside = _despell(_RULES["aos"]).lower()
# Each phrase is one the notebook carries; the three marked BOTH are also
# aos.html's own wording, so they fail from either side and say which.
# REWRITTEN 2026-12-27, when the tab stopped teaching the stages ending.
# Every claim here was about one Program in three stages; the tab now
# teaches the attrition finale, because that is the ending the AoS button
# sets up and the ending rules/aos.html describes. The tab was a design
# generation behind for six days once and this is the check that catches it.
_aos_says = ("win by completing every mission the difficulty demanded",
             "an empty pool is not a loss",
             "running out of dice is not one of them",
             "one fewer approaching than the last reset",
             "every assembly asks two programs",
             "the finale effect printed under its build slots")
# THE RETIRED WORDINGS HAVE TO DISCRIMINATE, which two of these did not
# when they were first written. "at most one failed element" is still the
# INSTALL rule and always will be - only the finale's copy moved - and
# "loses the game outright. the exhaust-2-misses" survives verbatim into
# the new sentence, where the THIRD element is what loses. Both passed
# while saying nothing. These three name the old sentences whole.
#   AND THE STAGES SENTENCES JOINED THEM. Each of the three added in
# 2026-12-27 is a WHOLE sentence of the retired tab rather than a fragment,
# for the reason above: "at most two" alone is three words the new text has
# every right to use about something else.
_aos_gone = ("at most one failed element across all three stages",
             "the second failed element is a catastrophic failure on that "
             "one program and loses the game outright",
             "two purple slots need two separate programs",
             "at most two failed elements across all three stages",
             "three stages of one advanced program",
             "the number of slots tells you nothing about the back")
_aos_bad = (["%r is not in the AoS notebook" % _q
             for _q in _aos_says if _q not in _nbaos]
            + ["%r is back in the AoS notebook" % _q
               for _q in _aos_gone if _q in _nbaos])
check("the mod's AoS notebook prints the finale's threshold and the flat "
      "fronts (%d claims, %d retired)" % (len(_aos_says), len(_aos_gone)),
      not _aos_bad, "; ".join(_aos_bad))
# THE THREE THE BOOK AND THE TAB REALLY SHARE, so each fails from either
# side. A pin has to be a phrase both actually carry, not the longer one of
# them: the tab shouts where the book bolds, and the two write the same rule
# in different words more often than not.
#   RE-PINNED 2026-12-27 onto the attrition finale. The two losses are the
# pins, because both are rules a player will assume the other way round -
# an empty pool reads like a loss and is not one.
_aos_both = ("an empty pool is not a loss",
             "running out of dice is not one of them",
             "the finale effect")
_aos_miss = [_q for _q in _aos_both
             if _q not in _aos_bookside or _q not in _nbaos]
check("...and aos.html says the three that are its wording too",
      not _aos_miss, "%r" % (_aos_miss,))

# EVERY DECK THAT WAITS IN A BOX HAS SOMETHING THAT TAKES IT OUT.
#
# IN_THE_BAG names the decks no SETUP deals, because they belong to a
# part of the game you reach rather than one you set up: the Final
# Exams, the Tyrant Attacks, the Health track card and the Advanced
# Programs. Every one of them now has a finale that deals it - the
# Health track card was the last holdout, and the Tyrant battle now puts
# it out with the Health die standing on the difficulty's number. So
# the list is empty, which is a stronger claim than the one this
# made while the card was still called optional.
_bagged = re.findall(r"'([^']+)'",
                     re.search(r"IN_THE_BAG = \{([^}]*)\}",
                               _lua, re.S).group(1))
_dealt_by_finale = [d for d in _bagged
                    if re.search(r"deckOut\('%s'" % re.escape(d), _lua_code)]
# ...EXCEPT THE ONE THE PLAYER FETCHES. The Wake-Up card belongs in a
# packet three cards deep, row 1 is full at Tier III, and TTS deck
# surgery at setup is the least reliable thing in lua.lua - so the setup
# tells the player to build the clock by hand instead of guessing at a
# put that may not land. It is named here so that staying in the bag is a
# DECISION rather than a deck somebody forgot, and the setup has to say
# so out loud.
# THE PROTOTYRANT SYSTEMS CARDS WERE IN HERE AND LEFT ON 2026-12-08.
# They joined on 2026-12-03 because WHICH face is in play is read off the
# sides the Lab Rats were set to in the lab and the script never saw those
# chosen - so the battle overlay said it in words and nothing was dealt.
# What that looked like at the table was the card the whole battle is
# played off being nowhere on it. The battle button now deals BOTH and
# lets the player take the one those sides call for, which needs no
# guess at the face, so the pair is an ordinary finale deal and this
# list is back to the one card nobody can deal: the Wake-Up's packet is
# three deep, row 1 is full at Tier III, and TTS deck surgery at setup
# is the least reliable thing in lua.lua.
# THE FIVE DRAFT DECKS WERE IN HERE AND LEFT ON 2026-12-23, after one
# day. They joined because nothing reached for them: the kit was handed
# over in words, on the argument that the AoS setup deals the SHIPPED
# stages finale and the rework's components alongside it would be two
# finales on one table. That argument was about the SETUP and it still
# holds - IN_THE_BAG in tts/lua.lua is where it lives. What it never
# justified was leaving the player no button at all.
#   WHAT THAT COST, exactly: Jon pressed "Start the Finale" on the AoS
# panel expecting the missions and got the stages, and reported it as
# nothing happening. The button was correct, the mod was correct, every
# check here passed, and the one thing nobody had written was the
# sentence saying which finale that button starts. A component that
# ships with no way to reach it reads as a broken component.
#   SO THE REWORK HAS ITS OWN BUTTON NOW - startDraftFinale, beside the
# shipped one, sharing STATE.finale so only one ending can be started.
# The five decks are an ordinary finale deal and _dealt_by_finale finds
# them, which is why this list is back to the one card nobody can deal.
BY_HAND = {"Wake-Up"}
check("every deck that waits in a box is dealt by a finale or handed "
      "to the player in words",
      sorted(set(_bagged) - set(_dealt_by_finale) - BY_HAND) == [],
      "never dealt: %r"
      % (sorted(set(_bagged) - set(_dealt_by_finale) - BY_HAND),))

# AND THERE IS NO RETIRED CARD IN THE BAG ANY MORE. A third set sat
# here for a day - RETIRED = {"Health Track"} - for a printed card the
# table had no job for: the dial took its number on 2026-11-21 and the
# rulebook dropped the component on 2026-11-22, but the sheet was still
# rendered and the deck was still in the box, so the mod had to tell a
# player who fetched it what carried the number instead.
#
# JON RETIRED THE PRINT ON 2026-11-23, so the whole chain is gone and
# this check is the stronger claim: not that the card is explained, but
# that no registry makes one.
#
# A PREDICATE SIX FILES WIDE, because a removal like this half-happens.
# A deck dropped from tts/decks.py while build_bat.py still renders the
# sheet leaves a PnP page no rulebook mentions; a sheet dropped while
# the manifest stands leaves the mod baking an art URL deploy.py never
# writes, and TTS answers that 404 by opening the Custom Tile dialog
# over a blank face - which reads as a broken object, not a missing
# file. So every file that named it is asked, in its CODE and not in
# its prose: each one carries a comment saying what left and why.
_track_homes = (("generator/build_bat.py",
                 ("BAT_HealthTrack", "TRACK_CSS", "TRACK_GREEN")),
                ("generator/pack.py", ("BAT_HealthTrack",)),
                ("generator/build_catalog.py", ("BAT_HealthTrack",)),
                ("tts/decks.py", ("BAT_HealthTrack", "Health Track")))
_track_left = sorted(
    "%s: %s" % (f, n) for f, names in _track_homes for n in names
    if n in chr(10).join(l.split("#")[0]
                         for l in text(f).splitlines()))
check("the Health track card is gone from every registry that made it",
      not _track_left
      # ...AND OUT OF THE SCRIPT'S OWN LISTS, which is where the
      # evidence of a half-removal sits: a label left in IN_THE_BAG
      # with no deck behind it, or a drop handler for a card that
      # cannot be held.
      and "'Health Track'" not in _lua_code
      and "Health track card is not used" not in _lua
      and "deckOut('Health Track'" not in _lua
      # ...AND OUT OF THE BOOK, and out of the SAVE, which is the only
      # one of these a player can see.
      and "Health track card" not in _RULES["bat"]
      and "Health Track" not in json.dumps(_sv),
      "still registered: %r" % (_track_left,))
# AND THE SPECIMENS DECK IS NEVER ASKED FOR ALL BUT ONE OF ITSELF.
#
# TTS COLLAPSES A DECK OF ONE into the card inside it: the Deck object
# is destroyed and a Card respawns in its place. moveN sends the
# remainder home after taking what it was asked for, so a call that
# leaves exactly one card is a call whose putHome is handed a handle
# that no longer exists - and the card stands where the deck was. That
# is pad(4), the staging band at the bottom edge of the felt. Jon
# photographed it there on 2026-11-21 and again on 2026-11-22: a
# Specimen lying across the exhausted corner, at Standard and at Hard,
# which take 7 of the 8.
#
# tts/test_setup.py CANNOT CATCH THIS. Its deck model keeps a deck of
# one alive and named, so putHome succeeds there and the card goes
# home; every assertion about the band passed while the table had a
# card lying in it. Modelling the collapse is the real fix and is not
# done - so this is a SOURCE check, and it is the only thing standing
# between that card and the felt.
#
# THE PREDICATE IS THE CALL, not a name: setupBAT hands moveN the whole
# deck, and no moveN call anywhere is handed BAT's per-rung count.
_spec_n = len(_gbat["SPECIMENS"])
_moveN_args = re.findall(r"moveN\([^;]*?,\s*([A-Za-z_][\w.\[\]']*)\)",
                         _lua_code)
check("BAT asks moveN for the whole Specimens deck, never all but one",
      ("upg = moveN(deckOut('Specimens', pad(4)), upg, BAT_SPECIMENS)"
       in _lua_code)
      and ("BAT_SPECIMENS = %d" % _spec_n) in _lua_code
      and "spec" not in _moveN_args
      # ...AND THE RUNG'S COUNT IS REACHED BY TAKING THE SURPLUS BACK
      # OUT, one card per step, after the pool is shuffled - so which
      # Specimens go back to the box is random rather than whichever
      # two the deck order put first.
      and "if held > spec and pick then dropCard(upg, pick) end" in _lua_code
      and _lua_code.index("if upg then upg.shuffle() end")
      < _lua_code.index("if held > spec and pick"),
      "%d Specimens printed; moveN counts in lua.lua: %r"
      % (_spec_n, _moveN_args))

check("...and the setup really tells them to build the clock",
      "BUILD THE CLOCK BEFORE YOU START" in _lua
      and "shuffle it" in _lua and "underneath the first six" in _lua,
      "the Wake-Up card waits in the bag and nothing says to fetch it")


# THE HEALTH TRACK CARD'S PRINTED GRID WAS MEASURED HERE, off the
# rendered sheet, and held against TRACK_PITCH and TRACK_GRID_DZ: the
# mod put a snap point in the middle of each of the fifteen spaces, so
# an art change that moved the grid a millimetre would have dropped
# the Health die between numbers.
#
# NOTHING POINTS AT THAT GRID ANY MORE. The dial beside the battle
# pool carries the Prototyrant's Health as of 2026-11-21, nothing
# deals the card, and TRACK_PITCH, TRACK_GRID_DZ, TRACK_SPACES and
# TRACK_CELL went with it - so this measured a card against constants
# that no longer exist. The claim that replaces it is below: that the
# constants really are gone, which is what makes the measurement
# unnecessary rather than merely unperformed.
# IN THE CODE, NOT IN THE PROSE. Both files carry a comment naming
# what was removed and why, which is the point of the comment; what
# must be gone is every line that could still be executed.
_mod_code = chr(10).join(l.split("#")[0]
                        for l in _mod.splitlines())
_gone = [n for n in
         ("TRACK_PITCH", "TRACK_GRID_DZ", "TRACK_SPACES", "TRACK_CELL",
          "trackSpace", "trackPark", "BAT_TRACK")
         if n in _lua_code or n in _mod_code
         or re.search(r"^%s" % n, _sv["LuaScript"], re.M)]
check("nothing in the mod still points at the Health track's grid",
      not _gone and "def track_cells" not in _mod_code,
      "still live: %r" % (_gone,))
# ONE BUTTON PER GAME THAT HAS A FINALE, and none for the Imposter
# scenario, which is itself NRJ's finale and has nothing after it.
_fin = re.search(r"^FINALE = \{(.*?)^\}", _lua, re.M | re.S)
_fingames = re.findall(r"(\w+) = \{'([^']+)', (\w+),",
                       _fin.group(1) if _fin else "")
check("each of the three games has a finale button",
      sorted(g for g, _, _ in _fingames) == ["AoS", "BAT", "NAP"],
      "%r" % (_fingames,))
check("...and each one calls a function that exists",
      all(re.search(r"^function %s\(" % fn, _lua, re.M)
          for _, _, fn in _fingames),
      "%r" % ([fn for _, _, fn in _fingames],))
# THE PANEL SHOWS IT ONCE. It deals cards and shuffles decks, so
# pressing it twice would deal a second set of Final Exams onto the
# first - and the thing that stops that is one flag, set before the
# work starts and cleared by every setup.
check("...shown only after a setup, and only until it is used",
      "if FINALE[g] and not STATE.finale then" in _lua_code
      and _lua_code.count("STATE.finale = false") == 5
      and "STATE.finale = true" in _lua_code,
      "%d resets" % _lua_code.count("STATE.finale = false"))
# A SWEEP ASKS DECK_OF, NOT o.type. In TTS the overlay is a Tile and
# the type test spares it; in the harness every leaf answers "Card",
# and the sweep bagged the NAP table - the mat is 56 units wide, so
# its centre sits inside an Assignment space. DECK_OF holds exactly
# the cards this mod prints, which is the question being asked.
check("the finale sweep decides what a card is from DECK_OF",
      "function isGameCard" in _lua_code
      and "DECK_OF[base] ~= nil" in _lua_code
      and "if isGameCard(o) and packable(o) then" in _lua_code
      and not re.search(r"t == 'Card' or t == 'Deck'", _lua_code))
check("...and the harness checks the overlay survives all three",
      "and the table overlay is still on the table" in _ts
      and "and so is the rulebook and both counters" in _ts)
# EVERY FINALE PLACEMENT IS A BOX THE MAT ALREADY DRAWS. The overlay
# is a printed image built when the mod is built, so a finale space
# that is not one of the drawn ones is a card on bare felt with no
# outline under it and no snap to catch it.
_placed = re.findall(r"deckOut\('(?:Final Exams|Tyrant Attacks|"
                     r"Advanced Programs)'[^)]*\{([^}]*)\}", _lua_code)
check("the finales deal onto spaces, not onto coordinates",
      _placed and not [p for p in _placed if re.search(r"-?\d+\.\d", p)],
      "literal positions: %r" % (_placed,))

# THE ALT VIEW IS TOLD WHICH WAY UP A LANDSCAPE CARD IS.
#
# SidewaysCard is what makes the card landscape ON THE TABLE and it was
# always right; the Alt preview is a separate thing that reads
# AltLookAngle, and with no angle set it stands every card's long edge
# up. Eleven of the thirty decks are landscape, so this was most of the
# text in the mod being read with your head tilted.
#
# AND ONE ANGLE IS NOT ENOUGH. A flip reverses the sense of the roll,
# so a single value is right for the face it was measured on and 180
# degrees out on the other: the first one tried gave Jon side B of a
# Lab Rat correct and side A - the side you read - upside down. The
# save bakes the face-up angle, which is the one every landscape card
# is dealt on and the one that still reads correctly if assigning the
# angle from a script turns out not to take; lua.lua swaps them as
# cards are turned over.
#
# BOTH HALVES, OR NEITHER. A card dragged off a deck is built from the
# entry inside it, so the deck and every card in it have to carry the
# angle - exactly like SidewaysCard and the scale, both of which were
# once set on the deck alone.
_alt_up = re.search(r"^ALT_LOOK_UP = \((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)",
                    _mod, re.M)
_alt_dn = re.search(r"^ALT_LOOK_DOWN = \((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)",
                    _mod, re.M)
_up = tuple(float(v) for v in _alt_up.groups()) if _alt_up else None
_dn = tuple(float(v) for v in _alt_dn.groups()) if _alt_dn else None
check("there is an Alt-view angle for each face of a landscape card",
      None not in (_up, _dn), "up %r, down %r" % (_up, _dn))
check("...and they are a half turn apart, which is what a flip does",
      _up and _dn and round(abs(_up[2] - _dn[2]) % 360.0, 3) == 180.0,
      "up %r, down %r" % (_up, _dn))
# ONE OWNER. Both numbers are generated into the header, so the script
# cannot drift from the angle the save was built with.
check("...and the script is given both of them, not its own copies",
      bool(re.search(r"^ALT_LOOK_UP = \{-?\d+, -?\d+, -?\d+\}$",
                     _sv["LuaScript"], re.M))
      and bool(re.search(r"^ALT_LOOK_DOWN = \{-?\d+, -?\d+, -?\d+\}$",
                         _sv["LuaScript"], re.M))
      and not re.search(r"^ALT_LOOK_(UP|DOWN) = ", _lua, re.M),
      "the header or lua.lua has the wrong one")
_noangle, _extra = [], []
_counts = {True: 0, False: 0}


def _walk_cards(o):
    if o.get("Name") in ("Card", "CardCustom", "Deck"):
        got = o.get("AltLookAngle")
        got = ((got["x"], got["y"], got["z"]) if got else None)
        name = o.get("Nickname") or o.get("Name")
        _counts[bool(o.get("SidewaysCard"))] += 1
        if o.get("SidewaysCard"):
            if got != _up:
                _noangle.append((name, got))
        elif got is not None:
            _extra.append((name, got))
    for k in o.get("ContainedObjects") or []:
        _walk_cards(k)


for _o in _sv["ObjectStates"]:
    _walk_cards(_o)
check("every landscape card and deck is built holding the face-up angle",
      not _noangle and _counts[True] > 0,
      "%d sideways objects, %d wrong: %r"
      % (_counts[True], len(_noangle), _noangle[:4]))
check("...and no portrait one carries an angle it does not need",
      not _extra, "%d with an angle they should not have: %r"
      % (len(_extra), _extra[:4]))
# AND IT IS THE LANDSCAPE DECKS OF decks.py, not a list typed twice:
# the sheets are 1050x750 cells for exactly those, so the flag, the
# scale and now the Alt angle all come off the same `land`.
_land = re.findall(r"land=(True|False)", _decks)
check("the mod's landscape cards are decks.py's landscape decks",
      _counts[True] > 0 and _land.count("True") > 0
      and "alt_look(bool(d['land']))" in _mod
      and "out.update(alt_look(sideways))" in _mod,
      "%d sideways objects for %d landscape decks"
      % (_counts[True], _land.count("True")))
# THE SWAP ITSELF: read off the face the card is lying on, and only
# for a landscape CARD - a deck is not a card and a portrait card
# wants no angle at all. tts/test_setup.py turns one over both ways
# and checks the angle follows; this is that the mechanism is there.
check("the script sets the angle from the face that is actually up",
      "function onObjectRotate" in _lua_code
      and "o.is_face_down and ALT_LOOK_DOWN or ALT_LOOK_UP" in _lua_code
      and "o.type ~= 'Card'" in _lua_code
      and "d.SidewaysCard == true" in _lua_code)
check("...and the harness turns a card over and checks it followed",
      "...and turning it over gives the Alt view the other angle" in _ts
      and "and turning it back gives the first one again" in _ts
      and "leaves its Alt angle alone" in _ts)
# THREE WAYS IN, because onObjectRotate alone did not catch the flip
# Jon actually made. The docs raise it for a deliberate rotation and
# not for physics, which leaves F - a player ACTION with its own
# event - and picking a card up and putting it down the other way up.
check("every way of turning a card over reaches the Alt angle",
      all(t in _lua_code for t in ("function onObjectRotate",
                                   "function onPlayerAction",
                                   "Player.Action.FlipOver",
                                   "altFace(obj)")),
      "a trigger is missing")
check("...and the harness exercises all three of them",
      "the F key" in _ts and "a pick-up and drop" in _ts
      and "g.onObjectRotate(" in _ts)
# A VECTOR. Every rotation in lua.lua is a plain {x, y, z} and TTS
# takes them all, so the first version assigned one here too and
# nothing changed at the table; every published example of
# alt_view_angle uses Vector(), and the plain form is reported to
# error from the console.
check("the Alt angle is assigned as a Vector, not three loose numbers",
      "Vector(a[1], a[2], a[3])" in _lua_code
      and "o.alt_view_angle = altVector(want)" in _lua_code
      and "and the angle was set as a Vector" in _ts)

# DECK_OF IS WHAT LETS A MERGED DECK BE TAKEN APART AGAIN - it is the
# only table that says a Task belongs to the Assignment deck - so it is
# generated from decks.py rather than typed, and it has to cover every
# deck: one missing entry is one deck that never comes back.
_dof = re.search(r"^DECK_OF = \{(.*)\}$", _hdr, re.M)
_dcards = dict(re.findall(r"\['([^']+)'\] = '([^']+)'",
                          _dof.group(1) if _dof else ""))
_dlabels = set(re.findall(r"label='([^']+)'", _decks))
check("every deck in tts/decks.py can be found again from its cards",
      set(_dcards.values()) == _dlabels
      and all(_dcards.get(l) == l for l in _dlabels),
      "DECK_OF covers %r, decks.py has %r"
      % (sorted(set(_dcards.values())), sorted(_dlabels)))
check("nothing writes that table down a second time",
      "DECK_OF = {" not in _lua and "'DECK_OF = { %s }'" in _mod)

# ONE OBJECT PER FACE. The Chip was a Custom_Token carrying one image,
# and a token with one image shows that image MIRRORED on its
# underside - which is why the script spent weeks turning to a number
# side that did not exist. It briefly became a two-faced Custom_Tile;
# it is a token again, and BAT's dial is an object of its own, because
# no game reads both and two objects cost almost nothing.
_chip_obj = [o for o in _sv['ObjectStates'] if o.get('Nickname') == 'Chip']
_ci = (_chip_obj[0].get('CustomImage') or {}) if _chip_obj else {}
_dial_obj = []


def _find_dial(objs):
    for o in objs:
        if o.get('Nickname') == 'Dial':
            _dial_obj.append(o)
        _find_dial(o.get('ContainedObjects', []))


_find_dial(_sv['ObjectStates'])
_di = (_dial_obj[0].get('CustomImage') or {}) if _dial_obj else {}
check("the Chip carries the colours and nothing else",
      bool(_chip_obj) and _chip_obj[0]['Name'] == 'Custom_Token'
      and 'Chip_Colour' in (_ci.get('ImageURL') or '')
      and not (_ci.get('ImageSecondaryURL') or ''),
      'the Chip is %r with a second image %r'
      % (_chip_obj[0]['Name'] if _chip_obj else None,
         (_ci.get('ImageSecondaryURL') or '(none)')[-22:]))
check("the Dial is an object of its own, with the dial on it",
      len(_dial_obj) == 1 and 'Chip_Dial' in (_di.get('ImageURL') or ''),
      'found %d Dial objects' % len(_dial_obj))
# ITS OWN ROTATION VALUES, so TTS turns it when a number is typed.
_dv = (dict((int(v['Value']), int(v['Rotation']['y']))
            for v in (_dial_obj[0].get('RotationValues') or []))
       if _dial_obj else {})
check("the Dial turns itself when you type a number at it",
      sorted(_dv) == list(range(21)),
      'rotation values %r' % sorted(_dv))
check("both faces ship from images/",
      len([f for f in os.listdir(os.path.join(ROOT, 'images'))
           if f.startswith('Chip_Colour')]) == 1
      and len([f for f in os.listdir(os.path.join(ROOT, 'images'))
               if f.startswith('Chip_Dial')]) == 1)
# AND NOTHING CLAIMS THE OLD IMAGINARY ONE. CHIP_NUM was five angles
# for a face that was never there.
check("nothing turns the Chip to a face it does not have",
      not re.search(r'^CHIP_NUM', _lua, re.M)
      and bool(re.search(r'^CHIP_DIAL = ', _sv['LuaScript'], re.M)),
      'CHIP_NUM is back, or CHIP_DIAL is not generated')

# ---------------------------------------------------------------------
# EVERY ASSET THE MOD LOADS COMES OUT OF THIS REPOSITORY.
#
# The dice were the official 20 Strong mod's, served from Steam, and
# both Chip faces were photographs of the physical component sitting
# in images/ - which made CONTENT_NOTICE.md false where it says no
# Chip Theory Games artwork is reproduced here. tts/make_dice.py and
# tts/make_chip.py draw replacements. This is the check that keeps
# the notice honest: anything loaded from a host that is not the
# repo's own CDN is a dependency on art the set does not own.
_hosts = set()
for _m in re.finditer(r'"(?:FaceURL|BackURL|ImageURL|ImageSecondaryURL'
                      r'|DiffuseURL|PDFUrl|URL)": "([^"]+)"',
                      json.dumps(_sv)):
    _u = _m.group(1)
    if _u:
        _hosts.add(re.sub(r'^(https?://[^/]+).*', r'\1', _u))
check("every image and book the mod loads comes from this repository",
      _hosts <= set(["https://cdn.jsdelivr.net",
                     "https://raw.githubusercontent.com"]),
      "also loads from %r" % (sorted(_hosts - set([
          "https://cdn.jsdelivr.net",
          "https://raw.githubusercontent.com"])),))
# AND THE EIGHT DICE ARE REALLY THERE. A die whose URL 404s shows as
# a blank white cube with no error anywhere, which is the same way a
# missing card sheet failed for a month.
_dice_want = ["Blue", "Green", "Health", "Purple", "Recovery", "Red",
              "Strategy", "Yellow"]
_dice_have = sorted(set(re.findall(r'Die_(\w+)_[0-9a-f]{8}\.png',
                                   json.dumps(_sv))))
_dice_png = sorted(set(re.findall(r'^Die_(\w+)_[0-9a-f]{8}\.png$', f)[0]
                       for f in os.listdir(os.path.join(ROOT, "images"))
                       if re.match(r'^Die_\w+_[0-9a-f]{8}\.png$', f)))
check("the save names all eight dice, and all eight are in images/",
      _dice_have == _dice_want and _dice_png == _dice_want,
      "save %r, images/ %r" % (_dice_have, _dice_png))

# AND EACH DIE SHOWS THE FACES IT IS ROLLED WITH.
#
# simulation/dice.py FACES is the project's canonical table - every
# simulation run and both playtest engines roll against it - and the
# colours are a ladder: red hits on five faces in six, purple four,
# blue three, green two, yellow one, each with a single crit.
#
# THE FIRST GENERATED DICE GAVE EVERY COLOUR FIVE HITS AND A CRIT,
# which is the red die drawn five times, so a yellow die hit on five
# faces instead of one. Nothing caught it: the geometry was verified
# to the pixel, the registration to a tenth of a degree, and the mod
# harness counts cards rather than reading art. A playtest on those
# dice would have produced numbers that meant nothing and no error
# anywhere. This reads the ink off the drawing and holds it to the
# table the model uses.
_FACES_SRC = text("simulation/dice.py")
_faces_m = re.search(r"^FACES = \{(.*?)^\}", _FACES_SRC, re.S | re.M)
_faces = dict((k, [int(v) for v in re.findall(r"\d+", vals)])
              for k, vals in re.findall(r'"(\w+)":\s*\[([^\]]*)\]',
                                        _faces_m.group(1) if _faces_m else ""))
check("simulation/dice.py still gives every colour six faces",
      len(_faces) == 5 and all(len(v) == 6 for v in _faces.values()),
      "got %r" % (dict((k, len(v)) for k, v in sorted(_faces.items())),))


def _die_faces(path):
    """The six faces of a die sheet as success values, read off the art.

    BY LEVEL, NOT BY THRESHOLD. A blank is an empty face here and a
    full gear ring on the components these replace, so no absolute
    cut classifies both; the crit is the single highest ink level,
    and if two levels remain below it the lower is the blank.
    """
    from PIL import Image, ImageChops
    im = Image.open(path).convert("RGB")
    side = im.size[0]
    cell = side / 3.0
    vals = []
    for r in (1, 2):
        for c in (0, 1, 2):
            box = (int(cell * (c + 0.5) - cell / 2),
                   int(cell * (r + 0.5) - cell / 2),
                   int(cell * (c + 0.5) + cell / 2),
                   int(cell * (r + 0.5) + cell / 2))
            f = im.crop(box)
            flat = Image.new("RGB", f.size, f.getpixel((3, 3)))
            ch = ImageChops.difference(f, flat).split()
            m = ImageChops.lighter(ImageChops.lighter(ch[0], ch[1]),
                                   ch[2]).point(lambda v: 255 if v > 25 else 0)
            vals.append(sum(1 for v in m.get_flattened_data() if v))
    lv = sorted(set(int(round(v / 2000.0)) for v in vals))
    out = []
    for v in vals:
        k = int(round(v / 2000.0))
        out.append(2 if k == lv[-1] else (0 if len(lv) > 2 and k == lv[0]
                                          else 1))
    return out


_face_bad = []
for _c in sorted(_faces):
    _png = [f for f in os.listdir(os.path.join(ROOT, "images"))
            if f.startswith("Die_%s_" % _c.capitalize())]
    if not _png:
        _face_bad.append((_c, "no image"))
        continue
    _drawn = sorted(_die_faces(os.path.join(ROOT, "images", _png[0])))
    if _drawn != sorted(_faces[_c]):
        _face_bad.append((_c, _drawn, sorted(_faces[_c])))
check("every die is drawn with the faces simulation/dice.py rolls",
      not _face_bad, "drawn vs table: %r" % (_face_bad,))


# AND THE GEAR COUNTS THEM TOO.
#
# The components encode the ladder in the teeth: counted off the real
# dice, yellow has 2, green 3, blue 4, purple 5, red 6 - each one its
# number of non-blank faces, so a die says what it is worth before it
# is rolled. Ours do the same, from the same FACES table, which means
# a die now carries the claim twice and the two must agree.
#
# COUNTED OFF THE DRAWING, not off the constant that drew it. The
# radial profile has to be centred on the INK, not on the cell: two
# of the real dice have a glyph a few pixels off centre, and centring
# on the cell adds a one-cycle wobble that merges peaks and reads
# 2/2/4/4/6 instead of 2/3/4/5/6.


def _tooth_count(path, cell_col=0, cell_row=0):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    side = im.size[0]
    cell = side / 3.0
    box = (int(cell * (cell_col + 0.5) - cell / 2),
           int(cell * (cell_row + 1.5) - cell / 2),
           int(cell * (cell_col + 0.5) + cell / 2),
           int(cell * (cell_row + 1.5) + cell / 2))
    f = im.crop(box)
    w, h = f.size
    px = f.load()
    bg = px[3, 3]

    def ink(x, y):
        p = px[int(x), int(y)]
        return (abs(p[0] - bg[0]) + abs(p[1] - bg[1])
                + abs(p[2] - bg[2]) > 60)

    sx = sy = n = 0
    for y in range(0, h, 3):
        for x in range(0, w, 3):
            if ink(x, y):
                sx += x
                sy += y
                n += 1
    if not n:
        return 0
    cx, cy = sx / float(n), sy / float(n)
    prof = []
    for d in range(360):
        t = math.radians(d)
        got = 0
        for rr in range(int(w * 0.49), 10, -2):
            x, y = cx + rr * math.sin(t), cy - rr * math.cos(t)
            if 0 <= x < w and 0 <= y < h and ink(x, y):
                got = rr
                break
        prof.append(got)
    sm = [sum(prof[(i + k) % 360] for k in (-1, 0, 1)) / 3.0
          for i in range(360)]
    mean = sum(sm) / 360.0
    return sum(1 for i in range(360) if sm[i] > mean and sm[i - 1] <= mean)


_teeth_bad = []
for _c in sorted(_faces):
    _png = [f for f in os.listdir(os.path.join(ROOT, "images"))
            if f.startswith("Die_%s_" % _c.capitalize())]
    if not _png:
        continue
    _want = sum(1 for v in _faces[_c] if v)
    _got = _tooth_count(os.path.join(ROOT, "images", _png[0]))
    if _got != _want:
        _teeth_bad.append((_c, _got, _want))
check("each gear has one tooth per scoring face",
      not _teeth_bad, "drawn vs table: %r" % (_teeth_bad,))


# THE COLOUR WHEEL IS HELD TO CHIP_SEGMENT, the way the dial is held
# to CHIP_DIAL_MARK below. The script TURNS this face - CHIP_ANGLE is
# derived from these numbers - so art a few degrees out of register
# sends every turn to the wrong colour, and nothing about the picture
# looks wrong. make_chip.py draws the wedges FROM these angles; this
# measures the drawing and says so independently.
#
# ART_OFFSET is build_mod.py's own 197: its comment records the
# wedges at Red 233, Yellow 305, Green 17, Blue 89, Purple 161 and
# every CHIP_SEGMENT number as that less 197, the difference absorbed
# by CHIP_TRIM. CHIP_TRIM itself is not held here and cannot be - it
# is the nudge that lands a colour where a player reads it, and only
# the table can say what that is.
_ART_OFFSET = 197
_WEDGE_RGB = {"Red": (193, 18, 86), "Yellow": (233, 209, 55),
              "Green": (93, 146, 54), "Blue": (57, 124, 233),
              "Purple": (119, 70, 210)}


def _wedge_angles(path):
    import math
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    acc = {}
    for deg in range(1440):
        a = deg / 4.0
        t = math.radians(a)
        for rf in (0.33, 0.36, 0.39, 0.42):
            x, y = cx + (w * rf) * math.sin(t), cy - (h * rf) * math.cos(t)
            if not (0 <= x < w and 0 <= y < h):
                continue
            r, g, b, al = px[int(x), int(y)]
            if al < 200:
                continue
            best, bd = None, 1e9
            for nm, (R, G, B) in _WEDGE_RGB.items():
                dd = (r - R) ** 2 + (g - G) ** 2 + (b - B) ** 2
                if dd < bd:
                    best, bd = nm, dd
            if bd < 2500:
                acc.setdefault(best, []).append(a)
    out = {}
    for nm, angs in acc.items():
        sx = sum(math.sin(math.radians(x)) for x in angs)
        sy = sum(math.cos(math.radians(x)) for x in angs)
        out[nm] = math.degrees(math.atan2(sx, sy)) % 360.0
    return out


_seg_said = dict((k, int(v)) for k, v in re.findall(
    r"'(\w+)': (\d+)",
    re.search(r"CHIP_SEGMENT = \{(.*?)\}", _mod, re.S).group(1)))
_colour_png = [f for f in os.listdir(os.path.join(ROOT, "images"))
               if f.startswith("Chip_Colour")]
_got_wedge = (_wedge_angles(os.path.join(ROOT, "images", _colour_png[0]))
              if _colour_png else {})
_off = []
for _c, _a in sorted(_seg_said.items()):
    _want = (_a + _ART_OFFSET) % 360
    _have = _got_wedge.get(_c)
    if _have is None or min((_have - _want) % 360,
                            (_want - _have) % 360) > 1.5:
        _off.append((_c, None if _have is None else round(_have, 1), _want))
check("every colour wedge is where CHIP_SEGMENT says it is",
      not _off, "off register: %r" % (_off,))

# ---------------------------------------------------------------------

# THE DIAL IS HELD TO ITS OWN PICTURE. CHIP_DIAL is generated from
# where the numbers sit, so the picture is what can say the table is
# wrong: find the olive marker again and check it is where
# build_mod.py says it is, and that the numbers come out one slot
# apart all the way round.
#
# This outlived the scan it was written for. make_chip.py now draws
# the dial FROM CHIP_DIAL_MARK, and the check reads the same 327.8
# off the drawing that it read off the photograph.
#
# CHIP_DIAL_TRIM is NOT held here and cannot be: it is the nudge that
# lands the numbers where a player reads them, and only the table can
# say what that is. The same is true of CHIP_TRIM on the other face.
_dial_png = [f for f in os.listdir(os.path.join(ROOT, 'images'))
             if f.startswith('Chip_Dial')]
_said_mark = float(re.search(r'^CHIP_DIAL_MARK = ([\d.]+)', _mod,
                             re.M).group(1))
_slots = int(re.search(r'^CHIP_DIAL_SLOTS = (\d+)', _mod, re.M).group(1))


def _marker_angle(path):
    import math
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    w, h = im.size
    px = im.load()
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    sx = sy = 0.0
    n = 0
    for rr in range(int(cx * 0.55), int(cx * 0.95)):
        for d in range(1440):
            t = d * math.pi / 720
            x, y = cx + rr * math.sin(t), cy - rr * math.cos(t)
            if not (0 <= x < w and 0 <= y < h):
                continue
            r, g, b, a = px[int(x), int(y)]
            if (a > 200 and 90 < r < 175 and 100 < g < 185
                    and b < 110 and g > b + 30):
                sx += math.sin(math.radians(d / 4.0))
                sy += math.cos(math.radians(d / 4.0))
                n += 1
    if not n:
        return None
    return math.degrees(math.atan2(sx, sy)) % 360.0


_got_mark = (_marker_angle(os.path.join(ROOT, 'images', _dial_png[0]))
             if _dial_png else None)
check("the dial's zero is measured off the dial",
      _got_mark is not None and abs(_got_mark - _said_mark) < 1.5,
      'the scan puts the marker at %s, build_mod.py says %s'
      % (None if _got_mark is None else round(_got_mark, 1), _said_mark))
_dial = dict((int(a), int(b)) for a, b in
             re.findall(r'\[(\d+)\] = (\d+)',
                        re.search(r'^CHIP_DIAL = \{([^}]*)\}',
                                  _sv['LuaScript'], re.M).group(1)))
_step = 360.0 / _slots
_gaps = [(_dial[n + 1] - _dial[n]) % 360 for n in range(20)]
# EITHER WAY ROUND. The numbers run one way on the picture and the
# turn that brings them to the player goes the other, so what is
# held here is the size of the step, not its sign.
check("its numbers are one slot apart, all the way round",
      sorted(_dial) == list(range(21))
      and all(abs(min(g, 360 - g) - _step) < 1.0 for g in _gaps),
      'gaps %r, a slot is %.2f' % (sorted(set(_gaps)), _step))


# HOW MANY SLOTS THE RIM HOLDS IS AN OBSERVATION, like the five
# segment angles on the other face, and it is NOT checked here.
# Laying the numbers out for each candidate count and asking where
# the white ink falls looked like a measurement and is not one:
# 22 scores 1.19 against 24's 1.33, so the test prefers a count
# that is plainly wrong. A predicate that cannot tell right from
# wrong is worse than none - it would have passed whatever the
# table said. The count and CHIP_DIAL_TRIM are both for the table
# to confirm; what is held above is that the marker is where the
# scan puts it and that the numbers come out evenly spaced.

# THE RULEBOOK IN THE CORNER. Four PDFs fetched from rules/ rather than
# images/, so they are the one set of files the image manifest would
# not have covered, and a URL that 404s shows as a blank page with no
# error anywhere.
# FOUR BOOKS, ONE PER GAME. It was one Custom_PDF whose URL the
# script rewrote with setCustomObject and reload, which is the
# documented way and did not work at Jon's table: his autosave after a
# NAP setup still held BAT_Rulebook.pdf as the object's own URL. No
# error anywhere, right GUID, right URL table, wrong book in the
# corner. Each game's book is a component in that game's box now.
#
# They are fetched from rules/ rather than images/, so they are the
# one set of files the image manifest does not cover, and a URL that
# 404s shows as a blank page with no error anywhere.
_pdf = [o for o in _sv["ObjectStates"] if o["Name"] == "Custom_PDF"]
_bagged = [d for o in _sv["ObjectStates"] if o["Name"] == "Bag"
           for d in o.get("ContainedObjects", [])
           if d["Name"] == "Custom_PDF"]
# FIVE BOOKS AND FOUR GAMES, which still counts BOOKS and not games: IMP
# is a book and not a fifth game, and NAPM is not a sixth.
#   IT WAS FIVE FOR THREE DAYS BEFORE, from 2026-12-24. The attrition
# finale had one of its own, on the argument that it was a different game
# of AoS with its own setup, turn and loss conditions that the shipped AoS
# book described none of. That argument was right about the book and wrong
# about which book should move: the ending was the real one and aos.html
# was the stale one, so on 2026-12-27 the finale went into aos.html and the
# second book went.
#   AND IT IS FIVE AGAIN SINCE 2026-12-28, for NAP - and that one is
# UNCOMFORTABLE rather than decided. rules/nap.html is not stale: the
# Final Exam is the ending NAP's ladder was measured through, and
# simulation/nap.py models it. But the Master Adept is the only ending the
# finale button deals, so by the AoS test - a second book is right for a
# DRAFT ending beside a shipped one and wrong for THE ending - this book
# should be a chapter of nap.html, and by the other half of it nap.html is
# the calibrated game and should not be rewritten around something nothing
# has simulated. The licence has run out and nothing has replaced it;
# AGENTS.md says which way it can close. Do not resolve it by editing this
# comment.
# The two numbers are what they are because exactly one stands on the rail
# at a time.
#   AND IT IS FOUR AGAIN SINCE 2026-12-30. That discomfort closed the way
# AoS's did: Jon put the Master Adept into rules/nap.html and the second
# book went. THE PRICE IS NAMED RATHER THAN HIDDEN - simulation/nap.py
# still models the shipped Final Exam, so NAP's published ladder is now a
# figure about an ending no book describes, exactly as AoS's was between
# 2026-12-27 and the day aosatt.py was written. Nothing models the Master
# Adept.
check("there are four rulebooks, and one of them starts out",
      (len(_pdf), len(_bagged)) == (1, 3),
      "%d on the table, %d in boxes" % (len(_pdf), len(_bagged)))
_books = dict((o["Nickname"], o["CustomPDF"]["PDFUrl"])
              for o in _pdf + _bagged)
_nick = re.search(r"RULES_NICK = \{([^}]*)\}", _sv["LuaScript"])
_want = dict(re.findall(r"(\w+) = '([^']+)'",
                        _nick.group(1))) if _nick else {}
check("the script names a rulebook for every game",
      sorted(_want) == ["AoS", "BAT", "IMP", "NAP"],
      "got %r" % (sorted(_want),))
# ONE OF THOSE KEYS IS NOT A GAME, and it is a trap of its own: IMP reads
# NRJ's supplement and goes home to the NRJ box. A key that is taken for a
# box name files a book into a bag that does not exist, and the only
# symptom is deckOut finding nothing and saying MISSING RULEBOOK at the
# moment a player presses the button. There were two such keys while the
# attrition finale had a book - AoSF went home to the AoS box - which is
# what made RULES_BOX a table rather than an `if`.
# AND EVERY RUNG IS ON ITS OWN SIDE OF THE RIGHT MASTER ADEPT CARD. The
# deck is two DOUBLE-SIDED cards over four difficulties, so a player's
# card is a (card, face) pair and three of the four rungs are wrong if
# only the card is right. build_napmaster.adept_sides() renders RUNGS in
# order as fronts [0, 2] and backs [1, 3], so rung i is card i//2 + 1,
# face up when i is even; tts/lua.lua types that pairing out as two
# tables, and NOTHING ELSE COMPARES THEM. A face off by one deals a player
# somebody else's difficulty and every count on the table still reads
# right - the same shape as a card losing its text to another card, which
# is the failure the AoS book check could not see.
_rungs = [r[0] for r in (py_tables("generator/build_napmaster.py").get("RUNGS") or [])]
_pair = re.search(r"return \[faces\[0\], faces\[2\]\], \[faces\[1\], faces\[3\]\]",
                  text("generator/build_napmaster.py"))
check("build_napmaster.py still renders RUNGS as fronts 0,2 over backs 1,3",
      bool(_pair) and len(_rungs) == 4, "rungs %r" % (_rungs,))
def _lua_table(name, pattern):
    m = re.search(r"%s = \{([^}]*)\}" % name, _sv["LuaScript"])
    return dict(re.findall(pattern, m.group(1))) if m else {}

_acard = dict((k, int(v)) for k, v in _lua_table(
    "NAPM_ADEPT_CARD", r"(\w+) = (\d+)").items())
_aface = _lua_table("NAPM_ADEPT_FACE", r"(\w+) = (FACEUP|FACEDOWN)")
_want_pair = dict((r, (i // 2 + 1, "FACEUP" if i % 2 == 0 else "FACEDOWN"))
                  for i, r in enumerate(_rungs))
_got_pair = dict((r, (_acard.get(r), _aface.get(r))) for r in _rungs)
check("the mod deals each rung its own side of the Master Adept",
      bool(_rungs) and _got_pair == _want_pair,
      "want %r, got %r" % (_want_pair, _got_pair))

_hmap = dict(re.findall(r"\['([^']+)'\] = '([^']+)'",
                        re.search(r"HOME = \{(.*?)\}",
                                  _sv["LuaScript"], re.S).group(1)))
check("...and each book goes home to a box that is really on the rail",
      all(_hmap.get(_n) in ("BAT", "NAP", "AoS", "NRJ")
          for _n in _want.values()),
      "%r" % ({_n: _hmap.get(_n) for _n in _want.values()},))
check("...with the AoS book in the AoS box, naming the AoS rulebook",
      _want.get("AoS") == "AoS Rules"
      and _hmap.get("AoS Rules") == "AoS"
      and _books.get("AoS Rules", "").split("/")[-1].split("?")[0]
          == "AoS_Rulebook.pdf",
      "%r / %r" % (_hmap.get("AoS Rules"), _books.get("AoS Rules")))
# AND NO SECOND BOOK IS REACHABLE. This asked that DRAFT_BOOK named a book
# RULES_NICK knew, because the kit's own bug was a component correct in
# every table and loaded by no button. The table is gone, so what is
# checked is that it has not come back under a name nothing can serve: a
# book the script can deal is a file in rules/, two checks further down.
#   THE ASSIGNMENT AND NOT THE WORD. tts/lua.lua explains above
# rulesWanted() what DRAFT_BOOK was and why it went, so the bare name is in
# the published script on purpose - the third time in this one change that a
# substring could not tell a comment from a registration.
check("...and no ending names a second book of its own",
      "DRAFT_BOOK = {" not in _sv["LuaScript"],
      "DRAFT_BOOK is back in the published script")
check("...and rulesWanted is what the panel and the book's button read",
      _sv["LuaScript"].count("rulesWanted()") >= 3
      and "showRules(rulesWanted())" in _sv["LuaScript"])
check("...and every name it uses is a book that is really there",
      sorted(_want.values()) == sorted(_books),
      "script %r vs save %r" % (sorted(_want.values()), sorted(_books)))

# THE ATTRITION FINALE'S FIVE DECKS, and the one simplification that
# retired a whole class of bug. AoSD_Missions was a deck of TWO KINDS -
# eight missions and six Overheat cards sharing one back, because a
# face-down Mission deck had to give nothing away - so it carried a
# `names` list, build_mod.py published DRAFT_OVERHEAT out of it, and the
# Lua iterated that list to put the Overheat cards home. Three owners of
# one list, each of which had been a real hole before it was plugged.
#
# AoSF_Missions IS EIGHT MISSIONS AND NOTHING ELSE. A Program's two uses
# replaced the Overheat cards on 2026-12-26, so build_mod.py's positional
# default - 'Mission 1' .. 'Mission 8' - is true and no list is published.
# WHAT IS CHECKED HERE IS THAT IT STAYED THAT WAY: a `names` list on this
# deck means a second kind of card has joined the sheet, and then all
# three owners have to come back together.
#
# decks.py IS IMPORTED rather than walked. It renders nothing and imports
# nothing, which is the only reason the ban at the top of this file does
# not reach it; every build_*.py still goes through py_tables.
sys.path.insert(0, os.path.join(ROOT, "tts"))
import decks as _ttsdecks
_kitdecks = {d["key"]: d for d in _ttsdecks.DECKS if d["key"].startswith("AoSF_")}
_kitwantdecks = {
    "AoSF_Missions": (8, "CardBack_AoSF_Mission", "Attrition Missions"),
    # UNDER THE RETIRED DECKS' OWN NAMES, since 2026-12-27. These are the
    # cards construction deals now, so setupAoS reaches them by the labels
    # it has always used - 'Assemblies' and 'Covert Sensor Array' - and
    # 'Assembly 4' is once more the card Tier III drops. The names were
    # only free because AoS_Assemblies left tts/decks.py in the same
    # change; two decks answering to one nickname is what card='Attrition
    # Assembly' was there to prevent, and the distinct-nickname check
    # below is what would say so if they ever collided again.
    "AoSF_Assemblies": (8, "CardBack_AoSF_Assembly", "Assemblies"),
    "AoSF_CovertAssembly": (1, "CardBack_AoSF_Assembly",
                            "Covert Sensor Array"),
    "AoSF_Threats": (5, "unique", "Attrition Threats"),
    "AoSF_Payload": (3, "CardBack_AoSF_Track", "Attrition Payload"),
}
check("the attrition finale's five decks are registered in the mod",
      {k: (d["count"], d["back"], d["label"])
       for k, d in _kitdecks.items()} == _kitwantdecks,
      "%r" % ({k: (d["count"], d["back"], d["label"])
               for k, d in _kitdecks.items()},))
check("...and the Mission deck is one kind of card, so it names none of them",
      bool(_kitdecks) and not any(d.get("names") for d in _kitdecks.values()),
      "names on %r" % ([k for k, d in _kitdecks.items() if d.get("names")],))
# AND THE GENERATOR RENDERS THAT MANY FACES ONTO EACH SHEET. The counts
# in decks.py are what build_mod.py cuts the sprite grid by, so a deck
# that renders one card fewer than it registers deals a blank.
_fin = py_tables("generator/build_aosfinale.py")
check("...and the generator renders exactly those counts",
      len(_fin.get("ASSEMBLIES") or []) == 8
      and len(_fin.get("MISSIONS") or []) == 8
      and _fin.get("THREATS") == 5 and _fin.get("PAYLOAD") == 3,
      "ASSEMBLIES %r MISSIONS %r THREATS %r PAYLOAD %r"
      % (len(_fin.get("ASSEMBLIES") or []), len(_fin.get("MISSIONS") or []),
         _fin.get("THREATS"), _fin.get("PAYLOAD")))
# AND A BUTTON REACHES EVERY ONE OF THEM. This is the check the kit's own
# first day needed and did not have: five decks were in the box, every
# registry agreed, and the only wrong thing was that no control dealt
# them - which reads as a broken component and arrives as a bug report.
#
# IT READS THE FINALE TABLE NOW, not a second one beside it. Until
# 2026-12-27 AoS had two finale buttons and this check looked in
# DRAFT_FINALE for the attrition one; FINALE is where it lives, and
# asserting that is also how this check notices if AoS's entry is ever
# pointed back at startAdvanced, which is still in the file.
_lua = text("tts/lua.lua")
_aosfin = [l for l in _lua.split("FINALE = {", 1)[1].split("\n}", 1)[0].splitlines()
           if l.strip().startswith("AoS =")]
check("...and the attrition finale button deals all five of them",
      "function startAttritionFinale()" in _lua
      and "DRAFT_FINALE" not in _lua
      # THE TABLE'S OWN 'AoS =' LINE, not the first N characters after
      # it. The window was 600 and a comment written above that line the
      # same hour pushed the name out of it, so the check failed on
      # prose. A check whose answer depends on how much you explained
      # above the code is a check that punishes explaining.
      and len(_aosfin) == 1 and "startAttritionFinale" in _aosfin[0]
      and all("deckOut('%s'" % d["label"] in _lua
              or "deckOut('%s'," % d["label"] in _lua
              for d in _kitdecks.values()),
      "undealt %r" % ([d["label"] for d in _kitdecks.values()
                       if "deckOut('%s'" % d["label"] not in _lua],))
# AND THE THREAT ROW IS LAID OUT IN ORDER, which is a rule and not a
# layout. The row is read LEFT TO RIGHT - the rightmost Approaching card
# is the one that turns - so the deal has to take cards BY NAME. spread()
# would centre them on world x=0, which is not AoS's end of the table,
# and would deal them in whatever order takeObject handed back.
check("...and the threat row is dealt by name, in order, not spread",
      "lineUp(threats, AOSF_THREATS" in _lua
      and "spread(threats" not in _lua)
# AND NO TWO DECKS ANSWER TO ONE NICKNAME. build_mod.py nicknames a deck's
# cards '<card> N', so two decks sharing a `card` give two different cards
# the same name - and every by-nickname mechanism in lua.lua (dropCard,
# putHome, lineUp, findDeck's loose arm) then has two answers to one
# question. AoSF_Assemblies was written with card='Assembly' on 2026-12-26
# and collided with AoS_Assemblies' own cards, on a table where both decks
# are out at once; nothing in the repository would have said a word.
#
# A deck whose `card` IS its `label` is not a collision - a one-card deck
# names itself - so this counts distinct KEYS per name and not names.
_owners = {}
for _d in _ttsdecks.DECKS:
    for _n in {_d.get("card") or _d["label"], _d["label"]}:
        _owners.setdefault(_n, set()).add(_d["key"])
_shared = {k: sorted(v) for k, v in _owners.items() if len(v) > 1}
check("no two decks give their cards the same nickname",
      not _shared, "%r" % (_shared,))
# AND A DECK DEALT AS A ROW OR A COLUMN NEEDS ITS LABEL TO START WITH ITS
# CARD NAME. lineUp() and column() finish with snapFirst(label), which
# hunts for the nearest object whose name STARTS WITH the card name and
# drags it into slot 1 - that is how they repair TTS respawning a
# collapsed deck's final card wherever it likes. If the deck's own label
# does not match that prefix, snapFirst finds no deck, grabs the card in
# slot 2 instead, and the row comes out with a hole in it and the deck
# adrift. AoSF_Threats shipped that way for an hour on 2026-12-26.
#
# BAT's 'Lab Rats' / 'Lab Rat N' satisfies this BY LUCK, which is why it
# was never written down. A deck dealt as a pile does not care at all, so
# this only asks it of the decks lua.lua actually rows or columns out.
_rowed = set()
for _v, _lab in re.findall(r"local (\w+) = deckOut\('([^']+)'", _lua):
    if re.search(r"(?:lineUp|column)\(%s\b" % re.escape(_v), _lua):
        _rowed.add(_lab)
_bylabel = {d["label"]: (d.get("card") or d["label"]) for d in _ttsdecks.DECKS}
_prefix = sorted(l for l in _rowed
                 if l in _bylabel and not l.startswith(_bylabel[l]))
check("...and every deck dealt as a row starts with its own card's name",
      not _prefix and bool(_rowed),
      "rowed %r, mismatched %r"
      % (sorted(_rowed), {l: _bylabel.get(l) for l in _prefix}))
# AND THE KIT IT REPLACED IS REALLY GONE. A rename that leaves the old
# name somewhere is this repository's commonest failure - a deck can be
# right in every owner and still be registered twice.
#
# ASKED OF THE REGISTRIES AND NOT OF THE PROSE, which is the whole lesson
# of the paragraph above about positive phrase checks, from the other
# side. The first version of this check searched these files for the
# substring "AoSD" and failed instantly: decks.py, lua.lua and
# build_mod.py all EXPLAIN what the AoSD kit was and why it went, which is
# exactly the comment a reader wants and exactly what a substring sweep
# cannot tell from a live registration. So this reads the tables.
_dead = []
if any(d["key"].startswith("AoSD_") for d in _ttsdecks.DECKS):
    _dead.append("tts/decks.py DECKS")
if "AoSD" in (py_tables("tts/build_mod.py").get("RULEBOOK") or {}):
    _dead.append("build_mod.py RULEBOOK")
if "AoSD" in (py_tables("tts/build_mod.py").get("RULES_NICK") or {}):
    _dead.append("build_mod.py RULES_NICK")
for _g, _ds in (py_tables("generator/pack.py").get("GAMES") or {}).items():
    if any("AoSD" in str(_d) for _d in _ds):
        _dead.append("pack.GAMES[%s]" % _g)
if "aos_finale_draft" in (py_tables("rules/build.py").get("BOOKS") or {}):
    _dead.append("rules/build.py BOOKS")
check("...and no registry still carries the draft kit it replaced",
      not _dead, "still registered in %r" % (_dead,))
# THE CARRY-FORWARD BAG, and the two things about it that matter.
#
# Jon asked for somewhere to keep the cards he is carrying into the next
# game of the campaign (2026-11-12). It is a fifth bag on the rail, off
# the left end outside BAT - and it is NOT one of BOX, which is the
# whole point: BOX is what deckOut searches, putHome files into and
# packUp sweeps towards, so a fifth entry there would have the next
# setup deal the carried cards straight back out again.
_bags = dict((o.get("Nickname") or "", o) for o in _sv["ObjectStates"]
             if o["Name"] == "Bag")
_carry = [n for n in _bags if n.startswith("CARRY")]
check("there is one carry-forward bag on the rail",
      len(_carry) == 1, "%r" % (sorted(_bags),))
if len(_carry) == 1:
    _cb = _bags[_carry[0]]
    _ct = _cb["Transform"]
    # EMPTY IN THE SAVE. It is a place the player puts things; a bag
    # that shipped with cards in it would be holding them out of a game
    # nobody has played yet.
    check("...and it ships empty",
          not _cb.get("ContainedObjects"),
          "%d object(s) inside" % len(_cb.get("ContainedObjects") or []))
    # ON THE RAIL WITH THE OTHERS, at the pitch the pair it joins uses,
    # rather than at a number typed in here.
    _xs = dict((n, _bags[n]["Transform"]["posX"]) for n in _bags)
    _bat = [n for n in _bags if n.startswith("BAT")]
    _nap = [n for n in _bags if n.startswith("NAP")]
    _pitch = (round(_xs[_nap[0]] - _xs[_bat[0]], 2)
              if _bat and _nap else None)
    check("...to the left of the BAT box, at the same pitch",
          _pitch is not None
          and round(_xs[_bat[0]] - _ct["posX"], 2) == _pitch,
          "carry at %r, BAT at %r, pitch %r"
          % (_ct.get("posX"), _xs.get(_bat[0] if _bat else ""), _pitch))
    # AND CLEAR OF EVERYTHING ELSE ON THAT RAIL, which is the check
    # that was missing. The bag went to the right end first and landed
    # on BAT's rulebook, 2.6 away on the same z - the position checks
    # above all passed, because every one of them only compared the bag
    # with the other bags. One pitch of room is what the rail already
    # proves is enough for an object this size, so ask for that from
    # every neighbour rather than for a measured width.
    _rail = [o for o in _sv["ObjectStates"]
             if abs(o["Transform"]["posZ"] - _ct["posZ"]) < 2.5
             and o["GUID"] != _cb["GUID"]]
    _near = [((o.get("Nickname") or o["Name"]),
              round(o["Transform"]["posX"] - _ct["posX"], 2)) for o in _rail
             if _pitch is not None
             and abs(o["Transform"]["posX"] - _ct["posX"]) < _pitch - 0.01]
    check("...and a clear pitch from everything else on the rail",
          _pitch is not None and not _near, "%r" % (_near,))
    check("...and on the same rail, not in front of it",
          sorted(set(round(_bags[n]["Transform"]["posZ"], 2)
                     for n in _bags)) == [round(_ct["posZ"], 2)],
          "z values %r" % (sorted(set(round(_bags[n]["Transform"]["posZ"], 2)
                                      for n in _bags)),))
    # YELLOW, which is what was asked for and what tells it from the
    # four game boxes at a glance. Red and green high, blue low.
    _c = _cb["ColorDiffuse"]
    check("...and it is yellow",
          _c["r"] > 0.6 and _c["g"] > 0.5 and _c["b"] < 0.3
          and _c["r"] >= _c["g"] > _c["b"], "%r" % (_c,))
    # AND ONE FUNCTION TURNS THE GUID INTO AN OBJECT. It was settle()
    # alone until 2026-11-13, when Jon asked for the Imposter setup to
    # read what the campaign carried forward - so there are callers
    # now, and carryBag() is the single place that resolves it.
    _lua_all = _sv["LuaScript"]
    _boxtab = re.search(r"\nBOX = \{([^}]*)\}", _lua_all)
    check("...and its GUID is not one of BOX",
          _boxtab is not None and _cb["GUID"] not in _boxtab.group(1),
          "BOX = %r" % (_boxtab and _boxtab.group(1),))
    check("...but the script is given it, resolved in carryBag() alone",
          ("CARRY = '%s'" % _cb["GUID"]) in _lua_all
          and _lua_all.count("getObjectFromGUID(CARRY)") == 1
          and re.search(r"function carryBag\(\)[^}]*?"
                        r"getObjectFromGUID\(CARRY\)", _lua_all) is not None)
    # AND IT HAS NO HOME OF ITS OWN, which is NOT the same statement as
    # "it is not one of BOX" and is where the hole was. boxFor() does
    # not ask BOX; it asks what is INSIDE, so a bag holding a Research
    # Note answered the NRJ box and Pack up had somewhere to put the
    # carry bag. Two cards in, press a setup button, one card left.
    check("...and boxFor() exempts it, so Pack up cannot file it",
          "if isCarry(obj) then return nil end" in _lua_all
          and "function isCarry(obj)" in _lua_all)
    # AND EXACTLY ONE SETUP READS IT. A second one would be dealing
    # somebody else's carried cards into its own game.
    _reads = [_f for _f in re.findall(
        r"\nfunction (\w+)\([^)]*\)(.*?)\nend\n", _lua_all, re.S)
        if "carriedPool()" in _f[1]]
    check("...and the Imposter setup is the only thing that reads it",
          [_f[0] for _f in _reads] == ["setupImposter"],
          "%r" % ([_f[0] for _f in _reads],))

# THE RESEARCH POOL'S CAPS REACH THE MOD, out of the same tuple the
# rulebook and the lab are measured against above - see "HOW MANY CARDS
# ARE RETAINED". build_mod.research_pool() reads RETAIN out of
# simulation/finale.py and writes IMP_POOL into the generated header, so
# this compares the save with the file it was generated from rather than
# with a fifth copy of 3/2/2 typed in here.
#
# AND THE ORDER IS decks.py'S OWN, which is not decoration: the three
# sit side by side on the felt and only the landscape deck in the middle
# makes them fit, so a reordered table is a row that runs off the table.
_impool = re.search(r"\nIMP_POOL = \{(.*?)\}\n", _sv["LuaScript"])
check("the mod's IMP_POOL carries the same caps, in decks.py's order",
      _impool is not None
      and re.findall(r"\{'([^']+)', (\d+), (true|false), (\d+), '([^']+)'\}",
                     _impool.group(1))
      == [("Research Notes", "2", "false", "6", "Physical"),
          ("Devious Opportunities", "3", "true", "6", "Knowledge"),
          ("Backdoor Routines", "2", "false", "6", "Cover-Up")],
      "%r" % (_impool and _impool.group(1),))

# AND THE DOMAIN IN IT IS THE MODEL'S OWN. A retained card answers one
# domain and nothing printed on it says which, so the felt labels the
# row and the setup says it out loud - two more places for
# Knowledge/Physical/Cover-Up to drift from the three the simulation
# scores. build_mod.py reads ANSWERS out of simulation/finale.py; this
# is the other end of that wire.
_answers = py_tables("simulation/finale.py").get("ANSWERS", {})
check("...and the domains are simulation/finale.py's ANSWERS",
      _impool is not None
      and {g: d for d, g in _answers.items()}
      == {{"Research Notes": "BAT", "Devious Opportunities": "NAP",
           "Backdoor Routines": "AoS"}[n]: d
          for n, _c, _l, _k, d in re.findall(
              r"\{'([^']+)', (\d+), (true|false), (\d+), '([^']+)'\}",
              _impool.group(1))},
      "%r" % (_answers,))

# EVERY PLACE THE IMPOSTER TABLE DEALS TO HAS A BOX AND A SNAP UNDER
# IT (Jon, 2026-11-13: "label all the spaces and create snap points").
# impBoxes() is the one list the felt is painted from and the snap
# points are made from, so this counts the places rather than trusting
# that the two agree: the two corner piles, the row a session is
# played along, and one slot per card the caps allow.
_boxes = re.search(r"\nfunction impBoxes\(\)(.*?)\nend\n",
                   _sv["LuaScript"], re.S)
check("...and the mod builds those stacks and names them",
      "grp[k] = gatherInto(grp[k], d)" in _sv["LuaScript"]
      and "cand.setName('Candidates')" in _sv["LuaScript"]
      and "cand.setRotation(FACEDOWN)" in _sv["LuaScript"])
# AND NOTHING IN THAT CORNER IS TURNED. One build had both stacks laid
# on their side so a portrait card would fit a landscape row; the
# Opportunities ARE landscape, so that stood them on end and hung them
# over the back edge. Each stack keeps the shape of the card in it now,
# and the portrait one drops to share the back edge.
check("...and sets both of them down square, not on their side",
      "IMP_CAND_ROT" not in _sv["LuaScript"]
      and "IMP_CORNER_Z = ROW_CHAR + (CARD_W - CARD_L) / 2"
      in _sv["LuaScript"])
# AND IT MAKES TWO OF THEM, SPLIT BY CARD SHAPE - which is the one
# place the mod cannot do what the book says, and the reason is the
# tool rather than the game.
#
# A Deck in TTS carries ONE card size, taken from the sheet its cards
# were cut from, and the three families are not cut the same: a
# Devious Opportunity is 1050x750 per card and a Research Note
# 750x1050. Merged into one deck the stack keeps one aspect and paints
# the other family's back into it, stretched and hanging out of its
# box - which is what came out at Jon's table on 2026-11-13 with all
# eighteen cards correctly placed. On a table the eighteen really do
# shuffle together, every card being the same 63.5 x 88.9 stock, so
# rules/nrj.html is right and stays as it is.
check("...and splits them by card shape, because a TTS deck is one size",
      "local k = p[3] and 2 or 1" in _sv["LuaScript"]
      and "IMP_CANDW_X = impCorner(3)" in _sv["LuaScript"])
check("...and the sheets really are cut two ways",
      "land=False, game='NRJ', label='Research Notes'"
      in text("tts/decks.py")
      and "land=False, game='NRJ', label='Backdoor Routines'"
      in text("tts/decks.py")
      and "land=True, game='NRJ', label='Devious Opportunities'"
      in text("tts/decks.py"))
# AND unmix CAN TAKE IT APART AGAIN, which is not the same claim. A
# box cannot see into a deck it holds, so a Candidate deck stowed
# whole is cards the next deal cannot find: it came out 11, then 10,
# then 9, and every census said all 18 still existed.
check("...and unmix reads a pile the mod does not print by its contents",
      "if mine == '' or DECK_OF[mine] == nil then" in _sv["LuaScript"]
      and "DECK_OF[(n:gsub(' %d+$', ''))] ~= nil then" in _sv["LuaScript"])

check("the Imposter table paints its boxes from impBoxes()",
      _boxes is not None
      and "function impSnaps()" in _sv["LuaScript"]
      and "for _, b in ipairs(impBoxes()) do" in _sv["LuaScript"]
      and "step(function() impSnaps() end)" in _sv["LuaScript"])
check("...and make_template.py draws that same list",
      "for b in g.impBoxes().values():" in text("tts/make_template.py")
      and "draw_imp(d, lua)" in text("tts/make_template.py"))


def _bookfile(u):
    """The PDF a book's URL names, token and all stripped off."""
    return os.path.join(ROOT, "rules", u.rsplit("/", 1)[-1].split("?")[0])


_norules = [n for n, u in sorted(_books.items())
            if not os.path.exists(_bookfile(u))]
check("every rulebook the script can deal is a file in rules/",
      not _norules, "no such PDF: %r" % (_norules,))
# ...AND ITS URL MOVES WHEN THE BOOK DOES.
#
# The books keep fixed FILENAMES, unlike every image in the mod,
# because they are published deliverables that the README and the
# print-and-play both link by name. That makes their URLs stable,
# and a stable URL is one TTS answers out of its own asset cache for
# as long as the cache lives: Jon re-read a three-revision-old NAP
# book on 2026-11-11 while jsdelivr was serving the current file
# byte for byte. Nothing was broken. The fetch never happened.
#
# So build_mod hangs the file's own content hash off the URL as ?v=,
# which jsdelivr ignores and TTS keys its cache on. This checks the
# token against the bytes on disk, so a rebuilt book whose URL did
# not move fails here rather than at the table.
_stale = []
for _n, _u in sorted(_books.items()):
    _f = _bookfile(_u)
    if not os.path.exists(_f):
        continue
    _h = hashlib.md5(io.open(_f, "rb").read()).hexdigest()[:8]
    if _u.split("?")[-1] != "v=" + _h:
        _stale.append((_n, _u.split("?")[-1], "v=" + _h))
check("...and its URL carries that file's content hash, so no cache"
      " can pin an old one",
      not _stale, "%r" % (_stale,))

# ...AND SO DOES EVERY IMAGE THE MOD LOADS.
#
# The overlays and the eight dice carry their hash in the FILENAME,
# because make_template and make_dice rename them when the picture
# changes. Every card sheet and card back does not: those names are
# fixed, so a re-rendered deck arrives at a URL TTS already holds and
# the old art goes on showing. The Tyrant Attack cards were lightened
# on 2026-11-12 and would not have changed on the table.
_img_stale = []
for _m in re.finditer(r'"(?:FaceURL|BackURL|ImageURL|ImageSecondaryURL)":'
                      r' "([^"]+\.(?:png|jpg))(\?v=([0-9a-f]+))?"',
                      json.dumps(_sv)):
    _nm = _m.group(1).rsplit("/", 1)[-1]
    _f = os.path.join(ROOT, "images", _nm)
    if not os.path.exists(_f):
        _img_stale.append((_nm, "no such file"))
        continue
    _h = hashlib.md5(io.open(_f, "rb").read()).hexdigest()[:8]
    if _m.group(3) != _h:
        _img_stale.append((_nm, _m.group(3), _h))
check("every image URL carries its own file's content hash",
      not _img_stale, "%r" % (_img_stale[:3],))

# AND THE MANIFEST DOES NOT CARRY IT. REQUIRED_IMAGES.txt is not
# decoration: deploy.py reads it to learn which images the mod needs
# and protects exactly those from --prune. Its regex wants a filename
# followed by whitespace, so a ?v= on the end makes every line miss
# and every image read as unreferenced. deploy refused to run rather
# than delete 67 files, which is the only reason that was caught at
# the desk.
_manifest = text("tts/REQUIRED_IMAGES.txt")
check("...and tts/REQUIRED_IMAGES.txt lists bare filenames, for deploy",
      "?v=" not in _manifest and "MISSING" not in _manifest,
      "tokens in the manifest: %s, missing files: %s"
      % ("?v=" in _manifest, "MISSING" in _manifest))
check("the rulebooks are served from rules/, not images/",
      all("/rules/" in u for u in _books.values()), "%r" % (_books,))
# EACH BOOK GOES HOME TO ITS OWN GAME'S BOX, which is what lets
# showRules put the three it does not want away; the Imposter
# scenario's is the campaign supplement and belongs with NRJ.
_hm = re.search(r"^HOME = \{(.*)\}$", _sv["LuaScript"], re.M)
_homes = dict(re.findall(r"\['([^']+)'\] = '([^']+)'",
                         _hm.group(1) if _hm else ""))
check("every rulebook has a box to go home to",
      all(_homes.get(_want.get(g)) == ("NRJ" if g == "IMP" else g)
          for g in ("BAT", "NAP", "AoS", "IMP")),
      "%r" % ({n: _homes.get(n) for n in _want.values()},))
# AND NOTHING REWRITES A BOOK ANY MORE. setCustomObject on a PDF is
# the mechanism that failed; leaving the call in the script would
# leave the next person to read it believing it works.
# CODE ONLY. The comment above showRules explains what setCustomObject
# did and why it is gone, and a check that reads the prose fails on
# the explanation - which is the trap the spread() check fell into
# further down, and the deck-name check before it.
check("no book has its URL rewritten at the table",
      "setCustomObject" not in _lua_code and ".reload()" not in _lua_code
      and "RULES_GUID" not in _lua_code)

# THE MAT IS STRETCHED OVER THE FELT, so a picture drawn to any other
# rectangle puts every printed box somewhere the cards are not. That is
# not a figure of speech: the mat was widened to the table without the
# drawing being redrawn, and the boxes and the cards ended up working
# from two different tables. Three things have to hold, and all three
# are measurable here.
_tile = [o for o in _sv["ObjectStates"] for k in (o.get("ContainedObjects") or [])
         if False] or None
_fx = re.search(r"FELT_X0, FELT_X1 = (-?[\d.]+), (-?[\d.]+)", _mod)
_fz = re.search(r"FELT_Z0, FELT_Z1 = (-?[\d.]+), (-?[\d.]+)", _mod)
check("build_mod.py records the felt it was measured to", bool(_fx and _fz))


def _jpeg_wh(path):
    """(width, height) of a JPEG, read from its own header."""
    with open(path, "rb") as fh:
        d = fh.read()
    i = 2
    while i < len(d) - 9:
        if d[i] != 0xFF:
            i += 1
            continue
        m = d[i + 1]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            return ((d[i + 7] << 8) | d[i + 8], (d[i + 5] << 8) | d[i + 6])
        i += 2 + ((d[i + 2] << 8) | d[i + 3])
    return None


# EVERY GAME THAT LAYS AN OVERLAY, not just NAP. Each one is its own
# tile in its own bag, so they can be - and now are - different felts:
# gold for BAT, turquoise for NAP. Both are stretched over the same
# rectangle, so both have to be drawn to its shape, and a drawing made
# for a different one puts every printed box somewhere the cards are
# not.
if _fx and _fz:
    _fw = float(_fx.group(2)) - float(_fx.group(1))
    _fd = float(_fz.group(2)) - float(_fz.group(1))
    for _g in ("NAP", "BAT", "AoS", "IMP"):
        _mo = [k for o in _sv["ObjectStates"]
               for k in (o.get("ContainedObjects") or [])
               if k.get("Nickname") == "%s Table" % _g]
        _img = [f for f in os.listdir(os.path.join(ROOT, "images"))
                if f.startswith("%s_Table" % _g)]
        check("one %s overlay image ships" % _g,
              len(_img) == 1 and len(_mo) == 1,
              "%d images %r, %d tiles" % (len(_img), _img, len(_mo)))
        if _img:
            _wh = _jpeg_wh(os.path.join(ROOT, "images", _img[0]))
            check("the %s overlay is drawn to the felt's own shape" % _g,
                  bool(_wh) and abs(_wh[0] / float(_wh[1]) - _fw / _fd) < 0.002,
                  "image %r vs felt %.4f" % (_wh, _fw / _fd))
        if _mo:
            _t = _mo[0]["Transform"]
            check("the %s mat is scaled to cover the felt exactly" % _g,
                  abs(2 * _t["scaleZ"] - _fd) < 0.01
                  and abs(_t["scaleX"] - _t["scaleZ"]) < 0.01,
                  "scale %.3f/%.3f for a felt %.2f deep"
                  % (_t["scaleX"], _t["scaleZ"], _fd))
    # AND EVERY GAME HAS A FELT TO BE BUILT FROM. One shared file,
    # unless a game has its own beside it: felt_AoS.jpg would make
    # AoS green again without a line of code changing.
    #
    # WHAT IS NOT HELD HERE is that they are four DIFFERENT felts.
    # That check existed for a day and was wrong the moment Jon said
    # he preferred the turquoise everywhere: four colours was a
    # preference, and a preference written down as an invariant fails
    # the first time somebody changes their mind. The shape is not a
    # preference - a felt cut differently sits differently - so that
    # is what is checked.
    _felts = {}
    for _g in ('BAT', 'NAP', 'AoS', 'IMP'):
        _own = os.path.join(ROOT, 'tts', 'felt_%s.jpg' % _g)
        _fp = _own if os.path.exists(_own) else os.path.join(
            ROOT, 'tts', 'felt.jpg')
        if os.path.exists(_fp):
            _felts[_g] = _fp
    check("every game has a felt to draw its overlay on",
          sorted(_felts) == ['AoS', 'BAT', 'IMP', 'NAP'],
          'felts found for %r' % sorted(_felts))
    _sizes = set(_jpeg_wh(v) for v in _felts.values())
    check("the felts are all one shape",
          len(_sizes) == 1, 'sizes %r' % sorted(_sizes))

check("the template is drawn to the felt build_mod.py records",
      "from build_mod import (EXHAUSTED, FELT_X0, FELT_X1" in _tmpl
      and "X0, X1 = FELT_X0, FELT_X1" in _tmpl)
# Pillow's text engine is blocked here, so the labels come from glyph
# outlines. Without it the overlay cannot be redrawn at all - and it
# has to be redrawn every time the felt is re-measured.
check("the template can draw text without Pillow's text engine",
      "import glyphs" in _tmpl and "glyphs.draw_text(" in _tmpl
      and "ImageFont" not in _tmpl
      and os.path.exists(os.path.join(ROOT, "tts", "glyphs.py")))

# ONE OWNER FOR HOW BIG A DIE IS, and the spacing derived beside it.
# The row is laid out in multiples of a die, so a scale changed without
# the pitch would pile them up - which the harness now measures, with
# the half-width read from the save rather than remembered.
_dscale = sorted(set(o["Transform"]["scaleX"] for o in _sv["ObjectStates"]
                     if o["Name"] == "Custom_Dice"))
check("every die in the save is the one size build_mod.py sets",
      len(_dscale) == 1 and "DIE_SCALE = " in _mod
      and "DIE_SCALE if o['Name'] == 'Custom_Dice'" in _mod,
      "scales present: %r" % (_dscale,))
check("the harness measures the dice it was given",
      "w.die_half = 0.45 * max(" in _ts
      and "f[3] + w.die_half" in _ts
      and "no two dice sit on each other" in _ts)
# Jon placed the rulebook himself; settling it would drop it somewhere
# else and call that the same place.
check("the rulebook is not settled onto anything",
      "if RULES_OBJ then table.insert(t, RULES_OBJ) end" not in _lua
      and "THE RULEBOOK IS NOT SETTLED" in _lua)

# A TWEEN AND A PHYSICS CALL IN THE SAME FRAME FIGHT, and this mod has
# now lost that fight twice: setRotationValue cancelled the stat dice's
# move, and the move cancelled the Chip's turn part way round. Neither
# is visible to the harness, which has no physics - so the shape of the
# fix is checked instead. The turn is handed to setMarker and happens
# after the marker has landed, with an instant setRotation.
check("the setup turns the Chip after it lands, not while it moves",
      re.search(r"setMarker\('Chip'[^;]*CHIP_FACE\[ATTENTION\[1\]\],"
                r"\s*CHIP_FACE_Z\}", _lua)
      and "function setMarker(name, x, z, value, face, onto)" in _lua
      and "o.setRotation({r.x, face[1], face[2]})" in _lua)

# AND A DIE THAT STANDS ON A CARD IS LET GO ABOVE IT. moveMarker used
# one height for every marker, 1.6, which is a height for bare felt: a
# die is 1.62 across, so its underside arrives below the face of a card
# lying on the table, and the move is made with collide off so nothing
# stops it. Three dice in this mod stand on a card, and two of the
# three were seen to end up under it - the Red die on its Rat (Jon,
# 2026-11-12) and the Health die on the Health track before that.
#
# NAMED, NOT COUNTED. "three calls pass ONTO" would pass with the wrong
# three; these are the three, and a fourth on-card die that forgot the
# flag is the failure this is for. The behaviour - that the height
# really does clear the card - is tts/test_setup.py's on_card
# assertions; this is only that each call asks for it.
# TWO, NOT THREE. The Health die stood on the Health track card until
# 2026-11-21; nothing deals that card now, so the only dice that go on
# a card are the two in a Lab Rat's corners.
_onto = ["setMarker('Recovery', batMarkX(1), batMarkZ(), nil, nil, ONTO)",
         "setMarker('Red', batRedX(math.random(BAT_ROWS)), batRedZ(), nil,"
         " nil,\n              ONTO)"]
check("every die a setup stands on a card is dropped onto it",
      all(s in _lua for s in _onto)
      and _lua.count("ONTO)") == len(_onto)
      and "function dropOnto(o, x, z)" in _lua,
      "missing: %r" % ([s[:34] for s in _onto if s not in _lua],))

# The three dice say what the card says. One literal prints all six
# Apprentice sides, so there is nothing to average over.
#
# DERIVED FROM THE MODEL AS OF 2026-11-25, because the 2s were typed in
# here and REC rose to 3 that day - the compensation for the Special
# Recovery age rule - and this check was the only thing in the suite that
# had the old value written into it. Four owners now: the card literal, the
# die the mod stands up, the sentence the mod says, and Setup in the book.
_stats = (sn["HP_START"], sn["STR_START"], sn["REC_START"])
check("an Apprentice starts NAP at the stats its own card prints",
      sn["HP_START"] == sn["STR_START"]
      and "HP %d &nbsp;|&nbsp; STR %d &nbsp;|&nbsp; REC %d" % _stats in text(
          "generator/build_nap.py")
      and "NAP_START = %d" % sn["HP_START"] in _lua
      and "NAP_REC_START = %d" % sn["REC_START"] in _lua
      and "setMarker('Recovery', sx[3], STAT_Z, NAP_REC_START)" in _lua
      and "is out at %d HP / %d STR / %d REC" % _stats in _lua,
      "model says %d HP / %d STR / %d REC" % _stats)
# THE BOOK'S SETUP SENTENCE LEFT THIS CHECK ON 2026-12-10, at Jon's call:
# "All six begin at 2 HP / 2 STR / 3 REC" is no longer printed in Setup,
# which now says only "Choose an Apprentice." FIVE OWNERS REMAIN and all
# five are still asserted above - the card literal in build_nap.py,
# NAP_START and NAP_REC_START in lua.lua, the marker the mod stands on the
# Recovery die, and the sentence the mod says. Only the sixth, the book's
# prose, is gone.
#   BE CLEAR ABOUT WHAT THAT COSTS, because this check is the one with a
# history: REC rose to 3 on 2026-11-25 and this was the only thing in the
# suite carrying the old value. The stats are still DERIVED from the model
# here, so they cannot drift from it - what is no longer guarded is
# narrower than it looks, namely a player reading Setup and finding no
# stats at all. The Apprentice cards print them, which is where a player
# looks anyway.
# ONE DROP FOR ALL THREE GAMES. NAP, AoS and the Imposter scenario all
# stand their character in the same corner and all three print their
# stats on it, so the row of dice under it is one rule measured from
# the card rather than three numbers that can drift apart. Every
# character card in the set is landscape, which is what makes one drop
# right for all of them.
check("the stat dice are a row under the character card, measured from it",
      "STAT_DROP = CARD_W / 2 + 1.3" in _lua
      and "function statZ(cardZ) return cardZ - STAT_DROP end" in _lua
      and "function statRow(x)" in _lua
      and _lua.count("statRow(") == 4
      and "MARKER_X" not in _lua)
# Three stat rows - NAP, AoS, the Imposter scenario - and ONE die
# placed once more, in BAT, where it is not a stat at all but the
# marker on the active Lab Rat's corner.
#
# NOT [4, 3, 3]. Those were the counts the day it was written and the
# extra one was the Health die, which was the bug: the moment the
# marker became the Strategy die, and then the Recovery die, the
# numbers moved and a check about
# stat rows failed for a reason that had nothing to do with stat rows.
# What has to hold is that the three rows are complete and exactly one
# game marks a card as well.
_mk = dict((d, _lua.count("setMarker('%s'" % d))
           for d in ("Health", "Strategy", "Recovery"))
_mark_die = _mark_src.group(1) if _mark_src else None
# ...AND BAT NOW STANDS THEM IN A ROW. Jon's placing: the spare stat
# dice beside the exhausted corner rather than lost in the shared dice
# band. So Health and Strategy appear four times - three stat rows
# each, plus BAT once - but for different reasons, and a bare "all
# four" would pass if BAT dealt a second stat row by mistake. The row
# calls are named here so the count has something behind it.
#
# THE ROW IS MEASURED OFF THE BAND, not typed: EXHAUST_Z is
# generated by build_mod from the same EXHAUSTED the mat is drawn
# from, so moving that corner moves the dice beside it.
# FIVE FOR RECOVERY SINCE 2026-12-09, and the fifth is the one that is
# not a stat: three stat rows, BAT's active-Rat mark in a Lab Rat's
# corner, and the Tyrant battle bringing that same die DOWN to the
# third seat of BAT's row, because the battle is where the book says
# the Recovery die is not used. Health and Strategy stay at four: they
# are placed once in BAT, at setup, and the battle leaves them alone.
# A COLUMN UNTIL THAT DAY, and it is the third die that changed it: the
# band is 4.03 deep and three dice cannot clear each other down it
# without the bottom one hanging off the felt. See lua.lua.
check("...and every game that has a character places all three of them",
      _mark_die in _mk
      and _mk == {"Health": 4, "Strategy": 4, "Recovery": 5}
      and "setMarker('Health', batStatX(1), BAT_STAT_Z)" in _lua
      and "setMarker('Strategy', batStatX(2), BAT_STAT_Z)" in _lua
      # THE THIRD SEAT IS THE BATTLE'S, and it is the same row: a
      # fourth name for the same place is how two dice end up in one.
      and "setMarker('Recovery', batStatX(3), BAT_STAT_Z)" in _lua
      and "function batStatX(i) return BAT_STAT_X - (i - 1)" in _lua
      # ...AND NOTHING STANDS IT ON A CARD ANY MORE. A predicate a
      # name cannot satisfy: this is the call that did it.
      and "setMarker('Health', bx, bz" not in _lua_code
      and "BAT_STAT_X = BAT_EXHAUST_X0 -" in _lua
      and "EXHAUST_Z[1]" in _lua
      and re.search(r"^EXHAUST_Z = \{", _sv["LuaScript"], re.M),
      "%r, with %r marking the active Rat" % (_mk, _mark_die))

# AND RED COMES DOWN TO THE POOL WITH IT, Jon's call the same day. Both
# dice stood on a Lab Rat all through the lab and the Rats leave the
# table at the battle, so both were left standing on bare felt in an
# empty slot - which is what this pair of moves is for.
#
# A SEAT AT THE POOL AND NOT A SLOT IN IT. The book still says "The Red
# die is not part of the pool" and batrev.py still models it as the die
# the graft rule trades against - all_dice() is the Rats' dice and Red
# is not among them - so the position is derived from the tray's own
# constants, one pitch clear of the grid's last column, rather than
# being handed to batPoolAt as an eleventh die. A predicate a name
# cannot satisfy: the seat has to be MEASURED off the pool and the
# battle has to MOVE the die there.
check("the battle seats Red at the pool, clear of the ten",
      "function batRedPoolX()" in _lua
      and "BAT_POOL_X + (BAT_POOL_COLS + 1) / 2 * BAT_DIE_PITCH" in _lua
      and "setMarker('Red', batRedPoolX(), batRedPoolZ())" in _lua
      # ...and the sweep still cannot see the die: the pool is built
      # out of BAT_RAT_DICE, which Red is not in, so nothing can feed
      # it to batPoolAt as an eleventh pool die by accident.
      and "BAT_RAT_DICE = { 'Purple', 'Blue', 'Green', 'Yellow' }" in _lua
      and "for _, colour in ipairs(BAT_RAT_DICE) do" in _lua_code,
      "Red has no seat of its own at the pool")

# THE BATTLE CARRIES THE DIAL, it does not reset it. One Experiment in
# the deck writes to the Tyrant's core Health - Degraded Tissue Study,
# "reduce the Prototyrant's Health dial by 2" - and startBattle used
# to turn the dial back to the difficulty's printed core, which threw
# that away on the way into the fight it was earned for. The rulebook
# had the same hole in the same place: its Awakening paragraph said
# the dial is SET to the core Health.
#
# THREE SOURCES AND ALL THREE NAMED, because this script has no
# onSave: STATE.dial is 0 again after a reload while the disc still
# shows the number, so the disc is asked first and the difficulty is
# only the last resort.
_satk = text("simulation/bat.py")
_sdial = text("generator/build_bat.py")
# THE DIAL IS THE PROTOTYRANT'S HEALTH, and the battle still has to
# carry what the table left on it rather than resetting it: one
# Experiment raises it - "If successful, raise the Prototyrant's Health
# track by 2" - and the raise is earned in a lab phase that is long and
# a dial is a thing players lean on. The shape of the fallback chain is
# the invariant - read the dial, else a non-zero STATE.dial, else the
# rulebook's 12 - because a 0 is not an answer: STATE.dial starts and
# reloads at 0, and a battle announcing 0 Health is worse than one
# that resets.
#
# AND THE 0 HAS TO BE REFUSED EXPLICITLY, because 0 is truthy in
# Lua: `dialRead() or ...` took a 0 off the disc and neither
# fallback below it ever ran, which is the 2026-12-07 bug. The
# refusal belongs HERE and not in dialRead - 0 is a real Health
# once a battle is running, and the plate counts down to it - so
# what is pinned is that the battle's own read discards it.
check("the Tyrant battle carries the dial rather than resetting it",
      "local hp = read or (((STATE.dial or 0) > 0) and STATE.dial)"
      in _lua
      and "if read == 0 then read = nil end" in _lua_code
      and "or PROTO_HP" in _lua
      and re.search(r"function dialRead\(\).*?getRotationValue", _lua, re.S)
      and "CARRIED, NOT RESET" in _lua
      # ...AND THE ROUNDS ARE STILL A REAL LIMIT, even though nothing
      # on the table counts them: the battle reads the rung's number
      # and announces it. "If its last Splice is still standing when
      # your difficulty's rounds are used up, it finishes the job and
      # the Rats lose."
      and "local rounds = BAT_DIFF[STATE.difficulty][2]" in _lua
      and "' ROUNDS.' .." in _lua
      # ...AND readoutOut TAKES NO NUMBER, so nothing can hand it one
      # that is not the dial. A predicate a name cannot satisfy: this
      # is the call, and the only argument it ever took was the rounds.
      and "function readoutOut()" in _lua
      and not re.search(r"readoutOut\([^)]", _lua_code)
      and "rounds are used up" in _RULES["bat"]
      and "the Rats lose" in _RULES["bat"]
      # ...AND batrev BOUNDS THE BATTLE BY IT, at the call site rather
      # than in a
      # table. Nothing is asserted ABSENT here: the first version of this
      # forbade "self.round_limit - self.rounds", which is a real line in
      # the clock-aware pass rule, so the check failed on correct code.
      and "if self.round_limit and self.rounds >= self.round_limit:"
      in _satr,
      "the battle does not carry the Health it was handed")
# AND THE ROUNDS ARE A SEPARATE THING FROM IT, on the plate beside the
# dial. Two quantities on one object is how the printed game's core
# Health and Health got confused for each other, and this pair can end
# the game two different ways - so one number must not write the other.
check("...and the Prototyrant's Health is 12, on the dial and nowhere else",
      "BAT_PROTO_HP = 12" in _lua
      and _lua_code.count("local PROTO_HP = BAT_PROTO_HP") == 2
      and not re.search(r"local PROTO_HP = \d", _lua_code)
      # ...AND IT REACHES THE DISC AS A VALUE, NOT AS AN ANGLE.
      # 2026-12-07: both of these handed moveMarker the angle
      # CHIP_DIAL[12] as a FACE, which is a raw setRotation. The
      # disc ends up pointing at 12 and TTS has no rotation VALUE
      # for it, because nothing asked it to turn - so startBattle
      # read the disc back, got 0, and opened the battle on a dead
      # Prototyrant. Passing the Health itself makes TTS do the
      # turning off the disc's own 21 RotationValues, and the angle
      # and the value cannot part.
      #
      # A predicate a name cannot satisfy: the two calls that set
      # it pass the number, dialSet asks TTS for the turn, and the
      # only angle arithmetic left in the file is dialSet's own
      # fallback for a disc whose RotationValues did not survive a
      # rebuild.
      and "setMarker('Dial', BAT_CHIP_X, BAT_CHIP_Z, PROTO_HP)"
      in _lua_code
      and "setMarker('Dial', BAT_CHIP_X, BAT_CHIP_Z, hp)" in _lua_code
      and "d.setRotationValue(STATE.dial)" in _lua_code
      and len(re.findall(r"CHIP_DIAL\[", _lua_code)) == 2
      and re.search(
          r"if d and not pcall\(function\(\)\s+"
          r"d\.setRotationValue\(STATE\.dial\) end\)\s+then\s+"
          r"d\.setRotation\(\{0, CHIP_DIAL\[STATE\.dial\]"
          r" or CHIP_DIAL\[0\], 0\}\)", _lua_code)
      # ...AND THE PLATE IS NEVER HANDED THE HEALTH.
      and "readoutOut(hp)" not in _lua_code
      and "readoutOut(PROTO_HP)" not in _lua_code
      and _brev["SHARED_HP_START"] == 12,
      "lua and batrev disagree on the Prototyrant's starting Health, or"
      " the plate has been handed it")
# NOTHING IS TURNED UP OUT OF THE ATTACK DECK. A card was flipped at
# setup to seed the first commit colour, which also showed the table
# one of the seven attacks coming for it; Jon, 2026-11-17. The deck is
# one card longer for it and the Rats' first attack honours no colour,
# which has to be true in all four places or the lab and the table
# play different games.
_atk_block = re.search(r"deckOut\('Tyrant Attacks'.*?end\)", _lua, re.S)
# INVERTED 2026-12-16. Jon's revision turns a card up on purpose: setup
# now says "Reveal an Attack card, but do not apply the effect (the card
# is there for the Commit Color)", so the discard does NOT start empty and
# the first attack honours a colour like every other. The three book
# clauses this used to require are gone with it, and the retired model's
# FIRST_ATTACK_FREE flipped to False to match.
#   THE LIVE MODEL WAS ALREADY THERE and that is why no figure moves:
# batrev seeds attack_color off the top Attack card in startBattle and has
# no free-first-attack branch, so the shipped ladder was measured through
# the revised rule all along. What the 2026-11-17 measurement priced -
# 20,000 games a cell, +2.0 / +0.7 / -0.1 / +0.2 for restricting it - is
# the cost of the rule, not of this change.
#   THE MOD IS THE ONE OWNER STILL BEHIND: deckOut('Tyrant Attacks')
# shuffles and turns nothing, so the table deals a game the book no longer
# describes. That is what this check now fails on, deliberately, until the
# Lua deals the reveal.
check("a card IS turned up out of the Tyrant Attack deck, for the colour",
      _atk_block is not None
      and "d.shuffle()" in _atk_block.group(0)
      and "takeObject" in _atk_block.group(0)

      # REPOINTED 2026-12-01. The book used to say the cards are
      # shuffled face-down "and leave them that way"; that clause went
      # in a copyedit. What replaced it carries the property BETTER,
      # because it states the consequence rather than the handling: a
      # card turned up at setup would either sit in the discard or
      # restrict the first attack, so "the Attack discard starts empty,
      # so the Rats' first attack is unrestricted" cannot be true of a
      # deck that was flipped. Both halves are read, plus the
      # face-down setup itself, so this is three statements where the
      # deleted clause was one.
      and "cards face-down" in _RULES["bat"]
      and "discard starts empty" not in _RULES["bat"]
      and "first attack is unrestricted" not in _RULES["bat"]
      and "Reveal an Attack" in _RULES["bat"]
      and "do not apply the effect" in _RULES["bat"]
      and "FIRST_ATTACK_FREE = False" in _satk,
      "the book, the retired model and the mod disagree about whether a "
      "card is turned up for the first commit colour")


# THE SPLICE PHASE DIALS SHIP SET TO THE PRINTED GAME. Both of these
# change the Splice Phase for every game the model plays, so a dial left
# on silently invalidates every BAT figure in this repository - and
# neither one is visible in any output a reader would check. The
# predicates are about the SOURCE OF THE ROW and the fallthrough branch,
# not about a value in BORROWABLE: a table of four colour lists proves
# nothing about which index is ever looked up.
_brow = _method("simulation/bat.py", "borrow_row")
_bfor = _method("simulation/bat.py", "borrow_for")
check("the borrow table still reads off the borrower's Upgrades",
      # the dial ships at the printed reading...
      'BORROW_RULE = "upgrades"' in _satk
      # ...the lookup really goes through it, so the dial cannot be
      # decoration sitting beside a hard-coded len(rat.upgrades)...
      and "BORROWABLE[min(3, self.borrow_row(rat))]" in _bfor
      # ...and "upgrades" is the fallthrough, which is what makes the
      # printed rule the one you get when the dial is misspelled.
      and "return len(rat.upgrades)" in _brow
      # The alternatives exist, so deleting them cannot pass this.
      and 'BORROW_RULE == "flat"' in _brow
      and 'BORROW_RULE == "splices"' in _brow
      ,
      "BORROW_RULE does not ship at the printed reading, or nothing reads it")

# AND THE BOOK'S OWN TABLE IS HELD AGAINST batrev, which is the model of
# record. The column narrowed on the borrower's own Upgrades in the printed
# game; here the Prototyrant holds every graft, so the row rises as IT grows
# and the lab's borrowing degrades as the machine does. Printed as
# "3 or more", because a graft count does not stop at three any more.
check("rules/bat.html's borrow table reads the Prototyrant's grafts, and "
      "batrev does too",
      "Grafts held" in _RULES["bat"]
      # REWORDED 2026-11-25: the old lead-in explained WHY the table
      # narrows, which is rationale. What has to stay is that the book
      # reads the Prototyrant's grafts and not something else.
      # REWORDED AGAIN 2026-12-01, "how many grafts the Prototyrant
      # holds" -> "the number of grafts the Prototyrant has". Matched on
      # the words that carry the rule - it is the PROTOTYRANT'S GRAFTS
      # the row reads - so a third rewrite of the rationale passes and
      # swapping in a different subject still fails.
      and "grafts the Prototyrant" in _RULES["bat"]
      # BANDED 2026-11-26, two grafts to a row, and CUT TO TWO STEPS on
      # 2026-12-14 (R53): 0-3 any colour, 4 or more no Purple. The four
      # bands were a fixed schedule rather than a restriction - a graft
      # is taken on a failed Experiment too, so the count rose by
      # exactly 1 a turn - and the late rows allowed only the colours
      # recovery leaves exhausted, so borrowing was dead for the back
      # half of every lab.
      #   BOTH BOUNDARIES AND BOTH RETIRED ROWS ARE CHECKED, because the
      # bands ARE the rule: a book that printed one band and dropped the
      # other would still contain "0-3" and pass a laxer predicate, and
      # one that kept a stale row alongside the new pair would print two
      # tables' worth of rule and pass it too.
      # &ndash; resolves to "-" in _plain, so these are what a player reads.
      #   THREE TIERS SINCE 2026-12-16, measured before adopting: Jon's
      # revision prints 0-3 any colour, 4 OR 5 no Purple, 6 OR MORE Green
      # or Yellow, and it costs about 1.3 points on the great third
      # (-1.8 / -1.8 / -0.6 / -0.9 at 9,000 games a rung, the sign holding
      # on all four rungs, borrowing down 1.67 -> 1.47 a game).
      #   ALL THREE BANDS ARE READ, for the reason the two were: a book
      # that printed one band and dropped another would still contain the
      # survivors and pass a laxer predicate. "Yellow only" stays refused
      # because that is the FOUR-band bottom row, which is a different
      # table and not this one's third tier.
      and all(_b in _RULES["bat"] for _b in ("0-3", "4 or 5", "6 or more"))
      and "3 or more" not in _RULES["bat"]
      and "4 or more" not in _RULES["bat"]
      and "Yellow only" not in _RULES["bat"]

      # ...and the table the model looks up says the same thing. Rows 0
      # and 1 are one band and rows 2 and 3 are the other, which is what
      # "two steps" means where the lookup is still a row index.
      # ...and the table the model looks up says the same thing. Rows 0
      # and 1 are the first band, row 2 the second and row 3 the third,
      # which is what "three tiers" means where the lookup is a row index.
      and _batt["BORROWABLE"][0] == _batt["BORROWABLE"][1]
      and _batt["BORROWABLE"][2] != _batt["BORROWABLE"][3]
      and sorted(_batt["BORROWABLE"][0]) == sorted(bat_colors())
      and "purple" not in _batt["BORROWABLE"][2]
      and len(_batt["BORROWABLE"][2]) == 3
      and sorted(_batt["BORROWABLE"][3]) == ["green", "yellow"]
      # The model reads the band, and the dial that restores the old
      # reading ships OFF - every BAT figure published before the band
      # was measured with it off, and BAT is the peg NAP and AoS use.
      and "return min(3, n // 2 if BORROW_BANDS else n)" in _satr
      and "BORROW_BANDS = True" in _satr
      # ...and the third tier ships ON, with its restore dial intact.
      and 'BORROW_TIERS = "three"' in _satr
      and 'PRE_THIRD_TIER_ROW = ["blue", "green", "yellow"]' in _satr

      and "Upgrades held" not in _RULES["bat"],
      "the book and batrev no longer agree on what narrows a borrow")

# THE BORROW POLICY IS WORTH MORE THAN ANY RULE IN THE GAME: 10 to 12
# points, measured 2026-11-18, which is larger than every rule change
# priced in this repository put together. It is a POLICY and not a rule -
# the rules say what a Rat MAY borrow, never what it SHOULD - so nothing
# in any player-facing file can contradict it and no other check would
# ever notice it move. Every published BAT figure is measured through
# "short_best", so this one guards the figures themselves.
check("the borrow POLICY still ships as the one BAT's figures were measured "
      "through",
      'BORROW_POLICY = "short_best"' in _satk
      # The policy really reaches the choice of die...
      and 'pick = min if BORROW_POLICY == "short_cheapest" else max' in _bfor
      # ...and the two restraints that beat it are implemented, so the
      # check cannot be satisfied by deleting the comparison.
      and 'if BORROW_POLICY == "never":' in _bfor
      and 'BORROW_POLICY == "decisive"' in _bfor
      # The decisive policy needs the gap, so the call sites must pass it;
      # without this the policy silently never declines anything.
      and "self.borrow_for(rat, target - expected)" in _satk
      # And the finding is written down where a reader of the figures
      # would meet it, rather than living only in this predicate.
      and "ten to twelve points" in text("simulation/price_borrow.py").lower(),
      "BORROW_POLICY moved, or nothing reads it, or the finding went "
      "unrecorded")

# ONE VALUE SERVES BOTH SIDES, which is what the card prints and what the
# book describes. Jon asked for two numbers - a Rat value of Tyrant minus
# one - and simulation/price_split_values.py measures that design at zero
# on the Rat side and off a cliff on the Tyrant side, so the dials exist
# and all five ship at the printed game.
#
# THE COUNTS ARE THE POINT OF THIS CHECK. A value dial wired into some of
# its construction sites and not others builds the Tyrant's wall out of
# two different numbers, and no output any reader checks would show it.
# Three of the six Splice sites were missed on the first pass here.
check("one Value still serves both the Rat and the Tyrant",
      "RAT_VALUE_DELTA = 0" in _satk
      and "TYRANT_VALUE_DELTA = 0" in _satk
      and 'RAT_BLOCK_RULE = "spend"' in _satk
      and 'SPLICE_CHOICE = "never"' in _satk
      and "UPGRADE_CAP = 3" in _satk
      # Every Splice and every Upgrade is built through the helper...
      and "Splice(splice_value(" not in _satk
      and "Upgrade(splice_value(" not in _satk
      and _satk.count("Splice(tyrant_value(") == 6
      and _satk.count("Upgrade(rat_value(") == 2
      # ...and the readings that would move them are really implemented,
      # so deleting the question cannot pass this.
      # "absorb" takes TWO call sites - picking the card that soaks, and
      # letting the overflow through - and naming the dial proves neither.
      # Asserting only the name let a mutation delete half of it and pass.
      and "armor = [min(able, key=lambda u: u.value) if able" in _satk
      and "max(0, hits - lost.value)" in _satk
      and 'RAT_BLOCK_RULE == "threshold"' in _satk
      and "def choose_splice(" in _satk
      ,
      "a Value dial ships on or is half-wired")

# AND IN THE GAME AS IT SHIPS, ONE VALUE DOES THREE JOBS - which is the
# reason one lost Experiment is worth so much: the part you keep caps your
# dice, the part it takes sets the Target you must meet in one blow, AND
# sets how many dice it rolls back. The book prints all three and batrev
# reads Value at all three CALL SITES, not in a table.
check("rules/bat.html prints Value's three jobs, and batrev reads it at "
      "all three",
      "Value is the stake" in _RULES["bat"]
      # TRIMMED 2026-12-01: "exposed in," became "exposed during the
      # battle", so the tail is gone and the three jobs are not. This
      # reads up to "exposed", which is the job itself.
      and "dice cap for the round it is exposed" in _RULES["bat"]
      and "the damage you must land in one blow" in _RULES["bat"]
      and "cap = graft.value if graft is not None else NO_GRAFT_CAP" in _satr
      and "need = splice.value - splice.dmg if PARTIAL_DAMAGE" in _satr
      and "draws = min(SPLICE_ATTACK_DICE or splice.value" in _satr,
      "the book and batrev disagree on what a part's Value does")

# THE SPLICE TRACK IS THE CLOCK: the phase runs while there are fewer than
# 5 Splices, and play tops the track up to exactly 5 before the battle. So
# what a volunteered Splice really costs is a TURN, and the dial that prices
# it has to leave both the clock and the top-up reading the same count or
# the phase quietly runs long.
check("a volunteered Splice still ticks the clock",
      'SPLICE_CHOICE_CLOCK = "advance"' in _satk
      # Both other readings are really implemented, so deleting the
      # question cannot satisfy this.
      and 'SPLICE_CHOICE_CLOCK == "replace"' in _satk
      and 'SPLICE_CHOICE_CLOCK == "free"' in _satk
      and "self.volunteered += 1" in _satk
      # "replace" has to splice OVER the biggest card on the track, not
      # append beside it - naming the dial proves nothing.
      and "self.splices[top] = fresh" in _satk
      # AND THE TWO COUNTS HAVE TO AGREE. The clock and the end-of-phase
      # top-up both read the track, and a discount applied to one but not
      # the other builds a Tyrant out of the wrong number of cards.
      and _satk.count("len(self.splices) - self.volunteered < 5") == 2
      and "self.volunteered = 0" in _satk,
      "the volunteer dial ships on, is half-wired, or the clock and the "
      "top-up stopped counting the track the same way")

# THE SPLICE ROUTING SPLIT IN TWO on 2026-11-26. Until then every
# Experiment grafted one card and the old Tyrant reclaimed the other, win or
# lose, and its pile reshuffled into the deck on demand - so the deck could
# not run out and the Experiment deck was the only clock. Jon split the
# branches: a SUCCESS returns the card the Rats did not take to the BOTTOM
# of the Carcass deck, where it can be revealed again, and only a FAILURE
# retains one for good. The deck therefore loses one card on a success and
# two on a failure, it CAN run dry, and running it dry is the old Tyrant
# waking EARLY. An unattended Experiment grafts nothing at all.
#
# THE SPLICE COUNT STILL WAKES NOTHING - the first two clauses are the old
# check's and stay, because the clock is a deck running out and not a
# number on the table. What is new is that the book has to print all four
# routings and batrev has to implement all four.
#
# THE DIAL PREDICATES ARE CALL SITES, not names. Each of the three dials is
# checked where it reaches the cards, because a dial declared beside a
# hard-coded append would satisfy a check that only read the declaration -
# which is how R9 came to duplicate a card the day this shipped: it knew
# how to pull a swapped-in part out of the Tyrant's pile and not out of the
# deck, and conservation broke in about one game in sixty.
check("the carcass can run dry, and the book and batrev route a Splice the "
      "same way",
      "Five Splices and it wakes up" not in _RULES["bat"]
      and "awakens the moment it reaches" not in _RULES["bat"]
      # the book, all four routings
      and "bottom of the Carcass deck" in _RULES["bat"]
      and "Retained Splices" in _RULES["bat"]
      and "No Splice is grafted onto the Prototyrant" in _RULES["bat"]
      and "wakes early" in _RULES["bat"]
      # the model: the dials ship on...
      and "RETAIN_NO_RESHUFFLE = True" in _satr
      and "BOTTOM_ON_SUCCESS = True" in _satr
      and "ZERO_DICE_NO_GRAFT = True" in _satr
      # ...and each reaches the cards
      and "if RETAIN_NO_RESHUFFLE or not self.tyrant_discard:" in _satr
      # REPINNED 2026-12-11. The line was "if BOTTOM_ON_SUCCESS and ok:"
      # until DEBT_RECLAIMS gave a BOUGHT failure - a Note's debt falling
      # due - the option of routing like a success. That is a FIFTH
      # routing and the book prints four, so the default is pinned here
      # too: the dial may exist, and it may not ship without the book
      # changing with it. Loosening this to a substring would let exactly
      # that happen silently.
      and "if BOTTOM_ON_SUCCESS and (ok or soft):" in _satr
      and "DEBT_RECLAIMS = True" in _satr
      and "soft = paying and (DEBT_RECLAIMS is False" in _satr
      and "self.tyrant_deck.insert(0, p)" in _satr
      and "def wake_early(self, parts):" in _satr
      and "self.early_wake = True" in _satr
      # R9's swap has to look in the deck, or it duplicates the card
      and "if best in self.tyrant_deck:" in _satr
      # and an ordinary Experiment still grafts on both branches
      and "self.grafts.append(Part(graft))" in _satr
      and "graft = order[-1]" in _satr
      and "graft = max(parts, key=graft_score)" in _satr,
      "the book or batrev disagree about where a Splice goes")

check("Red still comes back free, as the printed rule has it",
      "RED_COSTS_REC = False" in _satk
      # The two charged readings are implemented, so this check cannot be
      # satisfied by deleting the dial and the question with it.
      and 'RED_COSTS_REC == "always"' in _satk
      and 'RED_COSTS_REC == "afford"' in _satk
      and "self.red_down = True" in _satk
      # "afford" has to be able to withhold Red, not merely charge for it:
      # the holder test is where that lands.
      and "has_red = self.red_holder is rat and not getattr(" in _satk,
      "the model charges for Red")

# RED IS SET ASIDE IN THE LAB AND EXHAUSTS IN THE BATTLE, and the two
# halves are a measured design choice rather than a tidy symmetry. Carried
# into the battle, the lab's set-aside rule made Red the one die that never
# runs out: usable in 100% of rounds and worth about one whole Splice.
# Exhausting, it is worth half that and usable in two rounds out of three -
# a die with downtime, which is the point. So the book prints both halves
# and batrev has to be running the second one.
check("rules/bat.html sets Red aside in the lab and exhausts it in the "
      "battle, and batrev agrees",
      "set aside rather than exhausted" in _RULES["bat"]
      and "exhausts</b> like any other committed die" in text("rules/bat.html")
      and "counts toward the exposed graft" in _RULES["bat"]
      and "RED_SET_ASIDE_IN_BATTLE = False" in _satr
      # ...and the dial is really wired, so deleting the question cannot
      # satisfy this: the commit site has to branch on it.
      #   THE LITERAL MOVED ON 2026-12-11 and this check caught it, which
      # is what it is for. Red Means Go (R35b) sets Red aside for ONE
      # battle round, so the commit site reads
      # "(RED_SET_ASIDE_IN_BATTLE or rmg)" now. The printed rule is
      # untouched - the dial is still False and the override is a Tier III
      # Research Note the Rats claimed and paid a pick for - but the exact
      # line is pinned rather than relaxed to the dial name alone, so a
      # THIRD way to set Red aside in the battle fails here and has to be
      # argued for in this comment.
      and ("elif d is self.red and (RED_SET_ASIDE_IN_BATTLE or rmg):"
           in _satr)
      and 'self.spend_reward("Red Means Go")' in _satr
      and "RED_IN_BATTLE = True" in _satr,
      "the book and batrev disagree about Red in the battle")

# The overlay's three box labels are one size, and make_template proves
# it at build time rather than leaving it to the eye: `fit` can shrink
# one of them below what it was asked for.
_tmpl = text("tts/make_template.py")
check("the overlay's box labels are all one size",
      "LABEL_PT = 34" in _tmpl
      and "size=LABEL_PT" in _tmpl
      and "assert len(sizes) == 1" in _tmpl
      and not re.search(r"label\(d, \"[A-Z][^\"]*\", [\d.]+, \w+\[\d\], \d\d",
                        _tmpl))

# ------------------------------------------------------------------ THE PEG
# WHY THIS SECTION EXISTS, and it is the plainest failure this file has ever
# been added for. From 2026-11-12 to 2026-11-26 the target the three games
# are tuned against was 63.7 / 52.8 / 37.8 / 25.8, typed by hand into eight
# files and described in most of them as "the pegged ladder in
# rules/bat.html". THREE THINGS ABOUT THAT WERE FALSE AT ONCE: no rulebook
# has ever printed a percentage, no BAT run ever produced those four numbers
# together (it is a composite of four cells from four configurations), and
# it was BAT's OVERALL column when BAT's own brief pegs it to its GREAT
# THIRD. NAP was re-pegged to it on 2026-11-25 and AoS was retuned at it on
# 2026-11-26, both against a column that had meant nothing since 2026-11-20.
#
# NOTHING CAUGHT IT BECAUSE NOTHING WAS ASKED TO. There was no owner and no
# check, and eight copies of a number cannot disagree with each other.
# simulation/peg.py is the owner now and this is the check.
_peg = text("simulation/peg.py")
_pegt = py_tables("simulation/peg.py")

# ONE OWNER, AND THE PREDICATE IS THAT py_tables CANNOT READ THE COPIES.
# py_tables evaluates module-level LITERALS, so a target it can resolve is
# one somebody typed - which is the whole failure in one line. The three
# sweeps that compare against the target must therefore derive it.
_typed = []
for _rel, _name, _want in (
        ("simulation/aosvol.py", "PEG", "PEG = dict(peg.HOUSE)"),
        ("simulation/napage.py", "HOUSE", "HOUSE = peg.house_tuple()"),
        ("simulation/nap_ladder.py", "TARGET", "TARGET = dict(peg.HOUSE)")):
    if py_tables(_rel).get(_name) is not None:
        _typed.append("%s types %s" % (_rel, _name))
    elif _want not in text(_rel):
        _typed.append("%s does not derive %s from peg.py" % (_rel, _name))
check("the difficulty target has one owner and nobody types a second copy",
      not _typed
      # ...and the owner derives it too, from the ladder it names, so there
      # is no literal anywhere for a hand to carry out of step.
      and _pegt.get("HOUSE") is None
      and "HOUSE = dict(zip(LEVELS, LADDERS[PEG_FAMILY][0]))" in _peg,
      "; ".join(_typed) or "simulation/peg.py stopped deriving HOUSE")

# THE PROVENANCE CHECK IS THE ANTI-ROT ONE: every ladder's four figures have
# to be FINDABLE IN THE OUTPUT FILE IT NAMES. A comment cannot satisfy that
# and neither can a rename - re-measure and the file changes, so the claim
# fails until the claim is updated with it. This is deliberately NOT done by
# calling peg.provenance(): a check that runs the code it is checking can be
# satisfied by breaking the helper.
_prov = []
for _fam, (_figs, _rel, _how) in sorted(_pegt["LADDERS"].items()):
    _path = os.path.join(ROOT, _rel.replace("/", os.sep))
    if not os.path.exists(_path):
        _prov.append("%s: %s is missing" % (_fam, _rel))
        continue
    _src = text(_rel)
    _gone = ["%.1f" % v for v in _figs if ("%.1f" % v) not in _src]
    if _gone:
        _prov.append("%s: %s lost %s" % (_fam, _rel, ", ".join(_gone)))
check("every ladder peg.py claims is findable in the file it was measured in",
      not _prov, "; ".join(_prov))

# AND THE COLUMN CANNOT BE SWAPPED BACK. BAT is pegged on its great third
# and NOT on its overall win rate, which is about 23% at Standard; reading
# one as the other is the mistake, so peg.py records both and they have to
# differ at every rung. A file holding only one of them could drift into
# being the other without anything noticing - which is what happened.
_bat = _pegt["LADDERS"]["BAT"][0]
check("peg.py says which BAT column the target is, and keeps the other one "
      "beside it",
      _pegt["PEG_COLUMN"] == "great third, normal wake"
      and _pegt["PEG_FAMILY"] == "BAT"
      and len(_bat) == len(_pegt["BAT_OVERALL"]) == 4
      and all(a != b for a, b in zip(_bat, _pegt["BAT_OVERALL"]))
      and all(a > b for a, b in zip(_bat, _pegt["BAT_OVERALL"]))
      # py_tables normalises every sequence literal to a list, so compare
      # as tuples rather than against the shape peg.py writes.
      and tuple(_pegt["BAND"]) == (47.0, 57.0),
      "the pegged column, its control or the band stopped being what peg.py "
      "says")

# AND WHETHER THE TARGET IS STILL IN THE BAND IS ITS OWN CHECK, SPLIT OUT
# 2026-12-16. It was the last clause of the check above, which made the
# composite fail without saying which half broke - and this is the half
# that broke the day the target was re-placed, so it now fails by name.
#   THE BAND IS NOT OURS TO MOVE. 47-57%, mean 53.0%, is the 20 Strong
# community's reading of the base game; it is the one figure in this
# repository that was not measured here, and widening it to admit a target
# that fell out of it would be the whole point of having it, undone.
#   SO THIS FAILING MEANS BAT, NOT THE CHECK. Re-placing the target on
# 2026-12-16 through two measured rules put Standard at 46.6%, which is 0.4
# BELOW the band for the first time. That is small, and it is also the
# strongest single argument for tuning BAT back up rather than bringing NAP
# and AoS down to it: the set can sit anywhere it likes relative to its own
# peg, but the peg itself was anchored on this band.
check("...and the target's Standard rung is still inside the community band",
      _pegt["BAND"][0] <= _bat[1] <= _pegt["BAND"][1],
      "BAT's Standard is %.1f%%, outside the %.0f-%.0f%% band the target is "
      "anchored on - the band is the base game's and does not move, so this "
      "is a question for BAT's dials"
      % (_bat[1], _pegt["BAND"][0], _pegt["BAND"][1]))


# NO RULEBOOK PRINTS A WIN RATE, which is the check whose absence let four
# files cite rules/bat.html for a ladder it does not contain. The books
# print difficulty tables, not measurements, and a decimal percentage in one
# is a measurement by definition.
#   WIDENED 2026-12-11, because as written it would not have caught the
# sentence that actually got out. It looked for a DECIMAL percentage, and
# what nrj.html printed until 2026-11-25 was "about 6 points of win rate
# and a second about 9 more" - no decimal, no percent sign, and the figure
# three modules then cited for a fortnight after it was deleted. An
# integer percentage counts now, and so does the phrase itself: a rulebook
# that says "win rate" is making a measurement whatever punctuation
# follows. None of the four contains either today.
_pct = [g for g in ("bat", "nap", "aos", "nrj")
        if re.search(r"\d+(\.\d+)?\s*%", text("rules/%s.html" % g))
        or "win rate" in text("rules/%s.html" % g).lower()]
check("no rulebook prints a measured win rate for anything to be pegged to",
      not _pct,
      "rules/%s.html now prints a percentage or a win rate" % ", ".join(_pct))

# AND NOBODY CITES A RULEBOOK FOR ONE EITHER, which is the other half of
# that check and was missing until 2026-12-11. The rulebook side has been
# guarded since 2026-11-26; nothing guarded the CITATION side, so when the
# percentages came out of all four books on 2026-11-25 the modules that
# quoted them simply went on quoting. batrev.py told its reader three
# times that "nrj.html quotes ... about 6 points of win rate and a second
# about 9 more", bat.py and HANDOFF.md once each, and a Tier III
# measurement was read against that ghost for a fortnight - including on
# the day this check was written. It is the peg failure exactly: four
# files citing rules/bat.html for a ladder it does not contain, one game
# over.
#   THE PREDICATE IS SHAPED LIKE A CITATION, which took three tries. It
# wants a rulebook, a PRESENT-tense verb of attribution, and a figure in
# points or percent - but unordered, those three words co-occur in honest
# prose all over this repository, and the first two drafts fired on a
# results TABLE sitting near a book name, on the sentence that CORRECTS
# the error ("...was attributed here to nrj.html, which does not say
# it"), and on nap.py explaining that rules/nap.html prints a rule, THEN
# separately that the old model was 5 points generous. None of those is a
# citation. What separates them is that an attribution keeps the figure as
# the verb's object - close, and on the near side of the next comma.
#   SO THERE ARE TWO PATTERNS, one per word order, and the gaps that
# carry the figure forbid a comma:
#     A  "nrj.html advertises ... 6 points"
#     B  "the 6 points and 9 more that the rulebooks advertise"
# B exists because that is how HANDOFF.md phrased it, and an ordered
# check would have let the one live citation outside the models through.
#   PAST TENSE PASSES, which is the point: "nrj.html QUOTED", "the
# rulebooks advertised UNTIL 2026-11-25". The fix for a withdrawn figure
# is to date it, not to delete it, and a check that forbade saying so
# would push this history out of the files that need it.
#   THE ARTICLE LOOKBEHINDS keep the NOUN "price" out - "nrj.html quoted
# the price it was expecting" is reporting, not citing. Each is fixed
# width because Python's re demands that.
_B = r"(?:(?:nrj|bat|nap|aos)\.html|\bthe rulebooks?\b)"
_V = (r"(?<!the )(?<!a )(?<!its )(?<!that )"
      r"\b(?:quotes?|advertises?|prices?|claims?|prints?|says?)\b")
_N = r"\b\d+(?:\.\d+)?\s*(?:%|points?\b)"
_CITE = [re.compile(_B + r"[^.,]{0,60}?" + _V + r"[^.,]{0,50}?" + _N,
                    re.I | re.S),
         re.compile(_N + r"[^.]{0,70}?" + _B + r"[^.,]{0,30}?" + _V,
                    re.I | re.S)]
# THIS FILE IS NOT SWEPT: the controls below are citations on purpose, and
# a checker is not a module that calibrates against a figure anyway.
_cites = []
for _dir in ("simulation", "generator", "tts"):
    for _f in sorted(os.listdir(os.path.join(ROOT, _dir))):
        if _f.endswith(".py") and _f != "check_app_sync.py":
            _cites.append("%s/%s" % (_dir, _f))
_cites.append("HANDOFF.md")
_ghost = []
for _rel in _cites:
    _body = text(_rel)
    for _re in _CITE:
        for _m in _re.finditer(_body):
            _ghost.append("%s: %s"
                          % (_rel, " ".join(_m.group(0).split())[:80]))
check("no module cites a rulebook for a win rate, in the present tense",
      not _ghost, " | ".join(_ghost[:3]))
# BOTH PATTERNS BITE AND NEITHER BITES HISTORY - the four controls are the
# two real phrasings that were in the tree on 2026-12-11 and the two
# corrections that replaced them.
_hit = lambda t: any(r.search(t) for r in _CITE)
check("  ...and the sweep read the modules, bites both ways, spares history",
      len(_cites) > 40
      and _hit('nrj.html quotes what it should be worth: "about 6 points'
               ' of win rate and a second about 9 more"')
      and _hit("against the 6 points and 9 more that the rulebooks"
               " advertise")
      and not _hit("nrj.html QUOTED the price it was expecting, when this"
                   " was written")
      and not _hit("the 6 points and 9 more the rulebooks advertised"
                   " UNTIL 2026-11-25"),
      "read %d file(s)" % len(_cites))

# AND NOBODY TYPES A SECOND COPY OF A SHIPPED LADDER EITHER, which is the
# same failure one file over and was found the same day. nap_ladder.py's
# LADDER read [("Easy", (4, 1)), ("Standard", (5, 2)), ("Hard", (6, 3)),
# ("Nobulous", (7, 4))] - the ladder of 2026-11-12 - where nap.LEVELS has
# shipped 3/2, 4/3, 5/4, 6/5 since 2026-11-25. So `nap_ladder.py confirm`
# spent a fortnight confirming a ladder nobody plays. nap.LEVELS and
# aos.LEVELS are the owners and the predicate is the same one the peg uses:
# a constant py_tables can evaluate is a constant somebody typed.
_copies = []
for _rel, _name, _want in (
        ("simulation/nap_ladder.py", "LADDER", "nap.LEVELS[n]"),
        ("simulation/napends.py", "SHIPPED", "SHIPPED = dict(nap.LEVELS)"),
        # ADDED 2026-11-27. nap_ladder.py and napladder.py are different
        # files one underscore apart, both had a typed SHIPPED, and the
        # check written on 2026-11-26 caught only the first. The second was
        # two re-pegs stale by the time anyone looked.
        ("simulation/napladder.py", "SHIPPED", "SHIPPED = dict(nap.LEVELS)"),
        ("simulation/aosends.py", "SHIPPED", "SHIPPED = dict(aos.LEVELS)"),
        # ADDED 2026-11-30 with the shape question. Both shape files read
        # the shipped ladder to decide what a rung MAY hold - napshape's
        # window() and aosshape's candidates() - so a typed copy there
        # would not merely go stale, it would silently widen or narrow the
        # legal set. napshape.py was written on 2026-11-29 and spent a day
        # outside this table.
        ("simulation/napshape.py", "SHIPPED", "SHIPPED = dict(nap.LEVELS)"),
        ("simulation/aosshape.py", "SHIPPED", "SHIPPED = dict(aos.LEVELS)"),
        ("simulation/aosgrid.py", "ORDER", "ORDER = tuple(aos.LEVEL_NAMES)"),
        # ADDED 2026-12-01 with the NRJ shape question. nrjshape.py reads
        # the finale's dice rows to decide which spreads a rung MAY deal,
        # and a typed copy there would widen or narrow the legal set
        # silently - the same risk the two shape files above carry, with
        # a different owner: finale.LADDER, not a LEVELS dict.
        ("simulation/nrjshape.py", "SHIPPED",
         "SHIPPED = dict(finale.LADDER)")):
    if py_tables(_rel).get(_name) is not None:
        _copies.append("%s types %s" % (_rel, _name))
    elif _want not in text(_rel):
        _copies.append("%s does not derive %s from LEVELS" % (_rel, _name))
check("no sweep types its own copy of the ladder it is measuring against",
      not _copies, "; ".join(_copies))

# AND THE ROSTER ABOVE IS A LIST WHERE ITS NAME IS A CLASS, which is the
# failure this file keeps writing down and keeps repeating. It tests eight
# named files for a named Python table, so three kinds of copy walk past it:
# a file nobody added, a copy that is not a table, and a copy in a comment.
# All three happened. batpeg.py - the file that MEASURES the peg - printed
# NAP's and AoS's ladders as literals inside print() calls and five of the
# eight figures were stale on 2026-12-01; aos.py and nap.py each carried
# the TARGET as prose, right in the paragraph explaining what they are
# pegged to, correct that day and stale the day BAT is re-measured.
#   SO THE PREDICATE HERE IS A PROPERTY OF THE TREE, NOT A ROSTER. No file
# under simulation/ except peg.py may carry all four of a published
# ladder's figures on ONE LINE, because four on a line is what a printed
# ladder looks like - one or two are an ordinary reading and are left
# alone. The figures come from py_tables("simulation/peg.py"), like every
# other peg check in this file, so a re-peg moves what this hunts for at
# the same moment it moves the ladder.
#   THIS MATTERS MOST RIGHT BEFORE A RE-PEG. BAT is peg.PEG_FAMILY, and
# any change to its battle economy - a Prototyrant hero, say - moves the
# target that NAP's and AoS's level and shape work closed against. The
# copies that would go quietly wrong are exactly the ones in the files
# being re-measured.
_quoted = []
_simdir = os.path.join(ROOT, "simulation")
for _fam, (_lfigs, _, _) in sorted(_pegt["LADDERS"].items()):
    _want = ["%.1f" % _v for _v in _lfigs]
    for _base in sorted(os.listdir(_simdir)):
        if not _base.endswith(".py") or _base == "peg.py":
            continue
        with io.open(os.path.join(_simdir, _base), encoding="utf-8",
                     errors="replace") as _f:
            for _i, _line in enumerate(_f, 1):
                if all(re.search(r"(?<![\d.])%s(?![\d])" % re.escape(_w),
                                 _line) for _w in _want):
                    _quoted.append("simulation/%s:%d types %s's whole ladder"
                                   % (_base, _i, _fam))
# THE EXPERIMENT VALUE WAS AN UNCOMPARED NUMBER until 2026-12-14. It is
# printed on 20 cards by build_bat.py, typed again as EXPERIMENT_TARGETS in
# bat.py for both models to read, and described in rules/bat.html - and no
# check in this file held any pair of those against each other. bat.py's own
# comment says it is "read straight off the cards", which was a promise and
# not a test; the comment right below it records the last time the two
# disagreed, when a rise printed onto the cards was then added a second time
# in the model and seven Experiments were charged for it twice.
#   SO THIS COMPARES THE CARDS TO THE TABLE ELEMENTWISE, in order. A count or
# a multiset would pass a deck whose values had been shuffled onto the wrong
# cards, and the ORDER is the thing that carries the design: the list runs
# easiest Target to hardest and the restrictive effects sit where the Target
# is low. Endurance Trial costs a Strategy roll, so it must stay in the
# cheap half; Structural Stress Trial hands out an extra Splice, so it must
# stay in the dear half.
_exp_cards = [_e[1] for _e in _gbat["EXPERIMENTS"]]
check("the 20 Experiment values are the same on the cards and in the model",
      _exp_cards == _batt["EXPERIMENT_TARGETS"]
      and len(_exp_cards) == 20,
      "cards %r vs model %r" % (_exp_cards, _batt.get("EXPERIMENT_TARGETS")))
# ...AND THE BOOK PRINTS THE RANGE THE CARDS ACTUALLY CARRY, which is the
# third owner and the one a player reads. Derived from the card data rather
# than typed, so flattening or re-spreading the deck fails here until the
# sentence is rewritten - the whole point of R53 having a dial.
_exp_lo, _exp_hi = min(_exp_cards), max(_exp_cards)
# The two commonest values, which R54 made a different thing from the two
# extremes - the book prints BOTH facts, because a player needs both: what
# can turn up at all, and what usually does.
_exp_common = sorted(sorted(set(_exp_cards),
                            key=lambda v: -_exp_cards.count(v))[:2])
check("...and rules/bat.html prints the values the cards carry",
      ("Experiment values run from %d to %d" % (_exp_lo, _exp_hi))
      in _RULES["bat"]
      and ("most are %d or %d" % tuple(_exp_common)) in _RULES["bat"]
      # ...and "most" is TRUE: the two named values really are the bulk of
      # the deck, so the sentence cannot go on passing once the spread
      # widens past what it claims.
      and sum(_exp_cards.count(_v) for _v in _exp_common) * 2 > len(_exp_cards)
      # Both sentences this replaced must be gone, not merely outvoted:
      # "range from 2 to 6" went at R53, "Every Experiment value is 3 or 4"
      # at R54.
      and "range from" not in _RULES["bat"]
      and "Every Experiment value is" not in _RULES["bat"],
      "the book's range is not the deck's (%d..%d, mostly %r)"
      % (_exp_lo, _exp_hi, _exp_common))
# ...AND THE PAIRING SURVIVES, which the elementwise check above cannot see.
# Reverse BOTH the card list and the model's table and they still agree,
# while every restriction has swapped onto the wrong Target. The design is
# that a card which TAKES something away sits where the Target is low, and a
# high Experiment value IS a low Target - it is the subtrahend. So this
# names six cards and reads the value actually paired with each, which a
# count, a multiset or a sorted comparison cannot do.
_exp_by_name = dict((_e[0], _e[1]) for _e in _gbat["EXPERIMENTS"])
# THE HALVES, NOT THE EXTREMES (R54). This read "== _exp_hi" and
# "== _exp_lo" while the deck held exactly two values, where half and
# extreme are the same test. With four values they are not, and Endurance
# Trial sitting at 4 rather than 5 is correct, so the test is the half it
# belongs to. The split is taken at the median card, so each half really is
# ten of the twenty whatever the spread - which the last clause asserts,
# because ">= _exp_mid" is vacuous if the deck is flat.
_exp_mid = sorted(_exp_cards)[len(_exp_cards) // 2]
check("...and a restrictive Experiment still sits where the Target is low",
      # these take something away, so they belong to the DEAR half
      _exp_by_name["Endurance Trial"] >= _exp_mid
      and _exp_by_name["Resource Depletion Study"] >= _exp_mid
      and _exp_by_name["Independent Performance Trial"] >= _exp_mid
      and _exp_by_name["Restricted Materials Trial"] >= _exp_mid
      # ...and these hand something out, so they belong to the CHEAP half
      and _exp_by_name["Structural Stress Trial"] < _exp_mid
      and _exp_by_name["Baseline Calibration"] < _exp_mid
      and sum(1 for _v in _exp_cards if _v >= _exp_mid) * 2 == len(_exp_cards),
      "a restriction was moved onto a harder Target, or a bonus onto an "
      "easier one")
# AND EVERY THRESHOLD THAT READS AN EXPERIMENT'S VALUE HAS TO BE A VALUE THE
# DECK PRINTS. Nothing held these against the card data until 2026-12-14, and
# flattening BAT's Experiments to 3 and 4 killed two NRJ Protocols outright in
# the same change: Accelerated Trials helped "printed Target 5+", which was
# then no Experiment at all, and Independent Funding taxed "4 or lower",
# which was then every one of them - a conditional cost turned unconditional.
# Both are printed cards in a different family's deck, which is exactly the
# kind of cross-family break no per-file check can see.
#   THE PREDICATE IS REACHABILITY AND PARTITION, not a pair of numbers. A
# threshold must select SOME Experiments and not ALL of them, measured
# against the values build_bat.py actually prints, so this keeps working
# through any future re-spread instead of pinning today's answer.
_nrj_src = text("generator/build_nrj.py")
_accel_m = re.search(r'"Experiments with printed Target (\d+)\+ have', _nrj_src)
_fund_m = re.search(r'printed Target (\d+) or lower, exhaust', _nrj_src)
_accel_n = int(_accel_m.group(1)) if _accel_m else None
_fund_n = int(_fund_m.group(1)) if _fund_m else None
_deck = set(_exp_cards)
_accel_hits = [_v for _v in _exp_cards if _accel_n is not None and _v >= _accel_n]
_fund_hits = [_v for _v in _exp_cards if _fund_n is not None and _v <= _fund_n]
check("an Experiment-value threshold is a value the deck prints, and splits it",
      _accel_n in _deck and _fund_n in _deck
      # each one fires on some Experiments and not on all of them
      and 0 < len(_accel_hits) < len(_exp_cards)
      and 0 < len(_fund_hits) < len(_exp_cards)
      # Accelerated Trials helps the dear half, Independent Funding taxes
      # the cheap half - the intent, which a bare reachability test misses
      # AS A PARTITION SINCE R54, not as max and min: with four values in
      # the deck the dear half is two of them, and "== max(_deck)" would
      # demand the card name the rarest value in the game instead of the
      # half it is for.
      and len(_accel_hits) * 2 == len(_exp_cards)
      and len(_fund_hits) * 2 == len(_exp_cards)
      and len(_accel_hits) + len(_fund_hits) == len(_exp_cards)
      and _fund_n < _accel_n
      # ...and batrev's own floors are the numbers the cards print
      and _brev["ACCEL_FLOOR_REV"] == _accel_n
      and _brev["FUNDING_CEIL"] == _fund_n
      # the two model-only floors have to be reachable too, or the card
      # they gate is dead without any card text being wrong
      and min(_deck) <= _brev["CF_DISCARD_AT"] <= max(_deck)
      and min(_deck) <= _brev["METHOD_FLOOR"] <= max(_deck),
      "Accelerated %r on %d of %d, Funding %r on %d of %d, deck %r"
      % (_accel_n, len(_accel_hits), len(_exp_cards),
         _fund_n, len(_fund_hits), len(_exp_cards), sorted(_deck)))
# AND THE NOTEBOOK IS THE FOURTH OWNER OF THE BORROW TABLE. It is the rules
# text some tables read INSTEAD of the book - that is this file's own
# finding, from the four days it went on printing a word every rulebook had
# dropped - and nothing held its borrow rows against the book's until R53
# moved them. Matched on the two band labels and the colour lists, so a
# reworded lead-in passes and a stale row does not.
_nb = text("tts/build_mod.py")
check("the notebook's borrow table is the book's",
      '"  0-3 grafts held: Purple, Blue, Green or Yellow\\n"' in _nb
      and '"  4 or more: Blue, Green or Yellow\\n"' in _nb
      and "6+: Yellow" not in _nb
      and "4-5: Green or Yellow" not in _nb
      and "grafts the Prototyrant holds" in _nb,
      "the notebook and rules/bat.html disagree on what narrows a borrow")
# THE THREE R53 DIALS SHIP AT THE PRINTED GAME. Each one changes the Lab
# Phase for every game batrev plays, so one left flipped silently
# invalidates every BAT figure in this repository, and none of the three is
# visible in any output a reader would check - the same argument the
# BORROW_BANDS and BORROW_POLICY checks above are built on.
#   THE PREDICATES ARE ABOUT THE CALL SITES, not the dial names. A dial
# whose value is never looked up is decoration, and EXPERIMENT_SPREAD had
# three call sites to wire - which is why exp_value() exists and why the
# raw subscript must be gone from the module entirely.
check("the three dials R53 added ship at the printed game, and are read",
      'EXPERIMENT_SPREAD = "printed"' in _satr
      and 'BORROW_STEPS = "two"' in _satr
      and 'LAB_BORROW = "short_best"' in _satr
      # one reader for the Experiment value, and no site that bypasses it
      and "def exp_value(exp):" in _satr
      and "EXPERIMENT_TARGETS[exp]" not in _satr
      and "EXPERIMENT_TARGETS[alt]" not in _satr
      and _satr.count("exp_value(") == 4
      # ...the table lookup really goes through its dial...
      and 'allowed = (bat.BORROWABLE if BORROW_STEPS == "two"' in _satr
      # ...and the policy gate is conditional rather than deleted, so
      # restoring it is a dial and not an edit.
      and 'if LAB_BORROW == "decisive" and EV[die.color] < need:' in _satr
      # The things each dial restores exist, so deleting them cannot pass.
      and "PRE_FLAT_TARGETS = [2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4," in _satr
      # R54 added a THIRD reading, and both frozen tables have published
      # figures standing on them, so both have to still be here and both
      # have to still be wired into the dispatch.
      and "R53_FLAT_TARGETS = [3, 3, 3, 3, 3, 3, 3, 3, 3, 3," in _satr
      and '"flat": R53_FLAT_TARGETS,' in _satr
      and '"2to6": PRE_FLAT_TARGETS}[EXPERIMENT_SPREAD]' in _satr
      and 'PRE_TWO_STEP = {0: ["purple", "blue", "green", "yellow"],' in _satr,
      "an R53 dial moved, or nothing reads it")

check("no file but peg.py carries a published ladder on one line",
      not _quoted, "; ".join(_quoted))

# AND THE SHAPE ARITHMETIC HAS ONE OWNER TOO, for the same reason the
# target does. peg.shape_error, peg.shape_floor and peg.over_budget all
# read peg.LADDERS, and a second copy of an arithmetic over the ladders is
# the same failure as a second copy of the ladders - it just takes longer
# to notice, because it keeps agreeing until a ladder moves. Both shape
# files had their own until 2026-11-30, which is how NAP's floor went
# uncomputed while its docstring quoted the figure: 6.6 is peg.shape_floor
# of NAP's span, and nothing anywhere could say so.
#   THE PREDICATE IS A CALL SITE, NOT A NAME. A file satisfies this by
# CALLING peg's version - assigning it, or invoking it - and fails by
# carrying a def of its own. The shape_error(steps) shims are allowed to
# exist because they take a step list where peg's takes a ladder, and
# each file's CLAIMS must assert the two agree; nothing may redefine the
# floor or the budget.
#   AND "ASSERT THE TWO AGREE" WAS A CLAIM THIS CHECK DID NOT MAKE until
# 2026-12-01. The sentence above said both files asserted it. napshape.py
# did; aosshape.py only MENTIONED peg.shape_error, in the docstring of
# its own copy, and this check asked for neither - so a file could carry
# a second copy of the arithmetic and pass on a comment. The test below
# now wants "peg.shape_error(" - an open paren, which a prose mention
# does not have - which is the whole difference between a name and a
# call site.
_shape = []
for _rel in ("simulation/napshape.py", "simulation/aosshape.py",
             # ADDED 2026-12-01. nrjshape.py aliases peg's three
             # functions outright rather than keeping a shim, so for it
             # the claim is identity and not agreement - but it is in
             # this check for the same reason: the day it grows a local
             # def is the day the finale's floor can drift from the
             # other three families' without anything failing.
             "simulation/nrjshape.py"):
    _src = text(_rel)
    for _fn in ("shape_floor", "over_budget"):
        if ("def %s(" % _fn) in _src and ("peg.%s" % _fn) not in _src:
            _shape.append("%s defines its own %s" % (_rel, _fn))
    if "peg.shape_floor" not in _src:
        _shape.append("%s does not call peg.shape_floor" % _rel)
    if "peg.over_budget" not in _src:
        _shape.append("%s does not call peg.over_budget" % _rel)
    # the open paren is the point: a docstring says peg.shape_error, a
    # claim says peg.shape_error(LADDER).
    if "peg.shape_error(" not in _src:
        _shape.append("%s defines shape_error but never checks it against "
                      "peg's" % _rel)
check("the shape arithmetic has one owner as well, and all three files call it",
      not _shape, "; ".join(_shape))
for _fn in ("shape_error", "shape_floor", "over_budget"):
    check("...and peg.py still defines %s" % _fn,
          ("def %s(" % _fn) in _peg)

# AND THE MEASUREMENT HAS TO BE OF THE GAME THAT SHIPS. batpeg.py asserts
# every dial it could be wrong about rather than assuming it - the retired
# composite was measured through four of them - and it reads the thirds from
# batrev itself rather than re-splitting the games its own way.
_bp = text("simulation/batpeg.py")
check("batpeg.py asserts the shipped dials and takes its thirds from batrev",
      "assert got == v" in _bp
      and all(d in _bp for d in ("RETAIN_NO_RESHUFFLE=True",
                                 "BOTTOM_ON_SUCCESS=True",
                                 "ZERO_DICE_NO_GRAFT=True",
                                 "BORROW_BANDS=True",
                                 "CLOCK_AWARE_PASS=True",
                                 "ROUND_LIMIT=0"))
      and "batrev.thirds_of(rows)" in _bp
      and "conservation broken" in _bp,
      "the peg measurement stopped pinning the game it measures")

# ...AND EVERY DIAL IT ASSERTS HAS TO ALREADY HOLD, or the script does not
# run at all. This is the check that was missing on 2026-12-03: PROTO_HERO
# was in batpeg's asserted dict, the hero shipped, the default went True,
# and batpeg.py died on its own first screenful - leaving peg.LADDERS["BAT"],
# the figure the whole set is measured against, with no reproducer. The
# check above passed throughout, because it looked for the WORD assert and
# not for whether the assertion could hold. An assert about a dial is only a
# guard while the dial's shipped value is the one being asserted; the moment
# it is not, the right move is to SET it, which is what PRE_HERO now does.
_bpa = re.search(r"SHIPPED = dict\((.*?)\)\n", _bp, re.S)
_bpbad = []
for _k, _v in re.findall(r"(\w+)=(True|False|None|-?\d+)",
                         _bpa.group(1) if _bpa else ""):
    _want = {"True": True, "False": False, "None": None}.get(_v, _v)
    if _want == _v:
        _want = int(_v)
    if _k in _brev and _brev[_k] != _want:
        _bpbad.append("%s: asserts %r, batrev ships %r"
                      % (_k, _want, _brev[_k]))
check("...and every dial it asserts still holds, so the script can run",
      not _bpbad, "; ".join(_bpbad))
# AND THE TWO THE HERO OWNS ARE SET RATHER THAN ASSERTED, which is what
# makes "the target is the pre-hero battle" a thing this file ASKS FOR
# instead of a thing it hopes nobody switched.
check("...and batpeg SETS the pre-hero dials rather than demanding them",
      "PRE_HERO = dict(PROTO_HERO=False, PROTO_FACE=None)" in _bp
      and "setattr(batrev, k, v)" in _bp
      and "PROTO_HERO=False" not in (_bpa.group(1) if _bpa else ""),
      "batpeg does not set PROTO_HERO/PROTO_FACE itself")

# EVERY AoS RUNG DEALS EVERY CLASS IT IS SUPPOSED TO, which is a ruling and
# not a tuning preference. Jon settled on 2026-11-27 that Specialized AND
# Unstable must appear at all four rungs, and the two ends were chosen under
# it: simulation/aosends.py had found cells that land dead on the target -
# Easy 4/6/0/0 at +0.0 and Nobulous 0/3/0/7 at +0.6, BOTH re-dealing less
# often than the rungs they would replace - and neither shipped, because
# each builds a rung from two classes and deals no Unstable Program at all.
# So the shipped ends are the nearest cells that carry every class, and they
# sit FURTHER from the target than the cells that do not. Without this check
# nothing records why the better-looking pair was refused, and the next
# person to chase the target by composition finds them again.
_afloor = []
for _lvl in sa["LEVEL_NAMES"]:
    _s, _u = sa["LEVELS"][_lvl][1], sa["LEVELS"][_lvl][2]
    if _s < 1 or _u < 1:
        _afloor.append("%s deals %d Specialized and %d Unstable"
                       % (_lvl, _s, _u))
check("every AoS rung deals at least one Specialized and one Unstable",
      not _afloor, "; ".join(_afloor))

# AND THE GRID NAMES ITS OWN SAMPLE, because a pilot is what a published
# figure goes wrong as. peg.py's docstring measures the cost: the 2,000-game
# pilot of the BAT peg read 71.6 / 47.8 / 35.6 / 24.1 against the 20,000-game
# 70.5 / 50.4 / 38.5 / 21.2 - up to three points out, which is larger than
# most of the gaps anyone is tuning. AoS's published cell is 20,000 games per
# TECHNICIAN, six of them, so 120,000 games; napgrid.py's 20,004 is the
# total. Two files say "20,000 games a cell" about samples six times apart,
# so aosgrid.py has to say which it means and refuse to be mistaken for the
# published run when it is not one.
_ag = text("simulation/aosgrid.py")
check("aosgrid.py measures at the published sample and says so when it does "
      "not",
      "DEFAULT_GAMES = 20000" in _ag
      and "THIS IS NOT THE PUBLISHED SAMPLE" in _ag
      and "games per Technician per cell" in _ag,
      "the AoS grid stopped naming its own sample size")

# AND THE PASTED COPY CANNOT DRIFT FROM THE GENERATED ONE. peg.py names a
# grid file per family, each written by a script; the grids in RESULTS.txt
# are pasted in by hand, so they are the copies that go stale - and they
# did, twice, before 2026-11-05. The provenance check above covers the
# generated files; this one covers the hand-made ones.
#   ALL THREE FAMILIES, as of 2026-11-27. This was written for AoS alone the
# day before, and the very next change was NAP's - so a stepped NAP rung
# could have left RESULTS.txt publishing the old figure with every check
# passing. The predicate was never AoS-specific; only the loop was.
_results = text("simulation/RESULTS.txt")
_rgone = []
for _fam, (_figs, _, _) in sorted(_pegt["LADDERS"].items()):
    for _v in _figs:
        if ("%.1f" % _v) not in _results:
            _rgone.append("%s %.1f" % (_fam, _v))
check("RESULTS.txt still carries every figure peg.py publishes",
      not _rgone, "RESULTS.txt lost %s" % ", ".join(_rgone))


# ---- R38. THE PROTOTYRANT HERO, WHOSE FIGURES USED TO LIVE ONLY IN A
# COMMENT. The hero was a harness monkeypatch of choose_rat, may_use_red and
# start_battle plus four dial assignments, re-typed in every scratch script
# that measured it, and PROTO_FACE was the only part of it inside batrev. So
# the placement in the R37 block - the row BAT is pegged against once every
# composition gets a face - could not be re-derived from the repository and
# nothing here could hold it to anything.
#   IT IS A MODULE DIAL NOW, SO TIE THE THREE OWNERS TOGETHER. The comment
# prints the rows, bathero.py measures them and asserts them, and
# bathero.txt is what that run wrote. Each pair below is checked, so a
# figure edited in one place fails in another instead of going quiet:
#     comment <-> bathero.py        here, offline
#     bathero.py <-> the model      bathero.py's own asserts, on re-run
#     comment <-> bathero.txt       here, offline, the anti-rot one
# This is the same shape as the peg provenance check above, and for the same
# reason: a figure in a comment with no file behind it cannot be checked.
_hero_prov = _brev.get("HERO_PROVENANCE")
_hero_dials = ("PROTO_HERO_REC", "PROTO_HERO_CAP_FLOOR",
               "PROTO_HERO_OPENING_RECOVERY", "PROTO_HERO_SPECIMENS_IN_POOL")

# THE DIAL DEFAULTS ON AS OF 2026-12-03, and what this guards changed with
# it. It used to say the hero was switched off; now the hero IS the printed
# battle, and the claim worth holding is that the dial SURVIVES - False still
# reproduces every figure published before the hero, which is why batpeg.py
# can set it explicitly and go on measuring the peg. The three moved dials
# are still read through accessors and never by reassigning a global, so
# _shipped() above can pin the rulebook and the mod to the right battle.
check("batrev's hero dial is on by default and names its own figures",
      _brev.get("PROTO_HERO") is True
      and all(_d in _brev for _d in _hero_dials)
      and isinstance(_hero_prov, str) and _hero_prov.endswith(".txt"),
      "PROTO_HERO %r (want True), provenance %r, missing %s"
      % (_brev.get("PROTO_HERO"), _hero_prov,
         ", ".join(_d for _d in _hero_dials if _d not in _brev) or "nothing"))

# AND THE THREE MOVED DIALS ARE READ THROUGH ONE ACCESSOR EACH, which is
# checked by WALKING THE SOURCE and not by looking for three def lines. The
# alternative was for the hero to assign CAP_FLOOR, OPENING_RECOVERY and
# SPECIMENS_IN_POOL - the first two of which are pinned to the rulebook and
# the mod a few hundred lines above - and a harness that forgot to put one
# back would leave the module lying about the SHIPPED battle for every
# later import in that process. That is the failure this guards.
#   SO THE PREDICATE NAMES THE OFFENDING FUNCTION. Every read of one of the
# three, anywhere in batrev except the accessor that owns it and the shape()
# sweep that saves and restores CAP_FLOOR deliberately, is reported with its
# line - because a COUNT of occurrences is the shape AGENTS.md warns about,
# and a new read site would keep a count passing if an old one went away.
_brev_src = text("simulation/batrev.py")
_moved = ("CAP_FLOOR", "OPENING_RECOVERY", "SPECIMENS_IN_POOL")
_accessors = ("cap_floor", "opening_recovery", "specimens_in_pool")
_btree = ast.parse(_brev_src)
_raw, _called = [], set()
for _nd in ast.walk(_btree):
    if isinstance(_nd, ast.Call) and isinstance(_nd.func, ast.Name):
        _called.add(_nd.func.id)
for _fn in ast.walk(_btree):
    if not isinstance(_fn, ast.FunctionDef):
        continue
    if _fn.name in _accessors or _fn.name == "shape":
        continue
    for _nd in ast.walk(_fn):
        if isinstance(_nd, ast.Name) and _nd.id in _moved:
            _raw.append("batrev.py:%d %s() reads %s itself"
                        % (_nd.lineno, _fn.name, _nd.id))
_missing = [_f for _f in _accessors
            if ("def %s(" % _f) not in _brev_src or _f not in _called]
check("every dial the hero moves is read through its accessor and nowhere "
      "else", not _raw and not _missing,
      "; ".join(_raw + ["%s is never called" % _f for _f in _missing]))

# ---- THE FOUR FACES, AND THE MOD'S TABLE OF THEM. The battle picks the
# face itself as of 2026-12-08 - it reads the four Lab Rats' chosen sides
# and deals the one card they call for - so lua.lua now PRINTS the four
# names, which build_bat.py's PROTO owns. Two owners, so pin them.
#   THE ORDER IS THE MAPPING. PROTO is fronts-then-backs interleaved:
# [0] and [1] are card 1's A and B faces, [2] and [3] are card 2's. Get
# that wrong and the mod deals a legal-looking card that is the wrong
# one, which no later check and no player at the table can see.
#   AND THE SUBTITLES SAY THE SAME THING A SECOND WAY, which is what
# makes this more than a copy of a list: every face prints its own
# composition, so Same/Same has to be the entry the table reaches for
# Rummage-and-Fidget-Same, Whiz-and-Mottle-Same. A reorder that kept all
# four names would pass a name check and fail this one.
_proto = _gbat.get("PROTO") or []
_pfaces = re.findall(r"\{A = '([^']+)',\s*B = '([^']+)'\}", _lua)
_pwant = ([(_proto[0][0], _proto[1][0]), (_proto[2][0], _proto[3][0])]
          if len(_proto) == 4 else [])
_psubs = [tuple(x.strip() for x in p[1].split("&middot;")) for p in _proto]
check("the mod's Prototyrant face table is build_bat.py's PROTO",
      len(_proto) == 4 and _pfaces == _pwant
      and _psubs == [("Same", "Same"), ("Same", "Split"),
                     ("Split", "Same"), ("Split", "Split")],
      "lua %r, build_bat %r, subtitles %r" % (_pfaces, _pwant, _psubs))

# AND THE READING IS THE CARD'S OWN FOOTER. Rummage and Fidget choose the
# CARD, Whiz and Mottle the SIDE - pinned because the two pairs are
# interchangeable to look at, and swapping them silently deals Flush
# Reserve where Welded Mounts belongs.
check("the mod reads the card off pair one and the side off pair two",
      "local one = (sides[1] == sides[2])" in _lua
      and "local two = (sides[3] == sides[4])" in _lua
      and "local card = one and 1 or 2" in _lua
      and "local side = two and 'A' or 'B'" in _lua
      and "Rummage &amp; Fidget choose the card" in text(
          "generator/build_bat.py"),
      "the pairs moved in one of the two places and not the other")

# AND IT REFUSES RATHER THAN GUESSES. batRatSides answers nil unless it
# sees all four Rats, each exactly once; the battle then deals the pair
# and says why. This is the check that matters most of the three, because
# what it guards against is the failure nobody can see.
check("the mod will not pick a face it cannot read",
      "if n ~= 4 then return nil end" in _lua
      and "if not i or i < 1 or i > 4 or seen[i] then return nil end" in _lua
      and "could not all be read" in _lua,
      "batRatSides stopped refusing a table it cannot read")

# THE PLACEMENT ROWS, SCRAPED OUT OF THE COMMENT ITSELF and compared with
# the table bathero.py asserts against. Five rows of four figures: the four
# faces and the mean, which is the row that matters because which face is
# in play is READ OFF the Rats' A/B composition rather than chosen.
_hrows = dict((_m[0], tuple(float(_x) for _x in _m[1:])) for _m in
              re.findall(r"^#\s+(PH\d|mean)\s+"
                         r"([\d.]+) / ([\d.]+) / ([\d.]+) / ([\d.]+)",
                         _brev_src, re.M))
_ht = py_tables("simulation/bathero.py")
_hwant = dict(_ht.get("PLACED") or {})
_hwant["mean"] = _ht.get("PLACED_MEAN")
_hbad = []
for _k in sorted(_hrows):
    _w = _hwant.get(_k)
    if _w is None:
        _hbad.append("bathero.py does not claim %s" % _k)
    elif tuple(_w) != _hrows[_k]:
        _hbad.append("%s: comment %s, bathero.py %s"
                     % (_k, _hrows[_k], tuple(_w)))
for _k in ("PH1", "PH2", "PH3", "PH4", "mean"):
    if _k not in _hrows:
        _hbad.append("the R37 block stopped printing %s" % _k)
check("batrev's hero placement and bathero.py's table are the same figures",
      not _hbad, "; ".join(_hbad))

# AND THE ANTI-ROT ONE: every figure in those rows has to be FINDABLE in the
# file HERO_PROVENANCE names. A comment cannot satisfy that and neither can
# a rename - re-measure and the file changes, so the claim fails until the
# claim is updated with it. The Nobulous column of the PRE-PAYMENT ladder is
# in here too, because "PH1 is the low face, last by 3.0 points" is the one
# asymmetry that sample resolves and it is a claim like any other.
_hgone = []
if not isinstance(_hero_prov, str):
    _hgone.append("batrev names no provenance file")
elif not os.path.exists(os.path.join(ROOT, _hero_prov.replace("/", os.sep))):
    _hgone.append("%s is missing - run `python bathero.py > bathero.txt`"
                  % _hero_prov)
else:
    _hsrc = text(_hero_prov)
    for _k in sorted(_hrows):
        for _v in _hrows[_k]:
            if ("%.1f" % _v) not in _hsrc:
                _hgone.append("%s lost %s's %.1f" % (_hero_prov, _k, _v))
    for _v in re.findall(r"the four read ([\d.]+) / ([\d.]+) / "
                         r"([\d.]+) / ([\d.]+)", _brev_src):
        for _x in _v:
            if _x not in _hsrc:
                _hgone.append("%s lost the pre-payment Nobulous %s"
                              % (_hero_prov, _x))
    if "20000 games a cell" not in _hsrc:
        _hgone.append("%s does not say it is the published sample"
                      % _hero_prov)
check("every hero figure batrev claims is findable in the file it was "
      "measured in", not _hgone, "; ".join(_hgone))

# ---- AND THE PAYMENT'S TILT, WHICH TOOK TWO RANDOM STREAMS TO EARN. The
# R37 block says the Wake-Up recovery takes more at Nobulous than at Easy.
# That is a SHAPE claim about a cost, and a cost cell at 20,000 games holds
# about 0.9 of a point, so four flat estimates spread 2.4 or more about a
# fifth of the time - one stream cannot tell the two apart. It was published
# off one stream anyway, doubted on the strength of a 4000-game row that is
# NOISIER and not a second opinion, and then settled by re-drawing it on
# seed 77. So both rows have to stay findable in their own files, or the
# claim is back to resting on one stream and nobody can see that it does.
_pay = [_f for _f in ("simulation/batpay.py", "simulation/batpay.txt",
                      "simulation/batpay.seed77.txt")
        if not os.path.exists(os.path.join(ROOT, _f.replace("/", os.sep)))]
_pbad = list("%s is missing" % _f for _f in _pay)
if not _pay:
    _p20, _p77 = text("simulation/batpay.txt"), text("simulation/batpay.seed77.txt")
    # The two cost rows the comment prints, each against the stream that
    # produced it. IT HAS TO BE THE TABLE ROW AND NOT THE FILE: batpay.py's
    # docstring quotes the seed-20 row, and that docstring heads BOTH output
    # files, so a plain substring test passes on the PROSE in the wrong file
    # and checks nothing. Crossed over, the test below fails both ways.
    # NOT anchored at the end: the row carries spread, |off| and shape
    # after the four costs, which is what broke the first attempt here.
    _prow = r"^\s+Wake-Up 4 -> 3\s+one-off\s+%s\s"
    for _row, _src, _name in ((("-2.1", "-2.9", "-2.7", "-4.5"), _p20,
                               "batpay.txt"),
                              (("-1.5", "-3.0", "-3.2", "-4.9"), _p77,
                               "batpay.seed77.txt")):
        _pat = _prow % r"\s+".join(re.escape(_v) for _v in _row)
        if not re.search(_pat, _src, re.M):
            _pbad.append("%s does not measure the incumbent at %s"
                         % (_name, " / ".join(_row)))
    if "seed 77" not in _p77:
        _pbad.append("batpay.seed77.txt is not the second stream")
    for _src, _name in ((_p20, "batpay.txt"), (_p77, "batpay.seed77.txt")):
        if "20000 games a cell" not in _src:
            _pbad.append("%s is not the published sample" % _name)
    if "--seed" not in text("simulation/batpay.py"):
        _pbad.append("batpay.py can no longer re-draw on a second stream")
check("the payment's tilt still has two streams behind it, each in its own "
      "file", not _pbad, "; ".join(_pbad))

# ---- AND THE HERO IS HELD TO WHAT THE SET ACTUALLY SHIPS, which is the
# reason a better-measured payment was refused on 2026-12-02. batpay.py
# found one - Wake-Up 3 plus all eight Specimens - that beats the incumbent
# on level AND shape on two streams, and it was turned down because the
# incumbent already puts the hero at the same |off| as NAP and AoS: the
# remaining gap to peg.HOUSE is the SET's gap, not the hero's, and closing
# it would have cost a printed Protocol clause and the Specimen pool's
# existence as a per-rung dial.
#   SO THE CLAIM TO DEFEND IS COMPARATIVE, NOT ABSOLUTE. "The hero is 2.1
# off" rots the moment anything is re-pegged; "the hero is no further off
# than the families that shipped" survives a re-peg, because every term
# moves together. This check is the second one, computed from peg.py's
# LADDERS and bathero.py's own mean - never from the figures in the comment,
# which is what it is checking.
# peg.py derives HOUSE rather than typing it, so take the target the same
# way the file itself does: the pegged family's own ladder.
_pegfam = _pegt.get("PEG_FAMILY")
_phouse = (_pegt["LADDERS"].get(_pegfam) or (None,))[0]
_fam_off = {}
for _fam, (_figs, _r, _h) in sorted(_pegt["LADDERS"].items()):
    _fam_off[_fam] = sum(abs(_figs[_i] - _phouse[_i])
                         for _i in range(4)) / 4.0
_hero_mean = (py_tables("simulation/bathero.py") or {}).get("PLACED_MEAN")
_fbad = []
if _phouse is None or len(_phouse) != 4:
    _fbad.append("peg.py no longer publishes a ladder for PEG_FAMILY %r"
                 % _pegfam)
elif _hero_mean is None or len(_hero_mean) != 4:
    _fbad.append("bathero.py no longer publishes PLACED_MEAN")
elif len(_fam_off) < 2:
    _fbad.append("peg.py publishes fewer than two ladders to compare against")
else:
    _hoff = sum(abs(_hero_mean[_i] - _phouse[_i]) for _i in range(4)) / 4.0
    # The bar is the WORST shipped family, not the best: the hero only has
    # to be in company, and 0.05 of slack is one printed decimal.
    _bar = max(_v for _k, _v in _fam_off.items() if _k != _pegfam)
    if _hoff > _bar + 0.05:
        _fbad.append("the hero is %.1f off peg.HOUSE, worse than every "
                     "shipped family (%s) - either re-run batpay.py or say "
                     "in batrev why the hero may sit further out"
                     % (_hoff, ", ".join("%s %.1f" % _i
                                         for _i in sorted(_fam_off.items()))))
    # AND THE COMMENT HAS TO AGREE WITH THE ARITHMETIC. batrev prints the
    # whole comparison as the reason; a stale row there is a decision
    # resting on a figure nothing produces any more.
    _fclaim = dict((_m[0].strip(), float(_m[1])) for _m in re.findall(
        r"^#\s+(shipped \w+|hero, as it ships)\s+\|off\|\s+([\d.]+)",
        _brev_src, re.M))
    for _k, _v in sorted(_fclaim.items()):
        _real = (_hoff if _k.startswith("hero")
                 else _fam_off.get(_k.split()[-1]))
        if _real is None:
            _fbad.append("batrev names %r, which peg.py does not publish" % _k)
        elif abs(_real - _v) > 0.05:
            _fbad.append("batrev says %s is %.1f off, the tables say %.1f"
                         % (_k, _v, _real))
    for _k in ("shipped NAP", "shipped AoS", "hero, as it ships"):
        if _k not in _fclaim:
            _fbad.append("batrev stopped printing %r in the refusal" % _k)
check("the hero's ladder is no further off the peg than the families that "
      "shipped", not _fbad, "; ".join(_fbad))


# AND THE DOT RULE NAMES THE RIGHT CLASSES, derived from the cards rather
# than from either sentence. Every check on this rule was about the NUMBER
# of dots - two for Specialized, one for the rest - and none about WHICH
# CLASSES carry one, so when Volatile was added on 2026-11-25 the book
# picked it up and the mod's notebook did not: it taught "Routine and
# Unstable carry one required-color dot" for two days short of a fortnight,
# a rule rules/aos.html does not print. Found 2026-11-27 while the mix was
# being stepped in the same passage. The one-dot classes are computed from
# PROGRAM_REQS, so this cannot be satisfied by a list somebody retyped.
_onedot = [_d for _d in sa["DECKS"]
           if max(sum(1 for _c in _card if _c)
                  for _card in sa["PROGRAM_REQS"][_d]) == 1]
_dotwant = ", ".join(_onedot[:-1]) + " and " + _onedot[-1]
_dotbad = []
if (_dotwant + " carry one required-color dot"
        not in _mod.replace(chr(92) + 'n"\n         "', " ")):
    _dotbad.append("the mod notebook")
if _dotwant + " Programs carry one required-color dot" not in _plain(
        "rules/aos.html"):
    _dotbad.append("rules/aos.html")
check("the one-dot Program classes are named wherever the dot rule is "
      "taught",
      not _dotbad,
      "%s does not say %r" % (" and ".join(_dotbad), _dotwant))


# EVERY BOOK'S COLOUR BARS ARE ITS OWN FAMILY'S CARD COLOUR. gen.ACCENT
# is the one palette the cards print - header bands, pills, the big
# numbers - and each rulebook repeats its own family's entry in a :root
# rule, because HTML cannot import a Python dict. The copy is
# unavoidable; the drift is not. NAP's colour moved on 2026-12-09, from
# the brighter #6b3f8c to the deeper purple the Council Tests print, and
# a book is the easiest place for that to be forgotten: nothing renders
# the cards and the book in one pass, so the two can disagree for weeks
# and each look right on its own.
#
# READ OUT OF THE DICT, not retyped here. Four hexes written into this
# file would be a fifth copy of the very thing being checked - and the
# count is asserted too, so a family dropped out of the palette fails
# here instead of quietly going unchecked.
_acc_src = re.search(r"ACCENT = \{(.*?)\}", text("generator/gen.py"), re.S)
_acc = dict(re.findall(r"'([A-Za-z]+)': '(#[0-9a-fA-F]{6})'",
                       _acc_src.group(1) if _acc_src else ""))
_acc_bad = []
for _b, _fam in sorted({"bat": "BAT", "nap": "NAP",
                        "aos": "AoS", "nrj": "NRJ"}.items()):
    _m = re.search(r"--accent:\s*(#[0-9a-fA-F]{6})",
                   text("rules/%s.html" % _b))
    if not _m or _m.group(1).lower() != _acc.get(_fam, "").lower():
        _acc_bad.append("%s.html says %s, gen.ACCENT[%r] is %s"
                        % (_b, _m.group(1) if _m else "nothing", _fam,
                           _acc.get(_fam, "nothing")))
check("each rulebook's colour bars are its own family's card colour",
      len(_acc) == 5 and not _acc_bad,
      "; ".join(_acc_bad) or "gen.ACCENT read as %r" % (_acc,))

# AND SO ARE THE MOD'S BUTTONS AND ITS BOXES. The panel's four setup
# buttons are the first thing anyone reads at this table - a row of
# four colours before a single card is out - and the box each game
# comes out of is the second. Both are the family's card colour, as an
# RGB triple at two decimals, so a button is never a colour the cards
# it deals are not.
#
# THE IMPOSTER BUTTON IS THE ONE EXCEPTION, AND IT IS NAMED HERE
# rather than left out: it takes NRJ's blue and not the purple its own
# Exhibits print, because the scenario is the NRJ campaign's finale -
# and since NAP took that same purple on 2026-12-09, a purple Imposter
# button sat beside a purple NAP button reading as one game.
#
# TWO DECIMALS IS THE WHOLE CONVERSION, and it is done here rather
# than written down: TTS wants 0-1 floats and the palette is hex, so
# the check is ACCENT itself divided by 255 - not a second list of
# triples that would need keeping in step with the first.
def _rgb2(h):
    return tuple(round(int(h[i:i + 2], 16) / 255.0, 2) for i in (1, 3, 5))


_mod_cols = [
    (r"btn\('Set up BAT', 'btnBAT'.*?\{([\d., ]+)\}", "BAT", "the BAT button"),
    (r"btn\('Set up NAP', 'btnNAP'.*?\{([\d., ]+)\}", "NAP", "the NAP button"),
    (r"btn\('Set up AoS', 'btnAoS'.*?\{([\d., ]+)\}", "AoS", "the AoS button"),
    (r"btn\('Imposter', 'btnIMP'.*?\{([\d., ]+)\}", "NRJ",
     "the Imposter button (NRJ's blue, deliberately)"),
    (r"NAP = \{'Start the Final Exam'.*?\{([\d., ]+)\}", "NAP",
     "the Final Exam button"),
    (r"BAT = \{'Start the Tyrant Battle'.*?\{([\d., ]+)\}", "BAT",
     "the Tyrant Battle button"),
    (r"AoS = \{'Start the Finale'.*?\{([\d., ]+)\}", "AoS",
     "the AoS Finale button"),
]
_col_bad = []
for _pat, _fam, _what in _mod_cols:
    _m = re.search(_pat, _lua)
    _got = (tuple(float(_v) for _v in _m.group(1).split(",")) if _m else None)
    if _got != _rgb2(_acc.get(_fam, "#000000")):
        _col_bad.append("%s is %s, %s is %s"
                        % (_what, _got, _fam, _rgb2(_acc.get(_fam, "#000000"))))
# ...and the four boxes on the rail, out of decks.py. IMP is in that
# table too and is checked against its own entry, which is NAP's hex
# since 2026-12-09 - the same numbers, for the reason gen.py gives.
_gc = re.search(r"GAME_COLOR = \{(.*?)\}", text("tts/decks.py"), re.S)
_box_cols = dict(
    (_k, tuple(float(_x) for _x in _v.split(",")))
    for _k, _v in re.findall(r"'(\w+)': \(([\d., ]+)\)",
                             _gc.group(1) if _gc else ""))
for _fam in sorted(_acc):
    if _box_cols.get(_fam) != _rgb2(_acc[_fam]):
        _col_bad.append("GAME_COLOR[%r] is %s, not %s"
                        % (_fam, _box_cols.get(_fam), _rgb2(_acc[_fam])))
check("every button and box in the mod is its game's card colour",
      len(_box_cols) == 5 and not _col_bad,
      "; ".join(_col_bad) or "GAME_COLOR read as %r" % (_box_cols,))

# WHICH BACK A DECK PRINTS HAS THREE OWNERS, and nothing held them
# together until 2026-12-09. The build script renders the sheet and
# names the back the PnP interleaves; tts/decks.py tells TTS which
# image to put on the back of every card in that deck; CARD_MANIFEST
# is where a human looks it up. Two were wrong that day and each had
# been wrong for as long as the deck existed:
#
#   * the five ELEMENT MATS came out of the box with a back that reads
#     LIMITATION. decks.py named the Limitation deck's back while
#     build_aos.py had been rendering CardBack_AoS_ElementMat for them
#     all along - a file the mod never asked for, and the manifest
#     said the mats had no back at all.
#   * the six UNAUTHORIZED MODIFICATIONS printed an NRJ back. They are
#     shuffled into BAT's Splice deck - "Remove 6 ordinary Splices...
#     and shuffle the 6 Unauthorized Modifications in to replace them"
#     - so the PRINTED cards told the table which six they were from
#     the back. decks.py and the manifest both said the Splice back;
#     the generator and the catalog were the two that disagreed, and
#     the generator is the one that prints.
#
# THE SECOND IS WHY THIS COMPARES THE PRINT AND NOT ONLY THE TABLE: an
# agreement between the mod and the manifest is worth nothing if the
# sheet that goes to the printer was rendered against neither.
#
# DUPLEX DECKS ARE NOT IN IT. A two-sided deck has no shared back -
# decks.py says 'unique' and the manifest names the sheet's own back
# image - so there is nothing for three files to disagree about. Nor
# is NAP_SlotsFINF: it was one sheet under two TTS decks with two
# different backs until 2026-12-10, and is now one deck over the first
# three of its six cells. The check above it covers what is left.
_gen_back = {}
for _bf in ("build_bat", "build_nap", "build_aos", "build_nrj"):
    for _m in re.finditer(r"render_deck\('(\w+)',[^)]*?back='([^']+)'",
                          text("generator/%s.py" % _bf), re.S):
        _gen_back.setdefault(_m.group(1), _m.group(2))
_mod_back = {}
for _m in re.finditer(r"key='(\w+)'[^)]*?back='([^']+)'",
                      text("tts/decks.py"), re.S):
    _mod_back.setdefault(_m.group(1), []).append(_m.group(2))
_mn = text("CARD_MANIFEST.txt")
_mn = _mn[_mn.index("DECK SHEETS AND BACKS"):_mn.index("CARD BACKS")]
_man_back = dict(re.findall(
    r"^  (\w+)\s+\d+x\d+\s+(?:portrait|landscape)\s+(\S+)", _mn, re.M))
_back_bad, _back_seen = [], 0
for _k in sorted(_gen_back):
    _g, _d, _mb = _gen_back[_k], _mod_back.get(_k), _man_back.get(_k)
    if _d == ["unique"] or (_mb or "").endswith(".png"):
        continue
    if _d is None or _mb is None:
        continue
    _back_seen += 1
    if _d != [_g] or _mb != _g:
        _back_bad.append("%s: generator %s, mod %s, manifest %s"
                         % (_k, _g, _d and _d[0], _mb))
# BAT'S FOUR CATEGORY COLOURS ARE TYPED THREE TIMES, and unlike a
# family colour they have no single owner to derive from: build_bat.py
# prints the graft pills, build_nrj.py prints the Unauthorized
# Modifications that are shuffled in among them - so the two decks must
# agree or the intruders are visible face-up as well as face-down - and
# CARD_MANIFEST records the quartet. Neither script can import the
# other, because a build script BUILDS at import.
#
# NOTHING HELD THEM TOGETHER until 2026-12-09, which is the same gap
# that let the Element mats and the Modifications wear the wrong backs
# for as long as they existed. Power is #8a3d2e, the brownish rust AoS
# left that day; the collision was a coincidence and the two were never
# the same number twice over, so the rust stays here and this says so.
_cats = {}
for _cf in ("generator/build_bat.py", "generator/build_nrj.py"):
    _cm = re.search(r"^CAT = \{([^}]*)\}", text(_cf), re.M)
    _cats[_cf] = (dict(re.findall(r"'(\w+)': '(#[0-9a-f]{6})'", _cm.group(1)))
                  if _cm else {})
_cmn = re.search(r"\(Power #[0-9a-f]{6}[^)]*\)", text("CARD_MANIFEST.txt"))
_cats["CARD_MANIFEST.txt"] = (dict(re.findall(r"(\w+) (#[0-9a-f]{6})",
                                              _cmn.group(0))) if _cmn else {})
_cat_bad = [("%s: %s" % (_k, sorted(_v.items()) or "no quartet found"))
            for _k, _v in sorted(_cats.items())
            if _v != _cats["generator/build_bat.py"] or len(_v) != 4]
check("BAT's four category colours are the same in both build scripts "
      "and the manifest", not _cat_bad, "; ".join(_cat_bad))

check("a deck's back is the same in the generator, the mod and the "
      "manifest",
      _back_seen >= 20 and not _back_bad,
      "; ".join(_back_bad) or "only %d decks compared" % _back_seen)


print()
if SKIPPED:
    print("%d check(s) COULD NOT RUN here:" % len(SKIPPED))
    for s in SKIPPED:
        print("   ~", s)
    print()
print("%d check(s) failed" % len(FAILS))
for f in FAILS:
    print("   -", f)

sys.exit(len(FAILS))
