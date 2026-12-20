#!/usr/bin/env python3
"""Draws every image on this profile and writes README.md.

Run: python3 build.py
No dependencies.
"""
import os
import textwrap
from xml.sax.saxutils import escape

LOGIN = "saurav-codes"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets")
FONT = 'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace'

THEMES = {
    "dark": dict(win="#161b22", line="#30363d", fg="#e6edf3", dim="#8b949e", green="#3fb950",
                 blue="#58a6ff", yellow="#d29922", purple="#bc8cff", red="#ff7b72", ox="#c69063", hoof="#7d5a3c"),
    "light": dict(win="#f6f8fa", line="#d0d7de", fg="#1f2328", dim="#59636e", green="#1a7f37",
                  blue="#0969da", yellow="#9a6700", purple="#8250df", red="#cf222e", ox="#8b5e34", hoof="#4a3019"),
}
LAYOUTS = ("desktop", "mobile")

PROJECTS = [
    dict(slug="ox", name="ox", href="https://deploywithox.com", where="deploywithox.com",
         desc="Deploys GitHub repos to your own Ubuntu server with systemd and Caddy. HTTPS and backups, no Docker."),
    dict(slug="lazyplanner", name="LazyPlanner", href="https://lazyplanner.app", where="lazyplanner.app",
         desc="AI planning SaaS. Pulls tasks from GitHub, Asana, Gmail and Linear and reschedules your day with AI."),
    dict(slug="knob", name="knob", href=f"https://github.com/{LOGIN}/knob", where="GitHub",
         desc="Tiny macOS notch utility: speaker and mic priority, mic mute, open ports. 0% CPU when idle."),
    dict(slug="stacksync-mini", name="stacksync-mini", href=f"https://github.com/{LOGIN}/stacksync-mini", where="GitHub",
         desc="A small, readable two-way sync between Salesforce and Postgres, built step by step."),
    dict(slug="agent-skills", name="agent-skills", href=f"https://github.com/{LOGIN}/agent-skills", where="GitHub",
         desc="Index of AI agent skill repos with one-command installs."),
    dict(slug="oxzoo", name="oxzoo", href=f"https://github.com/{LOGIN}?tab=repositories&q=oxzoo", where="GitHub",
         desc="40+ example apps, from Django and Rails to Phoenix and Axum, each one deployed with ox."),
]

SKILLS = [
    ("design-wisdom", "design tactics and audit moves from ~800 talks by working designers"),
    ("frontend-design", "minimalist design-taste rules for frontend UI, with hard bans on AI-slop patterns"),
    ("avoid-ai-writing", "audit and rewrite text to remove AI writing patterns"),
    ("atomic-commits", "split a messy worktree into clean atomic commits"),
    ("tmux-agents", "run parallel coding agents as panes in your own tmux server"),
]

X_ICON = "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"
LINKEDIN_ICON = "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"

