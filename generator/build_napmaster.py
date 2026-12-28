"""The NAP MASTER ADEPT finale - the 2026-12-28 design, playable at the table.

A DRAFT KIT, AND DELIBERATELY NOT THE SHIPPED GAME. Every deck here is new
and named `NAPM_*`:

    NAPM_Examinations  the twelve exams, reclassified into three formats
    NAPM_MasterAdept   2 cards - the rotation cycle, and the rung values

`NAP_FinalExams` is UNTOUCHED, `rules/nap.html` still describes the shipped
Final Exam it was calibrated for, and `simulation/nap.py` still models that
exam. So NAP's published ladder - 64.7 / 50.2 / 41.2 / 21.3 - stays
measurable, which is the whole reason this is a parallel deck and not a
reprint: the design cuts the printed Targets from 5-8 down to 2-4 and puts a
knowledge gate in front of them, and NOTHING MODELS ANY OF THAT.

IT REPRINTS THE TWELVE RATHER THAN REWRITING THEM, which is the AoS draft
kit's shape (`AoSD_*`, then `AoSF_*`) and for the same reason: a player
swaps twelve cards at the finale and the apprenticeship this repository
calibrated is the apprenticeship they played. What the swap costs is the
shipped Final Exam, which has nowhere to read its Credit discount from once
these are on the table.

IT HOLDS ITS OWN CARD TABLE on purpose. `build_nap.py` RENDERS ON IMPORT -
that is why `check_cards.py` stubs `gen` before importing it - so this file
cannot read the shipped names out of it without building the whole NAP
family as a side effect. What it does instead is assert its table against
`simulation/nap.py`'s EXAMS, which is importable and is the model of record
for the mechanics. `_assert_shipped()` holds the ORDER, the subjects, the
dots and the shipped Targets, so a reclassification cannot silently attach a
format to the wrong card.

THE NUMBERS ARE OWNED BY `rules/NAP_FINALE_MASTER_ADEPT.md` and held against
the draft rulebook by `_book_check()`. Seven items in that document are
[PROPOSED] rather than decided, the knowledge values and success Targets
among them, and its own open question 3 - whether +0 spare leaves any
decision in the finale - is unresolved. When a model exists
(`simulation/napm.py`, which does not), that is the time to derive these.

RENDERS INTO `gen.OUT` like the AoSD kit did, because the mod needs the
sheets in `images/` and only `deploy.py` puts them there. It is NOT in
`pack.GAMES`: being there would force entries in `catalog.json`, which
`build_catalog.py` writes into the FROZEN lab. It merges its own booklet
instead, and `audit_pnp.py` exempts it from the two registry questions
through KIT_PREFIXES - the mechanism that exists for exactly this and whose
comment keeps its history.
"""
import html
import os
import re
import subprocess
import sys

from gen import (render_deck, make_back, hdr_fit, title_cls, subj_icon,
                 DOT_NAP as DOT, LANDSCAPE, ACCENT, OUT)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'simulation'))
import nap                                                    # noqa: E402

_BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     '..', 'rules', 'nap_finale_master.html')

CARD_SIZE = LANDSCAPE
ACC = '#241f1a'          # the shipped Final Exam accent; these replace them
ADEPT_ACCENT = '#6b2f5a'

# ---------------------------------------------------------------- numbers
#
# Every one of these is [PROPOSED] or provisional - see the design document.
# They are typed here because the components precede the model, exactly as
# build_aosfinale.py's did, and _book_check() compares all of them against
# the rulebook so the two cannot drift.
STACKS = 3               # one per FORMAT, not per subject
PER_STACK = 3            # three of the four examinations of that format
EXAMINATIONS = 9         # STACKS * PER_STACK, at every difficulty
ROTATIONS = 4            # the Master Adept's cycle
ROTATION_HP = 1          # Health lost on Rotation 4, at every rung
KNOWLEDGE_DIE = 1        # a committed die is worth this much knowledge

