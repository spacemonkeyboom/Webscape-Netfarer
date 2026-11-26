# Beacon (MIT): build browser/branding/netfarer from browser/branding/unofficial.
# Icons are cut and scaled from Grok-made Netfarer art (~/beacon/netfarer/art,
# credit_log.txt); no Mozilla artwork is copied. Text files derived from
# unofficial keep their MPL-2.0 headers.
import os, sys, shutil, base64, io
from PIL import Image
src, art, out = sys.argv[1:4]           # unofficial dir, art dir, new dir
assert not os.path.exists(out), out
os.makedirs(out + '/content'); os.makedirs(out + '/locales/en-US'); os.makedirs(out + '/pref')
g = Image.open(art + '/anim_v4/throbber_192.gif'); g.seek(0)
emb = g.convert('RGBA')
def sq(n): return emb.resize((n, n), Image.LANCZOS)
for n in (16, 22, 24, 32, 48, 64, 128, 256):
    sq(n).save(f'{out}/default{n}.png')
for name, n in (('about.png', 192), ('about-logo.png', 192), ('about-logo@2x.png', 384),
                ('about-logo-private.png', 192), ('about-logo-private@2x.png', 384)):
    sq(n).save(f'{out}/content/{name}')
b = io.BytesIO(); sq(192).save(b, 'PNG'); b64 = base64.b64encode(b.getvalue()).decode()
MPL = '<!-- This Source Code Form is subject to the terms of the Mozilla Public\n   - License, v. 2.0. If a copy of the MPL was not distributed with this\n   - file, You can obtain one at http://mozilla.org/MPL/2.0/. -->\n'
open(f'{out}/content/about-logo.svg', 'w').write(MPL + f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="192" height="192" viewBox="0 0 192 192"><image width="192" height="192" xlink:href="data:image/png;base64,{b64}"/></svg>\n')
word = lambda w: MPL + f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="40" viewBox="0 0 {w} 40"><text x="0" y="30" font-family="sans-serif" font-size="30" font-weight="bold" fill="context-fill #003262">Webscape Netfarer</text></svg>\n'
open(f'{out}/content/about-wordmark.svg', 'w').write(word(300))
open(f'{out}/content/firefox-wordmark.svg', 'w').write(word(300))  # path name kept for chrome refs
open(f'{out}/content/document_pdf.svg', 'w').write(MPL + '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><rect x="6" y="2" width="20" height="28" rx="2" fill="#fff" stroke="#003262" stroke-width="2"/><text x="16" y="21" font-family="sans-serif" font-size="8" font-weight="bold" text-anchor="middle" fill="#003262">PDF</text></svg>\n')
shutil.copy(src + '/content/aboutDialog.css', out + '/content/aboutDialog.css')
shutil.copy(src + '/content/moz.build', out + '/content/moz.build')
jar = open(src + '/content/jar.mn').read().replace('  content/branding/document.ico                  (../document.ico)\n', '')
open(out + '/content/jar.mn', 'w').write(jar)
for f in ('moz.build', 'locales/moz.build', 'locales/jar.mn'):
    shutil.copy(f'{src}/{f}', f'{out}/{f}')
