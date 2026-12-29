"""Writes ../README.md from the words in make.py, so the alt text always matches the pictures."""
from make import HERE, PROJECTS, TOOLS, WAY

LINKS = {n: f'https://jay2707.github.io/{n}/' for n in PROJECTS}
LINKS |= {'stadiumpulse': 'https://stadium-pulse-8.vercel.app/', 'dumpling': 'https://github.com/Jay2707/dumpling'}
SAY = 'https://jay2707.github.io/#contact'


def strip(name, alt, link=None, still=''):
    p = f'<picture>{still}<source media="(prefers-color-scheme: light)" srcset="art/{name}-day.webp"><img src="art/{name}-night.webp" width="100%" align="top" alt="{alt}"></picture>'
    return f'<a href="{link}">{p}</a>' if link else p


calm = ''.join(f'<source media="(prefers-reduced-motion: reduce){q}" srcset="art/name-{m}-still.webp">' for q, m in ((' and (prefers-color-scheme: light)', 'day'), ('', 'night')))
wall = [strip('name', 'The word jay, bent from one long wire. I make AI apps that still work when the model doesn’t. Jay Prajapati, CS with AI and ML at VIT Bhopal. Open to internships.', 'https://jay2707.github.io/', calm)]
wall += [strip(n, f'{t}. {" ".join(l)}', LINKS[n]) for n, (t, *l) in PROJECTS.items()]
wall += [strip('way', '. '.join(f'{a}: {b}' for a, b in WAY) + '.'), strip('tools', '. '.join(f'{a}: {b}' for a, b in TOOLS) + '.'),
         strip('hello', 'The same wire ends by writing hello. An internship, a project, or just an idea. I’d like to hear it.', SAY)]
# one line, no spaces: any gap here would show as a gap in the wall
(HERE.parent / 'README.md').write_text(f'''<p align="center">{"".join(wall)}</p>

<p align="center"><a href="https://jay2707.github.io/">Portfolio</a> &nbsp;&nbsp;·&nbsp;&nbsp; <a href="https://www.linkedin.com/in/jay-prajapati-69884b377/">LinkedIn</a> &nbsp;&nbsp;·&nbsp;&nbsp; <a href="{SAY}">Say hello</a></p>
''')
