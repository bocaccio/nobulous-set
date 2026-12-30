"""Assemble the per-deck output into one print-and-play file per game.

    python3 pack.py

Reads the card manifests written by render_deck / render_duplex, cuts the cards
back out of the TTS sheets, and fills every page: nine cards to a sheet, mixing
decks rather than starting a new page for each one. Each page of fronts is
followed by its page of backs, with the columns mirrored, so the whole file
prints double-sided on a long-edge flip.

Landscape cards are the same size as the rest, only turned, so they are rotated
a quarter turn and share the same pages. Every page carries a label in its
bottom margin: "Page 3 - Front", "Page 3 - Back".

EVERY CARD ON A PAGE MUST BE THE SAME PIXEL SIZE. The page grid strides by
one card, so a card of any other size lands on top of its neighbour. The
cards are cut out of the TTS sheets, which fit_tts may have shrunk below
the size they were rendered at, so each one is scaled back to the size the
manifest records before it goes anywhere near a page.
"""
import json
import os

from PIL import Image

from gen import OUT, paginate, pnp_layout, stamp, write_pnp

# Deck order within each game; the label is what the contents file prints.
GAMES = {
    'BAT': [
        ('BAT_Encounters', 'Encounters'),
        # THE WAKE-UP SITS NEXT TO THE DECK IT HIDES IN, and it was in no
        # print-and-play at all until 2026-12-10. It is rendered on the
        # Experiment back exactly so it cannot be told from one face
        # down, and it was registered in every place a deck is
        # registered - the generator, CARD_MANIFEST.txt, tts/decks.py and
        # the lab's catalog - except this list, which is the only one
        # that decides what a player can PRINT. So every registry check
        # passed while BAT shipped 57 cards for a 58-card game, and the
        # card the Lab Phase ends on was not among them. The same
        # omission had already happened once, to the Prototyrant Systems
        # cards; check_app_sync.py now compares this list too.
        ('BAT_WakeUp', 'Wake-Up'),
        ('BAT_Upgrades', 'Splices'),
        ('BAT_Specimens', 'Specimens'),
        ('BAT_TyrantAttacks', 'Tyrant Attacks'),
        ('BAT_Rats', 'Lab Rats (A / B)'),
        ('BAT_Prototyrant', 'Prototyrant Systems (A / B)'),
    ],
    'NAP': [
        ('NAP_Tasks', 'Tasks'),
        ('NAP_Opportunities', 'Opportunities'),
        ('NAP_Setbacks', 'Setbacks'),
        # NAP_FinalExams WAS HERE AND IS A REPRINT, 2026-12-30.
        # NAPM_Examinations carries the same twelve exam names with new
        # formats, targets and knowledge costs, so printing both would put
        # two versions of one card in the booklet - the AoS Assembly decks
        # of 2026-12-27 exactly. It stays in tts/decks.py and in
        # simulation/nap.py, because startExam is kept and the published
        # NAP ladder was measured through it; it is simply not printed.
        # THE MASTER ADEPT'S TWO DECKS, ADOPTED 2026-12-30. They were a kit
        # with a booklet of their own for two days, out of this list on
        # purpose: being in GAMES makes check_app_sync.py require a
        # catalog.json entry, and catalog.json is written into the FROZEN
        # lab, which is not worth moving for a draft ending. rules/nap.html
        # describes this ending now, so the exemption's reason is gone and
        # a deck the book describes that a player cannot print is the
        # Wake-Up card again.
        ('NAPM_Examinations', 'Final Examinations'),
        ('NAPM_MasterAdept', 'Master Adept (2, double-sided)'),
        ('NAP_Apprentices', 'Apprentices (2 per card)'),
        ('NAP_Slots', 'Time Slots'),
    ],
    'AoS': [
        ('AoS_Limitations', 'Limitations'),
        ('AoS_Routine', 'Routine Programs'),
        ('AoS_Specialized', 'Specialized Programs'),
        ('AoS_Unstable', 'Unstable Programs'),
        ('AoS_Volatile', 'Volatile Programs'),
        # THE ASSEMBLIES ARE SINGLE-SIDED AND THE FINALE IS IN THE BOOKLET,
        # 2026-12-27. AoS_Assemblies - design front, finale stage back - left
        # the print with the ending that read those backs; rules/aos.html
        # describes the attrition finale now, so what a player prints is
        # build_aosfinale.py's four decks. They were exempt from this list
        # while they were a draft kit with its own merged booklet, which is
        # exactly how a deck ends up printed and unprintable.
        ('AoSF_Assemblies', 'Assemblies'),
        ('AoS_Technicians', 'Technicians (2 per card)'),
        ('AoS_ElementMats', 'Element mats'),
        ('AoSF_Missions', 'Missions'),
        ('AoSF_Threats', 'Threats (Approaching / Imminent)'),
        ('AoSF_Payload', 'Payload stack'),
    ],
    'NRJ': [
        ('NRJ_BAT_Protocols', 'Experimental Protocols'),
        ('NRJ_BAT_Modifications', 'Unauthorized Modifications'),
        ('NRJ_BAT_ResearchNotes', 'Research Notes'),
        ('NRJ_NAP_ImposterTasks', 'Imposter Tasks'),
        ('NRJ_NAP_FollowingSetbacks', 'Following Setbacks'),
        ('NRJ_NAP_DeviousOpportunities', 'Devious Opportunities'),
        ('NRJ_AoS_Interference', 'Nobulous Interference'),
        ('NRJ_AoS_CorruptedLimitations', 'Corrupted Limitations'),
        ('NRJ_AoS_BackdoorRoutines', 'Backdoor Routines'),
        # Single-sided since 2026-12-27, with the rest of the Assemblies.
        # Still filed under NRJ, because it is offered only in a Tier III
        # setup - the deck name says AoSF because build_aosfinale.py renders
        # it, and this list is what decides which booklet it prints in.
        ('AoSF_CovertAssembly', 'Covert Sensor Array (Tier III Assembly)'),
        ('NRJ_ImposterScenarios', 'Exhibits'),
        ('NRJ_Imposters', 'Imposters (A / B)'),
    ],
}


