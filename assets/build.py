"""Builds the profile SVGs (light and dark) and README.md from assets/ledger.json: python assets/build.py

The ledger is refreshed by assets/update.py (daily in GitHub Actions): merged PRs and each project's star count.

The SVGs animate with CSS only (no script), and their resting state is the final frame, so static renderers and
prefers-reduced-motion both show the finished picture.
"""
import json
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote_plus

HERE = Path(__file__).parent
DATA = json.loads((HERE / "ledger.json").read_text(encoding="utf-8"))
PRS = DATA["prs"]  # merged PRs in other people's repositories
STARS = DATA.get("stars", {})  # GitHub stars per project, refreshed by update.py
NAMES = {  # display names; any other repository shows as its name
    "vllm-project/aibrix": "AIBrix", "xorbitsai/inference": "Xinference", "gpustack/gpustack": "GPUStack",
    "vllm-project/semantic-router": "Semantic Router", "vllm-project/guidellm": "guidellm",
    "sqlfluff/sqlfluff": "SQLFluff", "morluto/rea": "REA", "lballabio/QuantLib": "QuantLib",
    "vladmandic/sdnext": "SD.Next", "huggingface/diffusers": "diffusers", "python-pillow/Pillow": "Pillow",
}
REPO_COUNTS = Counter(p["repo"] for p in PRS)


def name(repo):
    return NAMES.get(repo, repo.split("/")[1])


FACTS = {
    "merged": len(PRS),
    "projects": len(REPO_COUNTS),
    "aibrix": REPO_COUNTS["vllm-project/aibrix"],
    "xinference": REPO_COUNTS["xorbitsai/inference"],
    "as_of": date.fromisoformat(max(p["merged"] for p in PRS)).strftime("%b %Y"),  # month of the latest merge
}

PALETTES = {
    "light": dict(paper="#f4efe6", ink="#1d1b18", muted="#7a7266", rule="#dcd3c4", seal="#c2412d", grain=0.06),
    "dark": dict(paper="#15130f", ink="#ece5d8", muted="#8f8778", rule="#302b24", seal="#e4573f", grain=0.09),
}

SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,Georgia,'Times New Roman',serif"
MONO = "ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

GRAIN = """
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
    <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 {g} 0"/>
    <feComposite in2="SourceGraphic" operator="in"/>
  </filter>"""

