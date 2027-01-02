#!/usr/bin/env python3
"""Regenerate the SVG dashboard(s) in this folder:  python3 docs/figures/make_figures.py
Values are hard-coded below, each with the audit section it comes from. Counts marked 산출 were
counted from the audit's own per-reference rows; everything else is quoted from the audit's summary.
Uses the vendored, dependency-free svgchart.py next to this file (no metadata, light/dark aware)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svgchart as S
from svgchart import E, _fmt, PAL

GREEN, BLUE, AMBER, RED, GREY = '#16a34a', '#2563eb', '#d97706', '#dc2626', '#64748b'
SRC_PAL = ['#0891b2', '#7c3aed', '#db2777', '#65a30d', '#ea580c', '#475569', '#2563eb', '#ca8a04']
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:28px;font-weight:800}.kl{font-size:12px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')


def _estw(s, px=11):
    return sum(px * (1.0 if ord(c) > 0x2e80 else 0.66 if (c.isupper() or c.isdigit()) else 0.56) for c in s)


def _wrapx(w, h, title, body, source=None, desc=''):
    """svgchart._wrap frame with EXTRA styles and a source line that wraps instead of clipping."""
    lines = []
    if source:
        cur = '근거/Source: '
        for word in source.split(' '):
            trial = (cur + ' ' + word) if cur not in ('', '근거/Source: ') else cur + word
            if _estw(trial) > w - 24 and cur.strip() not in ('', '근거/Source:'):
                lines.append(cur); cur = word
            else:
                cur = trial
        lines.append(cur)
    extra = max(0, len(lines) - 1) * 14; hh = h + extra
    src = ''.join(f'<text class="s" x="12" y="{hh - 8 - (len(lines) - 1 - i) * 14}">{E(l)}</text>' for i, l in enumerate(lines))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {hh}" width="100%" role="img" aria-labelledby="t d">'
            f'<title id="t">{E(title)}</title><desc id="d">{E(desc or title)}</desc>{S.STYLE}'
            f'<rect class="bg" width="{w}" height="{hh}" rx="10"/><text class="t" x="12" y="26">{E(title)}</text>'
            f'{EXTRA}{body}{src}</svg>')


def kpisx(title, items, source=None, w=760, per=3):
    """KPI cards (3 per row by default so mobile-width cards stay readable); source line wraps."""
    per = min(per, len(items)); cw = (w - 28 - (per - 1) * 10) / per; rows = (len(items) + per - 1) // per
    h = 46 + rows * 92 + 26; out = []
    for i, (val, lab) in enumerate(items):
        r, c = divmod(i, per); x = 14 + c * (cw + 10); y = 42 + r * 92
        out.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="82" rx="10"/>'
                   f'<text class="k" x="{x+14:.1f}" y="{y+40}" style="fill:{PAL[i%len(PAL)]}">{E(str(val))}</text>'
                   f'<text class="l" x="{x+14:.1f}" y="{y+64}">{E(str(lab))}</text>')
    return _wrapx(w, h, title, ''.join(out), source, title + ': ' + ', '.join(f'{lab} {val}' for val, lab in items))


def flow(title, stages, source=None, w=760, per=4):
    """stages: list of (head, detail) boxes in reading order with arrows (architecture / pipeline map)."""
    gap = 24; cw = (w - 28 - (per - 1) * gap) / per
    lines = [str(s[1]).split('\n') if len(s) > 1 and s[1] else [] for s in stages]
    maxl = max((len(l) for l in lines), default=0)
    bh = 42 + maxl * 14; rows = (len(stages) + per - 1) // per
    h = 42 + rows * (bh + 22) + 16
    out = []
    for i, (hd, _sub) in enumerate(stages):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); y = 40 + r * (bh + 22)
        col = PAL[i % len(PAL)]
        out.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{bh}" rx="10" stroke="{col}" stroke-width="1.5"/>')
        out.append(f'<circle cx="{x+17:.1f}" cy="{y+17}" r="10" fill="{col}"/><text class="v" x="{x+17:.1f}" y="{y+21}" text-anchor="middle" style="fill:#fff">{i+1}</text>')
        out.append(f'<text class="v" x="{x+32:.1f}" y="{y+21}">{E(str(hd))}</text>')
        for k, line in enumerate(lines[i][:6]):
            out.append(f'<text class="s" x="{x+10:.1f}" y="{y+38+k*14}">{E(line)}</text>')
        if c < per - 1 and i < len(stages) - 1:
            out.append(f'<text class="v" x="{x+cw+gap/2:.1f}" y="{y+bh/2+4:.1f}" text-anchor="middle">→</text>')
    for r in range(rows - 1):
        y = 40 + r * (bh + 22) + bh + 2
        out.append(f'<text class="v" x="{w/2:.1f}" y="{y+15}" text-anchor="middle">↓</text>')
    desc = title + ': ' + ' → '.join(f'{i+1} {s[0]}' for i, s in enumerate(stages))
    return _wrapx(w, h, title, ''.join(out), source, desc)


def metric_compare(title, systems, rows, source=None, w=760, labw=150, colors=None):
    """rows: [(label, [value per system], unit)] — each row is its own bar group scaled to that row's max."""
    cols = colors or PAL; k = len(systems); row = 40; top = 64
    h = top + row * len(rows) + 26; out = []
    for j, sname in enumerate(systems):
        x = labw + j * min(150, (w - labw - 20) / max(1, k))
        out.append(f'<rect x="{x:.1f}" y="38" width="12" height="12" rx="2" fill="{cols[j % len(cols)]}"/>'
                   f'<text class="s" x="{x+16:.1f}" y="48">{E(str(sname))}</text>')
    pw = w - labw - 90; bh = (row - 12) / k
    for i, (lab, vals, unit) in enumerate(rows):
        y = top + i * row; mx = max(vals) or 1
        out.append(f'<text class="l" x="{labw-8}" y="{y+17}" text-anchor="end">{E(str(lab))}</text>')
        for j, v in enumerate(vals):
            bl = max(2, pw * v / mx); yy = y + 2 + j * bh; c = cols[j % len(cols)]
            out.append(f'<rect x="{labw}" y="{yy:.1f}" width="{bl:.1f}" height="{bh-3:.1f}" rx="3" fill="{c}">'
                       f'<title>{E(str(lab))} · {E(str(systems[j]))}: {_fmt(v)}{E(unit)}</title></rect>')
            out.append(f'<text class="s" x="{labw+bl+5:.1f}" y="{yy+bh-5:.1f}">{_fmt(v)}{E(unit)}</text>')
    desc = f'{title}: ' + '; '.join(f'{r[0]} ' + ', '.join(f'{systems[j]} {_fmt(v)}{r[2]}' for j, v in enumerate(r[1])) for r in rows)
    return _wrapx(w, h, title, ''.join(out), source, desc)


