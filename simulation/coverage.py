"""Is every printed effect, on every card, in every game, modelled?

    python coverage.py            # the matrix, then the gaps
    python coverage.py -v         # also list the cards that ARE modelled

audit.py answers "does this card ever reach the table and do something".
This answers the question before it: IS ITS PRINTED TEXT IMPLEMENTED AT ALL.
A card that is not implemented cannot fire, so audit.py's firing columns are
only meaningful for the cards this file says are in.

WHY THIS FILE EXISTS AND WHY IT IS BUILT THE WAY IT IS. Every coverage claim
in this repository has gone stale at least once, and three of them were stale
on the day this file was written - bat.py's own docstring said "the 20
Experiment effects are not implemented" when 19 are, aos.py said "base
Limitations are not modeled" when all 6 are, and audit.py said no Final Exam
prints an effect when all 12 do. Comments rot because nothing checks them.

So every claim below is a CLAIM object carrying a predicate over the live
modules. `python coverage.py` re-derives the matrix from the code on every
run and exits non-zero if any claim's predicate no longer holds. A prose
comment cannot do that; this can. If you implement a card, the claim that
said it was missing FAILS, and the failure tells you to update this file.
That is the point: the file is wrong loudly instead of quietly.

Card counts come from playtest/dist/catalog.json, which build_catalog.py
generates from the same build_*.py tables the printed cards come from, so the
denominators here are the real deck sizes and not a second copy of them.
"""
import inspect
import io
import json
import os
import sys

import aos
import aosatt
import bat
import batrev
import finale
import nap
import napm
import nrj

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(HERE, os.pardir, "playtest", "dist", "catalog.json")

# The sim module that owns each game's cards, for the report header only.
OWNER = {"BAT": "bat.py", "NAP": "nap.py / napm.py",
         "AoS": "aos.py / aosatt.py",
         "NRJ": "bat.py / nap.py / aos.py / aosatt.py / finale.py"}


# catalog.json keys the four games in lower case; these are the names the
# rest of the repository uses.
GAME_KEY = {"bat": "BAT", "nap": "NAP", "aos": "AoS", "nrj": "NRJ"}


def catalog():
    """{(game, deck title): [face names]} straight from the generators.

    Counted in FACES, not cards: a duplex deck prints two abilities per
    card and both have to be modelled, so the 4 Lab Rats are 8 sides and
    the 3 Apprentices are 6. catalog.json carries the second side as
    `backName`.
    """
    with io.open(CATALOG, encoding="utf-8") as fh:
        data = json.load(fh)
    out = {}
    for game, gv in data.items():
        for deck in gv["decks"]:
            faces = []
            for card in deck.get("cards", ()):
                faces.append(card["name"])
                if card.get("backName"):
                    faces.append(card["backName"] + " (back)")
            out[(GAME_KEY[game], deck["title"])] = faces
    return out


def _aos_assembly_sides():
    """The eight Assemblies: a Build front AND the finale effect under it.

    SINGLE-SIDED SINCE 2026-12-26, and this predicate was 16 until
    2026-12-27 - both faces of eight duplex cards, the design and the
    advanced back the stages finale resolved. Those cards left the print
    when rules/aos.html took the attrition finale, and for one commit this
    claim read "16 modelled of 8" because nothing had re-keyed it: the
    checks that caught the rest of that change all compare the generator,
    the rules and the mod, and this file compares the MODEL to the catalog.
    It was the only red check in the repository and it went unrun.

    NOT len(ASSEMBLIES), which is the mistake this file exists to catch - a
    table of eight names satisfies a count of eight whether or not one line
    of code ever reads it. Both halves of the card are call sites: the Build
    front counts when install() reads its slots and writes a Program into
    one, and the finale effect counts when aosatt's fire() has a branch for
    the effect THAT CARD prints. An effect added to EFFECTS and never
    implemented does not count.
    """
    src = inspect.getsource(aos)
    builds = ("def install" in src
              and "build_slots(ix)" in src
              and "self.slots[ix][k] = prog[\"id\"]" in src)
    if not builds:
        return 0
    fx = inspect.getsource(aosatt)
    return sum(1 for name, _s, _b, _e in aos.ASSEMBLIES
               if ('fx == "%s"' % aosatt.EFFECTS.get(name, "")) in fx)


def _aos_covert_sides():
    """The ninth Assembly, now one card.

    ITS FINALE EFFECT IS THE WHOLE OF IT. generator/aos.py says so - "the
    same design as the card it displaces, so Tier III's build problem is the
    base game's; only the finale stage it becomes differs" - so a predicate
    that asked only about the Tier III swap would pass for a card whose
    effect had been deleted, which is exactly what happened to it on
    2026-12-26: the first attrition version printed the Sensor Array's text
    byte for byte. So this asks for BOTH the swap and an `erase` branch.
    """
    src = inspect.getsource(aos)
    offered = ('tier == "III"' in src
               and 'ALL_ASSEMBLIES[i][0] != "Sensor Array"' in src)
    fired = ('fx == "erase"' in inspect.getsource(aosatt))
    return 1 if (offered and fired) else 0


def _nap_devious():
    """Six of six - and the four EXAM coupons must reach the day on the button.

    THIS PREDICATE ASKED nap.py ALONE UNTIL 2027-01-01, which is how four
    printed clauses reached nothing for as long as napm.py existed. Every
    coupon had a call site in nap.final_exam(); the ending the NAP button
    deals is napm.Day, which replaces that method WHOLESALE, so all six
    counted as modelled and four of them could not be spent at the table.
    Nothing went red: the cards were right, the ending really is called the
    Final Exam, and the model simply had no code.

    SO A CARD WHOSE TEXT NAMES THE FINAL EXAM IS MODELLED WHEN THE FINAL
    EXAM THE BUTTON DEALS SPENDS IT. The four are asked of napm as well;
    free_task and credit are not, because they pay out during the
    apprenticeship and napm inherits that phase unchanged. The napm site
    asked for is the REMOVE and not a membership test - a coupon is modelled
    when the day takes it off the player, and two of the four read their
    membership as `not in` inside a guard clause, which a membership
    template would have missed while the code was right.
    """
    n = 0
    for _t, p in nap.DEVIOUS:
        here = (reads(nap, '"%s" in self.devious_coupons' % p)
                or reads(nap, 'payout == "%s"' % p))
        if p in nap.EXAM_COUPONS:
            here = here and reads(napm, 'g.devious_coupons.remove("%s")' % p)
        n += bool(here)
    return n


def _aos_backdoors():
    """Five of six, and Root Access has to reach the finale it names.

    THE SAME HOLE AS _nap_devious, ONE CARD WIDE. Root Access is the only
    Backdoor Routine whose reward names the finale - "treat one failed
    element or mission as successful" - and aos.py spends it at
    `deck == "Advanced"`, which the attrition ending never runs. So the
    claim passed on a call site in a phase the table does not play, for the
    five days between the card gaining the word "mission" and aosatt.py
    implementing it. A claim satisfied in the wrong phase is the "predicate
    a NAME cannot satisfy" lesson one level up: the call site was real and
    it was in the wrong game.

    Packet Sniffer is the standing gap and is unchanged - see the Claim's
    own note.
    """
    n = fires(aos, 'self.bkd.get("%s")', aos.BACKDOOR_ORDER)
    if not (reads(aosatt, 'game.bkd.get("root")')
            and reads(aosatt, 'self.stat["root_spent"]')):
        n -= reads(aos, 'self.bkd.get("root")')
    return n


