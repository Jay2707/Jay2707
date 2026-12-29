"""Grades the renders in out/, sets the type and writes ../art/*.webp.
npm i && sh all.sh && pip install numpy scipy pillow fonttools brotli resvg-py && python make.py"""
import io
from pathlib import Path
import numpy as np
import resvg_py
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
DROP = 84
ART = HERE.parent / 'art'
LOOK = {'night': dict(bg=(20, 20, 19), glow=(40, 38, 36), fg=(240, 236, 228), soft=(168, 162, 152), accent=(255, 186, 25), gain=1.2, bloom=1.0),
        'day': dict(bg=(226, 217, 201), glow=(246, 240, 229), fg=(34, 29, 25), soft=(98, 88, 77), accent=(166, 88, 8), gain=.66, bloom=.25)}
CARDS = {
    'stadium': ('StadiumPulse', 'One assistant for a World Cup stadium.', 'Still answers when the AI is down.'),
    'dumpling': ('Dumpling', 'A fluffy desktop helper. Just ask, and it', 'uses the mouse and keyboard for you.'),
    'shoal': ('Shoal', 'Card fraud you can see. Every payment', 'is a fish, and fraud swims the other way.'),
    'signalbox': ('Signalbox', 'AI agents drive little trains, and stop', 'when a person has to decide.'),
}


STACK = {  # name, file in icons/, brand colour; None takes the text colour
    'languages': ('Languages', ('Python', 'python', '#4b8bbe'), ('Java', 'openjdk', '#e8892b'), ('C', 'c', '#7f9fc4'), ('C++', 'cplusplus', '#3f83c4'), ('JavaScript', 'javascript', '#e9c81f'), ('TypeScript', 'typescript', '#3f83d1')),
    'thinking': ('AI and ML', ('PyTorch', 'pytorch', '#ee4c2c'), ('TensorFlow', 'tensorflow', '#ff8a1f'), ('LangGraph', 'langgraph', '#4aa8ea'), ('Gemini', 'googlegemini', '#8f7fe0'), ('ONNX', 'onnx', '#7b8794'), ('Streamlit', 'streamlit', '#ff4b4b')),
    'frontend': ('Front end', ('React', 'react', '#35b6dd'), ('Next.js', 'nextdotjs', None), ('Tailwind', 'tailwindcss', '#18b1d0'), ('HTML', 'html5', '#e8582f'), ('CSS', 'css', '#8a5cc7'), ('Vite', 'vite', '#8b7bff')),
    'backend': ('Back end', ('Node.js', 'nodedotjs', '#5fa04e'), ('FastAPI', 'fastapi', '#12a594'), ('MySQL', 'mysql', '#4f8fbe'), ('Redis', 'redis', '#f04b3f'), ('Docker', 'docker', '#3f8fe8'), ('Git', 'git', '#f0573a')),
}


def font(weight, size, cache={}):
    if (weight, size) not in cache:
        f = TTFont(HERE / f'node_modules/@fontsource/host-grotesk/files/host-grotesk-latin-{weight}-normal.woff2')
        f.flavor = None
        b = io.BytesIO()
        f.save(b)
        b.seek(0)
        cache[weight, size] = ImageFont.truetype(b, size)
    return cache[weight, size]


def write(d, x, y, s, f, fill, track=0.0, limit=None):
    """Draws s with its baseline at y; track is letter spacing in ems. Returns where it ends."""
    for i, c in enumerate(s):
        d.text((x, y), c, font=f, fill=fill, anchor='ls')
        pair = s[i:i + 2]
        x += f.getlength(pair) - (f.getlength(pair[1]) if len(pair) == 2 else 0) + track * f.size
    assert limit is None or x <= limit, f'too wide: {s}'
    return x


def load(name, w, h):
    return np.fromfile(HERE / f'out/{name}.f32', np.float32).reshape(h, w, 4)[::-1].copy()


