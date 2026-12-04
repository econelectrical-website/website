"""Hero illustration for the farm solar page: a Yorkshire farmyard at first light. A cattle shed with
its roof full of panels, a dairy with a smaller array, grain silos, battery storage and the pole that
takes the surplus to the grid, linked by animated energy lines. Drawn from scratch as SVG, in the same
hand as the home solar illustration so the two pages belong together.

Nothing here is a photograph of a real farm or a real installation, and the page never says it is."""
import random

W, H = 1600, 1000
VIEW = (140, 150, 1460, 800)   # the framed crop used on the page
GROUND = 752

# The shed: five bays, long side to the viewer. Eave line, and the roof plane leaning away.
SHED = (360, 1000)
EAVE = 520
BAYS = [360, 488, 616, 744, 872, 1000]
ROOF = ((338, 520), (1022, 520), (404, 366), (956, 366))        # eave left, eave right, ridge left, ridge right
DAIRY = (1212, 1432)
DAIRY_EAVE = 612
DAIRY_ROOF = ((1200, 612), (1444, 612), (1230, 556), (1414, 556))


def poly(points):
    return ' '.join('%.1f,%.1f' % p for p in points)


def plane(b0, b1, t0, t1):
    """A point on a roof plane: u runs along the eave, v from the eave up to the ridge."""
    def pt(u, v):
        bx, by = b0[0] + (b1[0] - b0[0]) * u, b0[1] + (b1[1] - b0[1]) * u
        tx, ty = t0[0] + (t1[0] - t0[0]) * u, t0[1] + (t1[1] - t0[1]) * u
        return bx + (tx - bx) * v, by + (ty - by) * v
    return pt


def panels(pt, cols, rows, ua, ub, va, vb, gu, gv, cells=(6, 3)):
    pw = (ub - ua - (cols - 1) * gu) / cols
    ph = (vb - va - (rows - 1) * gv) / rows
    out = []
    for j in range(rows):
        for i in range(cols):
            u0 = ua + i * (pw + gu)
            v0 = va + j * (ph + gv)
            u1, v1 = u0 + pw, v0 + ph
            out.append('<polygon class="pv" points="%s"/>' % poly([pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)]))
            lines = []
            for k in range(1, cells[0]):
                uu = u0 + pw * k / cells[0]
                lines.append('M%.1f %.1fL%.1f %.1f' % (pt(uu, v0) + pt(uu, v1)))
            for k in range(1, cells[1]):
                vv = v0 + ph * k / cells[1]
                lines.append('M%.1f %.1fL%.1f %.1f' % (pt(u0, vv) + pt(u1, vv)))
            out.append('<path class="cell" d="%s"/>' % ''.join(lines))
    area = [pt(ua, va), pt(ub, va), pt(ub, vb), pt(ua, vb)]
    return ''.join(out), poly(area)


def stars(seed=11, n=34):
    rnd = random.Random(seed)
    s = []
    for _ in range(n):
        x, y = rnd.uniform(150, 1000), rnd.uniform(150, 380)
        r = rnd.choice([0.8, 1.0, 1.2, 1.4])
        o = rnd.uniform(0.15, 0.6) * (1 - (y - 150) / 400)
        s.append('<circle cx="%.0f" cy="%.0f" r="%s" opacity="%.2f"/>' % (x, y, r, o))
    return ''.join(s)


def boarding(x0, x1, y0, y1, step=8):
    """Yorkshire boarding: upright boards with a gap between each, which is how these sheds breathe."""
    return ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x, y0, x, y1) for x in range(x0 + step, x1, step))


def stone_wall(x0, x1, top, courses=4, h=15, seed=5):
    """A dry stone wall: courses of odd sized stones with a row of upright copes on top."""
    rnd = random.Random(seed * 1000 + x0)
    out = []
    shades = ['#1b211c', '#20271f', '#252c25', '#1e241e', '#2a3129', '#222a23']
    for c in range(courses):
        y = top + c * h
        x = x0 - rnd.uniform(0, 14)
        while x < x1:
            w = rnd.uniform(16, 36)
            a, b = max(x, x0), min(x + w, x1)
            if b - a > 3:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3.5" fill="%s"/>' % (
                    a, y + 0.8, b - a - 1.6, h - 1.6, rnd.choice(shades)))
            x += w
    x = x0
    while x < x1 - 4:
        w = rnd.uniform(7, 11)
        hh = rnd.uniform(11, 15)
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s"/>' % (
            x, top - hh + 1, min(w, x1 - x) - 1.2, hh, rnd.choice(shades)))
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="1.4" rx="0.7" fill="#f3c886" opacity="0.16"/>' % (
            x + 1, top - hh + 1.4, max(min(w, x1 - x) - 3.2, 1)))
        x += w
    return ''.join(out)