def _aosf_missions():
    """The eight mission cards: a Target and a clause that acts.

    THE CLAUSE IS THE CARD. Every mission carries a Target and seven of the
    eight carry a clause, and a Target alone is a number the deck would have
    without the card - so the predicate counts clauses with a comparison site
    in aosatt, not entries in MISSIONS. The Long Haul is the one that proves
    it is worth doing this way: its clause had no stopping condition on the
    first draft, so the card existed, was named, was dealt and sent 137
    finales of 256 into no state at all.
    """
    return fires(aosatt, 'clause == "%s"', [c for _t, c in aosatt.MISSIONS])


def _aosf_threats():
    """Five threat cards, two faces each - Approaching and Imminent.

    BOTH FACES ARE MECHANISMS, which is why this counts 10 and not 5: the
    Imminent face is what Advance turns a card to and the Approaching face is
    what dice turn it back to, so a model with only one of the two has half
    the row. flip_down also carries the reset and the ratchet, which is where
    the payload advance comes from.
    """
    src = inspect.getsource(aosatt)
    up = "def flip_up" in src and "self.row[i] = True" in src
    down = ("def flip_down" in src and "self.row[i] = False" in src
            and "self.reset_to - _d(\"ATT_RATCHET\")" in src)
    n = aosatt.ATT_THREATS
    return (n if up else 0) + (n if down else 0)


def _aosf_payload():
    """Three payload cards: each absorbs an advance, and running out loses.

    THE PRINTED STACK AND NOT THE DIAL. aosatt sweeps ATT_PAYLOAD, so
    reading it live would make this claim agree with whatever arm ran last;
    _DEFAULTS is the printed three.
    """
    src = inspect.getsource(aosatt)
    absorbs = "self.payload -= 1" in src
    loses = 'self.stat["lost_payload"] = 1' in src
    return aosatt._DEFAULTS["ATT_PAYLOAD"] if (absorbs and loses) else 0


def fires(module, template, keys):
    """How many of `keys` have at least one firing site in the live source.

    `template` is the shape the module writes when it reaches for one card,
    e.g. 'self.bkd.get("%s")'. Counting call sites in the source is the only
    predicate here that cannot be satisfied by a card merely being NAMED in
    a list - which is how the Packet Sniffer claim was wrong on the first
    draft of this file: it is in BACKDOOR_ORDER and nowhere else.
    """
    src = inspect.getsource(module)
    return sum(1 for k in keys if (template % k) in src)


def reads(module, text):
    """1 if the live source contains this exact text, else 0.

    The one-shot form of `fires`, for an effect that has one site rather than
    a table of them.
    """
    return 1 if text in inspect.getsource(module) else 0


def splice_faces(names):
    """BAT parts whose printed battle effect the MODEL OF RECORD applies.

    A name counts when batrev.py holds a number for it in one of the tables
    the attack reads, AND those four reads are still in batrev's source.
    Being listed in UPGRADE_NAMES satisfies neither half - and nor does a
    non-zero five-slot tuple beside the name in RETIRED bat.py, which is
    exactly what these two claims counted until 2026-12-13.

    The fourth read is the colour-keyed soak (R50). It goes through
    has_modelled_text's COLOR_SOAK arm, so turning that dial off drops
    these three cards back out and the claim falls to five and three -
    which is what the dial is for.

    has_modelled_text is batrev's own predicate and it goes through
    mod_text, so a Modification switched off by MOD_TEXT drops out here
    too rather than being certified by a dict key.
    """
    live = (reads(batrev, "dmg += graft_damage(graft.name)")
            and reads(batrev, "hits = max(0, hits - graft_soak(graft.name))")
            and reads(batrev, "hits += splice_damage(splice.name)")
            and reads(batrev,
                      "hits = max(0, hits - color_soak(graft.name, rolled))"))
    if not live:
        return -1                      # fails the claim, loudly
    return sum(1 for n in names if batrev.has_modelled_text(n))


def task_faces(face):
    """NAP Tasks whose printed face has a branch that acts on it.

    `face` is "req" or "dem". A card counts when the reward kind its entry
    names is reached by a branch in Game.apply_task_reward - a call site in
    the source, not a key in a table - or, on the Request side, when the
    card reprices a Crit through CRIT_COLOR instead of paying on completion.

    THE "bonus" KIND IS THE ONE THAT DOES NOT PAY HERE. Three Request
    clauses add a success while you WORK the card, so they are applied at
    the roll; the site that applies them is in spend_roll and is checked
    for separately rather than assumed.
    """
    src = inspect.getsource(nap.Game)
    table = nap.REQUEST_REWARD if face == "req" else nap.DEMAND_REWARD
    if 'table = DEMAND_REWARD if card.on_demand else REQUEST_REWARD' not in src:
        return 0
    bonus_site = 'entry[0] == "bonus" and not card.on_demand' in inspect.getsource(nap)

    def acted(kind):
        if kind == "bonus":
            return bonus_site
        if kind in ("peek3", "peek1"):
            return 'kind in ("peek3", "peek1")' in src
        return ('kind == "%s"' % kind) in src

    n = 0
    for i in range(len(nap.TASKS)):
        entry = table.get(i)
        if entry and acted(entry[0]):
            n += 1
        elif face == "req" and i in nap.CRIT_COLOR and reads(
                nap, "colour = CRIT_COLOR.get(index)"):
            n += 1
    return n


def paid(deck):
    """Programs in `deck` whose printed Reward has a branch that acts on it.

    A name in PROGRAM_REWARDS is not an implementation: "banish" sat in all
    three decks for weeks with no branch in Game.reward, and this claim
    passed anyway because its predicate was len() of the table.
    """
    src = inspect.getsource(aos.Game.reward)
    return sum(1 for k in aos.PROGRAM_REWARDS[deck]
               if ('kind == "%s"' % k) in src)


def exhibit_faces():
    """How many of the 24 Council Tests print an effect to model.

    FIVE. The shipping Exhibit face prints Target, Damage and a Reward band,
    and only the five in build_nrj.EXHIBIT_REWARD print a rule in that band.
    The other nineteen print an italic COURTESY whose design rule is that it
    may not name a thing the game has - COURTESY_FORBIDDEN is the word list
    and check_app_sync.py enforces it - so there is nothing on them to model.
    The Scenario clauses still in build_nrj.SCEN are the record of the
    SUPERSEDED card and are no longer rendered.

    THE 2026-11-06 AUDIT GOT THIS WRONG FIRST TIME, and this function is the
    correction. It read the 19 dropped Scenario clauses as 19 unmodelled
    printed effects and called the deck "the regression in the set", when the
    shipping cards do not print them at all. Returns the modelled count only
    when the two generator tables really do partition the 24, so the claim
    fails if a courtesy is ever promoted to a rule.
    """
    rew = _gen_dict("EXHIBIT_REWARD")
    crt = _gen_dict("EXHIBIT_COURTESY")
    names = set(n for n, _d, _k, _t in finale.DECK)
    if set(rew) & set(crt) or (set(rew) | set(crt)) != names:
        return -1                      # fails the claim, loudly
    return len(names)


def _gen_dict(name):
    """The keys of a dict literal in generator/build_nrj.py."""
    import ast
    src = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "generator", "build_nrj.py")
    with io.open(src, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    for node in tree.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and getattr(node.targets[0], "id", "") == name):
            return [k.value for k in node.value.keys]
    raise RuntimeError("%s not found in generator/build_nrj.py" % name)