def grouped_hbars(title, labels, series, unit='', source=None, w=760, labw=170, fmt=None):
    """series: dict name -> values (one thin bar per series per label); fmt: value formatter."""
    f = fmt or _fmt; names = list(series); k = len(names); bh = 12; gap = 8; grp = k * bh + gap
    top = 58; h = top + grp * len(labels) + 20
    mx = max(v for s in series.values() for v in s) or 1; pw = w - labw - 76; out = []
    for j, nm in enumerate(names):
        out.append(f'<rect x="{labw+j*170}" y="32" width="12" height="12" rx="2" fill="{PAL[j%len(PAL)]}"/>'
                   f'<text class="s" x="{labw+j*170+16}" y="42">{E(str(nm))}</text>')
    for i, lab in enumerate(labels):
        y0 = top + i * grp
        out.append(f'<text class="l" x="{labw-8}" y="{y0+k*bh/2+3:.1f}" text-anchor="end">{E(str(lab))}</text>')
        for j, nm in enumerate(names):
            v = series[nm][i]; bl = pw * v / mx; y = y0 + j * bh
            out.append(f'<rect x="{labw}" y="{y}" width="{max(bl,1):.1f}" height="{bh-2}" rx="2" fill="{PAL[j%len(PAL)]}">'
                       f'<title>{E(str(lab))} · {E(str(nm))}: {f(v)}{E(unit)}</title></rect>')
            out.append(f'<text class="s" x="{labw+bl+4:.1f}" y="{y+bh-3}">{f(v)}{E(unit)}</text>')
    desc = f'{title}: ' + '; '.join(f'{lab} ' + ', '.join(f'{nm} {f(series[nm][i])}' for nm in names) for i, lab in enumerate(labels))
    return _wrapx(w, h, title, ''.join(out), source, desc)


