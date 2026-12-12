"""Render self-hosted profile art and a real public contribution board (stdlib only)."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
USER = "uniqueplayer9102"
FONT = "ui-monospace, SFMono-Regular, Consolas, monospace"


def text(x, y, value, size=14, color="#c9d1d9", extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{FONT}" font-size="{size}" {extra}>{html.escape(str(value))}</text>'


def svg(body, height, label):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-label="{html.escape(label)}">
<title>{html.escape(label)}</title>
{body}
</svg>'''


def artwork():
    header = '''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0d1117"/><stop offset="1" stop-color="#17132c"/></linearGradient>
<linearGradient id="neon"><stop stop-color="#83f7c7"/><stop offset="0.55" stop-color="#b6a3ff"/><stop offset="1" stop-color="#ff739d"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#b6a3ff" stroke-opacity="0.07"/></pattern>
</defs>
<rect width="1000" height="370" rx="20" fill="url(#bg)"/>
<rect width="1000" height="370" rx="20" fill="url(#grid)"/>
<rect x="1" y="1" width="998" height="368" rx="19" fill="none" stroke="#303048"/>
<path d="M32 39H250M32 331H968" stroke="url(#neon)" stroke-width="2"/>
<circle cx="968" cy="39" r="4" fill="#83f7c7"><animate attributeName="opacity" values="1;.35;1" dur="4s" repeatCount="indefinite"/></circle>
'''
    header += text(32, 65, "PLAYER PROFILE / 9102", 12, "#83f7c7", 'letter-spacing="3"')
    header += text(29, 179, "UNI", 112, "#f0f6fc", 'font-weight="900" letter-spacing="8"')
    header += text(34, 222, "CODE. PLAY. TAKE THINGS APART.", 18, "#b6a3ff", 'letter-spacing="2"')
    header += text(34, 268, "Roblox games / Linux drivers / unexpected experiments", 14)
    header += text(34, 304, "CZECH REPUBLIC", 11, "#8b949e", 'letter-spacing="2"')
    header += text(968, 353, "NO BORING SIDE QUESTS", 10, "#8b949e", 'text-anchor="end" letter-spacing="2"')
    # A hand-built pixel arcade machine / hardware schematic, not an external image.
    header += '''<g transform="translate(748 81)">
<path d="M15 0H155L175 22V167L190 192V220H0V192L15 167Z" fill="#121522" stroke="#b6a3ff" stroke-width="2"/>
<path d="M15 0H155L165 28H5Z" fill="#b6a3ff" fill-opacity=".14"/>
<rect x="29" y="43" width="127" height="92" rx="6" fill="#080d13" stroke="#83f7c7"/>
<path d="M35 153H152L164 175H23Z" fill="#242236" stroke="#b6a3ff"/>
<path d="M51 165V148" stroke="#ff739d" stroke-width="3"/><circle cx="51" cy="147" r="5" fill="#ff739d"/>
<circle cx="115" cy="163" r="4" fill="#83f7c7"/><circle cx="133" cy="163" r="4" fill="#ff739d"/>
<rect x="66" y="188" width="58" height="7" rx="2" fill="#080d13" stroke="#53516a"/>
<g fill="#83f7c7">
<path d="M71 66H79V74H71ZM103 66H111V74H103ZM79 74H103V82H79ZM63 82H119V90H63ZM55 90H127V106H55ZM55 106H63V114H55ZM119 106H127V114H119ZM71 106H87V114H71ZM95 106H111V114H95Z"/>
</g>
<path d="M71 90H79V98H71ZM103 90H111V98H103Z" fill="#080d13"/>
<path d="M-36 62H-8M-22 48V76M205 112H233M219 98V126" stroke="#ff739d" stroke-opacity=".7"/>
</g>'''
    (ASSETS / "header.svg").write_text(svg(header, 370, "Uni: neon arcade meets hardware lab"), encoding="utf-8")
    footer = '''<defs><linearGradient id="line"><stop stop-color="#83f7c7"/><stop offset=".5" stop-color="#b6a3ff"/><stop offset="1" stop-color="#ff739d"/></linearGradient></defs>
<rect width="1000" height="90" rx="14" fill="#0d1117"/>
<path d="M24 1H976" stroke="url(#line)" stroke-width="2"/>'''
    footer += text(500, 39, "PLAYER TWO IS ALWAYS WELCOME", 15, "#b6a3ff", 'text-anchor="middle" letter-spacing="3"')
    footer += text(500, 66, "THANKS FOR STOPPING BY / KEEP EXPLORING", 10, "#8b949e", 'text-anchor="middle" letter-spacing="2"')
    (ASSETS / "footer.svg").write_text(svg(footer, 90, "Player two is always welcome"), encoding="utf-8")


def query_github():
    query = '''query($login:String!) { user(login:$login) {
      contributionsCollection { contributionCalendar {
        totalContributions weeks { contributionDays { date contributionCount contributionLevel } }
      } }
      repositories(privacy:PUBLIC, ownerAffiliations:OWNER, isFork:false) { totalCount }
      followers { totalCount }
    } }'''
    payload = json.dumps({"query": query, "variables": {"login": USER}}).encode()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        request = urllib.request.Request("https://api.github.com/graphql", data=payload, headers={
            "Authorization": f"Bearer {token}", "Content-Type": "application/json",
            "User-Agent": "uni-profile-renderer",
        })
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    else:
        result = json.loads(subprocess.check_output(["gh", "api", "graphql", "--input", "-"], input=payload))
    if result.get("errors"):
        raise RuntimeError(result["errors"])
    return result["data"]["user"]


def activity(user):
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"]
    palette = {"NONE": "#212633", "FIRST_QUARTILE": "#244b44", "SECOND_QUARTILE": "#35856b", "THIRD_QUARTILE": "#56c69a", "FOURTH_QUARTILE": "#83f7c7"}
    body = '<rect width="1000" height="300" rx="18" fill="#0d1117"/><rect x="1" y="1" width="998" height="298" rx="17" fill="none" stroke="#303048"/>'
    body += text(28, 35, "LIVE FROM THE WORKBENCH", 12, "#b6a3ff", 'letter-spacing="2"')
    body += text(971, 35, "PUBLIC ACTIVITY / LAST 12 MONTHS", 10, "#8b949e", 'text-anchor="end"')
    metrics = [(28, calendar["totalContributions"], "CONTRIBUTIONS"), (365, user["repositories"]["totalCount"], "ORIGINAL PUBLIC REPOS"), (704, user["followers"]["totalCount"], "FOLLOWERS")]
    for x, number, label in metrics:
        body += text(x, 83, f"{number:,}", 32, "#f0f6fc", 'font-weight="700"')
        body += text(x, 106, label, 10, "#8b949e", 'letter-spacing="1"')
    for y, label in [(158, "M"), (190, "W"), (222, "F")]:
        body += text(28, y, label, 9, "#8b949e")
    stride = min(17, 923 / len(weeks))
    last_month = None
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            date = dt.date.fromisoformat(day["date"])
            x = 49 + i * stride
            y = 132 + ((date.weekday() + 1) % 7) * 16
            title = html.escape(f'{day["date"]}: {day["contributionCount"]} contributions')
            body += f'<rect x="{x:.1f}" y="{y}" width="12" height="12" rx="3" fill="{palette[day["contributionLevel"]]}"><title>{title}</title></rect>'
        first = dt.date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last_month and i < len(weeks) - 2:
            body += text(f"{49 + i * stride:.1f}", 126, first.strftime("%b"), 9, "#8b949e")
            last_month = first.month
    body += text(28, 275, "SOURCE: GITHUB / REFRESHED " + dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC"), 10, "#8b949e")
    body += text(817, 275, "LESS", 9, "#8b949e")
    for i, color in enumerate(palette.values()):
        body += f'<rect x="{850 + i * 16}" y="265" width="12" height="12" rx="3" fill="{color}"/>'
    body += text(936, 275, "MORE", 9, "#8b949e")
    (ASSETS / "activity.svg").write_text(svg(body, 300, f"{USER}: {calendar['totalContributions']} public contributions in the last year"), encoding="utf-8")


if __name__ == "__main__":
    artwork()
    activity(query_github())
    print("Rendered header.svg, footer.svg and activity.svg")