# aligned Credit, nonaligned Credit, dice exhausted a cycle, knowledge
# surcharge per examination. The surcharge is the [PROPOSED] fix for
# Nobulous sitting +2 on the Credits-per-examination reading; the other
# three rungs land at exactly +0 without it.
RUNGS = [
    ('Easy',     4, 2, 0, 0),
    ('Standard', 3, 2, 1, 0),
    ('Hard',     2, 1, 2, 0),
    ('Nobulous', 2, 1, 3, 1),
]

# successes asked by each format. Knowledge varies per card; successes do
# not, because the success side already carries texture through the
# restrictions and the knowledge side carried none.
FORMAT_SUCCESSES = {'Written': 2, 'Demonstration': 3, 'Practical': 4}

# ------------------------------------------------------------------ cards
#
# (name, subject, dot, format, knowledge, restriction, flavor)
#
# THE FORMATS WERE ALREADY LATENT IN THESE CARDS. Written is strictly the
# lowest shipped Target in all four subjects - 5 / 6 / 6 / 7 - against
# Demonstration at 7 / 7 / 7 / 8 and Practical at 7 / 7 / 8 / 8. The markers
# are the model's own clause semantics (`nap.py:215`): `need` and `among`
# CONTRIBUTE, so they are Demonstrations; `dice` is a commitment FLOOR, not
# a cap, so it is a Practical; `colors` and `no_red` shape which dice you
# throw, so they are Written.
#
# ONE CARD GAINS A CLAUSE. Procedure has no contribution clause at all, so
# its Demonstration had nothing to demonstrate. Unexpected Policy Debate
# gains "At least 1 Purple die must contribute", following the card's OWN
# printed dot rather than a placeholder colour.
ANA, ENG, PRO, THE = 'Anatomy', 'Engineering', 'Procedure', 'Theory'
EXAMS = [
 ("Cranial Integrity Inspection", ANA, 'B', 'Written', 4,
  "Commit dice of at least 3 different colors.",
  "The Council taps your skull. It is supposed to sound like that."),
 ("Fine Motor Assessment", ANA, 'Y', 'Demonstration', 2,
  "At least 1 Yellow and 1 Blue die must contribute.",
  "Thread the needle. The needle is in a specimen that is still moving."),
 ("Physiological Stress Test", ANA, 'P', 'Practical', 3,
  "At least 2 Blue/Purple dice total must contribute.",
  "Your pulse is being monitored. So is the examiner's."),
 ("Council Etiquette Simulation", THE, 'G', 'Written', 4,
  "Red cannot be committed; use at least 3 colors.",
  "Bow to the eldest member. Do not ask which one is the eldest."),
 ("Identity Recall Demonstration", THE, 'P', 'Demonstration', 4,
  "At least 1 Blue and 1 Purple die must contribute.",
  "State your name. Say it like you have always had it."),
 ("Final Imposter Examination", THE, 'Y', 'Practical', 1,
  "Use at least 4 different colors. A Red Crit counts as 1 success.",
  "Every answer is correct. That is what makes the Council suspicious."),
 ("Neural Response Screening", ENG, 'G', 'Written', 5,
  "Each Crit counts as 1 success instead of 2.",
  "Electrodes on, lights off. Try not to think anything incriminating."),
 ("Adaptive Reasoning Trial", ENG, 'B', 'Practical', 2,
  "Commit at least 4 dice. One Yellow Crit counts as 3 successes.",
  "The rules change halfway through. So does the examiner."),
 ("Council Recognition Drill", ENG, 'B', 'Demonstration', 3,
  "Red cannot be committed. At least 1 Purple die must contribute.",
  "Match every face to a name. Some of the faces have been replaced."),
 ("Procedural Knowledge Review", PRO, 'Y', 'Written', 3,
  "Red cannot be committed; use at least 3 different colors.",
  "Recite the procedure. Nobulous wrote it in a hurry and in the wrong order."),
 ("Unexpected Policy Debate", PRO, 'P', 'Demonstration', 3,
  "Commit at least 4 dice from at least 3 different colors. "
  "At least 1 Purple die must contribute.",
  "Nobody scheduled this debate. Everybody brought notes."),
 ("Nobulous&rsquo; Comprehensive Review", PRO, 'G', 'Practical', 2,
  "Commit at least 5 dice from at least 3 different colors.",
  "Nobulous has prepared questions. Nobulous has also prepared excuses."),
]