def diverging(title, labels, values, unit='', source=None, w=760, labw=230, neg='#2563eb', pos='#dc2626', legend=None, fmt=None):
    """Horizontal bars around a zero line; negative left, positive right."""
    f = fmt or (lambda v: f'{v:+g}')
    row = 30; top = 50 + (18 if legend else 0); h = top + row * len(values) + 24
    mx = max(abs(v) for v in values) or 1; pw = (w - labw - 30) / 2; zx = labw + pw
    out = [f'<line class="ax" x1="{zx:.1f}" y1="{top-6}" x2="{zx:.1f}" y2="{top+row*len(values)}"/>']
    if legend:
        out.append(f'<rect x="{labw}" y="{top-24}" width="12" height="12" rx="2" fill="{neg}"/><text class="s" x="{labw+16}" y="{top-14}">{E(legend[0])}</text>')
        out.append(f'<rect x="{zx+10:.1f}" y="{top-24}" width="12" height="12" rx="2" fill="{pos}"/><text class="s" x="{zx+26:.1f}" y="{top-14}">{E(legend[1])}</text>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = top + i * row; bl = (pw - 44) * abs(v) / mx; c = neg if v < 0 else pos
        x = zx - bl if v < 0 else zx
        out.append(f'<text class="l" x="{labw-8}" y="{y+17}" text-anchor="end">{E(str(lab))}</text>')
        out.append(f'<rect x="{x:.1f}" y="{y+4}" width="{max(bl,1):.1f}" height="{row-10}" rx="4" fill="{c}">'
                   f'<title>{E(str(lab))}: {f(v)}{E(unit)}</title></rect>')
        tx = x - 6 if v < 0 else x + bl + 6; anc = 'end' if v < 0 else 'start'
        out.append(f'<text class="v" x="{tx:.1f}" y="{y+18}" text-anchor="{anc}">{f(v)}{E(unit)}</text>')
    desc = f'{title}: ' + ', '.join(f'{l} {f(v)}{unit}' for l, v in zip(labels, values))
    return _wrapx(w, h, title, ''.join(out), source, desc)


def forest(title, rows, ref=None, unit='', source=None, w=760, labw=230, xmin=None, xmax=None, fmt='{:.2f}'):
    """Point estimate with interval per row: rows = (label, est, lo, hi); optional reference line at ref."""
    row = 34; top = 48; h = top + row * len(rows) + 46; pw = w - labw - 150
    lo0 = xmin if xmin is not None else min(min(r[2] for r in rows), ref if ref is not None else 9e9)
    hi0 = xmax if xmax is not None else max(max(r[3] for r in rows), ref if ref is not None else -9e9)
    pad = (hi0 - lo0) * 0.06 or 1; lo0 -= pad; hi0 += pad
    X = lambda v: labw + pw * (v - lo0) / (hi0 - lo0)
    out = []
    for t in range(0, 5):
        v = lo0 + (hi0 - lo0) * t / 4; x = X(v)
        out.append(f'<line class="ax" x1="{x:.1f}" y1="{top-4}" x2="{x:.1f}" y2="{top+row*len(rows)}" stroke-dasharray="2 4"/>')
        out.append(f'<text class="s" x="{x:.1f}" y="{top+row*len(rows)+16}" text-anchor="middle">{_fmt(round(v, 2))}{E(unit)}</text>')
    if ref is not None:
        out.append(f'<line x1="{X(ref):.1f}" y1="{top-8}" x2="{X(ref):.1f}" y2="{top+row*len(rows)}" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="5 3"/>')
        out.append(f'<text class="s" x="{X(ref):.1f}" y="{top-12}" text-anchor="middle" style="fill:#dc2626">ref {_fmt(ref)}</text>')
    for i, (lab, est, lo, hi) in enumerate(rows):
        y = top + i * row + 17; c = PAL[i % len(PAL)]
        out.append(f'<text class="l" x="{labw-10}" y="{y+4}" text-anchor="end">{E(str(lab))}</text>')
        out.append(f'<line x1="{X(lo):.1f}" y1="{y}" x2="{X(hi):.1f}" y2="{y}" stroke="{c}" stroke-width="3"/>')
        for v in (lo, hi):
            out.append(f'<line x1="{X(v):.1f}" y1="{y-6}" x2="{X(v):.1f}" y2="{y+6}" stroke="{c}" stroke-width="2"/>')
        out.append(f'<circle cx="{X(est):.1f}" cy="{y}" r="5" fill="{c}"><title>{E(str(lab))}: {fmt.format(est)}{E(unit)} ({fmt.format(lo)}–{fmt.format(hi)})</title></circle>')
        out.append(f'<text class="v" x="{X(est)+8:.1f}" y="{y-7}">{fmt.format(est)}</text>')
        out.append(f'<text class="s" x="{w-10}" y="{y+4}" text-anchor="end">[{fmt.format(lo)}–{fmt.format(hi)}]</text>')
    desc = f'{title}: ' + '; '.join(f'{r[0]} {fmt.format(r[1])}{unit} ({fmt.format(r[2])}–{fmt.format(r[3])})' for r in rows)
    return _wrapx(w, h, title, ''.join(out), source, desc)


def dashboard(title, subtitle, kpis, donut, panels, source, w=760):
    """kpis: [(value, label, tag)]; donut: (title, [(label, n, color)], center_text);
    panels: list of ('hbars', title, [(label, n)]) or ('groups', title, [(group, [(label, n, color)])]);
    the donut fills the left half of the first chart row, panels fill the right half and then full rows."""
    out = [EXTRA]; y = 44
    out.append(f'<text class="s" x="14" y="{y}">{E(subtitle)}</text>'); y += 14
    per = 4 if len(kpis) % 3 else 3; per = min(per, len(kpis)); gap = 10
    cw = (w - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); yy = y + r * 86
        col = [GREEN, BLUE, AMBER, RED, GREY, '#0891b2', '#7c3aed', '#db2777'][i % 8] if not isinstance(val, tuple) else val[1]
        v = val[0] if isinstance(val, tuple) else val
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="76" rx="10"/>'
                   f'<rect x="{x:.1f}" y="{yy}" width="4" height="76" rx="2" fill="{col}"/>'
                   f'<text class="big" x="{x+14:.1f}" y="{yy+36}" style="fill:{col}">{E(str(v))}</text>'
                   f'<text class="kl" x="{x+14:.1f}" y="{yy+55}">{E(lab)}</text>'
                   f'<text class="tag" x="{x+14:.1f}" y="{yy+69}">{E(tag)}</text>')
    y += ((len(kpis) + per - 1) // per) * 86 + 6
    half = (w - 38) / 2

    def panel_box(x, yy, pw, ph, ptitle):
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="10"/>'
                   f'<text class="pt" x="{x+12:.1f}" y="{yy+22:.1f}">{E(ptitle)}</text>')

    def draw_donut(x, yy, pw, d):
        dt, items, center = d
        ph = max(200, 70 + 24 * len(items)); panel_box(x, yy, pw, ph, dt)
        tot = sum(n for _, n, _ in items) or 1; cx, cy, r, rw = x + 80, yy + 30 + (ph - 30) / 2, 56, 24; a = -math.pi / 2
        for lab, n, col in items:
            f = n / tot
            if not n: continue
            if f >= 0.9999:
                out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n}</title></circle>'); continue
            b = a + 2 * math.pi * f; large = 1 if f > 0.5 else 0
            x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
            out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n} ({f:.0%})</title></path>')
            a = b
        out.append(f'<text class="big" x="{cx:.1f}" y="{cy+6:.1f}" text-anchor="middle">{E(center)}</text>')
        ly = cy - 12 * len(items) + 14
        for i, (lab, n, col) in enumerate(items):
            yy2 = ly + i * 24
            out.append(f'<rect x="{x+150:.1f}" y="{yy2-11:.1f}" width="12" height="12" rx="3" fill="{col}"/>'
                       f'<text class="v" x="{x+168:.1f}" y="{yy2:.1f}">{n} · {n/tot:.0%}</text>'
                       f'<text class="l" x="{x+232:.1f}" y="{yy2:.1f}">{E(lab)}</text>')
        return ph

    def draw_hbars(x, yy, pw, p):
        _, pt, items = p; row = 26; ph = 40 + row * len(items) + 8; panel_box(x, yy, pw, ph, pt)
        items = [(it[0], it[1], it[2] if len(it) > 2 else '') for it in items]
        labw = min(pw * 0.5, max(60, 6.6 * max(len(l) for l, _, _ in items) + 12)); mx = max(n for _, n, _ in items) or 1; bw = pw - labw - 64
        for i, (lab, n, unit) in enumerate(items):
            ry = yy + 36 + i * row; bl = bw * n / mx; col = SRC_PAL[i % len(SRC_PAL)]
            out.append(f'<text class="l" x="{x+labw:.1f}" y="{ry+14:.1f}" text-anchor="end">{E(lab)}</text>'
                       f'<rect x="{x+labw+8:.1f}" y="{ry+2:.1f}" width="{max(bl,2):.1f}" height="16" rx="4" fill="{col}"><title>{E(lab)}: {_fmt(n)}{E(unit)}</title></rect>'
                       f'<text class="v" x="{x+labw+14+bl:.1f}" y="{ry+15:.1f}">{_fmt(n)}{E(unit)}</text>')
        return ph

    def draw_groups(x, yy, pw, p):
        _, pt, groups = p; row = 44
        leg = []
        for _, parts in groups:
            for lab, n, col in parts:
                if (lab, col) not in leg: leg.append((lab, col))
        lrows, lx = 1, 0
        for lab, _ in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: lrows += 1; lx = 0
            lx += wv
        ph = 40 + row * len(groups) + 4 + lrows * 18 + 4; panel_box(x, yy, pw, ph, pt)
        bw = pw - 24
        ly, lx = yy + 36 + row * len(groups) + 10, 0
        for lab, col in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: ly += 18; lx = 0
            out.append(f'<rect x="{x+12+lx:.1f}" y="{ly-9:.1f}" width="10" height="10" rx="2" fill="{col}"/>'
                       f'<text class="s" x="{x+26+lx:.1f}" y="{ly:.1f}">{E(lab)}</text>')
            lx += wv
        for i, (g, parts) in enumerate(groups):
            ry = yy + 36 + i * row; tot = sum(n for _, n, _ in parts) or 1; gx = x + 12
            out.append(f'<text class="l" x="{gx:.1f}" y="{ry+11:.1f}">{E(g)} — {tot}</text>')
            for lab, n, col in parts:
                if not n: continue
                ww = bw * n / tot
                out.append(f'<rect x="{gx:.1f}" y="{ry+16:.1f}" width="{ww:.1f}" height="18" fill="{col}"><title>{E(g)} · {E(lab)}: {n}</title></rect>')
                if ww > 26: out.append(f'<text class="v" x="{gx+ww/2:.1f}" y="{ry+29:.1f}" text-anchor="middle" style="fill:#fff">{n}</text>')
                gx += ww
        return ph

    draw = {'hbars': draw_hbars, 'groups': draw_groups}
    # row 1: donut (left) + first panel (right)
    h1 = draw_donut(14, y, half, donut)
    rest = list(panels)
    if rest:
        p = rest.pop(0); h2 = draw[p[0]](24 + half, y, half, p); y += max(h1, h2) + 10
    else: y += h1 + 10
    while rest:
        if len(rest) >= 2:
            a_, b_ = rest.pop(0), rest.pop(0)
            ha = draw[a_[0]](14, y, half, a_); hb = draw[b_[0]](24 + half, y, half, b_); y += max(ha, hb) + 10
        else:
            p = rest.pop(0); y += draw[p[0]](14, y, w - 28, p) + 10
    h = y + 22
    desc = title + '. ' + '; '.join(f'{lab} {v[0] if isinstance(v, tuple) else v}' for v, lab, _ in kpis) + '. ' + \
        donut[0] + ': ' + ', '.join(f'{lab} {n}' for lab, n, _ in donut[1]) + '. ' + \
        ' '.join(p[1] + ': ' + (', '.join(f'{it[0]} {_fmt(it[1])}{it[2] if len(it) > 2 else ""}' for it in p[2]) if p[0] == 'hbars' else
                 '; '.join(g + ' ' + ', '.join(f'{l} {n}' for l, n, _ in parts) for g, parts in p[2])) + '.' for p in panels)
    return S._wrap(w, h, title, ''.join(out), source, desc)


