"""Build hero.svg: profile header card with a 3D contribution board.

Data comes from the GitHub GraphQL API through the gh CLI
(GH_TOKEN must be set in CI). Run: python scripts/hero.py
"""
import base64
import json
from pathlib import Path
import subprocess
from datetime import date
from html import escape

USER = "MohamedLouhabi"
TITLE = "Full-stack \u00b7 AI \u00b7 Data"
SUBTITLE = "Web apps, AI features and data pipelines, one feature at a time"
ICONS = ["ts", "nextjs", "supabase", "python", "kafka", "docker"]
ROOT = Path(__file__).resolve().parent.parent
ABOUT = [
    "I build web apps with real auth and a real",
    "database, and add AI where it actually helps.",
    "On the data side I work with Kafka and Airflow.",
]
CHECKS = [
    "Full-stack apps with Next.js and Supabase",
    "AI features on top of LLMs",
    "Data pipelines with Kafka and Airflow",
]
# Each cube takes the colour of the language most committed that day.
LANG_GROUPS = [
    # (label, icons, colour, languages)
    ("Python", ["python"], "#4263eb", {"Python", "Jupyter Notebook"}),
    ("TS / JS", ["ts", "js"], "#f2b705", {"TypeScript", "JavaScript"}),
    ("HTML / CSS", ["html"], "#e03131", {"HTML", "CSS", "SCSS"}),
]
OTHER = ("Other", "#2ea043")
DAY_NAMES = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
FONT = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { stargazerCount forkCount }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
      commitContributionsByRepository(maxRepositories: 100) {
        repository { primaryLanguage { name } }
        contributions(first: 100) { nodes { occurredAt commitCount } }
      }
    }
  }
}
"""


def fetch():
    out = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"login={USER}"],
        check=True, capture_output=True, text=True,
    ).stdout
    return json.loads(out)["data"]["user"]


def day_colors(collection):
    """date -> colour of the language with the most commits that day."""
    per_day = {}
    for item in collection["commitContributionsByRepository"]:
        lang = (item["repository"]["primaryLanguage"] or {}).get("name")
        for node in item["contributions"]["nodes"]:
            day = node["occurredAt"][:10]
            counts = per_day.setdefault(day, {})
            counts[lang] = counts.get(lang, 0) + node["commitCount"]
    colors = {}
    for day, counts in per_day.items():
        top = max(counts, key=counts.get)
        colors[day] = next((g[2] for g in LANG_GROUPS if top in g[3]), OTHER[1])
    return colors


def shade(hex_color, factor):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * factor))) for c in (r, g, b))


def poly(points, fill, extra=""):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}" {extra}/>'


def board(weeks, colors, ox, oy, c):
    """Isometric board: weeks run down-right, weekdays up-right."""
    # flatter than true isometric so the long board fits the card width
    W = (c, c * 0.3)
    D = (c * 0.6, -c * 0.5)

    def p(w, d, h=0.0):
        return (ox + w * W[0] + d * D[0], oy + w * W[1] + d * D[1] - h)

    n = len(weeks)
    parts = []
    # slab under the board
    t = 5
    a, b, cc, dd = p(0, 0), p(n, 0), p(n, 7), p(0, 7)
    parts.append(poly([a, b, (b[0], b[1] + t), (a[0], a[1] + t)], "#8c959f"))
    parts.append(poly([b, cc, (cc[0], cc[1] + t), (b[0], b[1] + t)], "#6e7781"))
    parts.append(poly([a, b, cc, dd], "#d0d7de"))
    # tile grid
    for w in range(n):
        for d in range(7):
            parts.append(poly([p(w, d), p(w + 1, d), p(w + 1, d + 1), p(w, d + 1)],
                              "#e6eaef", 'stroke="#c4ccd4" stroke-width="0.4"'))

    # text lying flat on the board: x along the weeks, glyphs up along the days
    wl, dl = (W[0] ** 2 + W[1] ** 2) ** 0.5, (D[0] ** 2 + D[1] ** 2) ** 0.5
    m = (f"{W[0]/wl:.3f} {W[1]/wl:.3f} {-D[0]/dl:.3f} {-D[1]/dl:.3f}")

    def flat(x, y, text, anchor, size=9.5, color="#8b949e", weight="400"):
        return (f'<text transform="matrix({m} {x:.1f} {y:.1f})" '
                f'text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" '
                f'fill="{color}">{text}</text>')

    labels = []
    # weekday names past the newest week (GitHub weeks start on Sunday)
    for d, name in enumerate(DAY_NAMES):
        if d % 2 == 0:
            continue  # Mon, Wed, Fri only, like GitHub, so the text can be big
        x, y = p(n + 0.35, d - 0.1)
        labels.append(flat(x, y, name, "start", round(c * 0.85, 1), "#c9d1d9", "600"))

    # months: darker line where a month starts, name on the back edge
    last_label = -9
    prev = None
    for w, week in enumerate(weeks):
        month = week["contributionDays"][0]["date"][:7]
        if prev and month != prev:
            parts.append(f'<line x1="{p(w, 0)[0]:.1f}" y1="{p(w, 0)[1]:.1f}" '
                         f'x2="{p(w, 7)[0]:.1f}" y2="{p(w, 7)[1]:.1f}" '
                         f'stroke="#6e7781" stroke-width="1.3"/>')
        starts = [k for k in range(1, n) if weeks[k]["contributionDays"][0]["date"][:7]
                  != weeks[k - 1]["contributionDays"][0]["date"][:7]]
        room = w > 0 or not starts or starts[0] >= 3  # first partial month only if wide enough
        if month != prev and w - last_label >= 3 and room:
            # under the front edge: cubes grow upward, so they never cover it
            t0, t1 = p(w, -0.15), p(w, -0.9)
            labels.append(f'<line x1="{t0[0]:.1f}" y1="{t0[1]:.1f}" x2="{t1[0]:.1f}" '
                          f'y2="{t1[1]:.1f}" stroke="#8b949e" stroke-width="1.2"/>')
            x, y = p(w + 0.2, -2.0)
            name = MONTH_NAMES[int(month[5:7]) - 1]
            labels.append(flat(x, y, name, "start", round(c * 1.0, 1), "#f0f6fc", "700"))
            last_label = w
        prev = month
    # cubes, back to front
    for w, week in enumerate(weeks):
        days = week["contributionDays"]
        for d in range(6, -1, -1):
            if d >= len(days):
                continue
            day = days[d]
            if not day["contributionCount"]:
                continue
            color = colors.get(day["date"], OTHER[1])
            h = c * min(0.6 + day["contributionCount"] * 0.2, 2.0)
            m = 0.12  # small gap so blocks read as separate pieces
            P0, P1 = p(w + m, d + m), p(w + 1 - m, d + m)
            P2, P3 = p(w + 1 - m, d + 1 - m), p(w + m, d + 1 - m)
            up = lambda q: (q[0], q[1] - h)
            parts.append(poly([P0, P1, up(P1), up(P0)], shade(color, 0.78)))
            parts.append(poly([P1, P2, up(P2), up(P1)], shade(color, 0.6)))
            parts.append(poly([up(P0), up(P1), up(P2), up(P3)], color))
    parts.extend(labels)
    return "\n".join(parts)


def check_icon(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="#1f6feb"/>'
            f'<path d="M{x-5},{y} l3.5,3.5 l6.5,-7" stroke="#fff" stroke-width="2.4" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def png_size(path):
    head = path.read_bytes()[16:24]
    return int.from_bytes(head[:4], "big"), int.from_bytes(head[4:], "big")


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def character(x, y, h):
    png = ROOT / "assets" / "character.png"
    cw, ch = png_size(png)
    w = h * cw / ch
    return (f'<image x="{x}" y="{y}" width="{w:.0f}" height="{h}" '
            f'href="{data_uri(png, "image/png")}" mask="url(#fadeBottom)"/>')


def cube_logo(x, y, s):
    top = [(x, y + s * 0.25), (x + s * 0.5, y), (x + s, y + s * 0.25), (x + s * 0.5, y + s * 0.5)]
    left = [(x, y + s * 0.25), (x + s * 0.5, y + s * 0.5), (x + s * 0.5, y + s), (x, y + s * 0.75)]
    right = [(x + s * 0.5, y + s * 0.5), (x + s, y + s * 0.25), (x + s, y + s * 0.75), (x + s * 0.5, y + s)]
    return "\n".join([poly(top, "url(#cubeTop)"), poly(left, "url(#cubeLeft)"),
                      poly(right, "url(#cubeRight)")])


def build(data):
    repos = data["repositories"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    forks = sum(r["forkCount"] for r in repos["nodes"])
    cal = data["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-26:]  # last six months, bigger blocks
    width, height = 1000, 970

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="{FONT}">',
           """<defs>
  <linearGradient id="cubeTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5ec8ff"/><stop offset="1" stop-color="#3b82f6"/></linearGradient>
  <linearGradient id="cubeLeft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b82f6"/><stop offset="1" stop-color="#6d28d9"/></linearGradient>
  <linearGradient id="cubeRight" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2563eb"/><stop offset="1" stop-color="#4c1d95"/></linearGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.72" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
  <mask id="fadeBottom" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#fade)"/></mask>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1730"/><stop offset="1" stop-color="#141a2e"/></linearGradient>