def _assert_shipped():
    """Hold this table against simulation/nap.py - order, subject, dot.

    A RECLASSIFICATION THAT ATTACHES A FORMAT TO THE WRONG CARD is the one
    error no later check would see: every deck would render, every count
    would be right, and the Written would simply be a different card. So the
    order is a rule here and not a tidiness, exactly as it is in
    build_aosfinale.py's ASSEMBLIES - with the difference that nothing deals
    these by nickname yet, which is the state that table was in on the day
    it turned out to matter.
    """
    bad = []
    if len(EXAMS) != len(nap.EXAMS):
        bad.append('%d cards against the model\'s %d' % (len(EXAMS), len(nap.EXAMS)))
    for i, (mine, theirs) in enumerate(zip(EXAMS, nap.EXAMS)):
        if (mine[1], mine[2]) != (theirs[0], theirs[1]):
            bad.append('card %d %r: %s/%s here, %s/%s in the model'
                       % (i, mine[0], mine[1], mine[2], theirs[0], theirs[1]))
    # every subject holds exactly one of each format
    for s in (ANA, ENG, PRO, THE):
        got = sorted(e[3] for e in EXAMS if e[1] == s)
        if got != sorted(FORMAT_SUCCESSES):
            bad.append('%s holds %s' % (s, got))
    # the knowledge sums the design document states
    for fmt, want in (('Written', 16), ('Demonstration', 12), ('Practical', 8)):
        got = sum(e[4] for e in EXAMS if e[3] == fmt)
        if got != want:
            bad.append('%s knowledge sums to %d, the design says %d' % (fmt, got, want))
    # Written must still be the lowest shipped Target in every subject
    for s in (ANA, ENG, PRO, THE):
        tgt = {e[3]: nap.EXAMS[i][2] for i, e in enumerate(EXAMS) if e[1] == s}
        if tgt['Written'] != min(tgt.values()):
            bad.append('%s: the Written is not the lowest shipped Target %s' % (s, tgt))
    if bad:
        raise AssertionError('build_napmaster.py disagrees with simulation/nap.py:\n  '
                             + '\n  '.join(bad))


def C(title, sub, body, ftr='', acc=None, flavor=''):
    f = ('<div class="ftr">%s</div>' % ftr) if ftr else ''
    fl = ('<div class="flavor c">%s</div>' % flavor) if flavor else ''
    st = ' style="--a:%s"' % acc if acc else ''
    cls = title_cls(title, CARD_SIZE)
    fit = hdr_fit(title, cls, CARD_SIZE)
    return ('<div class="card"%s><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">%s</div></div>'
            '<div class="body">%s<div class="spacer"></div>%s%s</div></div>'
            % (st, ' style="%s"' % fit if fit else '', cls, title, sub,
               body, fl, f))


def dotspan(c):
    return ('<span style="display:inline-block;width:2.8mm;height:2.8mm;border-radius:50%%;'
            'background:%s;border:.4pt solid #6b6459;vertical-align:-.4mm"></span>' % DOT[c])


NUM = ('<div style="text-align:center"><div style="font-size:21pt;font-weight:bold;'
       'color:%s;line-height:1">%d</div><div style="font-size:5.8pt;letter-spacing:.12em;'
       'text-transform:uppercase;color:#8a8272">%s</div></div>')

EXAM_FTR = ('Pay the knowledge before committing dice. Committed knowledge stays '
            'until this examination is complete, then returns at full value.')


def exam_card(name, subj, dot, fmt, know, restriction, flavor):
    body = ('<div class="row" style="gap:3.4mm;align-items:center">%s%s%s'
            '<div style="width:.6pt;height:11mm;background:#c9c0ae"></div>%s</div>'
            '<div class="txt">%s</div>'
            % (subj_icon(subj, '5.2mm'), dotspan(dot),
               NUM % ('#6b2f5a', know, 'Knowledge'),
               NUM % (ACC, FORMAT_SUCCESSES[fmt], 'Successes'),
               restriction))
    return C(name, '%s Examination &middot; %s' % (fmt, subj), body,
             EXAM_FTR, acc=ACC, flavor=flavor)