LINKS = [
    ("globe", "Portfolio", "https://sorv.dev"),
    ("rss", "Blog", "https://blog.sorv.dev"),
    ("x", "@saurav__codes", "https://x.com/saurav__codes"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/saurav-sharma-23b162315"),
]

JOBS = [
    ("Independent, own products", "", "Nov 2025 to present", [
        "Took a break after Generative Studio to rest, learn new stacks and try product ideas",
        "Those experiments became LazyPlanner and ox, both built and run on my own",
    ]),
    ("Senior Backend Engineer", "Generative Studio", "Jul 2025 to Oct 2025", [
        "Built Python backend services for real-time AI voice workflows (LiveKit, ElevenLabs, Deepgram, OpenAI APIs, Telnyx, FastAPI)",
        "Worked on low-latency processing, orchestration and third-party integrations",
        "Shipped backend features with a small remote product team",
    ]),
    ("Django Developer", "Fillyouin", "Oct 2024 to Nov 2024", [
        "Built AI candidate-to-job matching features with Django and the OpenAI API",
        "Added CKEditor-based email template editing for internal users",
        "Integrated Google Calendar and Jitsi meetings into the product",
    ]),
    ("Django Developer", "The Payroll App", "May 2023 to Sep 2024", [
        "Built and maintained features for a payroll SaaS covering payroll, tax reporting and employee benefits",
        "Refactored backend code to improve maintainability and test coverage with pytest",
        "Owned backend work for new features from implementation through deployment",
    ]),
    ("Python Django Developer", "Valar Digital", "Sep 2021 to Apr 2023", [
        "Built SaaS products including LeadPlane, GoodMeeting and EmailVerifier using Django and PostgreSQL",
        "Developed image-processing tools for Random Tools with NumPy and OpenCV",
        "Added background jobs with Celery and Redis and search features with Elasticsearch and Haystack",
        "Worked on backend refactors and product features for Clasiq Cars",
    ]),
]

TOOLBOX = [
    ("Languages and frameworks", "Python, Django, Django REST Framework, Django Channels, FastAPI, Go, Vue.js, HTMX, JavaScript"),
    ("Data", "PostgreSQL, MySQL, SQLite, Redis"),
    ("Infra and tools", "Celery, Docker, systemd, Caddy, Git, Linux, pytest, REST APIs, WebSockets, LiveKit, OpenAI and LLM APIs"),
]

STATIONS = ["git push", "build", "systemd", "caddy", "live"]


def css(t, extra=""):
    return f"""<style>
text{{font-family:{FONT};white-space:pre}}
.fg{{fill:{t['fg']}}}.dim{{fill:{t['dim']}}}.g{{fill:{t['green']}}}.bl{{fill:{t['blue']}}}
.y{{fill:{t['yellow']}}}.p{{fill:{t['purple']}}}.r{{fill:{t['red']}}}
.b{{fill:{t['fg']};font-weight:700}}.gb{{fill:{t['green']};font-weight:700}}
{extra}</style>"""


def run_text(x, y, runs, cw, fs):
    """Colored runs locked to a character grid, so every font lines up the same."""
    out, col = [], 0
    for text, cls in runs:
        lead = len(text) - len(text.lstrip(" "))
        body = text.strip(" ")
        if body:
            out.append(
                f'<text x="{x + (col + lead) * cw:.1f}" y="{y:.1f}" font-size="{fs}" class="{cls}" '
                f'textLength="{len(body) * cw:.1f}">{escape(body)}</text>'
            )
        col += len(text)
    return "".join(out)


def svg(w, h, body, label):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{w}" height="{h:.0f}" '
        f'viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{escape(label)}">{body}</svg>\n'
    )


SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
TITLE = "AI / Backend Engineer & Indie Hacker"
TAGLINE = "5+ years of Python and Django. Now building ox and LazyPlanner."


def hero(layout, t):
    desk = layout == "desktop"
    W, pad, name_fs, fs, sub_fs, px = (880, 40, 40, 18, 16, 6) if desk else (400, 20, 30, 13.5, 14, 3)
    cw = fs * 0.6
    lines = [TAGLINE] if desk else textwrap.wrap(TAGLINE, 34)
    y_name = pad + name_fs * 0.82
    y_title = y_name + (36 if desk else 28)
    y_sub = y_title + (34 if desk else 28)
    H = y_sub + (len(lines) - 1) * 21 + pad - 4
    ox_w, ox_h = 20 * px, 11 * px
    ox_x = W - pad - ox_w
    ox_y = (H - ox_h) / 2 if desk else pad - 4
    colors = dict(b=t["ox"], y=t["yellow"], e="#0d1117", n=t["red"], k=t["hoof"])
    style = css(t, f"""
.in{{opacity:0;animation:in .6s ease-out forwards}}
.cur{{animation:blink 1.1s steps(1) infinite}}
.lid{{opacity:0;animation:lid 5s steps(1) infinite}}
@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{50%{{opacity:0}}}}@keyframes lid{{95%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.in{{opacity:1;animation:none}}.cur,.lid{{animation:none}}}}
""")
    body = (
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1:.0f}" rx="12" fill="{t["win"]}" stroke="{t["line"]}"/>'
        f'<g class="in"><text x="{pad}" y="{y_name:.1f}" font-size="{name_fs}" font-weight="700" class="fg" '
        f'style="font-family:{SANS}">Saurav Sharma</text></g>'
        f'<g class="in" style="animation-delay:.15s">' + run_text(pad, y_title, [(TITLE, "bl")], cw, fs)
        + f'<rect class="cur" x="{pad + (len(TITLE) + .4) * cw:.1f}" y="{y_title - fs + 2:.1f}" width="{cw * .9:.1f}" height="{fs + 1}" fill="{t["blue"]}"/></g>'
        + f'<g class="in" style="animation-delay:.3s">'
        + "".join(f'<text x="{pad}" y="{y_sub + n * 21:.1f}" font-size="{sub_fs}" class="dim" style="font-family:{SANS}">{escape(line)}</text>' for n, line in enumerate(lines))
        + "</g>"
        + f'<g class="in" style="animation-delay:.45s"><g transform="translate({ox_x} {ox_y:.0f})" shape-rendering="crispEdges">'
        + pixels(OX + LEGS[0], px, 0, colors)
        + f'<rect class="lid" x="{15 * px}" y="{4 * px}" width="{px}" height="{px}" fill="{t["ox"]}"/></g></g>'
    )
    return svg(W, H, style + body, f"Saurav Sharma, {TITLE}. {TAGLINE}")


