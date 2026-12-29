"""Grades the renders in out/, sets the type and writes ../art/*.webp. python make.py [day|night]
The page is graded as one tall picture and only then cut, so the strips meet without a seam."""
import io
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import line
from line import TOP, W

HERE = Path(__file__).parent
ART = HERE.parent / 'art'
H = TOP['end']
PARTS = 14  # as in scene.py
LOOK = {'night': dict(gain=.95, bloom=.26, rich=1, fg=(243, 235, 222), soft=(178, 168, 156), accent=(255, 186, 96)),
        'day': dict(gain=np.array((.80, .765, .725), np.float32), bloom=.12, rich=1, fg=(40, 33, 27), soft=(74, 64, 54), accent=(134, 82, 12))}
PROJECTS = {
    'stadiumpulse': ('StadiumPulse', 'One assistant for a World', 'Cup stadium. Still answers', 'when the AI is down.'),
    'dumpling': ('Dumpling', 'A fluffy desktop helper.', 'Just ask, and it uses the', 'mouse and keyboard for you.'),
    'clarus': ('Clarus', 'Ask your insurance policy', 'a question, and see the', 'clause that answers it.'),
    'hunch': ('Hunch', 'Checks what an AI wrote,', 'and lights up the lines', 'with nothing behind them.'),
    'linnet': ('Linnet', 'A small GPT, built by hand.', 'It writes children’s stories.'),
    'foreshock': ('Foreshock', 'Servers tremble before', 'they fail. This feels it first.'),
    'shoal': ('Shoal', 'Card fraud you can see.', 'Every payment is a fish, and', 'fraud swims the other way.'),
    'signalbox': ('Signalbox', 'AI agents drive little trains,', 'and stop when a person', 'has to decide.'),
}
WAY = [('Top 2% of about 42,000', 'GenAI Exchange Hackathon, on my own'),
       ('InAmigos Foundation', 'Interned in data analytics and web development'),
       ('ICPC Huawei Challenge', 'Entered on my own, on Codeforces')]
TOOLS = [('Languages I speak', 'Python, Java, C, C++, JavaScript, TypeScript'),
         ('For the thinking', 'PyTorch, TensorFlow, LightGBM, LangGraph, Gemini, Groq'),
         ('For what you see', 'React, Next.js, Tailwind CSS, Framer Motion'),
         ('For what you don’t', 'Node.js, FastAPI, MySQL, Redis, Docker, Git')]


def font(weight, size, cache={}):
    if (weight, size) not in cache:
        f = TTFont(HERE / f'node_modules/@fontsource/host-grotesk/files/host-grotesk-latin-{weight}-normal.woff2')
        f.flavor = None
        b = io.BytesIO()
        f.save(b)
        b.seek(0)
        cache[weight, size] = ImageFont.truetype(b, size)
    return cache[weight, size]


def type_on(im, mode, k):
    """Sets every word on the page picture; k is pixels per page unit."""
    look, d = LOOK[mode], ImageDraw.Draw(im)

    def put(x, y, s, weight, size, colour, track, limit):
        f, x = font(weight, size * k), x * k
        wide = lambda t: font(weight, 1000).getlength(t) * size * k / 1000  # small sizes round every letter's width
        for i, c in enumerate(s):
            d.text((x, y * k), c, font=f, fill=look[colour], anchor='ls')
            pair = s[i:i + 2]
            x += wide(pair) - (wide(pair[1]) if len(pair) == 2 else 0) + track * size * k
        assert x <= limit * k, f'too wide: {s}'
        return x / k

    head = lambda x, y, s, limit=810, size=42: put(x, y, s, 600, size, 'fg', -.026, limit)
    body = lambda x, y, s, limit=810, colour='soft': put(x, y, s, 400, 23.5, colour, .002, limit)
    put(60, 556, 'I make AI apps that still work when the model doesn’t.', 600, 25, 'fg', .004, 745)
    body(60, 592, 'Jay Prajapati, CS with AI and ML at VIT Bhopal', 740)
    body(60, 626, 'Open to internships', 700, 'accent')
    for i, (name, (title, *lines)) in enumerate(PROJECTS.items()):
        x, y = 462 if i % 2 else 60, TOP[name] + (102 if len(lines) == 3 else 118)
        end = head(x, y, title)
        a, b, r = (end + 14) * k, (y - 5) * k, 15 * k  # the arrow that says this one opens
        d.line((a, b, a + r, b - r), fill=look['accent'], width=round(2.6 * k))
        d.line((a + r * .2, b - r, a + r, b - r, a + r, b - r * .2), fill=look['accent'], width=round(2.6 * k), joint='curve')
        for j, s in enumerate(lines):
            body(x, y + 38 + j * 31, s, 826 if i % 2 else 480)
    for i, (a, b) in enumerate(WAY):
        head(168, TOP['way'] + 68 + i * 112, a, 800, 36)
        body(168, TOP['way'] + 101 + i * 112, b, 800)
    for i, (a, b) in enumerate(TOOLS):
        head(60, TOP['tools'] + 84 + i * 80, a, 690, 28)
        body(60, TOP['tools'] + 115 + i * 80, b, 700)
    body(168, 3880, 'An internship, a project, or just an idea.', 800)
    body(168, 3914, 'I’d like to hear it.', 800)
    return im


