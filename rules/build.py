"""Rebuild the rulebook PDFs from the HTML sources.

    python3 build.py            # every book, drafts included
    python3 build.py bat nap    # just those
    python3 build.py aos_finale_attrition

Needs WeasyPrint:  pip install weasyprint

On Windows WeasyPrint needs GTK's libraries on PATH, not just installed. With
miniforge they are already there, in Library/bin, and only PATH is missing:

    PATH="/c/Users/weeks/miniforge3/Library/bin:$PATH" python build.py

Verified on Windows 2026-10-28: all four books build, and the two unchanged
ones came out byte-identical to the committed PDFs.

The HTML files are the master copy. style.css controls every visual choice --
typeface, the two-column body, the colored section bars, the boxes, the tables.
Editing text in the HTML is safe: it is ordinary prose between tags.

Useful patterns already in the stylesheet:

    <h2>Section bar</h2>              full-width colored heading
    <h3>Sub-heading</h3>             accent-colored, no bar
    <ol class="seq"> <li>...         numbered steps with circled numerals
    <div class="box">                tinted callout
      <span class="lbl">Label</span> ... its small caps heading
    <div class="box warn">           the same callout in warning orange
    <table><tr><th>..  <tr><td>..    rules table
    <span class="sw P"></span>       a colored die pip: P B G Y R

Each file sets its own accent color in the <style> block at the top.

HOW MUCH ROOM EACH BOOK HAS LEFT, measured 2026-12-10 by growing .foot's
top margin until the footer breaks to a page of its own. It is a proxy for
slack on the last page, in millimetres of body text:

    BAT   +10mm
    NAP   +20mm     (was +1mm; see below)
    AoS   +14mm
    NRJ   +40mm or more

NAP WAS THE TIGHT ONE AND IS NOW THE SECOND LOOSEST. It had 1mm on
2026-12-10, held there only by cutting .foot's top margin to 3mm for that
book, and it had printed a page blank but for the footer before that. The
room was found in the PAGE MARGIN the same day, 11mm -> 9.5mm, and .foot
went back to the shared 5mm.

WHICH KNOB TO REACH FOR, measured on NAP that day:

    @page 11mm -> 9.5mm         +19mm   <- what was used
    line-height 1.30 -> 1.29    +18mm   <- works, and is refused here
    .box padding -0.2mm          +2mm
    h2/h3 margins -0.4mm         +1mm

LEADING PAYS AS WELL AS MARGIN AND IS NOT YOURS TO SPEND. It multiplies
across every line, so it looks like the obvious lever - 1.295 buys 2mm
and 1.29 buys 18, because at 1.29 a whole line comes free in the last
column. check_app_sync pins each book's line-height for exactly that
reason, and NAP's 8.6pt type is a recorded decision: the book fits at
8.3pt too, which would have made it the only one in the set set smaller.
BAT did trade its leading, 1.31 -> 1.25, and recorded the measurement in
its own style block - that is the bar.

So: margin first, and record what you measured in the book's own style
block. Do not reword the rules to make text fit - AGENTS.md says not to
change rules wording casually and the numbers in them are calibrated. A
further page with real content on it is also a fine answer.
"""
import sys, os, re
from weasyprint import HTML