def card(layout, t, p):
    desk = layout == "desktop"
    W = 880 if desk else 400
    fs, dfs, x = 15, (13.5 if desk else 13), 20
    where = p["where"] + " ↗"
    lines = [p["desc"]] if desk else textwrap.wrap(p["desc"], int((W - x - 16) / (dfs * 0.6)))
    box = 40 + len(lines) * 20 + 10
    parts = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{box - 1}" rx="10" fill="{t["win"]}" stroke="{t["line"]}"/>',
        run_text(x, 29, [(p["name"], "b")], fs * 0.6, fs),
        run_text(W - 18 - len(where) * 7.5, 28, [(where, "bl")], 7.5, 12.5),
    ]
    for n, line in enumerate(lines):
        parts.append(run_text(x, 54 + n * 20, [(line, "dim")], dfs * 0.6, dfs))
    return svg(W, box + 10, css(t) + "".join(parts), f"{p['name']}: {p['desc']}")


def icon(kind, t):
    c = t["fg"]
    if kind == "x":
        return f'<path d="{X_ICON}" fill="{c}"/>'
    if kind == "linkedin":
        return f'<path d="{LINKEDIN_ICON}" fill="#0a66c2"/>'
    if kind == "rss":
        return (f'<circle cx="5" cy="19" r="2.6" fill="#f26522"/>'
                f'<path d="M3 11a10 10 0 0 1 10 10M3 3.5A17.5 17.5 0 0 1 20.5 21" fill="none" stroke="#f26522" stroke-width="3.2" stroke-linecap="round"/>')
    return (f'<g fill="none" stroke="{c}" stroke-width="1.9"><circle cx="12" cy="12" r="10"/>'
            f'<ellipse cx="12" cy="12" rx="4.2" ry="10"/><path d="M2 12h20"/></g>')


def pill(t, kind, text):
    fs, cw, h = 14, 8.4, 36
    w = round(40 + len(text) * cw + 16)
    body = (
        css(t)
        + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{t["win"]}" stroke="{t["line"]}"/>'
        + f'<g transform="translate(14 10) scale(.6667)">{icon(kind, t)}</g>'
        + run_text(40, 23, [(text, "fg")], cw, fs)
    )
    return svg(w, h, body, text)


OX = [
    "..............y...y.",
    "....bbbb......yy.yy.",
    "...bbbbbbbbb..bbbbb.",
    "..bbbbbbbbbbbbbbbbbb",
    ".bbbbbbbbbbbbbbbebbb",
    "b.bbbbbbbbbbbbbbbbbn",
    "b.bbbbbbbbbbbbb.bbb.",
    "..bbbbbbbbbbbbb.....",
]
LEGS = [
    ["..bb..bb...bb..bb...", "..bb..bb...bb..bb...", "..kk..kk...kk..kk..."],
    ["..bb...bb.bb...bb...", ".bb.....bbb.....bb..", ".kk.....kkk.....kk.."],
]


def pixels(rows, px, y0, colors):
    return "".join(
        f'<rect x="{c * px}" y="{y0 + r * px}" width="{px}" height="{px}" fill="{colors[ch]}"/>'
        for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != "."
    )


