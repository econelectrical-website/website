"""Renders an illustration to image files (CTA background and social share image).

    python3 render_art.py home     the home solar illustration
    python3 render_art.py farm     the farm solar illustration

One at a time, on purpose: a render is never byte for byte the same from one
browser version to the next, so redrawing an illustration that has not changed
would only put new copies of old pictures into the repository.
"""
import asyncio
import json
import os
import sys

from PIL import Image
from playwright.async_api import async_playwright

import farm_art
import illustration

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '_assets', 'assets', 'fonts', 'manrope-latin-wght.woff2')

# name: (the drawing, its framed crop, folder under assets/img, image key prefix, where it came from)
ART = {
    'home': (illustration.home_energy_svg, illustration.VIEW, 'residential', 'home-energy', 'illustration.py'),
    'farm': (farm_art.farm_energy_svg, farm_art.VIEW, 'farm', 'farm-energy', 'farm_art.py'),
}


async def shot(page, svg, w, h, path):
    html = ('<html><head><style>@font-face{font-family:"Manrope Local";src:url("file://%s") format("woff2");font-weight:200 800;}'
            'html,body{margin:0;background:#000}svg{display:block;width:%dpx;height:%dpx}'
            '*{animation:none!important}</style></head><body>%s</body></html>') % (FONT, w, h, svg)
    await page.set_viewport_size({'width': w, 'height': h})
    await page.set_content(html)
    await page.wait_for_timeout(500)
    await page.screenshot(path=path)


async def main(which):
    draw, view, folder, key, source = ART[which]
    out = os.path.join(HERE, '_assets', 'assets', 'img', folder)
    os.makedirs(out, exist_ok=True)
    art = draw(labels=False, pid='ra', cls='ra')
    og = art.replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page()
        tmp = os.path.join(out, '_art.png')
        await shot(page, art, 1920, round(1920 * view[3] / view[2]), tmp)
        im = Image.open(tmp).convert('RGB')
        variants = []
        for w in (960, 1920):
            h = round(im.height * w / im.width)
            path = 'assets/img/%s/%s-art-%d.webp' % (folder, key, w)
            (im.resize((w, h), Image.LANCZOS) if w != im.width else im).save(os.path.join(HERE, '_assets', path), 'WEBP', quality=82, method=6)
            variants.append({'path': path, 'w': w, 'h': h})
        os.remove(tmp)
        await shot(page, og, 1200, 630, os.path.join(out, '_og.png'))
        Image.open(os.path.join(out, '_og.png')).convert('RGB').save(os.path.join(out, '%s-og.jpg' % key), quality=86, optimize=True, progressive=True)
        os.remove(os.path.join(out, '_og.png'))
        await b.close()
    manifest = os.path.join(HERE, '_assets', 'media.json')
    m = json.load(open(manifest))
    m['images'][key + '-art'] = {'variants': variants, 'src_old': source}
    m['images'][key + '-og'] = {'variants': [{'path': 'assets/img/%s/%s-og.jpg' % (folder, key), 'w': 1200, 'h': 630}], 'src_old': source}
    # Sorted, one space of indent and no final newline: exactly how the manifest is
    # already written, so adding a picture changes only the lines for that picture.
    with open(manifest, 'w') as f:
        f.write(json.dumps(m, indent=1, sort_keys=True))
    print(variants)


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ART:
        raise SystemExit('usage: python3 render_art.py %s' % ' | '.join(ART))
    asyncio.run(main(sys.argv[1]))
