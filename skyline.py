"""Draws dist/city.svg: one building per week, taller = more contributions."""
import json, os, random, urllib.request

def fetch(user, token):
    query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
             "weeks{contributionDays{contributionCount}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": user}}).encode(),
        {"Authorization": f"bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]

def streak(days):
    if days and days[-1] == 0:      # today is not over yet
        days = days[:-1]
    n = 0
    for c in reversed(days):
        if c == 0:
            break
        n += 1
    return n

def draw(weeks):
    totals = [sum(w) for w in weeks]
    top = max(totals) or 1
    days = [c for w in weeks for c in w]
    random.seed(7)
    width, ground, step = 1000, 250, 1000 / len(totals)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="290" viewBox="0 0 {width} 290">',
           '<style>.b{transform-box:fill-box;transform-origin:bottom;animation:rise 1.2s ease-out both}'
           '@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}'
           '.w{animation:blink 3s infinite}@keyframes blink{50%{opacity:.15}}'
           'text{font-family:Segoe UI,Arial,sans-serif}</style>',
           '<rect width="1000" height="290" rx="14" fill="#0d1117"/>']
    for i, t in enumerate(totals):
        h = 6 + 170 * (t / top) ** 0.5
        x, y = i * step + 2, ground - h
        colour = "#4c1d95" if t < top * .25 else "#4f46e5" if t < top * .6 else "#8b5cf6"
        out.append(f'<g class="b" style="animation-delay:{i * .04:.2f}s">'
                   f'<rect x="{x:.1f}" y="{y:.1f}" width="{step - 4:.1f}" height="{h:.1f}" fill="{colour}"/>')
        for wy in range(int(y) + 6, ground - 6, 12):
            if t and random.random() < .5:
                out.append(f'<rect class="w" style="animation-delay:{random.random() * 3:.1f}s" '
                           f'x="{x + step / 2 - 5:.1f}" y="{wy}" width="6" height="4" fill="#fde68a"/>')
        out.append('</g>')
    out.append(f'<rect y="{ground}" width="1000" height="2" fill="#a78bfa"/>'
               f'<text x="20" y="34" font-size="22" font-weight="700" fill="#c4b5fd">Current streak: {streak(days)} days</text>'
               f'<text x="980" y="34" font-size="16" text-anchor="end" fill="#8b949e">{sum(totals)} contributions in the last year</text>'
               '<text x="500" y="278" font-size="13" text-anchor="middle" fill="#8b949e">one building = one week</text></svg>')
    return "".join(out)

if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    weeks = fetch(os.environ["GH_USER"], os.environ["GITHUB_TOKEN"])
    with open("dist/city.svg", "w", encoding="utf-8") as f:
        f.write(draw(weeks))