# -------------------------------------------------------- the Master Adept
#
# TWO CARDS, BOTH SINGLE-SIDED. The design calls for two; a double-sided
# pair would make the back a game face, and `duplex-deck-faces` is the note
# that says a deck dealt face down then shows a wrong state and hides
# nothing. The rotation is tracked with the dial chip on the printed track,
# which is a component the set already prints.
# A LANDSCAPE CARD'S BODY IS ABOUT 85 x 45mm, and the first draft of these
# two held an intro paragraph, a four-row table, a footer AND flavour text.
# It did not paginate - `.card` is position:absolute with overflow:hidden,
# so WeasyPrint OVERLAPPED the runs instead, and pdftotext read back
# "1onlyEoxuhtaruuns.t 1 available die". That is the same overflow family
# build_aosfinale.py's verify() exists for, seen from its ugliest side: the
# deck rendered, the face count was right, and the card was unreadable.
ROTATION_TEXT = [
    "Exhaust 1 die &mdash; Hard, Nobulous",
    "Exhaust 1 die &mdash; Standard, Hard, Nobulous",
    "Exhaust 1 die &mdash; Nobulous",
    "<b>Lose %d Health.</b> Reset to Rotation 1." % ROTATION_HP,
]


def adept_cards():
    rows = ''.join(
        '<tr><td style="font-weight:bold;color:%s;font-size:8.6pt;'
        'padding:.3mm 1.8mm .3mm 0;vertical-align:top">%d</td>'
        '<td style="font-size:7.4pt;line-height:1.2;padding:.3mm 0">%s</td></tr>'
        % (ADEPT_ACCENT, i + 1, t) for i, t in enumerate(ROTATION_TEXT))
    cycle = C("The Master Adept", "Master Adept &middot; Rotation cycle",
              '<table style="width:100%%;border-collapse:collapse">%s</table>' % rows,
              'Advance the chip one Rotation after each strategy roll. '
              'No success target: it cannot be attacked, only outrun.',
              acc=ADEPT_ACCENT)
    th = ('font-size:5.6pt;letter-spacing:.08em;text-transform:uppercase;'
          'color:#8a8272;font-weight:normal;padding-bottom:.4mm')
    hdr = ('<tr><th style="text-align:left;%s">Rung</th>'
           '<th style="%s">Align</th><th style="%s">Other</th>'
           '<th style="%s">Exhaust</th><th style="%s">Extra</th></tr>'
           % (th, th, th, th, th))
    body = ''.join(
        '<tr><td style="font-size:7.4pt;padding:.25mm 0;%s">%s</td>'
        '<td style="text-align:center;font-size:8pt;font-weight:bold;color:%s">%d</td>'
        '<td style="text-align:center;font-size:7.4pt">%d</td>'
        '<td style="text-align:center;font-size:7.4pt">%d</td>'
        '<td style="text-align:center;font-size:7.4pt">%s</td></tr>'
        % ('font-weight:bold' if r == 'Standard' else '', r, ADEPT_ACCENT,
           a, n, x, ('+%d' % su) if su else '&mdash;')
        for r, a, n, x, su in RUNGS)
    values = C("Preparation", "Master Adept &middot; Difficulty",
               '<table style="width:100%%;border-collapse:collapse">%s%s</table>'
               '<div class="txt sm" style="margin-top:1mm">A Credit is '
               '<b>Aligned</b> when its subject matches the examination. '
               'A committed die is worth %d.</div>' % (hdr, body, KNOWLEDGE_DIE),
               'Credits buy knowledge and nothing else.',
               acc=ADEPT_ACCENT)
    return [cycle, values]