def bale(cx, cy, r=24):
    rings = ''.join('<circle cx="%d" cy="%d" r="%.1f"/>' % (cx, cy, r * k) for k in (0.78, 0.56, 0.34, 0.14))
    return ('<circle cx="%d" cy="%d" r="%d" fill="url(#{p}-bale)"/>'
            '<g fill="none" stroke="#1d1509" stroke-width="1.3" opacity="0.7">%s</g>'
            '<path d="M%.1f %.1fA%d %d 0 0 1 %.1f %.1f" fill="none" stroke="#f3c886" stroke-width="1.6" opacity="0.5" stroke-linecap="round"/>'
            ) % (cx, cy, r, rings, cx - r * 0.72, cy - r * 0.69, r, r, cx + r * 0.72, cy - r * 0.69)


def tractor(x, y):
    """A tractor in silhouette against the lit shed, nose to the right. (x, y) is the ground under the back wheel."""
    return f'''<g transform="translate({x} {y}) scale(0.74)">
  <path d="M24 -62 H152 Q160 -62 160 -54 V-36 H24Z" fill="#0b0907"/>
  <path d="M78 -62 V-80 Q78 -84 82 -84 L148 -78 Q154 -77 154 -71 V-62Z" fill="#0b0907"/>
  <path d="M18 -62 V-120 Q18 -126 24 -126 H72 Q77 -126 79 -121 L88 -84 V-62Z" fill="#0b0907"/>
  <path d="M12 -132 H86 Q90 -132 90 -128 V-126 H12Z" fill="#0b0907"/>
  <path d="M26 -118 H50 V-78 H26Z M56 -118 H71 L80 -80 V-78 H56Z" fill="#ffd596" opacity="0.5"/>
  <rect x="96" y="-112" width="5" height="32" rx="2" fill="#0b0907"/><rect x="94.5" y="-118" width="8" height="8" rx="2" fill="#0b0907"/>
  <rect x="160" y="-56" width="9" height="18" rx="2" fill="#0b0907"/>
  <path d="M-6 -44 A46 46 0 0 1 84 -52 L74 -44 A36 36 0 0 0 4 -40Z" fill="#0b0907"/>
  <circle cx="40" cy="-38" r="38" fill="#0b0907"/><circle cx="40" cy="-38" r="17" fill="#2b2014"/><circle cx="40" cy="-38" r="6" fill="#0b0907"/>
  <circle cx="132" cy="-24" r="24" fill="#0b0907"/><circle cx="132" cy="-24" r="10" fill="#2b2014"/><circle cx="132" cy="-24" r="3.5" fill="#0b0907"/>
  <circle cx="50" cy="-136" r="3.6" fill="#ffb648"/>
</g>'''


def cow_body(x, y):
    """The dark bulk of a cow standing behind the feed barrier. (x, y) is the middle of her muzzle."""
    return ('<path d="M%d %dq-3 -38 30 -40q33 2 30 40l-4 34h-52z" fill="#0d0b09"/>'
            '<path d="M%d %dq9 -9 20 -6q5 7 -3 13q-11 4 -17 -7z" fill="#efe8d8" opacity="0.88"/>'
            '<path d="M%d %dq7 -3 10 4q-1 8 -8 8q-6 -4 -2 -12z" fill="#efe8d8" opacity="0.88"/>'
            ) % (x - 30, y - 28, x - 22, y - 50, x + 13, y - 36)


