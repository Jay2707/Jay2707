"""python test_year.py"""
import xml.dom.minidom
from year import LEVELS, chart, streak

assert streak([0, 1, 2, 0, 3, 4, 5]) == 3 and streak([0, 0]) == 0
day = lambda n, c: dict(date=f'2026-03-{n + 1:02}', weekday=n, contributionCount=c, contributionLevel=LEVELS[bool(c)])
for counts in ([0] * 7, [1, 0, 0, 9, 1, 0, 0]):  # a year with nothing in it must still draw
    svg = chart(dict(totalContributions=sum(counts), weeks=[dict(contributionDays=[day(n, c) for n, c in enumerate(counts)])]), 'day')
    xml.dom.minidom.parseString(svg)
    assert ('Busiest day: 9 on 4 March' in svg) == (max(counts) == 9)
print('ok')