HERE = os.path.dirname(os.path.abspath(__file__))
# THE FOUR SHIPPED BOOKS, AND THE ONE DRAFT UNDER THEM.
#
# A DRAFT BOOK THAT IS NOT BUILT HERE IS NOT CHECKED AT ALL. Both of these
# were rendered by hand before 2026-12-24 - a one-line weasyprint call in a
# shell - so neither got the footer-orphan question below, neither was
# rebuilt by `python build.py`, and nothing noticed when its HTML moved
# ahead of its PDF. The cost is the same one check_app_sync records against
# AoS_Rulebook.pdf on 2026-11-25: the HTML was right and the PDF a reader
# opens was a version behind, with no error anywhere.
#
# THEY ARE STILL NOT IN check_app_sync's RULEBOOK CHECKS, and that is not
# an oversight. Its _PAGES budget, its Chip Theory credit sweep and its
# PDF-matches-HTML comparison all name the four books the mod serves and
# the set ships. A draft has no page budget to hold - it is as long as the
# draft is - and it describes rules no card prints, so the number checks
# further down that file would be comparing a draft against the shipped
# generators and failing on purpose. What a draft DOES owe a reader is the
# attribution line and a last page with something on it, and that is
# exactly what this script asks of every key in here.
BOOKS = {
    'bat': 'BAT_Rulebook.pdf',
    'nap': 'NAP_Rulebook.pdf',
    'aos': 'AoS_Rulebook.pdf',
    'nrj': 'NRJ_Campaign_Supplement.pdf',
    # THE ATTRITION FINALE'S OWN BOOK IS GONE, 2026-12-27. It was
    # 'aos_finale_attrition' here for one day and a fifth Custom_PDF on the
    # table, and for that day AoS shipped TWO rulebooks that disagreed: the
    # one in the AoS box still described the stages ending, which no button
    # had started since 2026-12-26. A second book is the right shape for a
    # draft ending beside a shipped one and the wrong shape for THE ending,
    # so the finale moved into rules/aos.html and the book went. That is
    # also why AoS_Rulebook.pdf is 6 pages where its neighbours are 3:
    # check_app_sync.py's _PAGES carries the new budget with this reason.
    # THE MISSION DRAFT IS RETIRED, 2026-12-30, Jon's call. It was
    # keyed aos_mission_draft here, the whole mission rework written out as
    # rules prose - and the attrition finale
    # replaced that ending on 2026-12-26 while its construction half, the
    # three-element reprint, is approved and still unprinted. So half of it
    # described a game nobody plays and half a game nobody has printed, and
    # BOTH HALVES SHIPPED: deploy.py promotes rules/*.pdf, so the draft sat
    # in release/print and playtest/dist/assets beside AoS_Rulebook.pdf,
    # asking the reader for "8 Assembly cards - double-sided, the design on
    # the front and the Advanced Program it becomes on the back", which left
    # the print on 2026-12-27. Two AoS rulebooks in one release folder, the
    # longer one wrong about the components.
    #
    # THE HTML STAYS AND THE PDF GOES, which is the whole of the fix. The
    # hazard this comment used to warn about - an HTML drifting ahead of a
    # PDF nobody rebuilds - needs a PDF to drift ahead of. With no book
    # built from it the file is a design document like rules/AoS_REWORK.md,
    # and the reprint it argues for keeps its prose until the day aos.html
    # absorbs it.
    # THE NAP MASTER ADEPT DRAFT FINALE, 2026-12-28. A draft ending BESIDE
    # a shipped one, which is the shape a second book is right for - see the
    # AoS note above for the shape it is wrong for. It is here and NOT in
    # check_app_sync.py's _PAGES, credit sweep or PDF comparison, for the
    # reasons that file gives: those name the four books the set ships. What
    # being here buys is that `python build.py` rebuilds it, so its HTML
    # cannot drift ahead of its PDF the way AoS_Rulebook.pdf did on
    # 2026-11-25, and it gets the footer-orphan question asked of it.
    'nap_finale_master': 'NAP_Finale_Master_Adept.pdf',
}

FOOT = re.compile(r'<div class="foot">.*?</div>', re.S)


def footer_forces_a_page(src):
    """Does the footer break to a page it then has to itself?

    .foot is a column-span:all block at the end of the flow, so when the
    body fills its last page the footer goes to a new one and prints
    there ALONE - a page blank but for one line. NAP shipped that way on
    2026-12-10: cutting the FINF section shortened the book past the
    point where page 4 had any content of its own, and nothing said so.
    The PDF was valid, every other check passed, and only a reader
    turning the page could tell.

    ASKED BY BEHAVIOUR, NOT BY NAME. Render the book, then render it
    again with the footer cut out: if dropping the footer drops a page,
    that page existed only to carry it. No text extraction and no
    page-box internals - WeasyPrint exposes those only privately, as
    _page_box - and nothing a renamed class or a reworded footer can
    quietly satisfy. A last page with real content keeps its page either
    way and does not trip this.
    """
    html = open(src, encoding="utf-8").read()
    stripped, n = FOOT.subn("", html)
    if not n:
        # A MISSING FOOTER FAILS TOO, and not for symmetry. That block
        # carries "not affiliated with Chip Theory Games" - the line this
        # project relies on to be a fan expansion rather than a
        # reproduction. A book that loses it loses the disclaimer, and
        # "nothing to check" is the wrong answer to that: it is how a
        # check written only against the orphan case would have waived
        # itself the moment the footer it depends on went away.
        return True, "NO .foot BLOCK - the attribution line is gone"
    with_foot = len(HTML(string=html, base_url=src).render().pages)
    without = len(HTML(string=stripped, base_url=src).render().pages)
    if without < with_foot:
        return True, ("the footer breaks to page %d and is alone on it; "
                      "the body ends on page %d" % (with_foot, without))
    return False, "%d pages, footer shares the last one" % with_foot


want = [a.lower() for a in sys.argv[1:]] or list(BOOKS)
bad = 0
for key in want:
    if key not in BOOKS:
        print('unknown book:', key, '- choose from', ', '.join(BOOKS))
        continue
    src = os.path.join(HERE, key + '.html')
    out = os.path.join(HERE, BOOKS[key])
    HTML(src).write_pdf(out)
    print('%-4s %s -> %s' % (key, os.path.basename(src), os.path.basename(out)))
    orphan, why = footer_forces_a_page(src)
    if orphan:
        bad += 1
        print('     FOOTER  %s' % why)
        if why.startswith('the footer breaks'):
            print('     Find the room in %s.html - do not shave .foot'
                  ' further.' % key)
    else:
        print('     %s' % why)

if bad:
    print('')
    print('%d book(s) have a footer problem.' % bad)
sys.exit(1 if bad else 0)