def cow_head(x, y):
    """Her head, through the barrier and down to the feed, seen from the front."""
    return f'''<g transform="translate({x} {y})">
  <ellipse cx="-20" cy="-41" rx="9.5" ry="4.6" transform="rotate(-16 -20 -41)" fill="#2b2420"/>
  <ellipse cx="20" cy="-41" rx="9.5" ry="4.6" transform="rotate(16 20 -41)" fill="#2b2420"/>
  <rect x="-25" y="-40" width="4" height="5.4" rx="1" fill="#e9c24a"/><rect x="21" y="-40" width="4" height="5.4" rx="1" fill="#e9c24a"/>
  <path d="M-13 -44 Q-14 -51 0 -52 Q14 -51 13 -44 L8.5 -8 Q8 3 0 4 Q-8 3 -8.5 -8Z" fill="#1a1613"/>
  <path d="M-3 -48 Q0 -50 3 -48 L5 -15 Q0 -11 -5 -15Z" fill="#efe8d8"/>
  <ellipse cx="0" cy="-3" rx="8" ry="5.6" fill="#c9b79c"/>
  <circle cx="-3" cy="-3" r="1.1" fill="#3b2f25"/><circle cx="3" cy="-3" r="1.1" fill="#3b2f25"/>
  <circle cx="-7.6" cy="-31" r="1.4" fill="#f3c886" opacity="0.75"/><circle cx="7.6" cy="-31" r="1.4" fill="#f3c886" opacity="0.75"/>
</g>'''


def silo(x, w, top, p, ladder=False):
    """A corrugated grain silo standing on the yard, lit down its right side by the low sun."""
    cx = x + w / 2
    rings = ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (x, yy, x + w, yy) for yy in range(top + 9, GROUND, 9))
    lad = ''
    if ladder:
        lx = x + 12
        lad = ('<g stroke="#0c100d" stroke-width="1.6" opacity="0.85"><line x1="%d" y1="%d" x2="%d" y2="%d"/><line x1="%d" y1="%d" x2="%d" y2="%d"/>%s</g>'
               % (lx, top - 8, lx, GROUND, lx + 9, top - 8, lx + 9, GROUND,
                  ''.join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (lx, yy, lx + 9, yy) for yy in range(top, GROUND, 9))))
    return (f'<rect x="{x}" y="{top}" width="{w}" height="{GROUND - top}" fill="url(#{p}-steel)"/>'
            f'<g stroke="#0a0e0b" stroke-width="1" opacity="0.32">{rings}</g>'
            f'<polygon points="{x - 4},{top} {cx},{top - 34} {x + w + 4},{top}" fill="url(#{p}-cone)"/>'
            f'<polygon points="{cx},{top - 34} {x + w + 4},{top} {cx + w * 0.16},{top}" fill="#f3c886" opacity="0.2"/>'
            f'<rect x="{cx - 5}" y="{top - 41}" width="10" height="8" rx="2" fill="#2a312c"/>'
            f'<rect x="{x - 4}" y="{top - 1}" width="{w + 8}" height="4" fill="#0c100d"/>'
            f'<rect x="{x + w - 5}" y="{top + 3}" width="3" height="{GROUND - top - 3}" fill="#f3c886" opacity="0.28"/>'
            + lad)


def flow(d):
    return '<path class="flow-glow" d="%s"/><path class="flow-base" d="%s"/><path class="flow" d="%s"/>' % (d, d, d)


