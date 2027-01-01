"""Animated blue-and-cream contribution heatmap.
Real data: set GITHUB_TOKEN and GH_USER. Otherwise draws sample data."""
import datetime as dt, json, os, random, urllib.request

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
COLORS = ["#EDE3CC", "#BBD3EA", "#79A8D8", "#3D74B8", "#163E73"]
BG, INK = "#FBF6E9", "#163E73"

def real(user, token):
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
    weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": user}}).encode(),
        {"Authorization": f"bearer {token}"})
    data = json.load(urllib.request.urlopen(req))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(dt.date.fromisoformat(d["date"]), d["contributionCount"],
              LEVELS.index(d["contributionLevel"])) for d in w["contributionDays"]] for w in weeks]

def sample():
    random.seed(7)
    today = dt.date.today()
    day = today - dt.timedelta(days=364)
    day -= dt.timedelta(days=(day.weekday() + 1) % 7)  # back to Sunday
    weeks = []
    while day <= today:
        if day.weekday() == 6:
            weeks.append([])
        lv = random.choices(range(5), [30, 28, 22, 13, 7])[0]
        weeks[-1].append((day, lv * 3, lv))
        day += dt.timedelta(days=1)
    return weeks

def svg(weeks):
    step, x0, y0 = 15, 44, 58
    W, H = x0 + len(weeks) * step + 20, y0 + 7 * step + 42
    total = sum(c for w in weeks for _, c, _ in w)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} contributions in the last year">',
        f'''<style>
text{{font:11px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:{INK}}}
.t{{font-size:14px;font-weight:600}}
.w{{animation:in .6s ease-out both}}
@keyframes in{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:translateX(0)}}}}
@media (prefers-reduced-motion:reduce){{.w{{animation:none}}}}
</style>''',
        f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
        f'<text class="t" x="{x0}" y="26">{total:,} contributions in the last year</text>']
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="14" y="{y0 + row * step + 10}">{name}</text>')
    last_x = -99
    for i, w in enumerate(weeks):
        x = x0 + i * step
        out.append(f'<g class="w" style="animation-delay:{i * 0.04:.2f}s">')
        first = w[0][0]
        if first.day <= 7 and x - last_x > 30 and i < len(weeks) - 1:
            out.append(f'<text x="{x}" y="{y0 - 8}">{first:%b}</text>')
            last_x = x
        for d, c, lv in w:
            row = (d.weekday() + 1) % 7
            out.append(f'<rect x="{x}" y="{y0 + row * step}" width="12" height="12" rx="3" fill="{COLORS[lv]}"><title>{d}: {c}</title></rect>')
        out.append('</g>')
    ly, lx = y0 + 7 * step + 14, W - 156
    out.append(f'<text x="{lx}" y="{ly + 10}">Less</text>')
    for i, col in enumerate(COLORS):
        out.append(f'<rect x="{lx + 30 + i * step}" y="{ly}" width="12" height="12" rx="3" fill="{col}"/>')
    out.append(f'<text x="{lx + 110}" y="{ly + 10}">More</text></svg>')
    return "\n".join(out)

user, token = os.getenv("GH_USER"), os.getenv("GITHUB_TOKEN")
weeks = real(user, token) if user and token else sample()
open("heatmap.svg", "w").write(svg(weeks))