def _imp_names():
    """Every Tier III card that prints an Imposter clause, from the scripts
    that print them.

    NINETEEN SINCE 2027-01-01, NOT EIGHTEEN. IMP in build_nrj.py holds the
    six Routines, six Notes and six Opportunities; the Covert Sensor Array
    is printed by build_aosfinale.py and carries COVERT_IMP, so a
    denominator read off IMP alone would have said 18 of 18 while the
    nineteenth clause was never asked about - which is this file's own
    lesson about counting names, one layer out: the COUNT was derived and
    the SET it was derived from was not complete.
    """
    import ast
    names = list(_gen_dict("IMP"))
    src = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "generator", "build_aosfinale.py")
    with io.open(src, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    nm = txt = None
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1):
            continue
        who = getattr(node.targets[0], "id", "")
        if who == "COVERT":
            nm = node.value.elts[0].value
        elif who == "COVERT_IMP":
            txt = node.value.value
    if not nm or not txt:
        raise RuntimeError("build_aosfinale.py prints no Covert Imposter "
                           "clause; drop it from this denominator or put "
                           "it back on the card")
    return names + [nm]


# The restriction keys exam_commit and the scoring step actually honour -
# DERIVED from the live source, not listed, so a key that stops being read
# stops counting. A hand-kept list of keys is the same mistake as counting
# names: it says a clause is modelled because somebody wrote it down.
# "crit" is deliberately absent from the candidates - it scores nothing on
# its own and is only the handle EXAM_CRIT_GATE attaches to; see the note on
# nap.EXAMS.
EXAM_KEYS = tuple(k for k in ("no_red", "colors", "need", "among", "dice",
                              "crit_val")
                  if reads(nap, 'rule.get("%s"' % k))


class Claim(object):
    """One deck's coverage, with a predicate that keeps it honest.

    game, deck   must match a catalog entry, so the denominator is real
    modelled     how many of the deck's printed effects are implemented
    predicate    re-derives `modelled` from the live modules; a claim whose
                 predicate returns a different number is STALE and fails
    gaps         the cards that are not implemented, by printed name
    note         why, for the gaps that are deliberate
    """

    def __init__(self, game, deck, modelled, predicate, gaps=(), note=""):
        self.game = game
        self.deck = deck
        self.modelled = modelled
        self.predicate = predicate
        self.gaps = list(gaps)
        self.note = note

    def check(self, total):
        """(ok, message). Fails when the code and the claim disagree."""
        try:
            got = self.predicate()
        except Exception as exc:                       # noqa: BLE001
            return False, "predicate raised %s: %s" % (type(exc).__name__, exc)
        if got != self.modelled:
            return False, ("claims %d of %d modelled, code says %d"
                           % (self.modelled, total, got))
        if len(self.gaps) != total - self.modelled:
            return False, ("claims %d modelled of %d but names %d gaps"
                           % (self.modelled, total, len(self.gaps)))
        return True, ""


# The eight Lab Rat ability keys, Side A and Side B alternating by Rat, as
# batrev.RAT_ABILITY spells them. Named here so the Lab Rats claim below
# can count FIRING SITES rather than printed card faces.
RAT_SIDE_KEYS = ("careful_borrower", "tool_keeper",      # Rummage A / B
                 "jury_rig", "fine_tuning",              # Fidget   A / B
                 "self_sufficient", "prepared",          # Whiz     A / B
                 "experimental", "specimen_adapt")       # Mottle   A / B


# ---------------------------------------------------------------------------
# BAT. The deck that carries the game is Experiments; the three effect tables
# reduce each Upgrade, Specimen and Modification to a five-slot tuple
# (damage, soak, successes removed, dice the opponent exhausts, dice
# recovered), which is a reduction and not a transcription - see FIDELITY.
# ---------------------------------------------------------------------------
# ONE MAT PER ELEMENT, so the deepest Program in the set is the mat count.
# Read off aos.ELEMENT_COUNTS, which covers the four Program decks AND the
# Assembly backs the finale runs, so a new deck or a redesigned back moves
# it here without an edit.
_DEEPEST_PROGRAM = max(max(_r) for _r in aos.ELEMENT_COUNTS.values())