REDUCE = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def frame(p, w, h):
    return (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="{p["paper"]}" stroke="{p["rule"]}"/>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="{p["paper"]}" filter="url(#grain)"/>')


def card(p):
    """Identity and attitude."""
    lines = [
        "Agentic coding is here.",
        "Open source iterates faster than ever.",
        "I'm in — finding, fixing, getting it merged.",
    ]
    rows = []
    for i, line in enumerate(lines):
        y = 200 + i * 34
        rows.append(
            f'<g class="type" style="animation-delay:{0.9 + i * 0.8:.2f}s">'
            f'<text x="44" y="{y}" class="num">0{i + 1}</text>'
            f'<text x="80" y="{y}" class="line{" me" if i == len(lines) - 1 else ""}">{escape(line)}</text></g>'
        )
    end = 0.9 + (len(lines) - 1) * 0.8 + 0.6
    w, h = 880, 300
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"
  aria-labelledby="t d">
  <title id="t">Jack</title>
  <desc id="d">SDET working on agentic workflows and open source. Agentic coding is here. Open source iterates faster than ever.
    I'm in: finding, fixing, getting it merged.</desc>
  <defs>{GRAIN.format(g=p['grain'])}
    <filter id="ink" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="7"/>
      <feDisplacementMap in="SourceGraphic" scale="1.3"/>
    </filter>
  </defs>
  <style>
    .name {{ font: 400 54px {SERIF}; fill: {p['ink']}; letter-spacing: -.5px; }}
    .dot {{ fill: {p['seal']}; }}
    .role {{ font: 500 12px {MONO}; fill: {p['muted']}; letter-spacing: 2.6px; }}
    .num {{ font: 600 12px {MONO}; fill: {p['seal']}; letter-spacing: 1px; }}
    .line {{ font: 400 20px {SERIF}; fill: {p['muted']}; }}
    .line.me {{ fill: {p['ink']}; }}
    .rule {{ stroke: {p['rule']}; stroke-width: 1; stroke-dasharray: 792; animation: draw 1.1s cubic-bezier(.6,0,.2,1) .2s both; }}
    .fade {{ animation: fade .9s ease-out .1s both; }}
    .type {{ animation: type .7s steps(30, end) both; }}
    .seal {{ transform-box: fill-box; transform-origin: center; animation: stamp .42s cubic-bezier(.3,1.6,.5,1) {end + .3:.2f}s both; }}
    .seal text {{ fill: {p['seal']}; }}
    .seal .big {{ font: 700 17px {SERIF}; letter-spacing: 1.5px; }}
    .seal .small {{ font: 700 7.6px {MONO}; letter-spacing: .6px; }}
    @keyframes draw {{ from {{ stroke-dashoffset: 792; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes fade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes type {{ from {{ clip-path: inset(0 100% 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
    @keyframes stamp {{ 0% {{ opacity: 0; transform: rotate(-8deg) scale(1.7); }} 70% {{ opacity: .95; }}
      100% {{ opacity: .92; transform: rotate(-8deg) scale(1); }} }}
    {REDUCE}
  </style>
  {frame(p, w, h)}
  <g class="fade">
    <text x="40" y="94" class="name">Jack<tspan class="dot">.</tspan></text>
    <text x="44" y="128" class="role">SDET  ·  AGENTIC WORKFLOWS  ·  OPEN SOURCE</text>
  </g>
  <line x1="44" y1="152" x2="836" y2="152" class="rule"/>
  {''.join(rows)}
  <g class="seal" style="opacity:.92" transform="rotate(-8 788 92)" filter="url(#ink)">
    <rect x="740" y="44" width="96" height="96" rx="6" fill="none" stroke="{p['seal']}" stroke-width="3"/>
    <rect x="747" y="51" width="82" height="82" rx="3" fill="none" stroke="{p['seal']}" stroke-width="1"/>
    <text x="788" y="98" text-anchor="middle" class="big">MERGED</text>
    <text x="788" y="117" text-anchor="middle" class="small">UPSTREAM · {FACTS['as_of'].split()[-1]}</text>
  </g>
</svg>
"""


def roller(x, y, value, cls, delay):
    """An odometer: each digit is a 0-9 column clipped to one cell, rolling up to its value."""
    cell, width = 64, 34
    out = []
    for i, ch in enumerate(str(value)):
        n = int(ch)
        cx = x + i * width
        digits = "".join(f'<text x="{cx}" y="{y + k * cell}" class="{cls}">{k}</text>' for k in range(10))
        out.append(
            f'<clipPath id="cell{i}_{x}"><rect x="{cx - 2}" y="{y - 52}" width="{width}" height="{cell}"/></clipPath>'
            f'<g clip-path="url(#cell{i}_{x})"><g class="roll" '
            f'style="--y:{-n * cell}px;animation-delay:{delay + i * .12:.2f}s">{digits}</g></g>'
        )
    return "".join(out)


def workflow(p):
    """How the work is done (agents do the legwork, I own the call), ending in the result."""
    steps = [
        ("AGENTS", "sweep", "releases, upstream"),
        ("AGENTS", "reproduce", "failing test first"),
        ("SECOND MODEL", "review", "independent check"),
        ("ME", "decide", "impact, not count"),
        ("ME", "ship", "small PR, follow-up"),
    ]
    x0, gap, ly = 62, 122, 118
    x_end = x0 + gap * (len(steps) - 1)
    nodes = []
    for i, (who, step, note) in enumerate(steps):
        x = x0 + i * gap
        d = 0.5 + i * 0.28
        human = who == "ME"
        nodes.append(
            f'<g class="pop" style="animation-delay:{d:.2f}s">'
            f'<text x="{x}" y="{ly - 22}" class="who{" me" if human else ""}" text-anchor="middle">{who}</text>'
            f'<circle cx="{x}" cy="{ly}" r="6" class="{"node me" if human else "node"}"/>'
            f'<text x="{x}" y="{ly + 30}" class="step" text-anchor="middle">{step}</text>'
            f'<text x="{x}" y="{ly + 48}" class="snote" text-anchor="middle">{note}</text></g>'
        )
    run = x_end - x0
    w, h = 880, 200
    rx = 652
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"
  aria-labelledby="t d">
  <title id="t">How I work</title>
  <desc id="d">Agents sweep releases and upstream changes and reproduce bugs with a failing test; a second model
    reviews independently; I decide by impact and ship small PRs with follow-up. Result: {FACTS['merged']} merged
    upstream pull requests, {FACTS['aibrix']} of them in vLLM AIBrix and {FACTS['xinference']} in Xinference, iterating with maintainers
    ({FACTS['as_of']}).</desc>
  <defs>{GRAIN.format(g=p['grain'])}</defs>
  <style>
    .kicker {{ font: 500 12px {MONO}; fill: {p['muted']}; letter-spacing: 2.6px; }}
    .motto {{ font: italic 400 16px {SERIF}; fill: {p['ink']}; }}
    .who {{ font: 600 9.5px {MONO}; fill: {p['muted']}; letter-spacing: 1.4px; }}
    .who.me {{ fill: {p['seal']}; }}
    .node {{ fill: {p['paper']}; stroke: {p['ink']}; stroke-width: 1.5; }}
    .node.me {{ fill: {p['seal']}; stroke: {p['seal']}; }}
    .step {{ font: 600 13.5px {MONO}; fill: {p['ink']}; }}
    .snote {{ font: 400 11px {MONO}; fill: {p['muted']}; }}
    .wire {{ stroke: {p['rule']}; stroke-width: 1.5; stroke-dasharray: {run}; animation: draw 1.2s cubic-bezier(.6,0,.2,1) .2s both; }}
    .vrule {{ stroke: {p['rule']}; }}
    .pop {{ animation: fade .5s ease-out both; }}
    .num {{ font: 600 54px {MONO}; fill: {p['ink']}; }}
    .label {{ font: 600 13px {MONO}; fill: {p['ink']}; }}
    .sub {{ font: 400 11.5px {MONO}; fill: {p['muted']}; }}
    .roll {{ transform: translateY(var(--y)); animation: roll 1.5s cubic-bezier(.2,.75,.15,1) both; }}
    .pulse {{ fill: {p['seal']}; opacity: 0; animation: travel 4.8s cubic-bezier(.45,0,.25,1) 2.2s infinite; }}
    @keyframes draw {{ from {{ stroke-dashoffset: {run}; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes fade {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes roll {{ from {{ transform: translateY(0); }} }}
    @keyframes travel {{ 0% {{ opacity: 0; transform: translateX(0); }} 8% {{ opacity: 1; }}
      80% {{ opacity: 1; transform: translateX({run}px); }} 92%, 100% {{ opacity: 0; transform: translateX({run}px); }} }}
    {REDUCE}
  </style>
  {frame(p, w, h)}
  <text x="44" y="46" class="kicker">HOW I WORK</text>
  <text x="{rx - 52}" y="46" class="motto" text-anchor="end">agents do the legwork · I own the call</text>
  <line x1="{x0}" y1="{ly}" x2="{x_end}" y2="{ly}" class="wire"/>
  {''.join(nodes)}
  <circle cx="{x0}" cy="{ly}" r="3.5" class="pulse"/>
  <line x1="{rx - 30}" y1="30" x2="{rx - 30}" y2="172" class="vrule"/>
  {roller(rx, 104, FACTS['merged'], 'num', 1.9)}
  <g class="pop" style="animation-delay:2.4s">
    <text x="{rx}" y="134" class="label">merged upstream</text>
    <text x="{rx}" y="154" class="sub">{FACTS['aibrix']} AIBrix · {FACTS['xinference']} Xinference</text>
    <text x="{rx}" y="171" class="sub">iterating with maintainers</text>
  </g>
</svg>
"""


# The card shows merged PRs by project, and block colour shows the size of the change (user, 2026-12-09: the self-scored
# impact bands carried almost no information; new PRs could not reach "high" and the other two bands followed title
# wording). Rows: the projects with the most merges, then the rest; the star is the project's GitHub star count.
TOP = 6
SIZES = (("l", 200, "200+ lines"), ("m", 50, "50-199"), ("s", 0, "under 50"))  # (class, minimum changed lines, legend)


def size_class(lines):
    return next(c for c, least, _ in SIZES if lines >= least)


def stars(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def _ledger():
    """(label, star note, blocks) per row: the TOP projects by merges, then one row for the rest."""
    order = {c: i for i, (c, _, _) in enumerate(SIZES)}
    by_repo = {}
    for p in PRS:
        by_repo.setdefault(p["repo"], []).append(size_class(p["lines"]))
    ranked = sorted(by_repo, key=lambda r: (-len(by_repo[r]), -STARS.get(r, 0), r))
    rows = [(name(r), f"\u2605 {stars(STARS[r])}" if r in STARS else "", by_repo[r]) for r in ranked[:TOP]]
    rest = ranked[TOP:]
    if rest:
        rows.append((f"+{len(rest)} projects", "", [b for r in rest for b in by_repo[r]]))
    return [(label, note, sorted(blocks, key=order.get)) for label, note, blocks in rows]


LEDGER = _ledger()


def ledger(p):
    """Merged upstream PRs per project: one bar per row, its segments coloured by changed lines."""
    total = sum(len(b) for _, _, b in LEDGER)
    sizes = "; ".join(f"{sum(b.count(c) for _, _, b in LEDGER)} {legend}" for c, _, legend in SIZES)
    x_lab, x_bar, bh = 44, 250, 18
    unit = (790 - x_bar) / max(len(b) for _, _, b in LEDGER)
    y0, step = 112, 34
    rows = []
    for i, (label, note, blocks) in enumerate(LEDGER):
        y = y0 + i * step
        x, segs = float(x_bar), []
        for c, _, _ in SIZES:
            n = blocks.count(c)
            if n:
                segs.append(f'<rect x="{x:.1f}" y="{y - bh + 4}" width="{max(n * unit - 2, 1.5):.1f}" height="{bh}" rx="3" '
                            f'class="blk {c} grow" style="animation-delay:{0.3 + i * 0.12:.2f}s"/>')
                x += n * unit
        star = f'<text x="{x_bar - 14}" y="{y}" class="note" text-anchor="end">{escape(note)}</text>' if note else ""
        rows.append(f'<text x="{x_lab}" y="{y}" class="area">{escape(label)}</text>{star}{"".join(segs)}'
                    f'<text x="{x + 6:.1f}" y="{y}" class="cnt">{len(blocks)}</text>')
    keys, x = [], 44
    for c, _, legend in SIZES:
        keys.append(f'<rect x="{x}" y="62" width="12" height="9" rx="2" class="blk {c}"/>'
                    f'<text x="{x + 18}" y="70" class="legend">{legend}</text>')
        x += 40 + 7 * len(legend)
    foot = y0 + (len(LEDGER) - 1) * step + 42
    w, h = 880, foot + 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"
  aria-labelledby="t d">
  <title id="t">What got merged</title>
  <desc id="d">{total} merged upstream pull requests across {FACTS['projects']} projects:
    {escape('; '.join(f'{g} {len(b)}' for g, _, b in LEDGER))}. By changed lines: {sizes}.</desc>
  <defs>{GRAIN.format(g=p['grain'])}</defs>
  <style>
    .kicker {{ font: 500 12px {MONO}; fill: {p['muted']}; letter-spacing: 2.6px; }}
    .motto {{ font: italic 400 16px {SERIF}; fill: {p['ink']}; }}
    .legend {{ font: 400 11px {MONO}; fill: {p['muted']}; }}
    .note {{ font: 400 12px {MONO}; fill: {p['muted']}; }}
    .area {{ font: 600 14px {MONO}; fill: {p['ink']}; }}
    .cnt {{ font: 600 14px {MONO}; fill: {p['ink']}; }}
    .blk.l {{ fill: {p['seal']}; }}
    .blk.m {{ fill: {p['ink']}; fill-opacity: .78; }}
    .blk.s {{ fill: {p['ink']}; fill-opacity: .28; }}
    .grow {{ transform-box: fill-box; transform-origin: left center; animation: grow .6s cubic-bezier(.3,1.2,.5,1) both; }}
    @keyframes grow {{ from {{ opacity: 0; transform: scaleX(0); }} to {{ opacity: 1; transform: none; }} }}
    {REDUCE}
  </style>
  {frame(p, w, h)}
  <text x="44" y="46" class="kicker">WHAT GOT MERGED, BY PROJECT</text>
  <text x="836" y="46" class="motto" text-anchor="end">{total} PRs · {FACTS['projects']} projects</text>
  {''.join(keys)}
  {''.join(rows)}
  <text x="44" y="{foot}" class="legend">The {TOP} projects with the most merges, then the rest. \u2605 = the project's GitHub stars.</text>
</svg>
"""


def readme():
    total = len(PRS)
    top = f"{FACTS['aibrix']} in vLLM AIBrix and {FACTS['xinference']} in Xinference"
    groups = ", ".join(f"{g} {len(b)}" for g, _, b in LEDGER)
    query = "author:Jackmeson1 is:pr is:merged " + " ".join(f"repo:{r}" for r in sorted(REPO_COUNTS))
    link = f"https://github.com/search?q={quote_plus(query)}&type=pullrequests&s=created&o=desc"
    return f"""<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/card-dark.svg">
  <img alt="Jack. SDET, agentic workflows, open source. Agentic coding is here. Open source iterates faster than ever. I'm in: finding, fixing, getting it merged." src="assets/card-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg">
  <img alt="How I work: agents sweep and reproduce, a second model reviews, I decide and ship. {total} merged upstream PRs, {top}." src="assets/flow-light.svg" width="100%">
</picture>

<a href="{link}">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/merged-dark.svg">
  <img alt="What got merged: {total} upstream PRs across {FACTS['projects']} projects: {groups}" src="assets/merged-light.svg" width="100%">
</picture>
</a>
"""


if __name__ == "__main__":
    for old in HERE.glob("stats-*.svg"):
        old.unlink()
    outputs = {HERE.parent / "README.md": readme()}
    for mode, pal in PALETTES.items():
        outputs.update({HERE / f"card-{mode}.svg": card(pal), HERE / f"flow-{mode}.svg": workflow(pal),
                        HERE / f"merged-{mode}.svg": ledger(pal)})
    for path, text in outputs.items():
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("built", sorted(p.name for p in outputs), f"({FACTS['merged']} PRs, {FACTS['projects']} projects)")
