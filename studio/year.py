"""Draws the usual contributions chart in the profile's own colours. Reads GitHub's answer on stdin, writes ../art/year-{day,night}.svg.
.github/workflows/year.yml runs this every night. Standard library only."""
import base64
import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
LOOK = {'night': dict(bg='#1b1a18', glow='#282624', fg='#f0ece4', soft='#a8a298', accent='#ffba19', squares=['#33302b', '#664c12', '#a27310', '#dc9a12', '#ffc940']),
        'day': dict(bg='#e9e1d2', glow='#f6f0e5', fg='#221d19', soft='#62584d', accent='#8f4b05', squares=['#dcd2bf', '#efcb7c', '#e0a22c', '#c07410', '#8f4b05'])}
STEP, SIDE, LEFT, TOP = 14, 11.2, 74, 102  # one square, and where the first one sits


def streak(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


def chart(calendar, mode):
    look, weeks = LOOK[mode], calendar['weeks']
    days = [d for w in weeks for d in w['contributionDays']]
    if not days:
        raise SystemExit('GitHub sent no days')
    square = lambda x, y, level: f'<rect x="{x:g}" y="{y:g}" width="{SIDE}" height="{SIDE}" rx="2.6" fill="{look["squares"][level]}"/>'
    columns, months, seen = [], [], None
    for i, week in enumerate(weeks):
        x = LEFT + i * STEP
        columns.append(f'<g style="--i:{i}">' + ''.join(square(x, TOP + d['weekday'] * STEP, LEVELS.index(d['contributionLevel'])) for d in week['contributionDays']) + '</g>')
        first = dt.date.fromisoformat(week['contributionDays'][0]['date'])
        if first.month != seen and first.day <= 7:
            months.append(f'<text x="{x}" y="{TOP - 10}">{first:%b}</text>')
            seen = first.month
    top, run = max(days, key=lambda d: d['contributionCount']), streak([d['contributionCount'] for d in days])
    facts = f'Longest streak: {run} day{"s" * (run != 1)}'
    if top['contributionCount']:
        when = dt.date.fromisoformat(top['date'])
        facts += f'. Busiest day: {top["contributionCount"]} on {when.day} {when:%B}'
    total, foot = f'{calendar["totalContributions"]:,}', TOP + 7 * STEP + 30
    label = f'{total} contributions in the past year. {facts}.'
    font = base64.b64encode((HERE / 'host-grotesk.woff2').read_bytes()).decode()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 848 {foot + 28}" width="848" height="{foot + 28}" role="img" aria-label="{label}"><title>{label}</title><style>
@font-face{{font-family:H;src:url(data:font/woff2;base64,{font})}}
text{{font:14px H,sans-serif;fill:{look["soft"]}}}.t{{font-size:25px;letter-spacing:-.02em;fill:{look["fg"]}}}.n{{fill:{look["accent"]}}}
g{{animation:pass 9s ease-in-out calc(var(--i)*50ms) infinite}}
@keyframes pass{{0%,10%,100%{{opacity:1}}5%{{opacity:.45}}}}
@media (prefers-reduced-motion:reduce){{g{{animation:none}}}}
</style><defs><radialGradient id="b" cx=".3" cy=".3" r=".8"><stop stop-color="{look["glow"]}"/><stop offset="1" stop-color="{look["bg"]}"/></radialGradient></defs>
<rect width="848" height="{foot + 28}" rx="17" fill="url(#b)"/><text x="30" y="52" class="t"><tspan class="n">{total}</tspan> contributions in the past year</text>
{"".join(months)}{"".join(f'<text x="30" y="{TOP + n * STEP + 10}">{t}</text>' for n, t in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')))}
{"".join(columns)}
<text x="30" y="{foot}">{facts}</text><text x="706" y="{foot}" text-anchor="end">Less</text>{"".join(square(714 + n * STEP, foot - 10, n) for n in range(5))}<text x="789" y="{foot}">More</text></svg>
'''


if __name__ == '__main__':
    calendar = json.load(sys.stdin)['data']['user']['contributionsCollection']['contributionCalendar']
    for mode in LOOK:
        (HERE.parent / f'art/year-{mode}.svg').write_text(chart(calendar, mode), encoding='utf-8')
