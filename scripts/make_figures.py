"""Draw Figure 8 from the saved Phase 5 contrasts (no plotting dependency).

Usage: .venv/bin/python scripts/make_figures.py
Reads results/p5/local/contrasts.csv, writes report/figures/p5-contrasts.svg.
Convert with: rsvg-convert -z 2 -o report/figures/p5-contrasts.png \
  report/figures/p5-contrasts.svg
"""
import csv
from pathlib import Path

root = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader((root / "results/p5/local/contrasts.csv").open()))

want = {("B1", "envy"), ("B2", "envy"), ("B1", "government"), ("B2", "government")}
data = {}
for r in rows:
    if r["scenario"] == "central" and (r["baseline"], r["metric"]) in want:
        data[(r["baseline"], r["metric"])] = tuple(
            float(r[k]) for k in ("hallmatch_pct", "baseline_pct", "diff_pp", "lower", "upper")
        )

W, H = 1180, 460
panels = [("envy", "H1: justified-envy rate", -45, 5),
          ("government", "H2: government-tier coverage", -8, 60)]
left, right, top, bottom = 70, 30, 55, 90
gap = 60
pw = (W - left - right - gap) / 2
ph = H - top - bottom
colors = {"B1": "#20466b", "B2": "#c99a2e"}


def sx(v, lo, hi, x0):
    return x0 + (v - lo) / (hi - lo) * pw


def sy(v, lo, hi):
    return top + (hi - v) / (hi - lo) * ph


out = [
    (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
     f'viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif">'),
    f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
]
for i, (metric, title, lo, hi) in enumerate(panels):
    x0 = left + i * (pw + gap)
    out.append(f'<text x="{x0}" y="30" font-size="18" font-weight="600" fill="#1b1b1b">{title}</text>')
    # horizontal grid and axis labels
    step = (hi - lo) / 5
    v = lo + step
    while v < hi - 1e-9:
        y = sy(v, lo, hi)
        out.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0+pw:.1f}" y2="{y:.1f}" stroke="#e4e4e4"/>')
        out.append(f'<text x="{x0-10}" y="{y+4:.1f}" font-size="12" text-anchor="end" fill="#555">{v:.0f}</text>')
        v += step
    y0 = sy(0, lo, hi)
    out.append(f'<line x1="{x0}" y1="{y0:.1f}" x2="{x0+pw:.1f}" y2="{y0:.1f}" stroke="#333" stroke-width="1.4"/>')
    out.append(f'<text x="{x0+pw/2:.1f}" y="{H-52}" font-size="12" text-anchor="middle" fill="#555">percentage points (HallMatch minus comparator)</text>')
    bw = pw / 4.2
    for j, baseline in enumerate(["B1", "B2"]):
        diff, lower, upper = data[(baseline, metric)][2:]
        cx = x0 + pw * (0.3 + 0.42 * j)
        yv, yu, yl = sy(diff, lo, hi), sy(upper, lo, hi), sy(lower, lo, hi)
        out.append(f'<rect x="{cx-bw/2:.1f}" y="{min(yv,y0):.1f}" width="{bw:.1f}" '
                   f'height="{abs(y0-yv):.1f}" fill="{colors[baseline]}"/>')
        out.append(f'<line x1="{cx:.1f}" y1="{yu:.1f}" x2="{cx:.1f}" y2="{yl:.1f}" stroke="#222" stroke-width="1.6"/>')
        for y in (yu, yl):
            out.append(f'<line x1="{cx-6:.1f}" y1="{y:.1f}" x2="{cx+6:.1f}" y2="{y:.1f}" stroke="#222" stroke-width="1.6"/>')
        label = "arrival order (B1)" if baseline == "B1" else "channel queues (B2)"
        ty = yv - 8 if diff >= 0 else yv + 18
        out.append(f'<text x="{cx:.1f}" y="{ty:.1f}" font-size="12" text-anchor="middle" fill="#1b1b1b">{diff:+.1f}</text>')
        out.append(f'<text x="{cx:.1f}" y="{H-24+j*0}" font-size="0" fill="none">{label}</text>')
    # simple legend under the title
    lx = x0 + pw - 210
    for j, baseline in enumerate(["B1", "B2"]):
        label = "arrival order (B1)" if baseline == "B1" else "channel queues (B2)"
        out.append(f'<rect x="{lx:.1f}" y="{8+j*16}" width="12" height="10" fill="{colors[baseline]}"/>')
        out.append(f'<text x="{lx+18:.1f}" y="{17+j*16}" font-size="11" fill="#333">{label} (95% CI)</text>')
out.append("</svg>")
(root / "report/figures/p5-contrasts.svg").write_text("\n".join(out), encoding="utf-8")
print("wrote report/figures/p5-contrasts.svg")
