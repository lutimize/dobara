"""The trade-off figure, drawn from results/patram-test.json:  python docs/figure.py  -> docs/tradeoff.svg"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = json.loads((HERE.parent / "results/patram-test.json").read_text(encoding="utf-8"))
W, H, LEFT, TOP, PW, PH, GAP = 1120, 470, 64, 92, 470, 290, 76
X, Y = 50, 6  # axis ends, percent
NAMES = ["One read", "Asked twice", "Dobara, 1", "Dobara, 2 (default)", "Dobara, 3"]
# label offset per method: dx, dy, anchor
PLACE = {"marksheets": [(12, 5, "start")] * 3 + [(0, -14, "start"), (0, -14, "middle")],
         "cord": [(10, -9, "start"), (12, 18, "start"), (-6, 26, "start"), (12, -8, "start"), (0, -14, "middle")]}
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="15" fill="#191919">',
       f'<rect width="{W}" height="{H}" fill="#fff"/>',
       '<circle cx="70" cy="22" r="6" fill="#257de0"/><text x="84" y="27">Dobara with 1, 2 or 3 confirmations</text>',
       '<rect x="386" y="16" width="12" height="12" fill="#f47230"/><text x="406" y="27">Accepting without a check on the page</text>']
for k, (key, title) in enumerate([("marksheets", "90 marksheets (stress test)"), ("cord", "100 receipts (CORD v2)")]):
    x0, y0 = LEFT + k * (PW + GAP), TOP + PH
    px, py = lambda v: x0 + PW * v / X, lambda v: y0 - PH * v / Y  # noqa: E731
    out.append(f'<text x="{x0}" y="{TOP - 20}" font-weight="600" font-size="17">{title}<tspan font-weight="400" font-size="15" fill="#666" dx="10">wrong among the accepted values</tspan></text>')
    for v in range(0, Y + 1, 2):
        out.append(f'<line x1="{x0}" x2="{x0 + PW}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="{"#8a8a8a" if v == 0 else "#e6e6e6"}"/>'
                   f'<text x="{x0 - 10}" y="{py(v) + 5:.1f}" text-anchor="end" fill="#666">{v}%</text>')
    for v in range(0, X + 1, 10):
        out.append(f'<text x="{px(v):.1f}" y="{y0 + 24}" text-anchor="middle" fill="#666">{v}%</text>')
    out.append(f'<text x="{x0 + PW / 2}" y="{y0 + 52}" text-anchor="middle" fill="#666">Values sent to a person</text>')
    points = []
    for t in RESULTS[key]["methods"].values():
        points.append((px(100 - 100 * t["accepted"] / t["asked"]), py(100 * t["wrong"] / t["accepted"])))
    out.append('<polyline fill="none" stroke="#257de0" stroke-width="2" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in points[2:]) + '"/>')
    for i, ((x, y), (dx, dy, anchor)) in enumerate(zip(points, PLACE[key])):
        out.append(f'<rect x="{x - 6:.1f}" y="{y - 6:.1f}" width="12" height="12" fill="#f47230" stroke="#fff" stroke-width="2"/>' if i < 2 else
                   f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#257de0" stroke="#fff" stroke-width="2"/>')
        out.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}"{" font-weight=\"600\"" if i == 3 else ""}>{NAMES[i]}</text>')
out.append("</svg>")
(HERE / "tradeoff.svg").write_text("\n".join(out), encoding="utf-8", newline="\n")
