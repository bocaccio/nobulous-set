"""Draft Assemblies and missions for the attrition finale.

DRAFT, 2026-12-26. Builds AoSF_* decks beside the shipped AoS decks and
the AoSD_* draft kit, and changes none of them. Rules: rules/AoS_FINALE_ATTRITION_V2.md. Run it from
generator/, like the other build scripts.

It holds its own card table on purpose: aos.ASSEMBLIES still carries the
backs that the shipped stages finale resolves, and check_app_sync.py reads it.
"""
from gen import (render_deck, make_back, hdr_fit, title_cls, PORTRAIT, ACCENT, DOT)
from aos import ASSEMBLY_FLAVOR
from aos_faces import ASSEMBLY_CSS

ACC = '#8a5a20'      # build_aos.DECK_ACCENT['Advanced']; that module builds on import

# (name, build slots, effect name, effect text)
ASSEMBLIES = [
    ("Drive Train", "PY", "Momentum",
     "Skip Advance this turn. Recover 2 dice."),
    ("Balance Gyro", "PG", "Steady",
     "Gain 2 HP."),
    ("Sensor Array", "BY", "Early Warning",
     "Flip 2 Imminent threats to Approaching."),
    ("Articulated Arm", "GY", "Extra Hands",
     "On your next mission, you may spend up to 2 extra Programs from any of your Assemblies."),
    ("Traction Module", "PB", "Fresh Treads",
     "Recover 6 dice."),
    ("Control Array", "BGY", "Fine Control",
     "+1 STR for the rest of the finale."),
    ("Power Regulator", "BGP", "Steady Current",
     "+1 REC for the rest of the finale. Recover 4 dice now."),
    ("Load Frame", "PYB", "Reinforce",
     "Return 1 discarded Payload card. Flip 2 Imminent threats to Approaching."),
]
COVERT = ("Covert Sensor Array", "BY", "Early Warning",
          "Flip 2 Imminent threats to Approaching.")

FTR = ('Use once, after completing a mission with a Program from this Assembly. '
       'Turn this card sideways when used.')

# Same header and body sizes as build_aos.BIG, plus the effect block.
CSS = ('.hdr .t{font-size:11.6pt}.hdr .s{font-size:6.8pt}' + ASSEMBLY_CSS +
       '.slots{gap:2.8mm;margin-top:1.4mm}.slothint{margin-top:1.8mm}'
       '.fx{flex:none;margin-top:1.4mm;border:.8pt solid var(--a);border-radius:1.6mm;'
       'padding:1.7mm 2mm;background:#f3ead9}'
       '.fx b{display:block;font-size:9pt;margin-bottom:.6mm;color:var(--a)}'
       '.fx span{display:block;font-size:8.4pt;line-height:1.26}')


def card(name, slots, fx, text):
    assert len(set(slots)) == len(slots), '%s asks one color twice' % name
    cls = title_cls(name, PORTRAIT, 'aos')
    fit = hdr_fit(name, cls, PORTRAIT, 'aos')
    rings = ''.join('<div class="slot" style="--c:%s"></div>' % DOT[c] for c in slots)
    return ('<div class="card" style="--a:%s"><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">Assembly &middot; %d Programs</div></div><div class="body">'
            '<div class="sub">Build</div><div class="slots">%s</div>'
            '<div class="txt c slothint">Install a Program that survived its run.</div>'
            '<div class="sub" style="margin-top:2.6mm">Finale effect</div>'
            '<div class="fx"><b>%s</b><span>%s</span></div>'
            '<div class="spacer"></div><div class="flavor">%s</div>'
            '<div class="ftr">%s</div></div></div>'
            % (ACC, ' style="%s"' % fit if fit else '', cls, name, len(slots),
               rings, fx, text, ASSEMBLY_FLAVOR[name][0], FTR))


# (target, name, when it applies, text, flavor). Names and Targets are the
# draft kit's (build_aosdraft.MISSIONS); the text is not, because most of it
# referred to rules this finale does not have.
MISSIONS = [
    (5, "Dead Weight", "When revealed",
     "Flip the rightmost Approaching threat to Imminent.",
     "It has not moved in years. Nobulous takes this as a sign of commitment."),
    (6, "Sealed Corridor", "Restriction",
     "You may not commit <b>purple</b> dice to this mission.",
     "The door is rated for anything heavy. Nobody rated it for patience."),
    (6, "The Long Haul", "When revealed",
     "Set this mission aside and reveal another. Attempt it after all other missions.",
     "It is only one more trip. It has been only one more trip since noon."),
    (7, "Precision Extraction", "Restriction",
     "You get only <b>1</b> STR roll for this mission, whatever your STR.",
     "One steady motion, says Nobulous, demonstrating with a teacup he no longer has."),
    (7, "Service Tunnel", "On success",
     "Flip 1 Imminent threat to Approaching.",
     "It appears on no map, which Nobulous considers the best thing about it."),
    (8, "Hard Shoulder", "On success",
     "Skip Advance this turn.",
     "A place to stop safely, provided nothing else has the same idea."),
    (8, "Open Ground", "On success",
     "Recover 3 dice.",
     "No cover, no walls, and nothing left for the automaton to walk through."),
    (9, "Point of No Return", "On failure",
     "Lose <b>2</b> HP instead of 1.",
     "There is a sign. It faces the other way."),
]

MISSION_FTR = ('You may spend 1 Program: Regulated 3, Overheated 2. Roll dice '
               'for the rest. If you fail, lose 1 HP.')


def mission(target, name, when, text, flavor):
    cls = title_cls(name, PORTRAIT, 'aos')
    fit = hdr_fit(name, cls, PORTRAIT, 'aos')
    return ('<div class="card" style="--a:%s"><div class="hdr"%s><div class="t%s">%s</div>'
            '<div class="s">Mission</div></div><div class="body">'
            '<div class="c" style="margin-top:2mm"><div style="font-size:7pt;'
            'letter-spacing:.18em;text-transform:uppercase;color:#6b6257">Target</div>'
            '<div style="font-size:30pt;line-height:1.02;font-weight:700;'
            'color:var(--a)">%d</div></div>'
            '<div class="sub" style="margin-top:3mm">%s</div>'
            '<div class="txt" style="margin-top:.6mm;font-size:9.4pt">%s</div>'
            '<div class="spacer"></div><div class="flavor">%s</div>'
            '<div class="ftr">%s</div></div></div>'
            % (ACC, ' style="%s"' % fit if fit else '', cls, name, target,
               when, text, flavor, MISSION_FTR))


if __name__ == '__main__':
    make_back('CardBack_AoSF_Assembly', 'AoS', 'Assembly', ACCENT['AoS'])
    print('Assemblies', render_deck('AoSF_Assemblies', [card(*a) for a in ASSEMBLIES],
                                    'AoS', PORTRAIT, CSS, back='CardBack_AoSF_Assembly'))
    print('Covert', render_deck('AoSF_CovertAssembly', [card(*COVERT)],
                                'AoS', PORTRAIT, CSS, back='CardBack_AoSF_Assembly'))
    make_back('CardBack_AoSF_Mission', 'AoS', 'Mission', ACC)
    print('Missions', render_deck('AoSF_Missions', [mission(*m) for m in MISSIONS],
                                  'AoS', PORTRAIT, CSS, back='CardBack_AoSF_Mission'))
