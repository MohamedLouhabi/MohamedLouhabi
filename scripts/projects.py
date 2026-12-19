"""Build one SVG card per featured project into cards/.

Same look as hero.svg. Thumbnails come from assets/thumbs, icons from
assets/icons. Run: python scripts/projects.py
"""
import base64
from html import escape
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parent.parent
FONT = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
W, H = 600, 610
TX, TY, TW, TH = 20, 20, 560, 315

PROJECTS = [
    {
        "slug": "solstice",
        "title": "Solstice",
        "tagline": "AI e-commerce store",
        "accent": "#f2b705",
        "desc": "An AI shopping assistant that searches products and answers "
                "questions, plus an admin panel for products, orders and assistant logs.",
        "icons": ["nextjs", "ts", "supabase", "tailwind", "vercel"],
        "links": ["Live demo", "Code"],
    },
    {
        "slug": "trackly",
        "title": "Trackly",
        "tagline": "Project tracking SaaS",
        "accent": "#2ea043",
        "desc": "Multi-tenant app where teams manage projects on a kanban board "
                "and read weekly analytics computed in the database.",
        "icons": ["nextjs", "ts", "supabase", "postgres", "vercel"],
        "links": ["Live demo", "Code"],
    },
    {
        "slug": "reco",
        "title": "Reco pipeline",
        "tagline": "Product recommendations",
        "accent": "#e03131",
        "desc": "Events go through Kafka into a data lake, Spark trains ALS and "
                "FP-Growth models, Airflow runs it all. I built the Kafka "
                "ingestion and the Airflow + Streamlit part.",
        "icons": ["kafka", "python", "docker"],
        "links": ["Code"],
    },
    {
        "slug": "portfolio",
        "title": "3D portfolio",
        "tagline": "Scroll-driven 3D site",
        "accent": "#4263eb",
        "desc": "The camera follows a path around an animated character who "
                "walks, talks and points at the work as you scroll.",
        "icons": ["threejs", "js"],
        "links": ["Live demo", "Code"],
    },
]


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def pipeline_thumb():
    """Drawn diagram for the project that has no live site."""
    steps = [("Events", "#8b949e"), ("Kafka", "#e6edf3"), ("Data lake", "#5ec8ff"),
             ("Spark ML", "#f2b705"), ("Streamlit", "#e03131")]
    out = [f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" fill="url(#pipeBg)"/>']
    # faint grid
    for gx in range(TX, TX + TW, 28):
        out.append(f'<line x1="{gx}" y1="{TY}" x2="{gx}" y2="{TY+TH}" stroke="#ffffff" stroke-opacity="0.04"/>')
    for gy in range(TY, TY + TH, 28):
        out.append(f'<line x1="{TX}" y1="{gy}" x2="{TX+TW}" y2="{gy}" stroke="#ffffff" stroke-opacity="0.04"/>')
    bw, bh, gap = 92, 58, 18
    x0 = TX + (TW - (len(steps) * bw + (len(steps) - 1) * gap)) / 2
    y = TY + 104
    for i, (name, color) in enumerate(steps):
        x = x0 + i * (bw + gap)
        out.append(f'<rect x="{x:.0f}" y="{y}" width="{bw}" height="{bh}" rx="10" '
                   f'fill="#0d1117" stroke="{color}" stroke-width="1.6"/>')
        out.append(f'<text x="{x+bw/2:.0f}" y="{y+bh/2+6}" text-anchor="middle" '
                   f'font-size="15" font-weight="600" fill="#e6edf3">{name}</text>')
        if i:
            ax = x - gap
            out.append(f'<path d="M{ax+3:.0f},{y+bh/2} h{gap-9}" stroke="#58a6ff" stroke-width="2"/>')
            out.append(f'<path d="M{x-6:.0f},{y+bh/2-5} l5,5 l-5,5" stroke="#58a6ff" '
                       f'stroke-width="2" fill="none"/>')
    # Airflow orchestration bar under the flow
    bx, bwid = x0, len(steps) * bw + (len(steps) - 1) * gap
    out.append(f'<rect x="{bx:.0f}" y="{y+bh+34}" width="{bwid:.0f}" height="40" rx="10" '
               f'fill="#0d1117" stroke="#30363d" stroke-dasharray="5 4"/>')
    out.append(f'<text x="{bx+bwid/2:.0f}" y="{y+bh+60}" text-anchor="middle" font-size="15" '
               f'fill="#8b949e">Airflow schedules every step</text>')
    out.append(f'<text x="{TX+24}" y="{TY+48}" font-size="14" letter-spacing="2" '
               f'fill="#58a6ff">ALS + FP-GROWTH RECOMMENDATIONS</text>')
    return "\n".join(out)


def card(p):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}" font-family="{FONT}">',
           f"""<defs>
  <clipPath id="thumb"><rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="10"/></clipPath>
  <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.6" stop-color="#0d1117" stop-opacity="0"/><stop offset="1" stop-color="#0d1117" stop-opacity="0.55"/></linearGradient>
  <linearGradient id="pipeBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1730"/><stop offset="1" stop-color="#141a2e"/></linearGradient>
</defs>""",
           f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="#0d1117" stroke="#30363d"/>']

    # thumbnail
    out.append('<g clip-path="url(#thumb)">')
    thumb = ROOT / "assets" / "thumbs" / f"{p['slug']}.jpg"
    if thumb.exists():
        out.append(f'<image x="{TX}" y="{TY}" width="{TW}" height="{TH}" '
                   f'preserveAspectRatio="xMidYMid slice" href="{data_uri(thumb, "image/jpeg")}"/>')
    else:
        out.append(pipeline_thumb())
    out.append(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" fill="url(#shade)"/>')
    out.append("</g>")
    out.append(f'<rect x="{TX+0.5}" y="{TY+0.5}" width="{TW-1}" height="{TH-1}" rx="10" '
               f'fill="none" stroke="#30363d"/>')

    # status pill on the thumbnail
    live = "Live demo" in p["links"]
    label = "LIVE" if live else "CODE"
    dot = "#2ea043" if live else "#8b949e"
    out.append(f'<rect x="{TX+14}" y="{TY+TH-44}" width="{78 if live else 82}" height="30" rx="15" '
               f'fill="#0d1117" fill-opacity="0.85" stroke="#30363d"/>')
    out.append(f'<circle cx="{TX+32}" cy="{TY+TH-29}" r="5" fill="{dot}"/>')
    out.append(f'<text x="{TX+44}" y="{TY+TH-24}" font-size="14" font-weight="700" '
               f'letter-spacing="1.5" fill="#e6edf3">{label}</text>')

    # title and tagline
    out.append(f'<rect x="28" y="364" width="5" height="54" rx="2.5" fill="{p["accent"]}"/>')
    out.append(f'<text x="46" y="392" font-size="32" font-weight="700" fill="#f0f6fc">{escape(p["title"])}</text>')
    out.append(f'<text x="47" y="417" font-size="17" font-weight="600" fill="#58a6ff">{escape(p["tagline"])}</text>')

    # description
    for i, line in enumerate(textwrap.wrap(p["desc"], 64)[:4]):
        out.append(f'<text x="28" y="{454 + i*24}" font-size="16.5" fill="#c9d1d9">{escape(line)}</text>')

    # footer: icons left, links right
    out.append(f'<line x1="28" y1="540" x2="{W-28}" y2="540" stroke="#21262d"/>')
    for i, name in enumerate(p["icons"]):
        icon = ROOT / "assets" / "icons" / f"{name}.svg"
        out.append(f'<image x="{28 + i*46}" y="555" width="36" height="36" '
                   f'href="{data_uri(icon, "image/svg+xml")}"/>')
    x = W - 28
    for name in reversed(p["links"]):
        w = 14 + len(name) * 9
        x -= w
        primary = name == "Live demo"
        out.append(f'<rect x="{x}" y="558" width="{w}" height="30" rx="8" '
                   f'fill="{"#1f6feb" if primary else "#21262d"}" stroke="{"#1f6feb" if primary else "#30363d"}"/>')
        out.append(f'<text x="{x + w/2:.0f}" y="578" text-anchor="middle" font-size="14" '
                   f'font-weight="600" fill="#ffffff">{name}</text>')
        x -= 10

    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    out_dir = ROOT / "cards"
    out_dir.mkdir(exist_ok=True)
    for p in PROJECTS:
        (out_dir / f"{p['slug']}.svg").write_text(card(p), encoding="utf-8")
        print(f"cards/{p['slug']}.svg written")