# ----------------------------------------------------------------- checks
def _norm(t):
    """Tags out, entities resolved, whitespace collapsed.

    THE UNESCAPE IS LOAD-BEARING. The card table writes `&rsquo;` and
    `&middot;` and pdftotext emits the characters themselves, so a
    comparison without it never matches and reports a card as missing its
    own name - a failure that looks like a render bug and is not one.
    And the collapse keeps a phrase from encoding where a line wrapped,
    which is the trap build_aosfinale.py's _book_check fell into.
    """
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()


def _flat(path):
    import io
    return re.sub(r'\s+', ' ', io.open(path, encoding='utf-8').read())


def verify(label, faces, required):
    """Render the faces one per page and read each card's words back.

    `render_deck` returns how many faces it BUILT, which is not the same as
    how many printed correctly: `.card` is position:absolute with
    overflow:hidden, and WeasyPrint answers an overflow by PAGINATING it, so
    a card holding too much spills onto its neighbour and both are wrong
    while the count is right. This is build_aosfinale.py's verify(), and
    these cards carry two numbers and a restriction where the shipped ones
    carried one.
    """
    from weasyprint import HTML
    from gen import page
    html = ''.join('<div style="page-break-after:always">%s</div>' % c for c in faces)
    p = os.path.join(OUT, '_verify_%s.pdf' % label)
    HTML(string=page(html, ACCENT['NAP'], CARD_SIZE, '')).write_pdf(p)
    txt = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-layout', p, '-'],
                         capture_output=True, text=True, encoding='utf-8',
                         check=True).stdout
    pages = txt.split('\f')
    bad = []
    if len(pages) - 1 != len(faces):
        bad.append('%d faces produced %d pages' % (len(faces), len(pages) - 1))
    for i, want in enumerate(required):
        got = _norm(pages[i]) if i < len(pages) else ''
        for w in want:
            if _norm(w) not in got:
                bad.append('card %d is missing %r' % (i, _norm(w)[:48]))
    os.remove(p)
    if bad:
        raise AssertionError('%s: %s' % (label, '; '.join(bad)))
    print('   %s: each card\'s words on its own page' % label)


# THE DISCOUNT'S OWN SIGNATURE, not any sentence mentioning a Credit.
# 'Credit you earned' was in this tuple for one run and banned the book's
# OWN "every Credit you earned is available knowledge" - a phrase about the
# new mechanic, caught by a guard aimed at the old one. A negative check
# has to name what it bans narrowly enough that the replacement can still
# be described, which is harder than it sounds and is why the first draft
# of one usually fires on its author. Proved below to still reject the real
# regression.
_RETIRED = ('target by 1 for each', 'base Target', 'Base successes',
            'lose 1 Health for each success')


def _book_check():
    """The rulebook must state every number these cards print, and must not
    still state what they replaced.

    A PHRASE CHECK IS POSITIVE-ONLY, so the second half is the half that
    catches a leftover: the shipped Final Exam's Credit discount and its
    per-success Health loss are exactly the sentences a draft book written
    beside it would keep by accident.
    """
    flat = _flat(_BOOK)
    bad = []
    says = [
        ('<b>%d</b> examinations' % EXAMINATIONS, 'the examination count'),
        ('<b>%d</b> stacks' % STACKS, 'the stack count'),
        ('Rotation <b>%d</b>' % ROTATIONS, 'the rotation that costs Health'),
        ('lose <b>%d</b> Health' % ROTATION_HP, 'the Health price'),
    ]
    for phrase, what in says:
        if re.sub(r'\s+', ' ', phrase) not in flat:
            bad.append('%s: the book does not state it (%r)' % (what, phrase))
    # the twelve names and their formats
    for name, _s, _d, fmt, know, _r, _f in EXAMS:
        plain = _norm(name)
        if plain not in _norm(flat):
            bad.append('%r is on a card and not in the book' % plain)
    # every rung's four values, read back out of the book
    for r, a, n, x, s in RUNGS:
        row = re.search(r'<td>%s</td>\s*<td>(\d+)</td>\s*<td>(\d+)</td>'
                        r'\s*<td>(\d+)</td>\s*<td>([^<]+)</td>' % r, flat)
        if not row:
            bad.append('%s: no difficulty row in the book' % r)
            continue
        got = (int(row.group(1)), int(row.group(2)), int(row.group(3)),
               0 if row.group(4).strip() in ('\u2014', '&mdash;', '-') else int(row.group(4)))
        if got != (a, n, x, s):
            bad.append('%s: the book says %s, the cards say %s' % (r, got, (a, n, x, s)))
    # and must NOT still describe the exam these replace
    for phrase in _RETIRED:
        if phrase.lower() in flat.lower():
            bad.append('the book still says %r, which these cards replace' % phrase)
    if bad:
        raise AssertionError('rules/nap_finale_master.html disagrees with the cards:\n  '
                             + '\n  '.join(bad))
    print('   rulebook agrees with the cards: %d examinations, %d rungs, '
          '%d names, no retired wording' % (EXAMINATIONS, len(RUNGS), len(EXAMS)))


