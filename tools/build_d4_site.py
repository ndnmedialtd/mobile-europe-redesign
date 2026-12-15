#!/usr/bin/env python3
"""Build D4: the chosen direction. Starts as a copy of D2G (built MOBILE / EUROPE logo, Briefing redesign,
report page), then adds the latest live stories and the D4 clean-up round.

Built from me-redesign-d2g/ (run tools/build_d2g_site.py first); D2G is not changed.
For fresher stories run tools/fetch_live_stories.py first.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'me-redesign-d2g'
OUT = ROOT / 'me-redesign-d4'
VER = 'd4a4'

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)

for f in sorted(OUT.glob('*.html')):
    t = f.read_text()
    t = re.sub(r'(<body[^>]*class=")', r'\1d4 ', t, count=1)
    t = t.replace('Mobile Europe D2G mockup', 'Mobile Europe D4 mockup').replace('Mobile Europe – D2G homepage mockup', 'Mobile Europe – D4 homepage mockup')
    t = re.sub(r'(styles\.css|shared\.js)\?v=d2g\d+', r'\1?v=' + VER, t)
    f.write_text(t)

# latest stories from the live site (saved by tools/fetch_live_stories.py)
sys.path.insert(0, str(ROOT / 'tools'))
import d3_live_stories
d3_live_stories.apply(ROOT, OUT)

PAGES = sorted(OUT.glob('*.html'))
JS = OUT / 'shared.js'

# ---------- Partner content: no outline box or pin; a normal card with "Partner content" after its date ----------
SP = re.compile(r'<a class="card sp-card" href="([^"]*)">\s*<div class="sp-top">.*?</div>\s*(<div class="pic">.*?</div>)\s*(<h3>.*?</h3>)(.*?)</a>', re.S)
DATE = re.compile(r'class="date">([^<]+)<')
n_sp = 0
for f in PAGES:
    t = f.read_text()
    out, pos = [], 0
    for m in SP.finditer(t):
        before = DATE.findall(t[:m.start()])
        d = before[-1] if before else '18 Nov 2026'
        href, pic, h3, rest = m.groups()
        out.append(t[pos:m.start()])
        out.append(f'<a class="card sp-card pc" href="{href}">{pic}{h3}<div class="date">{d}<span class="pc-lbl">Partner content</span></div>{rest.strip()}</a>')
        pos = m.end()
        n_sp += 1
    if out:
        f.write_text(''.join(out) + t[pos:])

# channel pages: a pinned partner lead becomes a normal lead story with "Partner content" after its date
SPL = re.compile(r'(<a class="lead-big sp-lead" href="[^"]*">.*?<div class="txt">)\s*<div class="sp-top">.*?</div>\s*(<h2>.*?</h2>)\s*<p>Pinned by our partner: [^<]*</p>\s*<span class="btn red">Read more</span>', re.S)
for f in PAGES:
    t = f.read_text()
    t, k = SPL.subn(lambda m: m.group(1).replace('sp-lead', 'sp-lead pc') + m.group(2) + '\n        <p>Telco core and IT modernisation: how cloud-native convergence prepares operators for the AI era.</p>\n        <div class="date">12 Nov 2026<span class="pc-lbl">Partner content</span></div>', t)
    if k:
        n_sp += k
        f.write_text(t)

# ---------- Billboard placeholder -> the homepage's long billboard (GSMA case study) ----------
home = (OUT / 'index.html').read_text()
bb = re.search(r'<div class="bb-zone bb-lb"><div class="wrap"><div class="ad-label">Advertisement</div>.*?</a>\n  </div></div>', home, re.S).group(0)
PH = re.compile(r'<div class="bb-zone"><div class="ad-label">Advertisement</div><div class="ad ad-bb">Billboard \(BB\)<small>[^<]*</small></div></div>')
n_bb = 0
for f in PAGES:
    t = f.read_text()
    t, k = PH.subn(lambda _: bb, t)
    if k:
        n_bb += k
        f.write_text(t)

# ---------- RSS links: removed (WordPress keeps a feed at /feed/ for readers that look for it) ----------
for f in PAGES:
    t = f.read_text()
    t2 = t.replace('<a href="#">RSS</a>', '')
    if t2 != t:
        f.write_text(t2)

# ---------- Downloads is called Whitepapers in the navs; it opens with the Whitepapers filter selected ----------
WP_LINK = 'white-papers.html?f=whitepapers'
for f in PAGES:
    t = f.read_text()
    t = t.replace('<a class="on" href="white-papers.html" aria-current="page">Downloads</a>', f'<a class="on" href="{WP_LINK}" aria-current="page">Whitepapers</a>')
    t = t.replace('<a href="white-papers.html">Downloads</a>', f'<a href="{WP_LINK}">Whitepapers</a>')
    f.write_text(t)
js = JS.read_text()
js = re.sub(r'(<a href=")white-papers\.html(" class="\$\{page === \'white-papers\' \? \'on\' : \'\'\}">)Downloads(</a>)', r'\1' + WP_LINK + r'\2Whitepapers\3', js)
js = js.replace('<a href="white-papers.html">Downloads</a>', f'<a href="{WP_LINK}">Whitepapers</a>')
# the section strip (All / Whitepapers / Case Studies / ...) finds the nav link by its address
js = js.replace("[['news.html', 'news'], ['white-papers.html', 'white-papers'],", f"[['news.html', 'news'], ['{WP_LINK}', 'white-papers'],", 1)
assert f"['{WP_LINK}', 'white-papers'], ['insights.html'" in js
js = js.replace("['white-papers.html', 'white-papers', 'Downloads']", f"['{WP_LINK}', 'white-papers', 'Whitepapers']")
JS.write_text(js)

# Downloads page: no pinned carousel, no "Latest white papers & reports" heading
wp = OUT / 'white-papers.html'
t = wp.read_text()
a = t.index('<div class="wp-carousel"')
b = t.index('<div class="sh" style="margin-top:30px"><h2>Latest white papers &amp; reports</h2></div>')
t = t[:a] + t[b:].replace('<div class="sh" style="margin-top:30px"><h2>Latest white papers &amp; reports</h2></div>\n', '', 1)
assert 'wp-carousel"' not in t and 'Latest white papers &amp; reports' not in t
wp.write_text(t)

# ---------- Events: no pinned event; no play icon on on-demand pictures; no coloured line on top of the boxes ----------
ev = OUT / 'events.html'
t = ev.read_text()
t = re.sub(r'      <div class="ev-pinned">.*?\n      </div>\n(?=      <div class="sh"><h2>Upcoming)', '', t, count=1, flags=re.S)
assert 'ev-pinned' not in t
ev.write_text(t)

# ---------- Homepage: The Briefing block ----------
hp = OUT / 'index.html'
t = hp.read_text()
# small site logo square instead of the "ME" mark beside THE BRIEFING
old_logo = '<a class="mh-logo" href="the-briefing.html"><img src="../brand/me-the-briefing-logo.png" alt="ME The Briefing" width="1240" height="159"></a>'
assert old_logo in t
t = t.replace(old_logo, '<a class="mh-logo mh-built" href="the-briefing.html" aria-label="The Briefing from Mobile Europe"><span class="mh-sq" aria-hidden="true"><b>MOBILE</b><b>EUROPE</b></span><span class="mh-name">The Briefing</span></a>')
# holding slide: until the next Briefing has speakers, the first slide shows the event itself;
# the dummy speaker panels follow on the next slide (kept for development)
old_ev = "date: '2027-02-04', title: 'The critical role of telcos in defence', href: 'briefing-defence.html', cta: 'Register free' },"
assert old_ev in t
t = t.replace(old_ev, "date: '2027-02-04', title: 'The critical role of telcos in defence', href: 'briefing-defence.html', cta: 'Register free', topic: 'Security', sponsor: 'Red Hat', speakersAnnounced: false },")
old_out = "  document.getElementById('sn-grid').innerHTML = SP.map("
assert old_out in t
hold = r"""  // holding slide: shown first while the next Briefing has no speakers announced (the CMS will set speakersAnnounced)
  const nb = EV.brief, days = Math.max(0, Math.ceil((new Date(nb.date + 'T09:30:00') - new Date()) / 864e5));
  const HOLD = nb.speakersAnnounced ? '' : `
    <article class="sn brief sn-hold">
      <div class="sn-hold-in">
        <small class="sn-ev">${nb.name} · Next live event · ${nb.topic}</small>
        <p class="sn-hold-when">${nb.when}</p>
        <h3 class="sn-hold-t">${nb.title}</h3>
        <p class="sn-hold-note">Speakers to be announced soon. Register now and we’ll tell you as they’re confirmed.</p>
        <div class="sn-hold-row"><a class="btn white" href="${nb.href}">${nb.cta}</a><span class="sn-hold-days"><b>${days}</b> days to go</span>${nb.sponsor ? `<span class="sn-hold-sp">Sponsored by <b>${nb.sponsor}</b></span>` : ''}</div>
      </div>
    </article>`;