def grade(rgb, look):
    """Linear light to screen: bloom, a film curve, and highlights that fade to warm white rather than yellow."""
    x = rgb * look['gain']
    hot = np.clip(x - 1.1, 0, 5)
    x = x + look['bloom'] * sum(gaussian_filter(hot, (s, s, 0)) * k for s, k in ((4, .35), (16, .4), (60, .5)))
    lum = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    x = lum + (x - lum) * (.9 - .5 * np.clip((lum - .7) / 3, 0, 1))
    x = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
    return np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055) * 255


def rounded(im, r):
    m = Image.new('L', (im.width * 2, im.height * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 2, fill=255)
    im = im.convert('RGB')
    im.putalpha(m.resize(im.size, Image.LANCZOS))
    return im


def backdrop(w, h, look, cx=.5, cy=.45):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.exp(-((x / w - cx) / .55) ** 2 - ((y / h - cy) / .55) ** 2)[..., None]
    grain = np.random.default_rng(1).normal(0, .9, (h, w, 1))
    return np.array(look['bg']) * (1 - v) + np.array(look['glow']) * v + grain


def card(name, mode):
    look, (title, *lines) = LOOK[mode], CARDS[name]
    a = grade(load(f'{name}-{mode}', 880, 800)[..., :3], look)
    y = np.linspace(0, 1, 800)[:, None, None]  # settle the floor behind the words
    a = a * (1 - np.clip((y - .62) / .3, 0, 1) * .55) + np.array(look['bg']) * np.clip((y - .62) / .3, 0, 1) * .55
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    write(d, 48, 672, title, font(600, 60), look['fg'], -.035)
    for i, l in enumerate(lines):
        write(d, 48, 716 + i * 40, l, font(400, 31), look['soft'], -.01, 850)
    rounded(im, 36).save(ART / f'{name}-{mode}.webp', quality=88, method=6)


def notes(mode):
    look = LOOK[mode]

    def sheet(name, draw):
        im = Image.fromarray(np.clip(backdrop(880, 520, look, .3, .3), 0, 255).astype(np.uint8))
        draw(ImageDraw.Draw(im))
        rounded(im, 36).save(ART / f'{name}-{mode}.webp', quality=90, method=6)

    def pair(d, y, title, *lines):
        write(d, 48, y, title, font(600, 50), look['fg'], -.03, 850)
        for i, l in enumerate(lines):
            write(d, 48, y + 48 + i * 42, l, font(400, 32), look['soft'], -.01, 850)

    def top(d):
        write(d, 38, 286, 'Top 2%', font(600, 236), look['accent'], -.055, 860)
        write(d, 48, 412, 'of about 42,000 people', font(400, 34), look['fg'], -.01)
        write(d, 48, 456, 'GenAI Exchange Hackathon, on my own', font(400, 34), look['soft'], -.01)
    sheet('top', top)
    sheet('path', lambda d: (pair(d, 118, 'InAmigos Foundation', 'Interned in data analytics', 'and web development'), pair(d, 338, 'ICPC Huawei Challenge', 'Entered on my own,', 'on Codeforces')))


def stack(name, mode):
    look, (title, *tools) = LOOK[mode], STACK[name]
    im = Image.fromarray(np.clip(backdrop(880, 412, look, .3, .3), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    write(d, 48, 104, title, font(600, 50), look['fg'], -.03)
    for i, (tool, icon, colour) in enumerate(tools):
        x, y = 48 + i % 3 * 272, 168 + i // 3 * 116
        svg = (HERE / f'icons/{icon}.svg').read_text().replace('<svg', f'<svg fill="{colour or "#%02x%02x%02x" % look["fg"]}"', 1)
        logo = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=60, height=60))))
        im.paste(logo, (x, y), logo)
        write(d, x + 78, y + 41, tool, font(400, 33), look['fg'], -.01, x + 268)
    rounded(im, 36).save(ART / f'{name}-{mode}.webp', quality=90, method=6)