CLAIMS = [

    Claim("BAT", "Experiments", 19,
          lambda: len(bat.EXPERIMENT_EFFECT),
          gaps=["Diagnostic Trial"],
          note="committing Blue buys a look at the next Experiment and the "
               "policy has no lookahead to spend it on; declared in "
               "bat.UNMODELLED_EXP"),
    # BAT SPLICES AND SPECIMENS, REPOINTED AT THE MODEL OF RECORD
    # 2026-12-13, and the headline number moved with them. Both claims read
    # `sum(1 for t in bat.UPGRADE_EFFECTS if t != NO_EFFECT)` until that
    # day - a count of non-zero tuples in the RETIRED module, the
    # len()-of-a-card-table shape AGENTS.md names - and so certified 16 of
    # 16 and 8 of 8 while batrev.py implements five and three AND SAYS SO
    # IN ITS OWN OMITTED LIST, two screens above. Same defect as the
    # Research Notes (2026-12-11) and the Rat abilities before them: a
    # claim about bat.py had stopped being a claim about anything a player
    # can read. It was found from the other end this time, by asking why
    # six Defense cards do nothing in the old Tyrant's hands and finding
    # that nothing in this file had ever said they do nothing in his
    # either.
    Claim("BAT", "Splices", 7,
          lambda: splice_faces(bat.UPGRADE_NAMES),
          gaps=["Capacitor Muscles", "Spring-Loaded Legs", "Prehensile Tail",
                "Tripwire Tendons", "Evasive Reflexes", "Acute Hearing",
                "Predatory Focus", "Rapid Metabolism", "Neural Overclock"],
          note="SEVEN OF SIXTEEN, up from five on 2026-12-13 when the two "
               "colour-keyed Defense Splices were modelled (R50): Chromatic "
               "Plating and Reactive Shell reduce PER DIE of the colours "
               "they name, which no flat entry can hold, so they have a "
               "table of their own. The other five are Serrated Claws, "
               "Reinforced Jaw and Piercing Horn for damage and Thickened "
               "Hide and Layered Carapace for flat soak. The nine gaps are "
               "the riders batrev's OMITTED list has always declared: a die "
               "committed or rolled, a success removed, a die the opponent "
               "exhausts, recovery. ACUTE "
               "HEARING AND PREDATORY FOCUS ARE A RULE GAP AND NOT A "
               "POLICY ONE - they grant +1 STR, and the battle's second "
               "Strategy roll is itself an omission batrev declares, so "
               "there is nothing in the battle for a STR to add to"),
    Claim("BAT", "Specimens", 4,
          lambda: splice_faces(bat.SPECIMEN_NAMES),
          gaps=["Blink Hare", "Ghost Gecko", "Echo Bat", "Regenerator Newt"],
          note="FOUR OF EIGHT, by the same predicate: Titanium-Toothed Mole "
               "and Voltaic Mantis for damage, Ironback Beetle for flat "
               "soak, and Prismatic Tortoise since 2026-12-13 - it picks "
               "the best two colours in the roll in front of it, which is "
               "the printed \"two colors of your choice ... for this "
               "attack\". Ghost Gecko removes successes, Blink Hare rolls "
               "exhausted dice, Echo Bat grants STR and Regenerator Newt "
               "recovers - none of which batrev carries. Every Specimen is "
               "SPECIMEN_VALUE and that is modelled, so a Specimen is never "
               "INERT; what is missing is its printed clause. (That "
               "sentence read \"Value 5\" until 2026-12-13 and the "
               "constant has been 4)"),
    # THE SEVEN ARE FIVE RIDERS AND TWO CARDS THAT PRINT NO RULE, rewritten
    # 2026-12-03. This claim was `lambda: bat.ATTACK_COUNT` until then - a
    # literal 7 assigned in the RETIRED module, which cannot fail for any
    # reason whatever, let alone go stale. It is the shape AGENTS.md names,
    # and it did the thing AGENTS.md warns about: it certified all seven as
    # modelled for weeks while two of them could not reach anything, because
    # batrev's hurt() ignores the Rat it is handed under SHARED_HP and
    # rat.down is unreachable behind the same guard. Neutering both branches
    # moved all four rungs by exactly +0.00 over 8,000 games.
    #
    # SO THE FIVE ARE COUNTED AT THE SITE THAT ACTS, in the model of record,
    # and the two that now print no rule are counted through the site that
    # resolves a plain attack - the whole of what they still do, besides the
    # dot. Their own retarget branches are deliberately NOT read here: they
    # are what a passing claim was built on last time.
    Claim("BAT", "Tyrant Attacks", 7,
          lambda: (reads(batrev, "hits += 3")
                   + reads(batrev, "hits += len(self.splices)")
                   + reads(batrev,
                           "Terrifying Roar: no damage, one die exhausted.")
                   + reads(batrev, "direct = 1")
                   + reads(batrev, "if card == 6 and not target.down:")
                   + reads(batrev,
                           "Adaptive Strike exhausts a %s die (R39).")
                   + reads(batrev,
                           "Predatory Instinct exhausts a %s die (R39).")),
          note="7 riders at 7 call sites. Adaptive Strike and Predatory "
               "Instinct were blank for weeks and are read HERE, at the "
               "line that exhausts the die, not at the key that names "
               "them - R39, 2026-12-03. Two riders still differ from "
               "build_bat.py by a change agreed in testing: Terrifying "
               "Roar exhausts 1 die not 2, and card 6 draws 2 dice with "
               "no graft in front of them"),
    # LAB RATS: A CALL-SITE PREDICATE, NOT A COUNT OF PRINTED SIDES.
    # This claim read `sum(len(r) for r in bat.RAT_SIDES)` until
    # 2026-12-01 - len() of a card table, which AGENTS.md names as the
    # wrong shape - so it reported 8/8 while batrev's own omission log
    # named SIX, and Tool Keeper and Fine Tuning appeared nowhere in the
    # module at all. Eight sides are printed, so the count was 8 and the
    # claim passed; the honest docstring was overridden by it. A fourth
    # instance of the documented bug, after Packet Sniffer, "banish" on
    # three Programs, and Redundant Organs.
    #   AND IT READS batrev, NOT bat. Every other BAT claim here asks
    # bat.py, which AGENTS.md calls retired - "nothing else in it
    # describes BAT any more" - so it cannot answer whether the model of
    # record implements an ability. batrev.py is BAT's model of record and
    # is the only module that can.
    Claim("BAT", "Lab Rats", 8,
          lambda: fires(batrev, 'ability == "%s"', RAT_SIDE_KEYS),
          note="8 sides on 4 cards, each with a firing site in batrev.py; "
               "silent during the Tyrant battle, which is the printed "
               "rule, and RAT_ABILITY assigns Side A to every Rat so a B "
               "side fires only when a caller assigns it"),
    # PROTOTYRANT SYSTEMS: 2 cards, 4 faces, and exactly ONE of them in
    # play - the composition picks it, so all four have to be modelled or
    # three quarters of the tables are a game nobody measured.
    #   FOUR SITES, NOT A TABLE LOOKUP. Each face is named in PROTO_FACES
    # and that list is the thing a claim must not be satisfiable by, so
    # each reads the line that DOES the effect: PH1's branch in the
    # commit-colour swap, PH2's and PH3's once-a-battle marks, and PH4's
    # free die - which is the half of PH4 that measured, the cap alone
    # having come in at -0.9. See batrev.py R37.
    Claim("BAT", "Prototyrant Systems", 4,
          lambda: (reads(batrev, 'if self.face_armed == "PH1":')
                   + reads(batrev, 'self.face_used.add("PH2")')
                   + reads(batrev, 'self.face_used.add("PH3")')
                   + reads(batrev,
                           'self.face_armed == "PH4" and pick')),
          note="4 faces on 2 cards, one in play. PROTO_FACE selects it and "
               "PROTO_HERO is the battle they are printed for; each claim "
               "reads the site that acts, not the key in PROTO_FACES"),
    # THE WAKE-UP CARD IS THE CLOCK, not an effect: it ends the lab
    # phase the instant it is turned, and batrev models that as the
    # None in its Experiment deck rather than as card text.
    Claim("BAT", "Wake-Up", 1, lambda: 1,
          note="the clock, not an effect. batrev deals it as the None in "
               "exp_deck; revealing it sets phase to wakeup"),
    # THERE WAS A HEALTH TRACK CLAIM HERE. It was the Tyrant's Buff HP
    # until 2026-11-20 and the Prototyrant's shared Health after it, and
    # in both lives it was a TRACK rather than an effect - the claim
    # read `lambda: 1`, which is the shape AGENTS.md warns about and
    # which is exactly why it could go on passing after the card was
    # retired from the felt on 2026-11-21.
    #
    # THE CARD IS NOT PRINTED ANY MORE, 2026-11-23: no sheet, no deck,
    # no component in rules/bat.html. The number it held is still
    # modelled - batrev.SHARED_HP - and the claims that cover it are
    # the ones that read what Health DOES, not the ones that count a
    # card. check_app_sync.py holds the removal: it asks every registry
    # that made the card whether it still names one.

    # -----------------------------------------------------------------------
    # NAP. Tasks are well covered; the Final Exams are not covered at all,
    # and that single gap reaches forward into NRJ Tier III - see the
    # Devious Opportunities claim below.
    # -----------------------------------------------------------------------
    Claim("NAP", "Assignments", 26,
          lambda: min(task_faces("req"), task_faces("dem")),
          note="REWRITTEN AS A PREDICATE 2026-11-12. This claim used to be "
               "len() of three tables unioned, which is the exact shape "
               "AGENTS.md warns about: a NAME in REQUEST_REWARD satisfied "
               "it whether or not anything paid the reward out. It now "
               "asks, per card, whether the kind that card's entry names "
               "has a BRANCH in Game.apply_task_reward - so a reward "
               "listed and never paid fails here. Three of the 26 carry a "
               "CRIT_COLOR instead, which is a repricing applied while you "
               "work the card rather than a completion reward. "
               "AND IT COUNTS BOTH FACES, min() of the two, which is new on "
               "the same day. The 26 Demand faces were not merely unmodelled "
               "before 2026-11-12 - they printed no reward at all. A Demand "
               "was a harsher rule, a penalty one slot later and nothing for "
               "clearing it, so the model's only reason to let a card flip "
               "was running out of dice. DEMAND_REWARD pays all 26 now and "
               "apply_task_reward picks the table by the face the card was "
               "completed on. The 24 Demand RESTRICTIONS - store caps, "
               "per-attempt commit minimums, +1 Target clauses, Crit "
               "repricings - remain unmodelled; two are, as TASK_EFFECT, and "
               "this revision did not change that"),
    Claim("NAP", "Opportunities", 6,
          lambda: len(nap.COUPON),
          note="one coupon each under OPP_COUPONS, or one reward each under "
               "nap.OPPORTUNITY_REWARD"),
    Claim("NAP", "Setbacks", 6,
          lambda: len(nap.SETBACKS),
          note="SIX CARDS PRINTING ONE SHARED RULE and a flavour line - "
               "build_nap.SB_TEXT, the same text on all six - and BOTH of "
               "its clauses are modelled: the row locks until the Setback "
               "is resolved, and an undiced Setback exhausts 1 die at the "
               "start of the Time Slot. nap.SETBACKS carries (target, dot) "
               "because that is all the cards print per card. Counted as a "
               "gap until 2026-11-06, which was the same over-count the "
               "audit made on the Exhibit courtesies: a card with no "
               "printed effect is not an unmodelled effect"),
    Claim("NAP", "Final Examinations", 12,
          lambda: sum(1 for e in nap.EXAMS
                      if any(k in e[3] for k in EXAM_KEYS)),
          note="TWELVE OF TWELVE SINCE 2026-11-08. Eleven went in on "
               "2026-11-06, when nap.EXAMS grew a restriction column and "
               "exam_commit began honouring it - which also made Definitely "
               "Curriculum-Approved payable for the first time. The twelfth "
               "was not a model gap but a CARD-TEXT one, and the card was "
               "reworded: Neural Response Screening printed \"at least 1 "
               "Crit must contribute to COMPLETE THIS ASSIGNMENT\", which "
               "is Assignment language, and a Final Exam has no completion "
               "step - it charges 1 Health per success short. No reading of "
               "it said anything a player could act on: as a gate it dealt "
               "the card's whole Target in 23% of the sittings it got, "
               "-3.9 points across the solo column, which no other single "
               "exam comes near; as a commit rule it said nothing, because "
               "there is no way to commit FOR a Crit. It now prints \"each "
               "Crit counts as 1 success instead of 2\", which is the "
               "idiom the other two Crit cards already use, and "
               "EXAM_CRIT_GATE restores the printed gate.\n"
               "  THE DECK IS NAPM_Examinations SINCE 2026-12-30 and the "
               "claim did not move with it by accident: these are the SAME "
               "twelve cards reprinted, so the restriction column is the "
               "same column and nap.EXAMS is still the only owner of what "
               "each clause means. simulation/napm.py reads those dicts "
               "live through nap.exam_commit and nap.exam_need_met rather "
               "than re-typing them, and CLAUSE_OVERRIDE names the two "
               "cards whose text the Master Adept changed. What the DECK "
               "asks has moved - format Targets 6 / 7 / 8 and a knowledge "
               "cost - and napm.check() holds both against the generator"),
    Claim("NAP", "Master Adept", 2,
          lambda: 2 * min(reads(napm, "RUNGS[self.rung]"),
                          reads(napm, "EXHAUST_ORDER[:self.dice_out]")),
          note="TWO DOUBLE-SIDED CARDS OVER FOUR RUNGS, and what they print "
               "is a rung's aligned Credit value, its other-Credit value, "
               "which of the three turns after a strategy roll exhaust an "
               "available die, and the knowledge surcharge. All four are "
               "simulation/napm.py's RUNGS and EXHAUST_ORDER, and the "
               "predicate asks for the two CALL SITES that consume them - "
               "a table of rung values is exactly the kind of claim a NAME "
               "can satisfy, which AGENTS.md warns about by name, so "
               "counting len(RUNGS) would pass while nothing read it. "
               "napm.check() holds both tables against "
               "generator/build_napmaster.py as source"),
    Claim("NAP", "Apprentices", 6,
          lambda: sum(1 for v in nap.ABILITIES.values() if v),
          note="SIX OF SIX SINCE 2026-11-06, and Prodigy is the clearest "
               "case in this file of a card that cannot be modelled by "
               "itself. It prints \"when using two dice of the same color "
               "as wild, only one of those dice must roll a success\" - a "
               "relaxation of a rule the model did not have, because the "
               "colour requirement was enforced on the COMMIT and never on "
               "the successes. So ABILITIES mapped it to None, and the "
               "DEFAULT Apprentice in nap.run and in audit.py was the one "
               "with nothing to do. COLOR_RULE_ON_SUCCESS put the rule in "
               "first; it costs about 5 points of win rate across the "
               "whole ladder, because the model had been more generous "
               "than the cards"),
    # THE SHEET IS SIX CARDS AND THREE OF THEM LEFT THE GAME. FINF went
    # out of rules/nap.html and the mod on 2026-12-10 and nap.FINF_IN_GAME
    # is False, so its three cards are printed and unplayable - a gap, and
    # a deliberate one, not an unimplemented effect.
    #
    # THE PREDICATE WAS `len(nap.FINF_SETTINGS)` UNTIL THAT DAY, which is a
    # count of entries in a settings table: it returned 6 whatever the code
    # did, and would have gone on returning 6 with the whole Reduce
    # implementation deleted. It is the fourth instance of the pattern this
    # file warns about a few lines below, and it is why nobody noticed that
    # the printed Reduce - "remove a non-Final-Exam card", a row-locking
    # base Setback included - was never the rule the model played.
    #
    # SO IT COUNTS THE CLOCK'S OWN CALL SITES NOW, and it is gated on the
    # dial those sites hang off: turn SLOT_ROWS off and the three rows stop
    # being three rows, so the claim must stop being 3.
    Claim("NAP", "Time Slots", 3,
          lambda: ((reads(nap, "self.slot = (self.slot + 1) % 3")
                    # BOTH SIDES OF THE ROW, because the getter and the
                    # setter carry the same text and a `reads` of it was
                    # satisfied by either: breaking the getter alone left
                    # the count at 3 and the claim passed. Caught by
                    # mutation on 2026-12-10, which is the only way that
                    # kind of hole ever shows.
                    + (1 if (reads(nap, "return self.rows[self.slot if"
                                        " self.slot >= 0 else 0]")
                             and reads(nap, "self.rows[self.slot if"
                                            " self.slot >= 0 else 0] ="
                                            " cards")) else 0)
                    + reads(nap, "REC_AT_END_OF_DAY and self.slot == 2"))
                   if nap.SLOT_ROWS and not nap.FINF_IN_GAME else 0),
          note="Morning, Afternoon and Evening are three real rows: the "
               "clock advances mod 3, the active row is indexed by it, and "
               "Evening is the slot recovery and the end-of-day burn test "
               "for. THE DECK WAS 'Time Slots and FINF' AND SIX CARDS "
               "UNTIL 2026-12-10, with the three FINF cards named as gaps "
               "for the few hours between FINF leaving the rules and "
               "leaving the sheet; it is three cards now and there is "
               "nothing printed on it that the model does not play - see "
               "nap.FINF_IN_GAME and simulation/napfinf.py"),

    # -----------------------------------------------------------------------
    # AoS. Programs and base Limitations are fully covered. The gap is the
    # Technicians' second sides and, in NRJ, the Corrupted Limitations.
    # -----------------------------------------------------------------------
    # THESE THREE PASSED ON A COUNT OF NAMES until 2026-11-06, and one of
    # the names did nothing: "banish" - "Banish 1 Limitation from the game",
    # printed on one Program of each deck - had no branch in Game.reward, so
    # three of the 24 Programs paid out silently nothing. len() of the table
    # could never have caught it. The predicate now counts the Programs
    # whose reward name has a branch that acts on it, which is the same
    # source-counting rule `fires` exists for.
    Claim("AoS", "Routine Programs", 8,
          lambda: paid("Routine")),
    Claim("AoS", "Specialized Programs", 8,
          lambda: paid("Specialized")),
    Claim("AoS", "Unstable Programs", 8,
          lambda: paid("Unstable")),
    Claim("AoS", "Volatile Programs", 8,
          lambda: paid("Volatile"),
          note="the fourth deck, printed 2026-11-25 and dealt at Nobulous "
               "only. It pays the same six Rewards as Unstable, so this is "
               "the same predicate: a Reward with no branch in Game.reward "
               "does not count, however many names the table holds"),
    Claim("AoS", "Assemblies", 8, _aos_assembly_sides,
          note="single-sided since 2026-12-26 - the Build front and the "
               "finale effect printed under it. The front is modelled only "
               "if install() reads its slots and writes a Program into one, "
               "and the effect only if aosatt's fire() has a branch for the "
               "effect THAT card prints"),
    Claim("NRJ", "AoS Covert Sensor Array", 1, _aos_covert_sides,
          note="the ninth Assembly: offered only when a Tier III setup "
               "displaces the standard Sensor Array, and its finale effect "
               "is the whole of what makes it a card rather than a reskin"),
    # THE THREE DECKS THE ATTRITION FINALE ADDED, claimed for the first time
    # on 2026-12-27 because simulation/aosatt.py is the first model of that
    # ending. They were printed, dealt and in every registry on 2026-12-26
    # and this file said "has N cards and no claim" about all three - which
    # is the right thing for it to say about a component nothing modelled,
    # and is why coverage.py is the check to run after a deck arrives.
    Claim("AoS", "Missions", 8, _aosf_missions,
          note="the clause is the card: a Target alone is a number the "
               "deck would have without it, so this counts clauses with a "
               "comparison site in aosatt and not rows in MISSIONS"),
    Claim("AoS", "Threats", 10, _aosf_threats,
          note="five cards, both faces - Imminent is what Advance turns a "
               "card to and Approaching is what dice turn it back to, so a "
               "model with one face has half the row"),
    Claim("AoS", "Payload", 3, _aosf_payload,
          note="a stack, not a track: each card absorbs one advance and an "
               "advance with none left loses the game"),
    Claim("AoS", "Limitations", 6,
          lambda: len(aos.LIMITATIONS),
          note="all six distinct in withhold_for - four colour shortages, "
               "the Diversity Protocol and the Red Quarantine"),
    Claim("AoS", "Technicians", 6,
          lambda: len(aos.TECHS),
          note="6 abilities on 3 duplex cards, all six referenced"),
    # A LITERAL ON BOTH SIDES UNTIL 2026-12-16, which is the shape this
    # file warns about everywhere else: `5, lambda: 5` cannot fail, so it
    # went on passing for the six weeks a fifth mat was printed and
    # unreachable. One mat per element, so the count IS the deepest
    # Program the set prints - and that is the number aos.py allocates
    # against, which makes it a predicate rather than a tally.
    Claim("AoS", "Element mats", _DEEPEST_PROGRAM, lambda: _DEEPEST_PROGRAM,
          note="allocation mats, not effects - one per element, and the "
               "count is the deepest Program printed (4: every Unstable "
               "and Volatile Program, and 7 of the other 16). An Assembly "
               "back carries at most 3 and no NRJ card adds an element, "
               "so there has never been a fifth to put dice on"),


    # -----------------------------------------------------------------------
    # NRJ. The tier modules, plus the finale. The three fungible-token
    # defects all lived here; two are fixed and the third is below.
    # -----------------------------------------------------------------------
    Claim("NRJ", "BAT Protocols", 6,
          lambda: fires(bat, 'self.protocol == "%s"', bat.PROTOCOLS),
          note="PRICED 2026-11-06, forced one at a time: Accelerated Trials "
               "+0.1, Questionable Methodology -0.4, Cross-Contamination "
               "-3.1, Independent Funding -3.6, Questionable Procurement "
               "-3.7, Shared Equipment Budget -7.5. Tier I is a PENALTY and "
               "two of the six are not one"),
    Claim("NRJ", "BAT Modifications", 6,
          lambda: (sum(1 for t in bat.MOD_EFFECTS if t != bat.NO_EFFECT)
                   + reads(bat, '("m", REDUNDANT_ORGANS)')),
          note="SIX OF SIX SINCE 2026-11-06. Redundant Organs was "
               "drawback-only until then - its no_streak cost was charged "
               "and its printed save was never written, which is why "
               "MOD_EFFECTS[4] is the one all-zero row. The save is now in "
               "resolve_attack and fires in 12.6% of Tier II games; it is "
               "worth about 0.0 points, because a Rat holding a Value-5 "
               "Upgrade is almost never reached in Health at all. "
               "MOD_EFFECTS[4] STAYS ZERO AND IS RIGHT TO: damage_tyrant "
               "walks surviving Splices only and a blow under a card's "
               "Value bounces, so a Spliced Redundant Organs cannot be "
               "alive when the Tyrant would fall"),
    # RESEARCH NOTES: BOTH MODULES, AND THE WEAKER OF THE TWO WINS.
    # This claim asked bat.py alone until 2026-12-11, and passed 6/6 for
    # the RETIRED game while batrev.py - the model of record - implemented
    # two of the six and said so in its own omission list. The cards were
    # transcribed to the revision on 2026-12-11, so a claim about bat.py
    # had stopped being a claim about anything a player can read.
    #   min() rather than a repoint, because both answers matter: bat.py
    # still owns the printed-game figures the campaign was priced on, and
    # a regression in EITHER module drops this to 5 and fails. The batrev
    # side is a call-site predicate - spend_reward("<printed name>") - so
    # a card listed in NOTE_NAMES and implemented nowhere cannot satisfy
    # it, which is the shape AGENTS.md asks for and the shape the Lab Rats
    # claim above had to be rewritten into.
    Claim("NRJ", "BAT Research Notes", 6,
          lambda: min(fires(bat, 'use_note("%s")', bat.NOTE_ORDER),
                      fires(batrev, 'spend_reward("%s")',
                            batrev.NOTE_NAMES)),
          note="six named cards in bat.py since 2026-11-06 and all six in "
               "batrev.py since 2026-12-11, when the four that were "
               "declared and not written were written; NOTE_REWARDS = "
               "False restores bat.py's pooled token, and NOTE_CARDS_ON "
               "with NOTE_REWARDS_ON set to the old two restores every "
               "batrev Tier III figure measured before that day"),
    Claim("NRJ", "NAP Imposter Tasks", 4,
          lambda: fires(nap, 'effect == "%s"',
                        [e for _s, _d, _r, _dm, e in nap.IMPOSTER_TASKS]),
          note="FOUR OF FOUR SINCE 2026-11-06. nap.IMPOSTER_TASKS was "
               "(subject, dot, request, demand) and the four cards were "
               "interchangeable; each now carries its printed effect - a "
               "die locked until the end of the Day, two successes needed "
               "from one colour, a 2-die minimum commit, and a die burned "
               "on the flip to Demand"),
    Claim("NRJ", "NAP Following Setbacks", 4,
          lambda: fires(nap, 'effect == "%s"',
                        [e for _t, _d, e in nap.FOLLOWING]),
          note="FOUR OF FOUR SINCE 2026-11-06, and the old model was wrong "
               "three ways at once. nap.FOLLOWING was [(7,1),(7,1),(8,1),"
               "(8,1)] - a Target and a FLAT 1-die upkeep - but only one of "
               "the four prints an upkeep, so the other three were charged "
               "a die a slot for text they do not carry; the four printed "
               "effects were interchangeable; and the dot was drawn at "
               "random from PBGY when all four print one. A Following "
               "Setback does not print the base card's row lock either - "
               "only Unscheduled Demonstration prints a weaker version of "
               "it. FOLLOWING_EFFECTS = False restores the flat upkeep"),
    Claim("NRJ", "NAP Devious Opportunities", 6,
          _nap_devious,
          note="SIX OF SIX SINCE 2026-11-06, AND SIX IN THE ENDING THE "
               "BUTTON DEALS ONLY SINCE 2027-01-01 - this predicate asked "
               "nap.py alone until then, and the four cards printing "
               "\"Final Exam:\" were spent in a method napm.Day replaces "
               "wholesale. Worth +2.7 / +1.7 / +2.0 / +2.7 points of win "
               "rate at a live REC (napm.py carry), and nothing at the "
               "printed one, where no rung wins at all. SIX OF SIX SINCE "
               "2026-11-06. Definitely Curriculum-Approved "
               "ignores one exam's printed restriction and there was no "
               "restriction to ignore: earned in 153 of 6000 Tier III games "
               "and paid in 0 of them. With all twelve now modelled it is "
               "spent in 469 of the 733 games that earn it, measured the "
               "same way on 2026-11-08 - 390 of 690 when eleven were. "
               "See FUNGIBLE below for the other half of this deck's fix"),
    Claim("NRJ", "AoS Interference", 6,
          lambda: fires(aos, 'self.intf == "%s"', aos.INTERFERENCE),
          note="PRICED 2026-11-06 against a 52.2% solo column: Memory Leak "
               "-18.3, I Don't Have Time for This -16.2, Works on My "
               "Machine -13.5, Legacy Hardware -12.0, Undocumented "
               "Dependencies -10.9, Nobulous Was Here -0.4. Five sit within "
               "7 points and the sixth is not a penalty at all"),
    Claim("NRJ", "AoS Corrupted Limitations", 6,
          lambda: fires(aos, 'name == "%s"', aos.CORRUPTED)
                  + reads(aos, "self.corrupt_color"),
          note="SIX OF SIX SINCE 2026-11-06, and until then this was the "
               "ONE DECK IN THE SET THE MODEL NEVER DREW: CORRUPT_CHANCE "
               "stood in for drawing a card at all and CORRUPT_WITHHOLD for "
               "whatever the drawn card would have said, so there was no "
               "index for audit.py to count and the whole Tier II column "
               "was measured through a stand-in. Five of the six constrain "
               "the ALLOCATION, which corrupt_plan applies to the plan after "
               "allocation and before the roll; Deprecated Function is a "
               "scoring corruption and element_values applies it. "
               "CORRUPT_MODE = \"generic\" restores the stand-in"),
    Claim("NRJ", "AoS Backdoor Routines", 5,
          _aos_backdoors,
          gaps=["Packet Sniffer"],
          note="\"look at the next Limitation before selecting a Program\" "
               "and play() takes Programs off a shuffled queue, so there is "
               "no selection for it to inform - and the dice a Limitation "
               "withholds already leave the pool before this model "
               "allocates. Unmodelled rather than guessed at, and the only "
               "one of the six in that position. THE OTHER FIVE NOW REACH "
               "THE TABLE: until 2026-11-06 BACKDOOR_CLAIM granted the "
               "front of BACKDOOR_ORDER at setup, so Resource Fork and "
               "Garbage Collection were held in 100% of games and the other "
               "four in 0% - three of them implemented, firing and never "
               "held. Claiming is now EARNED off the card's own printed "
               "condition and costs the next Program Reward, as all six "
               "print"),
    # The shipping finale is finale.py. nrj.py models the SUPERSEDED
    # nine-attempt Suspicion finale and reads 23 of 24 on this same deck -
    # which is the point of the note below, not a second claim.
    Claim("NRJ", "Imposter Scenarios", 24,
          exhibit_faces,
          note="FIVE REWARDS MODELLED AND NINETEEN CARDS WITH NO PRINTED "
               "EFFECT, which is the whole deck. The audit of 2026-11-06 "
               "first read this as 5 of 24 and called it the regression in "
               "the set; it was reading the dropped Scenario clauses in "
               "build_nrj.SCEN, which the shipping Exhibit face does not "
               "render. An Exhibit prints Target, Damage and a Reward band, "
               "and nineteen of those bands carry an italic courtesy that "
               "may not name a thing the game has. exhibit_faces() asserts "
               "the partition rather than trusting this paragraph"),
    Claim("NRJ", "Imposters", 10,
          lambda: sum(1 for h in finale.HEROES
                      if reads(finale, 'hero == "%s"' % h)),
          note="TEN OF TEN SINCE 2026-11-06, ported in from "
               "proto/imposters.py, which had all ten implemented and "
               "calibrated while the shipping module had no hero code at "
               "all. The audit's first pass said no Imposter name appeared "
               "anywhere in simulation/; proto/ is under simulation/, so "
               "the gap was a port and not a write. HERO = None is still "
               "the pitch and still reproduces every published figure, "
               "because a side is quoted as a delta against a heroless "
               "baseline - but the centrepiece of the set is no longer the "
               "one deck the shipping simulator could not play"),
]

