#!/usr/bin/env python3
"""Build D3: the next round of ideas, starting from D2G (D2E plus the built MOBILE / EUROPE logo).

Built from me-redesign-d2g/ (run tools/build_d2g_site.py first); D2G is not changed.
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'me-redesign-d2g'
OUT = ROOT / 'me-redesign-d3'

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)

for f in sorted(OUT.glob('*.html')):
    t = f.read_text()
    t = re.sub(r'(<body[^>]*class=")', r'\1d3 ', t, count=1)
    t = t.replace('Mobile Europe D2G mockup', 'Mobile Europe D3 mockup').replace('Mobile Europe – D2G homepage mockup', 'Mobile Europe – D3 homepage mockup')
    t = re.sub(r'(styles\.css|shared\.js)\?v=d2g\d+', r'\1?v=d3a21', t)
    # standard horizontal logo (ME box + MOBILE EUROPE) in the header, in its own space: nothing overlaps it.
    # The old red square stays in the page, hidden, because the page scripts still measure it.
    old_word = '<img class="cv-word" src="../brand/mobile-europe-wordmark.png" alt="Mobile Europe" width="1289" height="159">'
    assert old_word in t, f.name
    t = t.replace(old_word, '<img class="cv-word me-logo-h" src="../brand/me-logo-horizontal.png" alt="Mobile Europe" width="1426" height="167">')
    f.write_text(t)

# latest stories from the live site
import sys
sys.path.insert(0, str(ROOT / 'tools'))
import d3_live_stories
d3_live_stories.apply(ROOT, OUT)
import d3_briefing

# article hero headline: white band on each line (ragged right), like the homepage cover
art = OUT / 'article.html'
t = art.read_text()
t, n = re.subn(r'<h1 class="ac-title">(.*?)</h1>', r'<h1 class="ac-title"><span>\1</span></h1>', t)
assert n == 1, n
old_js = ".querySelector('.ac-title').textContent = s.title"
assert t.count(old_js) == 2
t = t.replace(old_js, ".querySelector('.ac-title').replaceChildren(Object.assign(document.createElement('span'), { textContent: s.title }))")
art.write_text(t)

# Briefing nav: same three items as the live site
for name in ('the-briefing.html', 'briefing-event.html'):
    f = OUT / name
    t = f.read_text()
    old = '<a href="#">On demand</a><a href="#">Sponsor a Briefing</a><a href="#">Contact</a>'
    assert old in t, name
    f.write_text(t.replace(old, '<a href="#">Previous briefings</a><a href="#">Contact</a>'))

d3_briefing.apply(ROOT, OUT)
import d3_next_briefing
d3_next_briefing.apply(OUT)
import d3_report
d3_report.apply(OUT)

# Buttons: D3 defaults to Blue (action buttons blue, brand red kept for the brand); Red stays an option.
# D3 keeps its own saved choice (me-btn3) so a Red picked in D2E doesn't carry over.
EARLY_OLD = "if(b)localStorage.setItem('me-btn',b);if(localStorage.getItem('me-btn')==='blue')"
EARLY_NEW = "if(b)localStorage.setItem('me-btn3',b);if((localStorage.getItem('me-btn3')||'blue')==='blue')"
for f in sorted(OUT.glob('*.html')):
    t = f.read_text()
    if EARLY_OLD in t:
        f.write_text(t.replace(EARLY_OLD, EARLY_NEW))
js = (OUT / 'shared.js').read_text()
for a, b in [("let v = 'red'; try { v = localStorage.getItem('me-btn') || 'red'; } catch (e) {}", "let v = 'blue'; try { v = localStorage.getItem('me-btn3') || 'blue'; } catch (e) {}"),
             ("try { localStorage.setItem('me-btn', sel.value); } catch (e) {}", "try { localStorage.setItem('me-btn3', sel.value); } catch (e) {}")]:
    assert a in js, a
    js = js.replace(a, b)
(OUT / 'shared.js').write_text(js)

CSS = """

/* ===================== D3 ===================== */
/* standard logo: the old hanging red square is gone, the horizontal logo sits in the header with the strapline after a divider */
.d3.d2g .cv-me,.d3.d2g .cv-me.me-built,.d3.d2g.cv-sub .cv-me.me-built{display:none!important}
.d3 .cv-id .cv-word-link{display:block!important;flex:none}
.d3 .cv-id .cv-word.me-logo-h{height:40px!important;width:auto!important;max-width:none!important;display:block}
.d3 .cv-id{display:flex!important;align-items:center;justify-content:flex-start!important;gap:0}
.d3 .cv-id .cv-tag{display:block;border-left:1.5px solid #b9b9b4!important;padding-left:18px!important;margin-left:18px!important}
/* homepage: the first menu word lines up with the logo's left edge */
.d3[data-page="home"] .cv-sections a:first-child{padding-left:0!important}
/* The Briefing / Research: the big title no longer makes room for a hanging logo */
.d3:is([data-page="brief"],[data-page="brief-event"],[data-page="res"]) .fband .wrap{padding-left:20px!important}
/* narrower screens: smaller logo, and the strapline drops out before it gets squashed */
@media (max-width:1100px){.d3 .cv-id .cv-word.me-logo-h{height:34px!important}}
@media (max-width:960px){.d3 .cv-id .cv-tag{display:none!important}}
@media (max-width:760px){.d3 .cv-id .cv-word.me-logo-h{height:24px!important}}
@media (max-width:380px){.d3 .cv-id .cv-word.me-logo-h{height:21px!important}}
.d3 .ac-title{background:none!important;padding:0!important;line-height:1.2!important}
.d3 .ac-title>span{background:#fff;padding:0 18px 7px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
@media (max-width:760px){.d3 .ac-title>span{padding:0 10px 5px}}
/* tab row scrolls sideways (overflow:auto) and clipped the top of the active tab's curved corner: give it headroom */
@media (min-width:761px){.d3.d2d:is([data-page="brief"],[data-page="brief-event"],[data-page="res"])[data-page] .cv-sections .wrap{height:42px!important;padding-top:4px!important}.d3.d2d:is([data-page="brief"],[data-page="brief-event"],[data-page="res"])[data-page] .cv-sections{margin-top:-42px!important}}
/* article hero: no date above the headline (it is under the tags further down) */
.d3 .ac-head .cv-meta time{display:none!important}
/* headline bands: no top padding, so a line's band never paints over the descenders/underline of the line above */
.d3.d2d.cv2 .cv-head b span{padding-top:0!important}
.d3.d2d[data-page="brief"].cv-sub .fband.brief .name{font-size:clamp(40px,calc(13.3vw - 84px),76px)!important}
"""
(OUT / 'styles.css').write_text((OUT / 'styles.css').read_text() + CSS + d3_briefing.CSS + d3_next_briefing.EVENT_CSS + d3_report.CSS)
print('built', len(list(OUT.glob('*.html'))), 'pages in', OUT.name)