def footer(layout, t):
    desk = layout == "desktop"
    W, px, fs = (880, 4, 12) if desk else (400, 3, 10.5)
    colors = dict(b=t["ox"], y=t["yellow"], e="#0d1117", n=t["red"], k=t["hoof"])
    ox_w, ox_h = 20 * px, 11 * px
    ground = ox_h + 10
    H = ground + 46
    dur = 16
    travel = W + ox_w
    xs = [W * (i + 0.5) / len(STATIONS) for i in range(len(STATIONS))]
    frames, marks = [], []
    for i, (x, name) in enumerate(zip(xs, STATIONS)):
        at = (x + ox_w / 2) / travel * 92
        frames.append(f"@keyframes s{i}{{0%,{at:.1f}%{{fill:{t['dim']}}}{at + 1:.1f}%,94%{{fill:{t['green']}}}100%{{fill:{t['dim']}}}}}")
        text = name + (" ✓" if name == "live" else "")
        marks.append(
            f'<rect class="s s{i}" x="{x - 1:.1f}" y="{ground + 4}" width="2" height="6"/>'
            f'<text class="s s{i}" x="{x:.1f}" y="{ground + 26}" font-size="{fs}" text-anchor="middle">{text}</text>'
        )
    style = css(t, f"""
.s{{fill:{t['dim']}}}
{''.join(f'.s{i}{{animation:s{i} {dur}s linear infinite}}' for i in range(len(STATIONS)))}
.ox{{animation:walk {dur}s linear infinite}}
.la{{animation:step .5s steps(1) infinite}}.lb{{opacity:0;animation:step .5s steps(1) -.25s infinite}}
@keyframes walk{{0%{{transform:translateX({-ox_w}px);opacity:1}}92%{{transform:translateX({W}px);opacity:1}}93%,100%{{transform:translateX({W}px);opacity:0}}}}
@keyframes step{{0%{{opacity:1}}50%{{opacity:0}}}}
{''.join(frames)}
@media (prefers-reduced-motion:reduce){{.ox{{animation:none;transform:translateX({W - ox_w - 12}px)}}.la,.lb{{animation:none}}.s{{animation:none;fill:{t['green']}}}}}
""")
    body = (
        f'<line x1="0" y1="{ground + 1}" x2="{W}" y2="{ground + 1}" stroke="{t["line"]}" stroke-width="2" stroke-dasharray="2 6"/>'
        f'<g class="ox" shape-rendering="crispEdges"><rect x="{-W}" y="{ground}" width="{W + px}" height="2" fill="{t["green"]}"/>'
        + pixels(OX, px, 6, colors)
        + f'<g class="la">{pixels(LEGS[0], px, 6 + 8 * px, colors)}</g>'
        + f'<g class="lb">{pixels(LEGS[1], px, 6 + 8 * px, colors)}</g></g>'
        + "".join(marks)
    )
    return svg(W, H, style + body, "A pixel ox walks from git push to live, the path every ox deploy takes.")


def picture(name, alt, responsive=True, attrs='width="100%"'):
    src = (lambda lay, th: f"assets/{name}-{lay}-{th}.svg") if responsive else (lambda lay, th: f"assets/{name}-{th}.svg")
    rows = ["<picture>"]
    if responsive:
        rows.append(f'<source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="{src("mobile", "dark")}">')
    rows.append(f'<source media="(prefers-color-scheme: dark)" srcset="{src("desktop", "dark")}">')
    if responsive:
        rows.append(f'<source media="(max-width: 600px)" srcset="{src("mobile", "light")}">')
    rows.append(f'<img src="{src("desktop", "light")}" {attrs} alt="{escape(alt, {chr(34): "&quot;"})}">')
    rows.append("</picture>")
    return "".join(rows)


def readme():
    cards = "\n".join(
        f'<a href="{escape(p["href"])}">' + picture(f"card-{p['slug']}", f"{p['name']}: {p['desc']}") + "</a>"
        for p in PROJECTS
    )
    skills = "\n".join(f"- [`{name}`](https://github.com/{LOGIN}/{name}): {text}" for name, text in SKILLS)
    links = "\n".join(
        f'<a href="{href}">' + picture(f"link-{kind}", text, responsive=False, attrs='height="36"') + "</a>"
        for kind, text, href in LINKS
    )
    jobs = "\n\n".join(
        f"**{role}**" + (f" at **{org}**" if org else "") + f"<br>\n<sub>{when} · Remote</sub>\n\n"
        + "\n".join(f"- {b}" for b in bullets)
        for role, org, when, bullets in JOBS
    )
    toolbox = "\n".join(f"- **{k}:** {v}" for k, v in TOOLBOX)
    return f"""<!-- Generated by build.py. Edit that file, not this one. -->
{picture("hero", f"Saurav Sharma, {TITLE}. {TAGLINE}")}

<p>
{links}
</p>

I'm Saurav, an AI / backend engineer with 5+ years of client work building SaaS products, APIs, internal tools and real-time features in Python and Django.
Since late 2025 I have been building my own products: ox, a deployment platform written in Go, and LazyPlanner, an AI planning SaaS.

## What I'm building

<p>
{cards}
</p>

## Experience

{jobs}

Earlier: Django programming content creator at StudyGyaan.

## Skills

{toolbox}

## Agent skills I wrote

{skills}

{picture("footer", "A pixel ox walks from git push to live, the path every ox deploy takes.")}
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    files = {}
    for th, t in THEMES.items():
        for lay in LAYOUTS:
            files[f"hero-{lay}-{th}.svg"] = hero(lay, t)
            files[f"footer-{lay}-{th}.svg"] = footer(lay, t)
            for p in PROJECTS:
                files[f"card-{p['slug']}-{lay}-{th}.svg"] = card(lay, t, p)
        for kind, text, _ in LINKS:
            files[f"link-{kind}-{th}.svg"] = pill(t, kind, text)
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(content)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme())
    print(f"wrote {len(files)} images and README.md")


if __name__ == "__main__":
    main()