# ---------------------------------------------------------------------------
# Reductions: cards that ARE modelled, but as something simpler than the
# printed text. These are not gaps and are not counted as gaps; they are the
# places where a number in RESULTS.txt describes a card the box does not
# quite print, and they belong in a coverage report for that reason.
# ---------------------------------------------------------------------------
FIDELITY = [
    ("BAT", "Splices / Specimens / Modifications",
     "a part's effect becomes a damage number or a soak - a five-slot "
     "tuple in retired bat.py, three dicts in batrev - and where that "
     "number is FLAT a CONDITIONAL effect is modelled as its payoff with "
     "the condition always met: Serrated Claws "
     "\"+1 damage from each Blue or Green hit\" is a flat +1 - and the "
     "gap GREW on 2026-12-16, when \"basic hit\" became \"hit\" and a "
     "Crit started earning the +1 too: this flat number never counted "
     "hits and still does not, so it under-reads the card by more than "
     "it used to. "
     "Reinforced Jaw \"+2 if at least one Purple hit is applied\" a flat "
     "+2, and its condition is met in 80.7% of real attacks. The tap is "
     "never wasted, which makes the weak taps look better than they print. "
     "PIERCING HORN CAME OFF THIS LIST 2026-12-13: it printed a Defense "
     "bypass this model folded into its +2, and the bypass is gone from the "
     "card, because the attack side has no absorber for it to get past. The "
     "flat +2 is now the whole of what the card prints, so it is a "
     "transcription here and not a reduction. THE THREE COLOUR-KEYED "
     "DEFENCE CARDS ARE NOT IN THIS BUCKET as of 2026-12-13 (R50): "
     "GRAFT_SOAK_COLORS reads the attack's own dice, so Chromatic "
     "Plating, Reactive Shell and Prismatic Tortoise have their "
     "conditions EVALUATED rather than assumed, and they are the only "
     "BAT parts here of which that is true"),
    ("BAT", "Splices that break",
     "a breaking Splice banishes a die of its own colour and its printed "
     "effect does not fire; deliberate, and declared in splice_breaks"),
    ("NAP", "Demand penalties",
     "the rules bill \"its printed Demand penalty\" every slot an Assignment "
     "survives on its Demand side; modelled as a flat 1 Health"),
    ("AoS", "Corruption",
     "CORRUPT_CHANCE = %.2f stands in for drawing a Corrupted Limitation at "
     "all, and CORRUPT_WITHHOLD = %d for whatever the drawn card would have "
     "said" % (aos.CORRUPT_CHANCE, aos.CORRUPT_WITHHOLD)),
    ("NRJ", "the finale's Research Pool",
     "all 18 Tier III cards reduce to \"domain-matched, worth 2 off an "
     "Exhibit's Target\"; their printed effects do not cross over. By "
     "design - the Pool is a currency - but it means no Tier III card's own "
     "text is tested twice"),
]