def cut(sheet, cols, rows, index, card=None):
    """One card out of a TTS sheet, at the size it was rendered.

    `card` is the manifest's full-resolution cell size. It differs from the
    sheet's own cell only for a deck fit_tts had to shrink, and then the
    full-resolution images are long gone, so scaling back up is the best
    that is left - it keeps the page grid honest, which matters more.
    """
    w, h = sheet.width // cols, sheet.height // rows
    col, row = index % cols, index // cols
    im = sheet.crop((col * w, row * h, (col + 1) * w, (row + 1) * h))
    if card and tuple(card) != (w, h):
        im = im.resize(tuple(card), Image.LANCZOS)
    return im


def deck_cards(stem):
    """[(front, back or None, label)] for one deck, plus its manifest."""
    mf = os.path.join(OUT, '%s_cards.json' % stem)
    if not os.path.exists(mf):
        return None, None
    m = json.load(open(mf, encoding='utf-8'))
    sheet = Image.open(os.path.join(OUT, m['sheet'])).convert('RGB')
    back_names = m['back'] if isinstance(m['back'], list) else ([m['back']] * m['count'] if m['back'] else [])
    cache = {}

    def back_image(stem):
        if stem not in cache:
            cache[stem] = Image.open(os.path.join(OUT, stem)).convert('RGB')
        return cache[stem]

    backs = back_image(m['back']) if isinstance(m['back'], str) else None
    card = m.get('card')
    out = []
    for i in range(m['count']):
        front = cut(sheet, m['cols'], m['rows'], i, card)
        if not back_names:
            back = None
        elif m['backIsSheet']:
            back = cut(backs, m['cols'], m['rows'], i, card)
        else:
            img = back_image(back_names[i])
            back = img if img.size == front.size else img.resize(front.size)
        out.append((front, back))
    return out, m


