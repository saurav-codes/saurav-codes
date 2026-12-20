#!/usr/bin/env python3
"""Draws every image on this profile, and README.md, from live GitHub data.

Run: python3 build.py
No dependencies. A GitHub Action runs it every day.
"""
import datetime as dt
import json
import os
import textwrap
import urllib.request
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

UNITS = [
    dict(slug="ox", unit="ox.service", href="https://deploywithox.com", where="deploywithox.com",
         desc="Deploys GitHub repos to your own Ubuntu server with systemd and Caddy. HTTPS and backups, no Docker."),
    dict(slug="lazyplanner", unit="lazyplanner.service", href="https://lazyplanner.app", where="lazyplanner.app",
         desc="AI planning SaaS. Pulls tasks from GitHub, Asana, Gmail and Linear and reschedules your day with AI."),
    dict(slug="knob", unit="knob.service", href=f"https://github.com/{LOGIN}/knob", where=f"{LOGIN}/knob",
         desc="Tiny macOS notch utility: speaker and mic priority, mic mute, open ports. 0% CPU when idle."),
    dict(slug="stacksync-mini", unit="stacksync-mini.service", href=f"https://github.com/{LOGIN}/stacksync-mini",
         where=f"{LOGIN}/stacksync-mini",
         desc="A small, readable two-way sync between Salesforce and Postgres, built step by step."),
    dict(slug="agent-skills", unit="agent-skills.target", href=f"https://github.com/{LOGIN}/agent-skills",
         where=f"{LOGIN}/agent-skills",
         desc="Index of my skills for AI coding agents, with one-command installs."),
    dict(slug="oxzoo", unit="oxzoo.slice", href=f"https://github.com/{LOGIN}?tab=repositories&q=oxzoo",
         where="{n} repos",
         desc="{n} example apps, from Django and Rails to Phoenix and Axum, each one deployed with ox."),
]

SKILLS = [
    ("design-wisdom", "design tactics and audit moves from ~800 talks by working designers"),
    ("frontend-design", "minimalist design-taste rules for frontend UI, with hard bans on AI-slop patterns"),
    ("avoid-ai-writing", "audit and rewrite text to remove AI writing patterns"),
    ("gstack-review", "security audit: secrets archaeology, supply chain, CI/CD, LLM security, OWASP, STRIDE"),
    ("atomic-commits", "split a messy worktree into clean atomic commits"),
    ("htmx-expert", "production-grade htmx patterns and web security basics"),
    ("tmux-agents", "run parallel coding agents as panes in your own tmux server"),
]