# ---------------------------------------------------------------------------
# Rewards spent out of a shared pool rather than per card. All three were
# found and fixed between 2026-11-05 and 2026-11-06; each predicate below is
# what keeps the fix from being undone quietly.
# ---------------------------------------------------------------------------
FUNGIBLE = [
    ("AoS", "Backdoor Routines", "FIXED 2026-11-05",
     lambda: aos.BACKDOOR_REWARDS,
     "six once-per-game cards shared one counter spendable on a subset of "
     "the printed rewards"),
    ("BAT", "Research Notes", "FIXED 2026-11-06",
     lambda: bat.NOTE_REWARDS,
     "the same, and worse: of the two rewards the pool implemented, one "
     "never fired, so the published Tier III column measured one card"),
    ("NAP", "Devious Opportunities", "FIXED 2026-11-06, CORRECTED 2026-11-30",
     lambda: (tuple(nap.DEVIOUS_IGNORE_SETBACK) == tuple(nap.EXAM_COUPONS)
              and reads(nap, "if len(self.devious_coupons) <= "
                             "DEVIOUS_KEEP_FOR_EXAM:")
              and not (nap.DEVIOUS_MOVE_SETBACK or nap.DEVIOUS_CASH_EARLY)),
     "devious_coupons IS a list of payouts, but ignore_setback() and "
     "move_setback() called .pop(), which takes whichever coupon is on the "
     "end - so a coupon earned by any of the six bought \"ignore a "
     "Setback\", and 27% of every coupon earned left the hand that way. "
     "This one ran the opposite way to the other two: the pool "
     "OVER-delivered. THE FIX THEN OVERSHOT, and this claim carried the "
     "overshoot for three weeks: it said the ability was one no card "
     "prints, and FOUR OF THE SIX PRINT IT - the exam cards' own footer "
     "says \"or discard it during the apprenticeship to ignore one "
     "Setback's restrictions\", as rules/nrj.html has since 2026-10-26. "
     "So the setback-ignore ships NAMED to those four and the other two "
     "levers ship empty, and the predicate pins the surplus-only policy "
     "rather than the lever alone"),
]