"""
t = t.replace(old_out, hold + "  document.getElementById('sn-grid').innerHTML = HOLD + SP.map(", 1)
hp.write_text(t)

# ---------- 4 Feb Briefing: speakers as announced on the live page (15 Dec 2026) ----------
import d3_next_briefing as nbm
spk = nbm.spk
SPK_ROWS = {
    # operator keynote and vendor conversation: no names announced yet
    '09:35': '<div class="spk-row">' + spk('', 'Speaker to be confirmed', '', '') + '</div>',
    '10:05': '<div class="spk-row">' + spk('', 'Speakers to be confirmed', '', '') + '</div>',
    '10:35': '<div class="spk-row grid">'
             + spk('2026/12/Marina-Koytcheva-300x300.jpg', 'Marina Koytcheva', 'Research Director', 'STL Partners', 'Moderator')
             + spk('2026/12/Pascal-Saubion-1-300x300.jpeg', 'Pascal Saubion', 'Defence &amp; Security Advisor', 'Orange Business')
             + spk('2026/12/Jaakko-Wallenius-300x300.jpg', 'Jaakko Wallenius', 'VP Resilience and Defence', 'Elisa')
             + spk('', 'More speakers to be confirmed', '', '') + '</div>',
}
bd = OUT / 'briefing-defence.html'
t = bd.read_text()
for tm, row in SPK_ROWS.items():
    t, k = re.subn(r'(<div class="ag-time">' + tm + r' \|.*?)<div class="spk-row[^"]*">.*?</div>\s*</article>',
                   lambda m: m.group(1) + row + '\n        </article>', t, count=1, flags=re.S)
    assert k == 1, tm
assert 'Radovic' not in t and 'Catherine' not in t and 'Apesteguia' not in t
bd.write_text(t)

# homepage Speaking next: the announced panel (marked New) plus the host; no holding slide now speakers are out
t = hp.read_text()
t, k = re.subn(r"const SP = \[.*?\n  \];", """const SP = [
    ['brief', 'Marina Koytcheva', 'Research Director', 'STL Partners', '2026/12/Marina-Koytcheva-300x300.jpg', 'Moderates the panel on how telecoms can better support defence.', 'Moderator'],
    ['brief', 'Pascal Saubion', 'Defence &amp; Security Advisor', 'Orange Business', '2026/12/Pascal-Saubion-1-300x300.jpeg', 'Joins the panel on what defence needs from operators, in normal times and in a crisis.'],
    ['brief', 'Jaakko Wallenius', 'VP Resilience and Defence', 'Elisa', '2026/12/Jaakko-Wallenius-300x300.jpg', 'Joins the panel on keeping critical communications running when networks come under attack.'],
    ['brief', 'Annie Turner', 'Contributing Editor', 'Mobile Europe', '2025/12/annie-square.jpg', 'Opens the Briefing and hosts the discussion.', 'Host']
  ];""", t, count=1, flags=re.S)
assert k == 1
t = t.replace("const ADDED = { 'Nektaria Efthymiou': '2026-11-19' };",
              "const ADDED = { 'Marina Koytcheva': '2026-12-15', 'Pascal Saubion': '2026-12-15', 'Jaakko Wallenius': '2026-12-15' };", 1)
assert "'Jaakko Wallenius': '2026-12-15'" in t
t = t.replace("sponsor: 'Red Hat', speakersAnnounced: false }", "sponsor: 'Red Hat', speakersAnnounced: true }", 1)
# the speaker highlights take the event's topic colour (Security) instead of the old AI pink
t = t.replace("brief: { cls: 'brief',", "brief: { cls: 'brief t-security',", 1)
assert "cls: 'brief t-security'" in t
assert 'speakersAnnounced: true' in t
hp.write_text(t)

# ---------- mockup bar: D4 in the version switch ----------
js = JS.read_text()
js = js.replace('<option value="me-redesign-d3">D3</option></select>', '<option value="me-redesign-d3">D3</option><option value="me-redesign-d4">D4</option></select>', 1)
js = js.replace('(?:-d2[a-g]|-d3)?', '(?:-d2[a-g]|-d3|-d4)?', 1)
js = js.replace("/(d2[defg]|d3)$/", "/(d2[defg]|d3|d4)$/", 1)
# sticky bar and footer: the small red Mobile Europe square instead of the ME mark / wide logo
SQ = '<span class="mh-sq" aria-hidden="true"><b>MOBILE</b><b>EUROPE</b></span>'
js = js.replace('<img src="../brand/me-mark.png" alt="" width="400" height="400">', SQ, 1)
js, k = re.subn(r'(<a class="foot-logo" href="index.html")><img [^>]*>', r'\1 aria-label="Mobile Europe home">' + SQ, js)
assert k == 1 and 'stk-me" href="index.html" aria-label="Mobile Europe home"><span class="mh-sq"' in js
assert 'me-redesign-d4' in js
JS.write_text(js)

CSS = """