def build(game):
    """One stream of cards, nine to a page, fronts then their mirrored backs."""
    cards, missing = [], []
    for stem, label in GAMES[game]:
        deck, m = deck_cards(stem)
        if deck is None:
            missing.append(stem)
            continue
        for n, (front, back) in enumerate(deck, 1):
            if m['landscape']:
                # Same card, turned upright; front and back turn together so the
                # two sides still line up after cutting.
                front = front.rotate(90, expand=True)
                back = back.rotate(90, expand=True) if back is not None else None
            cards.append((front, back, label, n))

    pages, lines = [], []
    lay = pnp_layout(cards[0][0].size) if cards else None
    per = lay[2] * lay[3] if lay else 9
    for sheet_no, i in enumerate(range(0, len(cards), per), 1):
        chunk = cards[i:i + per]
        front_pg = paginate([c[0] for c in chunk], lay=lay)[0]
        stamp(front_pg, 'Page %d - Front' % sheet_no)
        pages.append(front_pg)
        if all(c[1] is not None for c in chunk):
            back_pg = paginate([c[1] for c in chunk], mirror=True, lay=lay)[0]
            stamp(back_pg, 'Page %d - Back' % sheet_no)
            pages.append(back_pg)
        span = []
        for label in dict.fromkeys(c[2] for c in chunk):
            nums = [c[3] for c in chunk if c[2] == label]
            span.append('%s %d-%d' % (label, nums[0], nums[-1]) if len(nums) > 1
                        else '%s %d' % (label, nums[0]))
        lines.append('  Page %-2d  %d cards  %s' % (sheet_no, len(chunk), ', '.join(span)))
    for stem in missing:
        lines.append('  MISSING  %s' % stem)
    out = os.path.join(OUT, 'NobulousSet_%s_PnP.pdf' % game)
    write_pnp(out, pages)
    return out, len(pages), lines


if __name__ == '__main__':
    report = []
    for g in ('BAT', 'NAP', 'AoS', 'NRJ'):
        out, pages, lines = build(g)
        print('%-4s %2d pages -> %s' % (g, pages, os.path.basename(out)))
        report.append('%s  (%d pages)' % (os.path.basename(out), pages))
        report += lines
        report.append('')
    # AND THE KIT BOOKLETS A PLAYER CAN ALSO PRINT. A kit deck is in no
    # GAMES above on purpose - being in GAMES makes check_app_sync.py
    # require a catalog.json entry, and catalog.json is written into the
    # FROZEN lab - so its booklet is merged by its own build script into
    # out/. This file is the only place that tells a player it exists, and
    # for four days it did not: the Master Adept's 14 cards were in the mod
    # and in no printable booklet. deploy.py's _check_kits() refuses to
    # promote a kit booklet this file does not name, so run pack.py AFTER
    # the kit builders.
    kits = sorted(f for f in os.listdir(OUT) if f.endswith('_Kit_PnP.pdf'))
    if kits:
        report.append('KIT BOOKLETS - draft components, printed the same way')
        for f in kits:
            try:
                from pypdf import PdfReader
                pages = len(PdfReader(os.path.join(OUT, f)).pages)
                report.append('%s  (%d pages)' % (f, pages))
            except Exception:
                report.append('%s' % f)
        report.append('')
    with open(os.path.join(OUT, 'PNP_CONTENTS.txt'), 'w') as f:
        f.write('PRINT AND PLAY CONTENTS\n'
                'Letter paper, 9 cards per page (3 x 3), poker size 63.5 x 88.9 mm.\n'
                'Print at 100%, scale to fit OFF.\n\n'
                'Pages alternate fronts and backs, labelled in the bottom margin:\n'
                'Page 1 - Front, then Page 1 - Back for those same nine cards. The\n'
                'back columns are mirrored, so print double-sided and flip on the\n'
                'LONG edge.\n\n')
        f.write('\n'.join(report))
    print('contents ->', os.path.join(OUT, 'PNP_CONTENTS.txt'))