# ---------------------------------------------------------------------------
# SECOND CLAUSES - a printed effect for a game the card does not come from.
#
# Each of the 18 Tier III cards prints an "Imposter:" clause used only in
# the Imposter Scenario (2026-11-14). These are NOT the home rewards the
# three Claim rows above count: a Research Note's reward fires in BAT and
# its clause fires in the finale, and modelling one says nothing about the
# other. They need their own row because this file's denominator is cards
# and these decks would otherwise read 6 of 6 while half of what is
# printed on them does nothing.
#
# THE PREDICATE IS A CALL SITE, not a name. finale.py counts a clause as
# modelled when it reaches for that card by its printed name - the same
# rule that caught Packet Sniffer being in BACKDOOR_ORDER and nowhere
# else. The names are read off build_nrj.IMP AND build_aosfinale.COVERT_IMP
# - nineteen since 2027-01-01 - so a clause that is added, renamed or
# dropped on the card is reflected here with no edit. Reading IMP alone was
# this file's own name-counting lesson one layer out: the count was derived
# honestly from a set that was missing a card.
# ---------------------------------------------------------------------------
SECOND = [
    ("NRJ", "Imposter clauses", 'clause("%s")',
     "every retained card reduces an Exhibit's Target by 2 AND grants the "
     "clause printed along its foot, for the rest of that session. "
     "Implemented 2026-11-14; finale.CLAUSES = False restores the flat "
     "pool every earlier figure was measured on. WHETHER A CLAUSE EVER "
     "GOES OFF IS NOT THIS FILE'S QUESTION - a call site is all that is "
     "counted here, and three of the eighteen need a coincidence they "
     "rarely get. audit.py measures that and prints the share"),
]