if __name__ == '__main__':
    _assert_shipped()
    print('shipped order, subjects and dots hold against simulation/nap.py')
    _book_check()

    faces = [exam_card(*e) for e in EXAMS]
    verify('Examinations', faces,
           [(n, '%d' % k, '%d' % FORMAT_SUCCESSES[f]) for n, _s, _d, f, k, _r, _fl in EXAMS])
    adept = adept_cards()
    verify('MasterAdept', adept, [('Master Adept',), ('Preparation', 'Aligned')])

    make_back('CardBack_NAPM_Exam', 'Master Adept', 'Examination', ACC, LANDSCAPE)
    print("Examinations", render_deck('NAPM_Examinations', faces, 'NAP', LANDSCAPE,
                                      back='CardBack_NAPM_Exam'))
    make_back('CardBack_NAPM_Adept', 'Master Adept', 'Reference', ADEPT_ACCENT, LANDSCAPE)
    print("Master Adept", render_deck('NAPM_MasterAdept', adept, 'NAP', LANDSCAPE,
                                     back='CardBack_NAPM_Adept'))

    # ONE BOOKLET, BUILT HERE AND NOT BY pack.py, which is the AoS draft
    # kit's arrangement and for its reason: adding NAPM to pack.GAMES makes
    # check_app_sync.py require each deck in catalog.json, and catalog.json
    # is written by build_catalog.py into playtest/dist/, the lab AGENTS.md
    # freezes. That registry is for the decks the SHIPPED game prints, and
    # this is a draft of an ending rules/nap.html does not describe.
    #
    # BUT A DECK IN NO BOOKLET IS A DECK NOBODY CAN PRINT, which is not a
    # theory here: the Wake-Up card was in build_bat.py, CARD_MANIFEST.txt,
    # tts/decks.py, the lab's catalog and bat.html's component list, and in
    # no print-and-play at all, because pack.py's GAMES is the one list that
    # decides what a player can print and nothing compared it. BAT shipped
    # 57 cards for a 58-card game while every registry check passed. Staying
    # out of GAMES is deliberate; being unprintable is not, so the booklet
    # is the price of the exemption and is built in the same breath as it.
    #
    # If the Master Adept is ever adopted, these decks join pack.GAMES in
    # the same change that rewrites rules/nap.html - and this merge goes,
    # exactly as the AoS one did on 2026-12-27.
    parts = ['NAPM_Examinations', 'NAPM_MasterAdept']
    try:
        from pypdf import PdfWriter
    except ImportError:
        print('Kit booklet SKIPPED (pypdf not installed); print the two '
              'per-deck _PnP.pdf files instead')
    else:
        w = PdfWriter()
        for stem in parts:
            src = os.path.join(OUT, '%s_PnP.pdf' % stem)
            assert os.path.exists(src), 'no PnP for %s' % stem
            w.append(src)
        dst = os.path.join(OUT, 'NAPM_Kit_PnP.pdf')
        with open(dst, 'wb') as fh:
            w.write(fh)
        print('Kit booklet', len(w.pages), 'pages ->', dst)
