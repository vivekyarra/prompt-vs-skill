"""Draw docs/assets/models.svg: pass rate per handoff on each model, from the committed trial log.

Numbers come from analysis/site.py (the same counts as the README tables and the results site).

Usage: python analysis/models_figure.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_spec = importlib.util.spec_from_file_location("handoff_site", HERE / "site.py")  # "site" is also a stdlib module name
_site = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_site)
ROOT, build = _site.ROOT, _site.build

GROUPS = [("primary", "MiniMax M3.1 Flash", "pre-registered · Flagsmith experiment 728 · the prompt wins"),
          ("deepseek3", "DeepSeek V4 Flash", "Flagsmith experiment 2104 · Flagsmith picks skill_v2"),
          ("minimax27", "MiniMax M2.7", "Flagsmith experiment 2165 · Flagsmith picks skill_v2")]
COLORS = {"prompt": "#7b5cff", "skill_v1": "#c97a0a", "skill_v2": "#f5a623"}
W, L, R, BAR, GAP = 860, 200, 700, 22, 8
STYLE = """
  svg{color:#1f2328}
  .t{fill:currentColor;font-family:Helvetica,Arial,sans-serif}
  .h{font-size:22px;font-weight:700}.s{font-size:13px;opacity:.75}.g{font-size:16px;font-weight:700}
  .m{font-size:13px}.b{font-size:14px;font-weight:700}.tr{fill:currentColor;opacity:.09}
  .bg{fill:#ffffff}
  @media (prefers-color-scheme: dark){svg{color:#e6edf3}.bg{fill:#0d1117}}
"""


def main() -> int:
    exps = {e["key"]: e for e in build()["experiments"]}
    body, y, desc = [], 78, []
    for key, model, sub in GROUPS:
        e = exps[key]
        body.append(f'<text class="t g" x="24" y="{y}">{escape(model)}</text>')
        body.append(f'<text class="t s" x="24" y="{y + 18}">{escape(sub)}</text>')
        y += 34
        for a in e["arms"]:
            w = max(a["rate"] * (R - L), 3)
            body.append(f'<text class="t m" x="{L - 12}" y="{y + 16}" text-anchor="end">{escape(a["label"])}</text>')
            body.append(f'<rect class="tr" x="{L}" y="{y}" width="{R - L}" height="{BAR}" rx="5"/>')
            body.append(f'<rect x="{L}" y="{y}" width="{w:.1f}" height="{BAR}" rx="5" fill="{COLORS[a["arm"]]}"/>')
            body.append(f'<text class="t b" x="{R + 12}" y="{y + 16}">{100 * a["rate"]:.1f}%</text>')
            body.append(f'<text class="t s" x="{R + 70}" y="{y + 16}">{a["pass"]}/{a["n"]}</text>')
            desc.append(f'{model} {a["label"]} {a["pass"]}/{a["n"]}')
            y += BAR + GAP
        y += 26
    h = y
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-labelledby="ttl dsc">\n'
           f'<title id="ttl">Pass rate per handoff on three models</title>\n<desc id="dsc">{escape("; ".join(desc))}</desc>\n'
           f'<style>{STYLE}</style>\n<rect class="bg" width="{W}" height="{h}"/>\n'
           '<text class="t h" x="24" y="36">Prompt or Agent Skill? It depends on the model.</text>\n'
           '<text class="t s" x="24" y="56">Share of trials with a correctly wired A/B test, decided by Flagsmith Experimentation</text>\n'
           + "\n".join(body) + "\n</svg>\n")
    (ROOT / "docs" / "assets" / "models.svg").write_text(svg, encoding="utf-8", newline="\n")
    print(f"wrote docs/assets/models.svg ({h}px high)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