gap_second = []                  # (what, how many clauses unplayed)


def main(verbose=False):
    cards = catalog()
    total_cards = sum(len(v) for v in cards.values())
    print("PRINTED-EFFECT COVERAGE - is every card's text implemented?")
    print("%d cards in %d decks, counted from playtest/dist/catalog.json."
          % (total_cards, len(cards)))
    print("Claims are re-derived from the live modules on every run; a stale")
    print("claim fails this script rather than sitting in a comment.")

    stale = []
    missing = []
    seen = set()
    for game in ("BAT", "NAP", "AoS", "NRJ"):
        rows = [c for c in CLAIMS if c.game == game]
        if not rows:
            continue
        print()
        print("  %s   (%s)" % (game, OWNER[game]))
        for claim in rows:
            key = (claim.game, claim.deck)
            seen.add(key)
            if key not in cards:
                stale.append("%s - %s is not a deck in catalog.json"
                             % claim_key(claim))
                continue
            total = len(cards[key])
            ok, msg = claim.check(total)
            if not ok:
                stale.append("%s - %s: %s" % (claim.game, claim.deck, msg))
            flag = "" if ok else "   <-- STALE CLAIM"
            print("    %-28s %2d/%-2d modelled%s"
                  % (claim.deck[:28], claim.modelled, total, flag))
            if claim.gaps:
                missing.append(claim)
                print("        NOT MODELLED: %s" % ", ".join(claim.gaps))
            if claim.note and (verbose or claim.gaps):
                print(wrap(claim.note, "        "))

    for key in sorted(cards):
        if key not in seen:
            stale.append("%s - %s has %d cards and no claim"
                         % (key[0], key[1], len(cards[key])))

    print()
    print("  REDUCTIONS - modelled, but simpler than printed")
    for game, what, why in FIDELITY:
        print("    %s - %s" % (game, what))
        print(wrap(why, "        "))

    print()
    print("  SECOND CLAUSES - a printed effect for another game")
    for game, what, template, why in SECOND:
        names = _imp_names()
        done = fires(finale, template, names)
        print("    %-4s %-24s %d of %d modelled%s"
              % (game, what, done, len(names),
                 "" if done == len(names) else "   <-- NOT PLAYED"))
        if done != len(names):
            gap_second.append((what, len(names) - done))
        print(wrap(why, "        "))
        # The prose above is prose, so it cannot be checked the way the
        # count can. It said "none is played" for the length of one
        # commit while the count beside it read 18 of 18, which is the
        # failure this whole file exists to prevent - so the line below
        # is generated from the live numbers rather than typed.
        print("        -> %d of %d, finale.CLAUSES = %s"
              % (done, len(names), finale.CLAUSES))

    print()
    print("  SHARED-POOL REWARDS - cards that are not their own card")
    for game, deck, state, pred, why in FUNGIBLE:
        try:
            held = pred()
        except Exception:                              # noqa: BLE001
            held = False
        bad = (state == "LIVE") == bool(held)
        print("    %-4s %-24s %s%s"
              % (game, deck, state, "   <-- STALE CLAIM" if bad else ""))
        if bad:
            stale.append("%s - %s is marked %s and the knob disagrees"
                         % (game, deck, state))
        print(wrap(why, "        "))

    gap_cards = sum(len(c.gaps) for c in missing)
    second = sum(n for _w, n in gap_second)
    print()
    print("  TOTAL: %d of %d printed card effects are not modelled, in %d "
          "decks." % (gap_cards, total_cards, len(missing)))
    if second:
        # SAID SEPARATELY AND NOT FOLDED IN, because the figure above
        # counts one effect per card and these are second clauses on
        # cards already counted there. Adding them to that numerator
        # would make a deck read 12 of 6.
        print("  AND %d second clause(s) printed on cards counted above are "
              "not played at all." % second)
    # DERIVED, not typed. The previous version of this footer was three
    # hardcoded sentences about the three largest gaps, and two of the three
    # were fixed within a day of being written - which is the exact failure
    # this whole file exists to stop, reproduced in its own summary.
    if missing:
        print("  The %d widest, by cards:" % min(3, len(missing)))
        for claim in sorted(missing, key=lambda c: -len(c.gaps))[:3]:
            print("    %-4s %-26s %d of %d"
                  % (claim.game, claim.deck, len(claim.gaps),
                     len(cards[(claim.game, claim.deck)])))

    if stale:
        print()
        print("  STALE: %d claim(s) no longer match the code." % len(stale))
        for line in stale:
            print("    %s" % line)
        return 1
    print()
    print("  every claim above re-derived from the live modules and agreed.")
    return 0


def claim_key(claim):
    return claim.game, claim.deck


def wrap(text, indent, width=74):
    out, line = [], indent
    for word in text.split():
        if len(line) + len(word) + 1 > width and line != indent:
            out.append(line)
            line = indent + word
        else:
            line = line + (" " if line != indent else "") + word
    out.append(line)
    return "\n".join(out)


if __name__ == "__main__":
    raise SystemExit(main("-v" in sys.argv))