/* ===================== D4 ===================== */
/* partner content: an ordinary card (no outline box, no pin); "Partner content" sits after the date */
.d4 .sp-card.pc{border:0!important;padding:0!important;background:none!important;box-shadow:none!important}
.d4 .sp-card.pc h3{margin-top:10px}
.d4 .sp-lead.pc{border:0!important;box-shadow:none!important;background:none!important;padding:0!important}
.d4 .sp-card.pc .date{display:flex;align-items:center;flex-wrap:wrap;gap:0}
.d4 .pc-lbl{margin-left:10px;padding-left:10px;border-left:1px solid #c9c9c4;color:var(--me);font:inherit;letter-spacing:inherit;text-transform:inherit}
/* the long billboard on inner pages sits in the page column like on the homepage */
.d4 .bb-zone.bb-lb{margin:34px 0}
/* Events: no coloured line on top of the Upcoming & featured boxes; no play icon on on-demand pictures */
.d4 .ev-card.brief,.d4 .ev-card.me,.d4 .ev-card.ind{border-top:0!important}
.d4 .ev-card .play{display:none!important}
/* Homepage: The Briefing heading with the small site logo square */
.d4 .mh-logo.mh-built{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--ink)}
.d4 .mh-sq{width:42px;height:42px;background:var(--me);color:#fff;display:flex;flex-direction:column;justify-content:flex-end;padding:0 0 4px 4px;font:900 9.5px/.9 'Roboto Condensed',var(--body);text-transform:uppercase;flex:none}
.d4 .mh-sq b{display:block;font-weight:900}
.d4 .mh-name{font:400 34px/1 var(--slab);text-transform:uppercase;letter-spacing:.01em;color:var(--ink)}
@media (max-width:760px){.d4 .mh-sq{width:32px;height:32px;font-size:7.2px;padding:0 0 3px 3px}.d4 .mh-name{font-size:26px}}
/* sticky bar and footer use the same red square */
.d4 .stk-me .mh-sq{width:38px;height:38px;font-size:8.6px;padding:0 0 3px 4px}
.d4 .foot-logo .mh-sq{width:64px;height:64px;font-size:14.5px;padding:0 0 6px 6px}
@media (max-width:760px){.d4 .stk-me .mh-sq{width:32px;height:32px;font-size:7.2px;padding:0 0 3px 3px}}
/* Security topic colour #919AA2 (event page band and homepage speaker highlights); dark text on it for legibility */
.d4 .t-security{--tc:#919aa2;--tc2:#6b727a}
.d4.t-security .ev-head{background:#919aa2!important;box-shadow:0 0 0 100vmax #919aa2!important}
.d4 .sn.brief[class*=" t-"] :is(.sn-count,.sn-tag){background:var(--tc);color:#0b1022}
.d4 .sn.brief[class*=" t-"] .sn-evbox .sn-ev{color:var(--tc)}
/* Homepage: holding slide for the next Briefing (before speakers are announced) - spans the visible width */
.d4 .sn-grid > .sn-hold{grid-column:span 2;display:flex;align-items:center;padding:34px 40px;min-height:250px}
@media (max-width:1100px){.d4 .sn-grid > .sn-hold{grid-column:span 1;padding:24px}}
.d4 .sn-hold .sn-ev{display:block;font:700 11px var(--body);letter-spacing:.14em;text-transform:uppercase;opacity:.8}
.d4 .sn-hold-when{font:400 20px/1.2 var(--slab);margin-top:14px}
.d4 .sn-hold-t{font:800 clamp(26px,3vw,40px)/1.05 var(--body);letter-spacing:-.02em;margin-top:6px;max-width:820px}
.d4 .sn-hold-note{margin-top:12px;font-size:15px;opacity:.85;max-width:620px}
.d4 .sn-hold-row{display:flex;align-items:center;gap:22px;flex-wrap:wrap;margin-top:22px}
.d4 .sn-hold-days{font-size:14px}.d4 .sn-hold-days b{font-size:22px;margin-right:2px}
.d4 .sn-hold-sp{font-size:12px;letter-spacing:.06em;opacity:.8}
"""
(OUT / 'styles.css').write_text((OUT / 'styles.css').read_text() + CSS)
print(f'D4: {n_sp} partner cards, {n_bb} billboards; built', len(PAGES), 'pages in', OUT.name)