# ---------------------------------------------------------------- data (docs/submission-esl-traditional-0usd.md)
# This checklist is an ARCHIVED R6 snapshot (historical record, see docs/README.md "Version boundary").
# The dashboard therefore shows only what that snapshot records; it is not live submission status.
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    svg = dashboard(
        'ESL checklist, R6 archived snapshot — dashboard',
        'Historical record of the R6 checklist (tag esl-r6): not live portal status — recheck for later revisions',
        [
            (('4 / 4', '#0891b2'), 'pages (limit incl. refs)', '§1, §2 rule 1'),
            (('5 / 5', '#0891b2'), 'index terms', '§2 rule 2, §4'),
            ('7 / 7', 'mandatory rules recorded as verified', '산출 · §2 rows'),
            (('$0', GREY), 'Traditional route, no APC', '§1'),
            (('1 · 4 · 15', '#7c3aed'), 'figure · tables · references', '§6 cover letter'),
            (('971', BLUE), 'v3.3-rc4 sites traced to 2026', '§3 abstract'),
        ],
        ('14-year fate of the 971 sites (§3 abstract)', [
            ('files removed/moved', 256, GREY),          # "256 (26.4%) lie in files removed or moved"
            ('functions absent', 110, '#94a3b8'),        # "110 (11.3%) in absent functions"
            ('outside 2026 scopes', 440, '#7c3aed'),     # "440 (45.3%) outside both x86_64 2026 scopes"
            ('re-testable', 162, BLUE),                  # "162 re-testable sites in fully checked files"
            ('partially checked', 3, AMBER),             # "3 more in two partially checked files"
        ], '971'),
        [
            ('groups', 'Re-testable sites persisting (§3, 산출)', [
                ('All re-testable', [('persist', 27, RED), ('no longer reported', 135, GREEN)]),      # 27 (16.7%) persist; 135 per §6
                ('dead-code', [('persist', 24, RED), ('no longer reported', 30, GREEN)]),            # 24/54; 30 = 54-24 (산출)
                ('null-pointer', [('persist', 3, RED), ('no longer reported', 57, GREEN)]),          # 3/60; 57 = 60-3 (산출)
            ]),
            ('hbars', 'Sites per 1,000 checked files (§3, §6)', [
                ('2012 v3.3-rc4, all', 173.8), ('2026 Linux 7.4, all', 392.7),
                ('2012, matched scope', 129.6), ('2026, matched scope', 465.1),
                ('2026 ARM64 scope', 311.6), ('ARM64 embedded driver dirs', 225.1),
            ]),
            ('hbars', 'Share of sites, 2012 → 2026 (§3 abstract)', [
                ('null-pointer, 2012', 49.6, '%'), ('null-pointer, 2026', 4.8, '%'),
                ('reported as error, 2012', 62.1, '%'), ('reported as error, 2026', 19.5, '%'),
            ]),
        ],
        'docs/submission-esl-traditional-0usd.md (R6 snapshot) §1–§4, §6; 산출 = counted/derived')
    S.save(os.path.join(here, 'esl-r6-checklist-dashboard.svg'), svg)
    print('wrote esl-r6-checklist-dashboard.svg')

    # ================= extended visual dashboards (Batch 1A, 2027-01-03) =================
    def out(name, svg):
        S.save(os.path.join(here, name), svg)
        print('wrote', name)

    # 1) analysis pipeline — README §R3–R6, §Reproduce; data/derived/*.csv
    svg = flow('Smatch drift analysis — data and reproducibility pipeline', [
        ('2012 archive', '11 files · SHA256SUMS\nv3.3-rc1 02-01 / 02-03\nv3.3-rc4 02-21 (i386)\n1,078 / 1,068 / 1,067 raw'),
        ('analyze_smatch.py', '2012 parser + statistics\n5,586 .c checked (rc4)\n971 distinct sites\nclasses · subsystems · CIs'),
        ('Linux 7.4 run', 'x86_64_defconfig\ndefconfig Smatch b8652e7d\n2,994 → 2,977 completed\n1,460 raw → 1,169 sites'),
        ('analyze_linux74.py', '2026 anchor + matched core\n216 files: 28 → 100 sites\nfate of 971 v3.3 sites'),
        ('ARM64 run', 'arm64 defconfig, 15 dirs\n1,887 → 1,884 completed\n670 raw → 587 sites'),
        ('analyze_arm64.py', 'x86_64 vs ARM64\n303 shared files\n222 / 255 sites identical'),
        ('figures + paper', 'fig1–fig3 PDF / PNG\npaper/main.tex → main.pdf\n4 pages · 0 overfull'),
        ('docs checklist', 'R6 ESL Traditional $0\n7 / 7 mandatory rules\nthis SVG dashboard set'),
    ], source='README §R3–R6, §Reproduce; data/derived/*.csv; scripts/*.py', w=760, per=4)
    out('smatch-pipeline.svg', svg)

    # 2) KPI dashboard — README Headline numbers; data/derived CSVs
    svg = kpisx('Smatch across 14 years — key figures (v3.3-rc4 2012 vs Linux 7.4 2026)', [
        ('971 → 1,169', 'distinct sites: 2012 → 2026'),
        ('173.8→392.7', 'sites per 1k files (×2.26)'),
        ('62.1→19.5 %', 'share reported as error'),
        ('27 / 162', 're-testable persist (16.7%)'),
        ('587', 'ARM64 scope sites (1,884 files)'),
        ('222 / 255', 'shared sites identical (87.1%)'),
        ('91 / 91', 'x86_64 C=2 re-check (100 %)'),
        ('4 pages', 'IEEE ESL manuscript, esl-r6'),
    ], source='README Headline numbers; data/derived/fate_summary.csv, arm64_vs_x86_summary.csv, r4_checks.csv, snapshot_summary.csv', w=760)
    out('smatch-dashboard.svg', svg)

    # 3) longitudinal metric comparison — data/derived/longitudinal_metrics.csv
    svg = metric_compare('Longitudinal drift: 2012 v3.3-rc4 (i386) vs 2026 Linux 7.4',
        ['2012 v3.3-rc4', '2026 Linux 7.4'], [
            ('checked .c files', [5586, 2977], ''),
            ('distinct sites', [971, 1169], ''),
            ('sites per 1k files', [173.8, 392.7], ''),
            ('files with ≥1 site', [508, 461], ''),
            ('error share (%)', [62.1, 19.5], '%'),
            ('warn share (%)', [18.1, 80.1], '%'),
            ('info share (%)', [19.8, 0.4], '%'),
            ('Gini (files)', [0.374, 0.451], ''),
            ('Gini (subsystems)', [0.758, 0.583], ''),
            ('top-3 subsystem share (%)', [83.0, 61.4], '%'),
            ('message templates', [28, 277], ''),
        ], source='data/derived/longitudinal_metrics.csv; README Headline numbers (rates, shares and matched scope)', labw=190)
    out('smatch-longitudinal.svg', svg)

    # 4) sites by message class — class_breakdown.csv (rc4_0221) + analysis_summary_linux74.json
    svg = grouped_hbars('Distinct sites by message class: 2012 vs 2026 (count)',
        ['null-pointer', 'dead code', 'bounds', 'uninitialized', 'logic/other', 'memory leak', 'lock imbalance'],
        {'2012 v3.3-rc4': [482, 200, 156, 49, 48, 33, 3], '2026 Linux 7.4': [56, 450, 179, 5, 479, 0, 0]},
        source='data/derived/class_breakdown.csv (rc4_0221 rows) and analysis_summary_linux74.json → runs.linux74_defconfig.classes', labw=130)
    out('smatch-classes.svg', svg)

    # 5) 14-year fate donut — data/derived/fate_summary.csv
    svg = S.donut('14-year fate of the 971 v3.3-rc4 distinct sites (count)', [
        ('file removed / moved', 256), ('function symbol absent', 110), ('file exists, out of 2026 scope', 440),
        ('no longer reported', 138), ('persists (21 same template + 6 same class)', 27),
    ], [256, 110, 440, 138, 27], source='data/derived/fate_summary.csv; persistence = 27/162 fully re-tested sites = 16.7 %', w=760,
        colors=['#64748b', '#94a3b8', '#7c3aed', '#16a34a', '#dc2626'], center='971')
    out('smatch-fate.svg', svg)

    # 6) x86_64 vs ARM64 — data/derived/arm64_vs_x86_summary.csv
    svg = metric_compare('Cross-architecture: x86_64 defconfig vs ARM64 scope (Linux 7.4)',
        ['x86_64 defconfig', 'ARM64 scope'], [
            ('completed files', [2977, 1884], ''),
            ('distinct sites (scope)', [1169, 587], ''),
            ('sites per 1k files', [392.7, 311.6], ''),
            ('shared files (both)', [303, 303], ''),
            ('sites in shared files', [239, 238], ''),
            ('shared sites per 1k', [788.8, 785.5], ''),
            ('identical shared sites', [222, 222], ''),
        ], source='data/derived/arm64_vs_x86_summary.csv (303 shared files; 222 / 255 union sites identical = 87.1 %; 17 x86-only, 16 ARM64-only)', labw=170)
    out('smatch-arch.svg', svg)

    # 7) ARM64 directory density — data/derived/arm64_embedded_dirs.csv
    svg = S.hbars('ARM64 scope: sites per 1,000 completed files by directory',
        ['drivers/tty', 'drivers/gpio', 'drivers/dma', 'kernel', 'mm', 'drivers/i2c', 'arch/arm64/kernel',
         'drivers/mmc', 'drivers/soc', 'drivers/spi', 'drivers/pinctrl', 'drivers/watchdog', 'drivers/clk', 'drivers/regulator'],
        [1391.9, 1107.1, 941.2, 729.4, 428.6, 408.2, 225.8, 174.6, 149.1, 133.3, 69.4, 64.5, 58.4, 38.5],
        source='data/derived/arm64_embedded_dirs.csv (distinct_sites ÷ files_completed × 1,000)', w=760, labw=150)
    out('smatch-arm64-dirs.svg', svg)

    # 8) repository composition — git tree at a456ff4 (산출)
    svg = metric_compare('Repository composition — files and text lines by area (git a456ff4, 산출)',
        ['files', 'text lines'], [
            ('data/ (raw + derived)', [90, 84363], ''),
            ('scripts/ (analysis + tests)', [8, 2884], ''),
            ('notes/ (change logs)', [6, 671], ''),
            ('docs/ (checklist + SVG)', [5, 651], ''),
            ('root files', [6, 490], ''),
            ('paper/ (LaTeX)', [5, 367], ''),
            ('figures/ (PNG + PDF)', [6, 0], ''),
        ], source='git ls-files at a456ff4; lines counted over text files; derived tables 55 CSV + 4 JSON; tests: 10 test functions (test_parser.py 7, test_verify_upstream_links.py 3)', labw=195)
    out('smatch-repro-map.svg', svg)
