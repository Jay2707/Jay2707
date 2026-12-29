"""Draws the past year of contributions as a block city. Reads GitHub's answer on stdin, writes ../art/year-{day,night}.svg.
.github/workflows/year.yml runs this every night. Standard library only."""
import base64
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
LOOK = {'night': dict(bg='#1b1a18', glow='#282624', fg='#f0ece4', soft='#a8a298', accent='#ffba19', blocks=['#38342f', '#6d5218', '#a87812', '#e09f14', '#ffc940']),
        'day': dict(bg='#e9e1d2', glow='#f6f0e5', fg='#221d19', soft='#62584d', accent='#8f4b05', blocks=['#dcd2c0', '#edcf86', '#e3ab3a', '#c97f12', '#a65808'])}
A, B = 13, 6.5  # half the width and height of a block's top
X, Y = 122, 78  # where the first day stands


def shade(colour, k):
    return '#' + ''.join(f'{round(int(colour[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))


def streak(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


def city(calendar, mode):
    look, weeks = LOOK[mode], calendar['weeks']
    days = [d for w in weeks for d in w['contributionDays']]
    if not days:
        raise SystemExit('GitHub sent no days')
    top = max(days, key=lambda d: d['contributionCount'])
    peak = max(1, top['contributionCount'])
    out, months, seen = [], [], None
    for i, week in enumerate(weeks):
        cells = []
        for d in week['contributionDays']:
            n, h = d['weekday'], 5 + 66 * (d['contributionCount'] / peak) ** .6 * (d['contributionCount'] > 0)
            x, y, a, b = X + (i - n) * A, Y + (i + n) * B, A * .93, B * .93
            c = look['blocks'][LEVELS.index(d['contributionLevel'])]
            p = lambda *q: 'M' + 'L'.join(f'{u:.1f} {v:.1f}' for u, v in q) + 'z'
            cells.append(f'<path fill="{shade(c, .62)}" d="{p((x - a, y - h), (x, y + b - h), (x, y + b), (x - a, y))}"/>'
                         f'<path fill="{shade(c, .8)}" d="{p((x + a, y - h), (x, y + b - h), (x, y + b), (x + a, y))}"/>'
                         f'<path fill="{c}" d="{p((x, y - b - h), (x + a, y - h), (x, y + b - h), (x - a, y - h))}"/>')
        out.append(f'<g style="--i:{i}">{"".join(cells)}</g>')
        first = dt.date.fromisoformat(week['contributionDays'][0]['date'])
        if first.month != seen and first.day <= 7:
            months.append(f'<text x="{X + (i - 7) * A - 6}" y="{Y + (i + 7) * B + 12}" text-anchor="end" class="s">{first:%b}</text>')
            seen = first.month
    pin = f'<path class="pin" fill="{look["accent"]}" d="M{x:.1f} {y - h - 34:.1f}l7 9-7 9-7-9z"/>'  # hovers over today
    total, run = f'{calendar["totalContributions"]:,}', streak([d['contributionCount'] for d in days])
    facts = [f'Longest streak: {run} day{"s" * (run != 1)}']
    if top['contributionCount']:
        when = dt.date.fromisoformat(top['date'])
        facts.append(f'Busiest day: {top["contributionCount"]} on {when.day} {when:%B}')
    w, height = 848, Y + (len(weeks) + 7) * B + 34
    label = f'{total} contributions in the past year. ' + '. '.join(facts) + '.'
    font = base64.b64encode((HERE / 'host-grotesk.woff2').read_bytes()).decode()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {height:g}" width="{w}" height="{height:g}" role="img" aria-label="{label}"><title>{label}</title><style>
@font-face{{font-family:H;src:url(data:font/woff2;base64,{font})}}
text{{font:19px H,sans-serif;fill:{look["soft"]}}}.s{{font-size:13px}}.big{{font-size:84px;letter-spacing:-.05em;fill:{look["accent"]}}}.f{{fill:{look["fg"]}}}
g g{{animation:land .7s cubic-bezier(.2,.8,.3,1.15) calc(var(--i)*26ms) backwards,wave 9s ease-in-out calc(3s + var(--i)*45ms) infinite}}
.pin{{animation:bob 2.4s ease-in-out infinite}}
@keyframes land{{from{{transform:translateY(-60px);opacity:0}}}}
@keyframes wave{{0%,8%,100%{{translate:0 0}}4%{{translate:0 -9px}}}}
@keyframes bob{{50%{{transform:translateY(-6px)}}}}
@media (prefers-reduced-motion:reduce){{g g,.pin{{animation:none}}}}
</style><defs><radialGradient id="b" cx=".5" cy=".45" r=".7"><stop stop-color="{look["glow"]}"/><stop offset="1" stop-color="{look["bg"]}"/></radialGradient></defs>
<rect width="{w}" height="{height:g}" rx="17" fill="url(#b)"/><g>{"".join(out)}</g>{"".join(months)}{pin}
<text x="812" y="100" text-anchor="end" class="big">{total}</text><text x="812" y="134" text-anchor="end" class="f">contributions in the past year</text>
{"".join(f'<text x="36" y="{height - 62 + k * 27:g}"{" class=" + chr(34) + "f" + chr(34) if not k else ""}>{t}</text>' for k, t in enumerate(facts))}</svg>
'''


if __name__ == '__main__':
    calendar = json.load(sys.stdin)['data']['user']['contributionsCollection']['contributionCalendar']
    for mode in LOOK:
        (HERE.parent / f'art/year-{mode}.svg').write_text(city(calendar, mode), encoding='utf-8')