LINKS = [
    ("sorv.dev", "https://sorv.dev"),
    ("blog.sorv.dev", "https://blog.sorv.dev"),
    ("x.com/saurav__codes", "https://x.com/saurav__codes"),
    ("linkedin.com/in/saurav-sharma", "https://www.linkedin.com/in/saurav-sharma-23b162315"),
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


def api(path):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-build"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def fetch():
    """Public data only: these endpoints never return private repos."""
    user = api(f"/users/{LOGIN}")
    repos, page = [], 1
    while True:
        batch = api(f"/users/{LOGIN}/repos?type=owner&sort=pushed&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    born = dt.datetime.strptime(user["created_at"], "%Y-%m-%dT%H:%M:%SZ")
    today = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    months = (today.year - born.year) * 12 + today.month - born.month - (today.day < born.day)
    pushes = [
        dict(when=dt.datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ"), name=r["name"],
             msg=(r["description"] or "pushed").strip())
        for r in repos
        if not r["fork"] and r["name"] != LOGIN and r["pushed_at"]
    ]
    pushes.sort(key=lambda p: p["when"], reverse=True)
    return dict(
        since=born.strftime("%a %Y-%m-%d"),
        since_short=born.strftime("%Y-%m-%d"),
        age=f"{months // 12}y {months % 12}mo",
        repos=user["public_repos"],
        place=(user["location"] or "earth").strip().lower(),
        zoo=sum(r["name"].startswith("oxzoo-") for r in repos),
        pushes=pushes,
    )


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


def clip_runs(runs, cols):
    out, used = [], 0
    for text, cls in runs:
        room = cols - used
        if len(text) > room:
            out.append((text[: max(room - 1, 0)].rstrip() + "…", cls))
            break
        out.append((text, cls))
        used += len(text)
    return out


def svg(w, h, body, label):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{w}" height="{h:.0f}" '
        f'viewBox="0 0 {w} {h:.0f}" role="img" aria-label="{escape(label)}">{body}</svg>\n'
    )


def hero(layout, t, d):
    desk = layout == "desktop"
    W, fs, pad, lh = (880, 14, 26, 22) if desk else (400, 12.5, 14, 20)
    cw, bar = fs * 0.6, 36
    cols = int((W - 2 * pad) / cw)
    kw = 11 if desk else 9
    indent = " " * (kw + 2)

    def kv(key, runs):
        return ("out", [(key.rjust(kw) + ": ", "dim")] + runs)

    def tree(last, name, text):
        return ("out", [(indent + ("└─" if last else "├─"), "dim"), (name.ljust(14 if desk else 13), "p"), (text, "dim")])

    L = [("cmd", "systemctl status saurav.service" if desk else "systemctl status saurav")]
    if desk:
        L += [
            ("out", [("●", "g"), (" saurav.service", "b"), (" - backend engineer and indie hacker, 5+ years building SaaS products", "fg")]),
            kv("Loaded", [(f"loaded (/{d['place']}/saurav.service; ", "fg"), ("enabled", "g"), ("; preset: ", "fg"), ("stubborn", "y"), (")", "fg")]),
            kv("Active", [("active (running)", "gb"), (f" since {d['since']}; {d['age']} ago", "fg")]),
            kv("Docs", [("https://sorv.dev", "bl")]),
            ("out", [(indent + "https://blog.sorv.dev", "bl")]),
            kv("Tasks", [(f"{d['repos']} public repos", "fg")]),
            kv("Memory", [("Python  Django  FastAPI  Go  HTMX  PostgreSQL  Redis  Vue.js", "fg")]),
            kv("CGroup", [("/shipping", "fg")]),
            tree(False, "ox", "deploy GitHub repos to your own server, no Docker"),
            tree(False, "lazyplanner", "AI planning SaaS, built solo"),
            tree(False, "knob", "macOS notch utility for audio switches"),
            tree(True, "agent-skills", "skills for AI coding agents"),
        ]
    else:
        L += [
            ("out", [("●", "g"), (" saurav.service", "b"), (" - backend engineer & indie hacker", "fg")]),
            kv("Loaded", [(f"loaded (/{d['place']}; ", "fg"), ("enabled", "g"), (")", "fg")]),
            kv("Active", [("active (running)", "gb"), (f" for {d['age']}", "fg")]),
            kv("Docs", [("https://sorv.dev", "bl")]),
            kv("Tasks", [(f"{d['repos']} public repos", "fg")]),
            kv("Memory", [("Python Django FastAPI Go HTMX", "fg")]),
            kv("CGroup", [("/shipping", "fg")]),
            tree(False, "ox", "deploy to your server"),
            tree(False, "lazyplanner", "AI planning SaaS"),
            tree(False, "knob", "macOS notch utility"),
            tree(True, "agent-skills", "AI agent skills"),
        ]
    n_log = 4 if desk else 3
    L += [("gap",), ("cmd", f"journalctl -u saurav -n {n_log}" + (" --no-pager" if desk else ""))]
    for p in d["pushes"][:n_log]:
        stamp = p["when"].strftime("%b %d %H:%M") + f" {d['place']} " if desk else p["when"].strftime("%b %d ")
        L.append(("out", [(stamp, "dim"), (f"push[{p['name']}]: ", "bl"), (p["msg"], "fg")]))
    L.append(("gap",))

    body, frames, y, clock, n_cmd = [], [], bar + 30, 0.3, 0
    for item in L:
        if item[0] == "gap":
            y += lh * 0.45
            continue
        if item[0] == "cmd":
            text, n = item[1], len(item[1])
            start, typing = clock, n * 0.045
            x0 = pad + 2 * cw
            frames.append(f"@keyframes c{n_cmd}{{to{{transform:translateX({n * cw:.1f}px)}}}}")
            body.append(
                f'<g class="l" style="animation-delay:{start:.2f}s">'
                + run_text(pad, y, [("$ ", "g"), (text, "b")], cw, fs)
                + f'<g class="cv" style="animation:c{n_cmd} {typing:.2f}s steps({n}) {start + 0.5:.2f}s forwards">'
                f'<rect x="{x0:.1f}" y="{y - fs:.1f}" width="{n * cw + 2:.1f}" height="{lh}" fill="{t["win"]}"/>'
                f'<rect class="off" style="animation-delay:{start + 0.5 + typing + 0.2:.2f}s" x="{x0:.1f}" '
                f'y="{y - fs + 1:.1f}" width="{cw:.1f}" height="{fs + 3}" fill="{t["fg"]}"/></g></g>'
            )
            clock = start + 0.5 + typing + 0.45
            n_cmd += 1
        else:
            body.append(
                f'<g class="l" style="animation-delay:{clock:.2f}s">'
                + run_text(pad, y, clip_runs(item[1], cols), cw, fs) + "</g>"
            )
            clock += 0.07
        y += lh
    body.append(
        f'<g class="l" style="animation-delay:{clock + 0.3:.2f}s">' + run_text(pad, y, [("$", "g")], cw, fs)
        + f'<rect class="cur" x="{pad + 2 * cw:.1f}" y="{y - fs + 1:.1f}" width="{cw:.1f}" height="{fs + 3}" fill="{t["fg"]}"/></g>'
    )
    H = y + 22
    style = css(t, f"""
.l{{opacity:0;animation:on .01s linear forwards}}
.off{{animation:off .01s linear forwards}}
.cur{{animation:blink 1.1s steps(1) infinite}}
@keyframes on{{to{{opacity:1}}}}@keyframes off{{to{{opacity:0}}}}@keyframes blink{{50%{{opacity:0}}}}
{''.join(frames)}
@media (prefers-reduced-motion:reduce){{.l{{opacity:1;animation:none}}.cv{{display:none}}.cur{{animation:none}}}}
""")
    title = f"saurav@{d['place']}: ~"
    chrome = (
        f'<clipPath id="w"><rect x="1" y="1" width="{W - 2}" height="{H - 2:.0f}" rx="10"/></clipPath>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1:.0f}" rx="10" fill="{t["win"]}" stroke="{t["line"]}"/>'
        f'<line x1="1" y1="{bar}" x2="{W - 1}" y2="{bar}" stroke="{t["line"]}"/>'
        + "".join(f'<circle cx="{20 + i * 18}" cy="{bar / 2}" r="5.5" fill="{t[c]}" opacity=".85"/>' for i, c in enumerate(("red", "yellow", "green")))
        + f'<text x="{W / 2}" y="{bar / 2 + 4.5}" font-size="12.5" text-anchor="middle" class="dim">{escape(title)}</text>'
    )
    label = (f"Terminal showing systemctl status saurav.service: active and running since {d['since_short']}, "
             f"{d['repos']} public repos, building ox, LazyPlanner, knob and agent-skills.")
    return svg(W, H, style + chrome + f'<g clip-path="url(#w)">{"".join(body)}</g>', label)


def unit(layout, t, u, i, d):
    desk = layout == "desktop"
    W = 880 if desk else 400
    desc = u["desc"].format(n=d["zoo"])
    where = u["where"].format(n=d["zoo"]) + " ↗"
    fs, cw = 14, 8.4
    dfs = 13 if desk else 12.5
    lines = [desc] if desk else textwrap.wrap(desc, int((W - 36 - 14) / (dfs * 0.6)))
    box = 34 + len(lines) * 19 + 11
    H = box + 8
    cy = 23
    parts = [
        f'<rect x=".5" y=".5" width="{W - 1}" height="{box - 1}" rx="8" fill="{t["win"]}" stroke="{t["line"]}"/>',
        f'<circle cx="21" cy="{cy}" r="4" fill="none" stroke="{t["green"]}" stroke-width="1.5">'
        f'<animate attributeName="r" values="4;12" dur="2.6s" begin="{i * 0.43:.2f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".8;0" dur="2.6s" begin="{i * 0.43:.2f}s" repeatCount="indefinite"/></circle>',
        f'<circle cx="21" cy="{cy}" r="4" fill="{t["green"]}"/>',
        run_text(36, cy + 5, [(u["unit"], "b")], cw, fs),
    ]
    status = "active (running)" if not u["unit"].endswith((".target", ".slice")) else "active"
    sx = 36 + (len(u["unit"]) + 2) * cw
    wx = W - 16 - len(where) * 7.5
    if desk or sx + len(status) * 7.5 + 12 < wx:
        parts.append(run_text(sx, cy + 5, [(status, "g")], 7.5, 12.5))
    if desk or sx + 12 < wx:
        parts.append(run_text(wx, cy + 5, [(where, "bl")], 7.5, 12.5))
    for n, line in enumerate(lines):
        parts.append(run_text(36, 34 + 14 + n * 19, [(line, "dim")], dfs * 0.6, dfs))
    return svg(W, H, css(t) + "".join(parts), f"{u['unit']}: {desc}")


def pill(t, text):
    fs, cw, h = 13, 7.8, 32
    w = round(34 + len(text) * cw + 14)
    lock = (
        f'<path d="M14.5 15v-2.6a3.5 3.5 0 0 1 7 0V15" fill="none" stroke="{t["green"]}" stroke-width="1.6"/>'
        f'<rect x="12.5" y="15" width="11" height="8.5" rx="2" fill="{t["green"]}"/>'
    )
    body = (
        css(t)
        + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="{t["win"]}" stroke="{t["line"]}"/>'
        + lock + run_text(32, 21, [(text, "fg")], cw, fs)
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


def readme(d):
    units = "\n".join(
        f'<a href="{escape(u["href"])}">' + picture(f"unit-{u['slug']}", f"{u['unit']}: {u['desc'].format(n=d['zoo'])}") + "</a>"
        for u in UNITS
    )
    skills = "\n".join(f"- [`{name}/`](https://github.com/{LOGIN}/{name}) {text}" for name, text in SKILLS)
    links = "\n".join(
        f'<a href="{href}">' + picture(f"link-{i}", text, responsive=False, attrs='height="32"') + "</a>"
        for i, (text, href) in enumerate(LINKS)
    )
    jobs = "\n\n".join(
        f"**{role}**" + (f" at **{org}**" if org else "") + f"<br>\n<sub>{when} · Remote</sub>\n\n"
        + "\n".join(f"- {b}" for b in bullets)
        for role, org, when, bullets in JOBS
    )
    toolbox = "\n".join(f"- **{k}:** {v}" for k, v in TOOLBOX)
    hero_alt = (f"systemctl status saurav.service: active (running) since {d['since_short']}. Backend engineer and indie "
                f"hacker with 5+ years building SaaS products. {d['repos']} public repos. Building ox, LazyPlanner, knob and agent-skills.")
    return f"""<!-- Generated by build.py. Edit that file, not this one. -->
{picture("hero", hero_alt)}

I'm Saurav, a backend engineer with 5+ years of client work building SaaS products, APIs, internal tools and real-time features in Python and Django.
Since late 2025 I have been building my own products: ox, a deployment platform written in Go, and LazyPlanner, an AI planning SaaS.

Every image on this page is drawn by [`build.py`](build.py) from live GitHub data and redrawn each day.

### `$ systemctl list-units`

<p>
{units}
</p>

### `$ history | grep work`

{jobs}

Earlier: Django programming content creator at StudyGyaan.

### `$ cat ~/toolbox`

{toolbox}

### `$ ls ~/agent-skills`

Skills I wrote for AI coding agents.

{skills}

### `$ cat /etc/caddy/Caddyfile`

<p>
{links}
</p>

{picture("footer", "A pixel ox walks from git push to live, the path every ox deploy takes.")}
"""


def main():
    d = fetch()
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    files = {}
    for th, t in THEMES.items():
        for lay in LAYOUTS:
            files[f"hero-{lay}-{th}.svg"] = hero(lay, t, d)
            files[f"footer-{lay}-{th}.svg"] = footer(lay, t)
            for i, u in enumerate(UNITS):
                files[f"unit-{u['slug']}-{lay}-{th}.svg"] = unit(lay, t, u, i, d)
        for i, (text, _) in enumerate(LINKS):
            files[f"link-{i}-{th}.svg"] = pill(t, text)
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(content)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme(d))
    print(f"wrote {len(files)} images and README.md")


if __name__ == "__main__":
    main()