def hero(mode, frames=36):
    W, H, look, night = 1696, 1160, LOOK[mode], mode == 'night'
    base, fire = load(f'island-{mode}', W, H), load(f'island-{mode}-fire', W, H)[..., :3]
    base, fire = (np.pad(a, ((DROP, 0), (0, 0), (0, 0))) for a in (base, fire))  # room for the name above the roof
    H += DROP
    alpha = np.clip(base[..., 3:], 0, 1)
    im = Image.fromarray(np.clip(backdrop(W, H, look, .5, .5), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = font(600, 288)
    end = write(d, 0, -999, 'Jay Prajapati', f, 0, -.047)
    write(d, (W - end) / 2 - 8, 268, 'Jay Prajapati', f, look['fg'], -.047)
    s, b = font(400, 34), font(600, 34)
    write(d, 60, 1120, 'I make AI apps that still work', b, look['fg'], -.01)
    write(d, 60, 1166, 'when the model doesn’t.', b, look['fg'], -.01)
    for y, t, c in ((1120, 'CS with AI and ML, VIT Bhopal', look['soft']), (1166, 'Open to internships', look['accent'])):
        write(d, W - 60 - write(ImageDraw.Draw(Image.new('L', (1, 1))), 0, 0, t, s, 0, -.01), y, t, s, c, -.01)
    poster = np.asarray(im).astype(np.float32)
    rnd = np.random.default_rng(5)
    petals = rnd.uniform(size=(16, 6))
    flies = rnd.uniform(size=(18, 6))

    def frame(t):  # t runs 0..1 and every motion returns to where it began
        tau = 2 * np.pi * t
        k = 1 + .10 * np.sin(3 * tau) + .07 * np.sin(7 * tau + 1) + .05 * np.sin(11 * tau + 2)
        lit = grade(base[..., :3] + fire * k, look)
        halo = grade(np.where(alpha < .5, 0, base[..., :3] + fire * k), look) * (1 - alpha)
        out = Image.fromarray(np.clip((poster + halo * .8) * (1 - alpha) + lit * alpha, 0, 255).astype(np.uint8))
        layer = Image.new('RGBA', out.size)
        g = ImageDraw.Draw(layer)
        for a, b_, c, e, q, r in petals:  # petals drift down from the cherry tree
            p = (t + a) % 1
            x, y = 860 + b_ * 470 - p * (60 + c * 90) + 16 * np.sin(2 * np.pi * (p * 2 + e)), 554 + q * 120 + p * (330 + r * 160)
            w = 4 + 5 * abs(np.cos(2 * np.pi * (p * 3 + e)))
            g.ellipse((x - w, y - 3.5, x + w, y + 3.5), fill=(240, 160, 184, int(235 * np.sin(np.pi * p) ** .5)))
        if night:
            for a, b_, c, e, q, r in flies:
                x, y = 380 + a * 940 + 22 * np.sin(tau + 6 * c), 600 + b_ * 380 + 16 * np.sin(tau * (1 + (r > .5)) + 6 * e)
                o = max(0, np.sin(tau * (1 + (q > .5)) + 6.28 * q))
                for rad, m in ((9, 40), (5, 90), (2.4, 255)):
                    g.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(255, 214, 120, int(m * o)))
        return rounded(Image.alpha_composite(out.convert('RGBA'), layer), 44)

    first = frame(0)
    first.save(ART / f'hero-{mode}-still.webp', quality=88, method=6)
    seq = [frame(i / frames).resize((1272, 933), Image.LANCZOS) for i in range(frames)]
    seq[0].save(ART / f'hero-{mode}.webp', save_all=True, append_images=seq[1:], duration=110, loop=0, quality=80, method=4)


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    ART.mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        jobs = [ex.submit(hero, m) for m in LOOK] + [ex.submit(notes, m) for m in LOOK] + [ex.submit(stack, n, m) for n in STACK for m in LOOK] + [ex.submit(card, n, m) for n in CARDS for m in LOOK]
        for j in jobs:
            j.result()
