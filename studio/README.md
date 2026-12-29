Source for the pictures in the profile README.

```bash
npm i && sh all.sh
```

```bash
pip install numpy scipy pillow fonttools brotli resvg-py && python make.py
```

Words and tools live in `make.py`, block models in `scenes.js`. `render.js` needs Playwright with Chromium.

`year.py` draws the contributions. `.github/workflows/year.yml` runs it every night, so nothing there is made by hand.

Logos are from [Simple Icons](https://simpleicons.org) and belong to their owners.