</defs>""",
           f'<rect x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="14" fill="#0d1117" stroke="#30363d"/>']

    # header
    out.append(character(34, 18, 196))
    out.append(f'<text x="196" y="88" font-size="44" font-weight="700" fill="#f0f6fc">{escape(TITLE)}</text>')
    out.append(f'<text x="198" y="124" font-size="19" fill="#8b949e">{escape(SUBTITLE)}</text>')

    # tech icons
    for i, name in enumerate(ICONS):
        icon = ROOT / "assets" / "icons" / f"{name}.svg"
        out.append(f'<image x="{198 + i*52}" y="148" width="42" height="42" '
                   f'href="{data_uri(icon, "image/svg+xml")}"/>')
    out.append(f'<line x1="40" y1="216" x2="{width-40}" y2="216" stroke="#21262d"/>')

    # about
    out.append('<text x="40" y="262" font-size="26" font-weight="700" fill="#f0f6fc">About</text>')
    for i, line in enumerate(ABOUT):
        out.append(f'<text x="40" y="{298 + i*25}" font-size="16.5" fill="#c9d1d9">{escape(line)}</text>')
    for i, item in enumerate(CHECKS):
        y = 286 + i * 36
        out.append(check_icon(552, y))
        out.append(f'<text x="574" y="{y+6}" font-size="17" fill="#e6edf3">{escape(item)}</text>')

    # 3D board panel, full width so days and months stay readable
    px, py, pw, ph = 40, 380, width - 80, 410
    out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="url(#panel)" stroke="#30363d"/>')
    out.append(f'<text x="{px+22}" y="{py+34}" font-size="19" font-weight="700" fill="#f0f6fc">Contributions</text>')
    out.append(f'<text x="{px+22}" y="{py+58}" font-size="14" fill="#8b949e">Last 6 months, one block per day, coloured by language</text>')
    n = len(weeks)
    c = 22
    ox = px + (pw - (n * 1.0 + 7 * 0.6 + 2) * c) / 2
    oy = py + 84 + (7 * 0.5 + 2.0) * c
    out.append(board(weeks, day_colors(data["contributionsCollection"]), ox, oy, c))

    # legend: which colour is which language
    x = 40
    for label, icons, color, _ in LANG_GROUPS + [(OTHER[0], [], OTHER[1], None)]:
        out.append(f'<rect x="{x}" y="816" width="16" height="16" rx="4" fill="{color}"/>')
        x += 24
        for name in icons:
            icon = ROOT / "assets" / "icons" / f"{name}.svg"
            out.append(f'<image x="{x}" y="812" width="24" height="24" '
                       f'href="{data_uri(icon, "image/svg+xml")}"/>')
            x += 29
        out.append(f'<text x="{x}" y="830" font-size="17" fill="#c9d1d9">{label}</text>')
        x += len(label) * 9 + 34

    # stats
    out.append('<text x="40" y="880" font-size="21" font-weight="700" fill="#f0f6fc">GitHub Stats</text>')
    out.append(f'<line x1="186" y1="873" x2="{width-40}" y2="873" stroke="#21262d"/>')
    stats = [
        (str(stars), "Stars"),
        (str(forks), "Forks"),
        (str(cal["totalContributions"]), "Contributions this year"),
        (date.today().strftime("%b %d, %Y"), "Last updated"),
    ]
    col = (width - 80) / 4
    for i, (value, label) in enumerate(stats):
        cx = 40 + i * col
        if i:
            out.append(f'<line x1="{cx:.0f}" y1="898" x2="{cx:.0f}" y2="950" stroke="#30363d"/>')
        out.append(f'<text x="{cx+28:.0f}" y="922" font-size="20" font-weight="700" fill="#f0f6fc">{escape(value)}</text>')
        out.append(f'<text x="{cx+28:.0f}" y="946" font-size="15" fill="#8b949e">{escape(label)}</text>')

    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    # new file name so GitHub drops the old cached image
    with open("profile-card.svg", "w", encoding="utf-8") as f:
        f.write(build(fetch()))
    print("profile-card.svg written")