def farm_energy_svg(labels=True, pid='fe', cls='farm-art', crop=True):
    p = pid
    shed_pt = plane(*ROOF)
    pv, area = panels(shed_pt, 16, 3, 0.03, 0.97, 0.1, 0.92, 0.0052, 0.036)
    dairy_pt = plane(*DAIRY_ROOF)
    pv2, area2 = panels(dairy_pt, 6, 2, 0.07, 0.93, 0.14, 0.9, 0.012, 0.06, cells=(4, 2))
    vb = '%d %d %d %d' % VIEW if crop else '0 0 %d %d' % (W, H)
    lab = ''
    if labels:
        def label(x, y, text, lx, ly):
            w = len(text) * 13 + 50
            bx = x - w / 2
            return ('<g class="hl"><path class="lead" d="M%.0f %.0fL%.0f %.0f"/><circle class="ldot" cx="%.0f" cy="%.0f" r="4.5"/>'
                    '<rect class="lpill" x="%.0f" y="%.0f" width="%.0f" height="40" rx="20"/>'
                    '<circle class="lmark" cx="%.0f" cy="%.0f" r="5"/>'
                    '<text class="ltext" x="%.0f" y="%.0f">%s</text></g>') % (
                x, y + 20, lx, ly, lx, ly, bx, y, w, bx + 22, y + 20, bx + 36, y + 26.5, text)
        lab = (label(680, 252, 'SOLAR ON THE BARN ROOF', 680, 404)
               + label(292, 560, 'BATTERY STORAGE', 286, 676)
               + label(1092, 404, 'GRAIN DRYING', 1092, 520)
               + label(1322, 470, 'MILKING AND COOLING', 1322, 584)
               + label(1440, 340, 'EXPORT TO THE GRID', 1516, 500))
    x0, x1 = SHED
    cols = ''.join('<rect x="%d" y="%d" width="6" height="%d"/>' % (b - 3, EAVE + 10, GROUND - EAVE - 10) for b in BAYS)
    lamps = ''.join('<circle cx="%d" cy="%d" r="2.4"/>' % (b, EAVE + 17) for b in BAYS)
    lamp_glow = ''.join('<ellipse cx="%d" cy="%d" rx="10" ry="16"/>' % (b, EAVE + 31) for b in BAYS)
    plinth_joints = ''.join('<line x1="%d" y1="664" x2="%d" y2="%d"/>' % (x, x, GROUND) for x in (424, 936))
    barrier = ''.join('<line x1="%d" y1="690" x2="%d" y2="744"/>' % (x, x) for x in (752, 808, 864))
    return f'''<svg class="{cls}" viewBox="{vb}" role="img" aria-label="Illustration of a Yorkshire farmyard at first light: a cattle shed with solar panels across its roof, a dairy, grain silos, battery storage and a power line, all linked as one energy system" xmlns="http://www.w3.org/2000/svg">
<defs>
  <linearGradient id="{p}-sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#040605"/><stop offset="0.3" stop-color="#0a110d"/><stop offset="0.47" stop-color="#17211a"/><stop offset="0.56" stop-color="#333624"/><stop offset="0.62" stop-color="#6b5530"/><stop offset="0.66" stop-color="#9a733a"/><stop offset="1" stop-color="#1a2219"/>
  </linearGradient>
  <radialGradient id="{p}-dawn" gradientUnits="userSpaceOnUse" cx="1478" cy="620" r="860"><stop offset="0" stop-color="#ffd596" stop-opacity="0.7"/><stop offset="0.14" stop-color="#f0b46a" stop-opacity="0.38"/><stop offset="0.46" stop-color="#b8834a" stop-opacity="0.13"/><stop offset="1" stop-color="#b8834a" stop-opacity="0"/></radialGradient>
  <radialGradient id="{p}-sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff6de"/><stop offset="0.7" stop-color="#ffe2a8"/><stop offset="1" stop-color="#f6c27a"/></radialGradient>
  <radialGradient id="{p}-sage" cx="0.22" cy="0.2" r="0.5"><stop offset="0" stop-color="#9eca84" stop-opacity="0.12"/><stop offset="1" stop-color="#9eca84" stop-opacity="0"/></radialGradient>
  <linearGradient id="{p}-field" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101d13"/><stop offset="1" stop-color="#050906"/></linearGradient>
  <linearGradient id="{p}-yard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c221d"/><stop offset="1" stop-color="#111611"/></linearGradient>
  <linearGradient id="{p}-wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#222a24"/><stop offset="1" stop-color="#151a17"/></linearGradient>
  <linearGradient id="{p}-conc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#343b35"/><stop offset="1" stop-color="#1f2520"/></linearGradient>
  <linearGradient id="{p}-timber" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4d3a27"/><stop offset="1" stop-color="#2e2318"/></linearGradient>
  <linearGradient id="{p}-roof" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0c100e"/><stop offset="1" stop-color="#1c2320"/></linearGradient>
  <linearGradient id="{p}-pv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141c26"/><stop offset="1" stop-color="#070b10"/></linearGradient>
  <linearGradient id="{p}-sheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0.1" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.4" stop-color="#d6e6ff" stop-opacity="0.1"/><stop offset="0.52" stop-color="#ffffff" stop-opacity="0.02"/><stop offset="0.86" stop-color="#f0b46a" stop-opacity="0.3"/><stop offset="1" stop-color="#ffd596" stop-opacity="0.4"/></linearGradient>
  <linearGradient id="{p}-warm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd596"/><stop offset="0.55" stop-color="#e9a95c"/><stop offset="1" stop-color="#b9763a"/></linearGradient>
  <linearGradient id="{p}-warm2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3c886"/><stop offset="1" stop-color="#a8682f"/></linearGradient>
  <linearGradient id="{p}-stone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3f37"/><stop offset="1" stop-color="#21261f"/></linearGradient>
  <linearGradient id="{p}-steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1a211c"/><stop offset="0.5" stop-color="#333c36"/><stop offset="0.86" stop-color="#57574a"/><stop offset="1" stop-color="#8a7a58"/></linearGradient>
  <linearGradient id="{p}-cone" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#141a16"/><stop offset="0.6" stop-color="#2c342f"/><stop offset="1" stop-color="#6b644c"/></linearGradient>
  <linearGradient id="{p}-unit" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#dfe4e1"/><stop offset="1" stop-color="#aab3ad"/></linearGradient>
  <radialGradient id="{p}-bale" cx="0.5" cy="0.3" r="0.8"><stop offset="0" stop-color="#8a6730"/><stop offset="1" stop-color="#2e2110"/></radialGradient>
  <radialGradient id="{p}-vig" cx="0.5" cy="0.45" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>
  <filter id="{p}-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="{p}-soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
  <filter id="{p}-haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="26"/></filter>
</defs>
<style>
  .{cls} .pv {{ fill: url(#{p}-pv); stroke: #020406; stroke-width: 1.5; }}
  .{cls} .cell {{ fill: none; stroke: #1b2633; stroke-width: 0.7; opacity: 0.8; }}
  .{cls} .slat line {{ stroke: #241b12; stroke-width: 2.2; }}
  .{cls} .flow {{ fill: none; stroke: #c4e8ab; stroke-width: 3; stroke-linecap: round; stroke-dasharray: 2 16; animation: {p}-flow 1.6s linear infinite; }}
  .{cls} .flow-base {{ fill: none; stroke: #9eca84; stroke-width: 3; stroke-linecap: round; opacity: 0.3; }}
  .{cls} .flow-glow {{ fill: none; stroke: #9eca84; stroke-width: 10; stroke-linecap: round; opacity: 0.25; filter: url(#{p}-soft); }}
  .{cls} .lead {{ stroke: rgba(158, 202, 132, 0.6); stroke-width: 1.5; stroke-dasharray: 3 5; }}
  .{cls} .ldot, .{cls} .lmark {{ fill: #9eca84; }}
  .{cls} .lpill {{ fill: rgba(6, 8, 6, 0.84); stroke: rgba(255, 255, 255, 0.22); stroke-width: 1.2; }}
  .{cls} .ltext {{ fill: #ffffff; font: 700 17px/1 "Manrope Local", "Manrope", Arial, sans-serif; letter-spacing: 1.6px; }}
  .{cls} .twinkle {{ animation: {p}-tw 4s ease-in-out infinite alternate; }}
  .{cls} .sunrise {{ animation: {p}-sun 6s ease-in-out infinite alternate; }}
  @keyframes {p}-flow {{ to {{ stroke-dashoffset: -36; }} }}
  @keyframes {p}-tw {{ from {{ opacity: 0.4; }} to {{ opacity: 1; }} }}
  @keyframes {p}-sun {{ from {{ opacity: 0.8; }} to {{ opacity: 1; }} }}
  @media (prefers-reduced-motion: reduce) {{ .{cls} .flow, .{cls} .twinkle, .{cls} .sunrise {{ animation: none; }} }}
</style>
<rect width="{W}" height="{H}" fill="url(#{p}-sky)"/>
<rect width="{W}" height="{H}" fill="url(#{p}-sage)"/>
<g fill="#f4efe2" class="twinkle">{stars()}</g>
<rect class="sunrise" width="{W}" height="{H}" fill="url(#{p}-dawn)"/>
<!-- the sun coming up behind the far hill -->
<circle cx="1478" cy="616" r="130" fill="#ffd596" opacity="0.34" filter="url(#{p}-haze)"/>
<circle cx="1478" cy="616" r="42" fill="url(#{p}-sun)"/>
<g fill="none" stroke="#0a100b" stroke-width="2" stroke-linecap="round" opacity="0.75"><path d="M880 372q8 -8 16 0q8 -8 16 0"/><path d="M938 344q6 -6 12 0q6 -6 12 0"/><path d="M846 404q5 -5 10 0q5 -5 10 0"/></g>
<!-- hills, far to near -->
<path d="M0 650 C170 606 300 628 450 612 C620 594 760 640 930 620 C1090 602 1190 664 1330 650 C1440 640 1520 612 1600 620 V1000 H0Z" fill="#162219"/>
<g fill="none" stroke="#0b130d" stroke-width="2" opacity="0.7"><path d="M150 640 C300 622 380 640 520 628"/><path d="M1060 628 C1140 640 1200 664 1300 660"/><path d="M1380 648 C1460 634 1520 624 1600 628"/></g>
<g fill="#0b130d"><circle cx="262" cy="622" r="12"/><circle cx="280" cy="618" r="14"/><circle cx="560" cy="604" r="10"/><circle cx="574" cy="600" r="12"/></g>
<path d="M0 704 C200 676 340 698 520 684 C720 668 900 694 1080 678 C1260 662 1420 688 1600 674 V1000 H0Z" fill="#0d170f"/>
<ellipse cx="820" cy="712" rx="900" ry="24" fill="#f4e6c4" opacity="0.1" filter="url(#{p}-haze)"/>
<g fill="#070d09">
  <circle cx="176" cy="590" r="74"/><circle cx="232" cy="536" r="62"/><circle cx="170" cy="500" r="56"/><circle cx="214" cy="640" r="56"/><rect x="186" y="620" width="12" height="140"/>
  <circle cx="1596" cy="668" r="34"/><circle cx="1578" cy="700" r="26"/>
</g>
<!-- field, yard and the lane in front -->
<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#{p}-field)"/>
<path d="M232 {GROUND} H1568 L1600 806 H200Z" fill="url(#{p}-yard)"/>
<rect x="232" y="{GROUND}" width="1336" height="2" fill="#39433b" opacity="0.8"/>
<path d="M1004 806 L1100 806 L1124 846 L986 846Z" fill="#141913"/>
<path d="M974 908 L1136 908 L1182 1000 L930 1000Z" fill="#141913"/>
<ellipse cx="640" cy="786" rx="330" ry="34" fill="#e3a75a" opacity="0.2" filter="url(#{p}-glow)"/>
<ellipse cx="1320" cy="782" rx="150" ry="22" fill="#e3a75a" opacity="0.14" filter="url(#{p}-glow)"/>
<!-- grid pole -->
<g>
  <rect x="1513" y="498" width="7" height="{GROUND - 498}" fill="#17130e"/>
  <rect x="1482" y="508" width="69" height="6" rx="2" fill="#17130e"/>
  <g fill="#3b4038"><rect x="1486" y="498" width="5" height="10" rx="2"/><rect x="1514" y="490" width="5" height="10" rx="2"/><rect x="1542" y="498" width="5" height="10" rx="2"/></g>
  <rect x="1522" y="536" width="26" height="42" rx="5" fill="url(#{p}-steel)"/><rect x="1522" y="536" width="26" height="4" rx="2" fill="#0c100d"/>
  <path d="M1519 520 Q1536 522 1535 536" fill="none" stroke="#17130e" stroke-width="2"/>
  <g fill="none" stroke="#17130e" stroke-width="1.6" opacity="0.9"><path d="M1488 499 Q1548 512 1600 494"/><path d="M1516 491 Q1562 504 1600 486"/><path d="M1544 499 Q1576 508 1600 500"/></g>
</g>
<!-- grain silos -->
{silo(1044, 74, 520, p, ladder=True)}
{silo(1128, 58, 566, p)}
<path d="M1081 486 L1157 532" stroke="#2a312c" stroke-width="5" stroke-linecap="round"/>
<!-- dairy -->
<rect x="{DAIRY[0]}" y="{DAIRY_EAVE}" width="{DAIRY[1] - DAIRY[0]}" height="{GROUND - DAIRY_EAVE}" fill="url(#{p}-stone)"/>
<g stroke="#161a15" stroke-width="1" opacity="0.6">{''.join('<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (DAIRY[0], yy, DAIRY[1], yy) for yy in range(DAIRY_EAVE + 14, GROUND, 14))}</g>
<polygon points="{poly([DAIRY_ROOF[0], DAIRY_ROOF[1], DAIRY_ROOF[3], DAIRY_ROOF[2]])}" fill="url(#{p}-roof)"/>
{pv2}
<polygon points="{area2}" fill="url(#{p}-sheen)"/>
<path d="M{DAIRY_ROOF[2][0] - 3} {DAIRY_ROOF[2][1]}H{DAIRY_ROOF[3][0] + 3}" stroke="#3c4741" stroke-width="4" stroke-linecap="round"/>
<rect x="1194" y="610" width="256" height="10" fill="#0a0d0b"/><rect x="1194" y="610" width="256" height="2" fill="#36403a"/>
<g><rect x="1236" y="652" width="44" height="46" fill="url(#{p}-warm2)"/><rect x="1300" y="652" width="44" height="46" fill="url(#{p}-warm2)"/>
   <rect x="1372" y="664" width="38" height="{GROUND - 664}" fill="url(#{p}-warm)"/>
   <rect x="1236" y="652" width="174" height="100" fill="#ffc77a" opacity="0.22" filter="url(#{p}-glow)"/></g>
<g fill="#0c0f0d"><rect x="1232" y="648" width="52" height="5"/><rect x="1296" y="648" width="52" height="5"/><rect x="1256" y="652" width="4" height="46"/><rect x="1320" y="652" width="4" height="46"/><rect x="1232" y="698" width="52" height="4"/><rect x="1296" y="698" width="52" height="4"/>
   <rect x="1368" y="660" width="46" height="5"/><rect x="1372" y="706" width="38" height="{GROUND - 706}" opacity="0.9"/><rect x="1372" y="704" width="38" height="3"/></g>
<!-- battery storage and inverters, under a canopy on the end of the shed -->
<rect x="246" y="634" width="114" height="{GROUND - 634}" fill="url(#{p}-wall)"/>
<rect x="238" y="622" width="126" height="13" fill="#0b0f0d"/><rect x="238" y="622" width="126" height="2" fill="#2e3731"/>
<circle cx="303" cy="640" r="2.6" fill="#fff0cf"/><ellipse cx="303" cy="668" rx="44" ry="34" fill="#ffd27f" opacity="0.2" filter="url(#{p}-soft)"/>
<rect x="258" y="660" width="34" height="90" rx="4" fill="url(#{p}-unit)"/><rect x="264" y="668" width="22" height="3" rx="1.5" fill="#9eca84"/>
<rect x="296" y="660" width="34" height="90" rx="4" fill="url(#{p}-unit)"/><rect x="302" y="668" width="22" height="3" rx="1.5" fill="#9eca84"/>
<g fill="#8f9892"><rect x="264" y="738" width="22" height="2"/><rect x="302" y="738" width="22" height="2"/></g>
<!-- the shed -->
<rect x="{x0}" y="{EAVE}" width="{x1 - x0}" height="{GROUND - EAVE}" fill="url(#{p}-timber)"/>
<g class="slat">{boarding(x0, x1, EAVE + 10, 664)}</g>
<rect x="{x0}" y="664" width="{x1 - x0}" height="{GROUND - 664}" fill="url(#{p}-conc)"/>
<rect x="{x0}" y="664" width="{x1 - x0}" height="2" fill="#4a544c" opacity="0.7"/>
<g stroke="#161b17" stroke-width="2">{plinth_joints}</g>
<!-- open bays, lit from inside -->
<rect x="488" y="{EAVE + 10}" width="256" height="{GROUND - EAVE - 10}" fill="url(#{p}-warm)"/>
<rect x="488" y="{EAVE + 10}" width="256" height="{GROUND - EAVE - 10}" fill="#ffc77a" opacity="0.35" filter="url(#{p}-glow)"/>
<path d="M488 {EAVE + 10} H744 V{EAVE + 44} L616 {EAVE + 22} L488 {EAVE + 44}Z" fill="#3a2716" opacity="0.55"/>
<g stroke="#2a1c10" stroke-width="3" opacity="0.6"><path d="M488 {EAVE + 46} L616 {EAVE + 24} L744 {EAVE + 46}"/><path d="M552 {EAVE + 35} V{EAVE + 12}M680 {EAVE + 35} V{EAVE + 12}"/></g>
<line x1="560" y1="{EAVE + 34}" x2="560" y2="{EAVE + 62}" stroke="#3a2a18" stroke-width="2"/><circle cx="560" cy="{EAVE + 67}" r="7" fill="#fff1d0"/>
<line x1="676" y1="{EAVE + 34}" x2="676" y2="{EAVE + 62}" stroke="#3a2a18" stroke-width="2"/><circle cx="676" cy="{EAVE + 67}" r="7" fill="#fff1d0"/>
<polygon points="488,{EAVE + 60} 560,{EAVE + 60} 488,680" fill="#ffffff" opacity="0.06"/>
<rect x="488" y="738" width="256" height="{GROUND - 738}" fill="#6b4523" opacity="0.5"/>
{''.join(bale(cx, cy, 20).replace('{p}', p) for cx, cy in [(646, 732), (686, 732), (726, 732), (666, 697), (706, 697), (686, 662)])}
{tractor(498, GROUND)}
<rect x="750" y="640" width="116" height="{GROUND - 640}" fill="url(#{p}-warm2)"/>
<rect x="750" y="640" width="116" height="{GROUND - 640}" fill="#2a1a0c" opacity="0.35"/>
{cow_body(780, 728)}{cow_body(836, 730)}
<g stroke="#9aa39b" stroke-width="2.2" opacity="0.9"><line x1="750" y1="690" x2="866" y2="690"/><line x1="750" y1="744" x2="866" y2="744"/></g>
<g stroke="#9aa39b" stroke-width="1.6" opacity="0.7">{barrier}</g>
{cow_head(780, 728)}{cow_head(836, 730)}
<path d="M750 752 V746 Q770 738 800 742 Q836 736 866 744 V752Z" fill="#6f6228"/>
<rect x="746" y="636" width="124" height="5" fill="#0c0f0d"/>
<g fill="#0c0f0d">{cols}</g>
<!-- roof and the array -->
<polygon points="{poly([ROOF[0], ROOF[1], ROOF[3], ROOF[2]])}" fill="url(#{p}-roof)"/>
<path d="M{ROOF[0][0]} {ROOF[0][1]}L{ROOF[2][0]} {ROOF[2][1]}M{ROOF[1][0]} {ROOF[1][1]}L{ROOF[3][0]} {ROOF[3][1]}" stroke="#2f3833" stroke-width="2.5"/>
{pv}
<polygon points="{area}" fill="url(#{p}-sheen)"/>
<path d="M{ROOF[2][0] - 4} {ROOF[2][1]}H{ROOF[3][0] + 4}" stroke="#3c4741" stroke-width="5" stroke-linecap="round"/>
<rect x="328" y="518" width="704" height="14" fill="#0a0d0b"/><rect x="328" y="518" width="704" height="2" fill="#36403a"/>
<g fill="#fff0cf">{lamps}</g>
<g fill="#ffd27f" opacity="0.3" filter="url(#{p}-soft)">{lamp_glow}</g>
<!-- dry stone wall and the gate on the lane -->
{stone_wall(0, 984, 846, seed=3)}
{stone_wall(1126, 1600, 846, seed=8)}
<g fill="#2a312a"><rect x="972" y="826" width="16" height="82" rx="3"/><rect x="1122" y="826" width="16" height="82" rx="3"/></g>
<g fill="#f3c886" opacity="0.16"><rect x="974" y="827" width="12" height="1.6" rx="0.8"/><rect x="1124" y="827" width="12" height="1.6" rx="0.8"/></g>
<g stroke="#5a4630" stroke-width="4" stroke-linecap="round" fill="none"><path d="M992 842V904M1118 842V904"/><path d="M992 846H1118M992 860H1118M992 874H1118M992 888H1118M992 902H1118"/><path d="M992 902L1118 846"/></g>
<!-- energy flowing through the farm -->
{flow('M350 534V600H312V660')}
{flow('M294 700H292')}
{flow('M360 774H1508Q1516 774 1516 766V580')}
{flow('M330 752V774')}
{flow('M616 774V756')}
{flow('M1081 774V756')}
{flow('M1391 774V756')}
{flow('M1516 512Q1560 520 1600 506')}
<rect width="{W}" height="{H}" fill="url(#{p}-vig)"/>
{lab}
</svg>'''


if __name__ == '__main__':
    import sys
    open(sys.argv[1], 'w').write(farm_energy_svg(crop=len(sys.argv) < 3))