def grade(rgb, look, k):
    """Linear light to screen: a little bloom, a film curve, and highlights that fade to warm white rather than yellow."""
    x = rgb * look['gain']
    hot = np.clip(x - .9, 0, 4)
    x = x + look['bloom'] * sum(gaussian_filter(hot, (s * k, s * k, 0)) * w for s, w in ((2, .4), (9, .35), (34, .4)))
    lum = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    x = lum + (x - lum) * look['rich'] * (1 - .35 * np.clip((lum - .7) / 3, 0, 1))
    x = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
    return np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055) * 255


def picture(a):
    # a little fixed grain, or the soft glow breaks into bands
    return Image.fromarray(np.clip(a + .5 + np.random.default_rng(1).normal(0, 1.1, (*a.shape[:2], 1)), 0, 255).astype(np.uint8))


def rounded(im, k, top, bottom):
    m, r = Image.new('L', (im.width * 2, im.height * 2), 0), 40 * k
    ImageDraw.Draw(m).rounded_rectangle((0, 0 if top else -r * 2, m.width - 1, m.height - 1 + (0 if bottom else r * 2)), r, fill=255)
    im = im.convert('RGB')
    im.putalpha(m.resize(im.size, Image.LANCZOS))
    return im


def load(name):
    return np.load(HERE / f'out/{name}.npy').astype(np.float32)


def strips(mode):
    page = np.concatenate([load(f'{n}-{mode}') for n, _ in line.CUTS[:-1]])
    k = page.shape[1] / W
    assert page.shape[0] == H * k
    im = type_on(picture(grade(page, LOOK[mode], k)), mode, k)
    im.save(HERE / f'out/page-{mode}.png')
    for (n, y0), (_, y1) in zip(line.CUTS, line.CUTS[1:]):
        s = im.crop((0, round(y0 * k), im.width, round(y1 * k)))
        if n in ('name', 'hello'):
            s = rounded(s, k, n == 'name', n == 'hello')
        s.save(ART / f'{n}-{mode}{"-still" if n == "name" else ""}.webp', quality=88, method=6)


def name(mode, k=1.5):
    """The header: at night the light writes the name; by day a glint runs along the brass."""
    look, h, w = LOOK[mode], round(TOP['stadiumpulse'] * k), round(W * k)
    P = np.array(line.smooth(line.wire()))
    end = int(np.argmax(P[:, 0] > 740))
    gy, gx = np.mgrid[0:h, 0:w]
    at = np.stack([gx.ravel(), gy.ravel()], 1) / k

    def nearest(a, b):
        dist, i = cKDTree(P[a:b]).query(at, workers=-1)
        return dist.reshape(h, w), ((i + a) / end).reshape(h, w).astype(np.float32)

    pool = ThreadPoolExecutor(4)
    ease = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))

    def frame(light):
        return rounded(type_on(picture(grade(light, look, k)), mode, k), k, True, False)

    if mode == 'night':
        *layers, rest = [load(f'name-night-{i}') for i in range(PARTS + 1)]
        along = [nearest(end * i // PARTS, end * (i + 1) // PARTS + 1)[1] for i in range(PARTS)]

        # below the name the wire stays lit; where the two meet, the light has to thin out while the name is dark
        dist, below = nearest(0, end + 60)
        wire = np.clip(3.9 - dist, 0, 1)[..., None]
        cold = np.median(rest[:200], (0, 1)) * (1 - wire) + np.median(rest[(dist < 2) & (below < .9)], 0) * wire
        ramp = ease((below - 1) / (58 / end))
        joint = np.where(below > .97, ramp, 1)[..., None]
        joint = gaussian_filter(joint, (24, 24, 0)) * (1 - wire) + joint * wire

        def at_time(s, level):
            m = joint + (1 - joint) * ease((s - 1) / .05) * level
            out = cold * (1 - m) + rest * m
            for l, a in zip(layers, along):
                out = out + l * (ease((s - a) / .05) * level)[..., None]
            return frame(out)
        n = 38
        steps = [(1.06 * (i / (n - 1)) ** .9, 1) for i in range(n)]
        times = [70] * (n - 1) + [7000]
        steps += [(2, 1 - ease(i / 9)) for i in range(1, 10)]
        times += [80] * 8 + [350]
        frames = list(pool.map(lambda a: at_time(*a), steps))
    else:
        base = shrink(load('name-day'), h, w)
        dist, along = nearest(0, end)
        core = np.exp(-(dist / 2.2) ** 2)
        n = 34
        frames = [frame(base), *pool.map(lambda s: frame(base + (core * np.exp(-((along - s) / .014) ** 2))[..., None] * np.array([2.6, 1.7, .55], np.float32)), np.linspace(-.05, 1.05, n))]
        times = [5000] + [80] * n
    f = ART / f'name-{mode}.webp'
    frames[0].save(f, save_all=True, append_images=frames[1:], duration=times, loop=0, quality=86, method=4)
    print(f.name, len(frames), f.stat().st_size // 1024, 'KB')


def shrink(a, h, w):
    return np.stack([np.asarray(Image.fromarray(a[..., c]).resize((w, h), Image.BILINEAR)) for c in range(3)], -1)


if __name__ == '__main__':
    ART.mkdir(exist_ok=True)
    for mode in sys.argv[1:] or ('day', 'night'):
        strips(mode)
        name(mode)
