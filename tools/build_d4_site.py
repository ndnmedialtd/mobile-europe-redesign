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
VER = 'd4a40'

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
t = t.replace(old_logo, '<a class="mh-logo mh-built" href="the-briefing.html" aria-label="The Briefing from Mobile Europe"><span class="mh-sq" aria-hidden="true"><b>MOBILE</b><b>EUROPE</b></span><img class="mh-word" src="../brand/the-briefing-wordmark.png" alt="The Briefing" width="1290" height="136"></a>')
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

# ---------- homepage Briefing panel to the rough (15 Dec 2026) ----------
# header: THE BRIEFING | <TOPIC> | SPEAKING NEXT; cards: days top right, photo with NEW, two-line name, role and org,
# event lozenge in the topic colour at the bottom (grows upwards for a two-line title); whole card links to the event
t = hp.read_text()
t = t.replace('<h2>Speaking next</h2>', '<h2 class="mh-sub"><span>Speaking next</span></h2>', 1)
assert '<h2 class="mh-sub">' in t
t, k = re.subn(r"SP\.map\(\(\[e, n, r, o, img, bio, tag\]\) => \{.*?\}\)\.join\(''\);", r"""SP.map(([e, n, r, o, img, bio, tag]) => { const ev = EV[e];
    const d = Math.max(0, Math.floor((new Date(ev.date + 'T09:30:00Z') - new Date()) / 864e5));  // whole days, same as the event countdown
    const sp = n.indexOf(' '), first = sp > 0 ? n.slice(0, sp) : n, rest = sp > 0 ? n.slice(sp + 1) : '';
    return `
    <a class="sn sn2 ${ev.cls}" href="${ev.href}">
      <div class="sn-lead"><img src="${U + img}" alt="" loading="lazy">${isNew(n) ? '<span class="sn-new">New</span>' : ''}<span class="sn2-days">${d === 0 ? 'Speaking today' : `Speaking in <b class="sn2-d" data-d="${d}">${d}</b> ${d === 1 ? 'day' : 'days'}`}</span></div>
      <div class="sn2-body">
        <h3 class="sn2-name"><span>${first}</span> <span>${rest}</span></h3>
        <p class="sn2-role">${r}, <b>${o}</b></p>
        <div class="sn2-loz"><p class="sn2-evt">${ev.title}</p><small class="sn2-when">${ev.name} • ${ev.when.replace(/ · /g, ' • ')}</small></div>
      </div>
    </a>`; }).join('');
  // days to go: worked out from the event date on every visit; the digits roll into place when the card comes into view
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
    const run = el => window.meOdoRoll(el, +el.dataset.d, 1, .1);
    const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { io.unobserve(x.target); run(x.target); } }), { threshold: .6 });
    document.querySelectorAll('#sn-grid .sn2-d').forEach(el => io.observe(el));
  }""", t, count=1, flags=re.S)
assert k == 1
hp.write_text(t)

# ---------- 4 Feb Briefing page: no "Read before the Briefing" box under the agenda ----------
bd = OUT / 'briefing-defence.html'
t = bd.read_text()
t, k = re.subn(r'\s*<div class="ev-after">.*?</a></div>', '', t, count=1, flags=re.S)
assert k == 1 and 'Read before the Briefing' not in t
bd.write_text(t)

# ---------- articles: the mockup note links to the Pulsant interview it refers to ----------
ap = OUT / 'article.html'
t = ap.read_text()
old = "text goes here, laid out like the Pulsant interview.</p>"
assert old in t
t = t.replace(old, 'text goes here, laid out like the <a href="article.html?s=pulsant">Pulsant interview</a>.</p>')
ap.write_text(t)

# ---------- the small red Mobile Europe square replaces every "ME" mark (Independent Research and elsewhere) ----------
SQ_ = '<span class="mh-sq" aria-hidden="true"><b>MOBILE</b><b>EUROPE</b></span>'
for name, old, new in [
    ('index.html', '<div class="res-word"><i>ME</i>Independent Research</div>', '<div class="res-word">' + SQ_ + 'Independent Research</div>'),
    ('white-papers.html', '<a class="nc-res" href="research.html"><i>ME</i>', '<a class="nc-res" href="research.html">' + SQ_),
    ('editorial-board.html', '<img src="../brand/me-mark.png" alt="ME" width="400" height="400">', SQ_.replace('aria-hidden="true"', 'role="img" aria-label="Mobile Europe"')),
]:
    f = OUT / name
    s = f.read_text()
    assert old in s, name
    f.write_text(s.replace(old, new))
for f in OUT.glob('*.html'):
    assert '<i>ME</i>' not in f.read_text() and 'me-mark.png' not in f.read_text(), f.name

# ---------- article pages: no page transition from the homepage (17 Dec 2026) ----------
ar = OUT / 'article.html'
t = ar.read_text()
t = t.replace('@view-transition{navigation:auto}', '', 1)
assert '@view-transition' not in t
ar.write_text(t)

# ---------- The Briefing page: circle arrow at the right of the main Briefing's white sponsor bar, like the rows below (17 Dec 2026) ----------
tb = OUT / 'the-briefing.html'
t = tb.read_text()
t, k = re.subn(r'(<div class="sp">Sponsored by <img [^>]*>)(</div>)', r'\1<span class="go" aria-hidden="true">→</span>\2', t, count=1)
assert k == 1
tb.write_text(t)

# ---------- homepage: the Downloads section is headed Whitepapers (17 Dec 2026) ----------
t = hp.read_text()
t = t.replace('<div class="sh"><h2>Downloads</h2><a href="white-papers.html">All downloads</a></div>', f'<div class="sh"><h2>Whitepapers</h2><a href="{WP_LINK}">All whitepapers</a></div>', 1)
assert '<h2>Downloads</h2>' not in t
hp.write_text(t)

# ---------- mockup bar: D4 in the version switch ----------
js = JS.read_text()
js = js.replace('<option value="me-redesign-d3">D3</option></select>', '<option value="me-redesign-d3">D3</option><option value="me-redesign-d4">D4</option></select>', 1)
js = js.replace('(?:-d2[a-g]|-d3)?', '(?:-d2[a-g]|-d3|-d4)?', 1)
js = js.replace("/(d2[defg]|d3)$/", "/(d2[defg]|d3|d4)$/", 1)
# odometer helper for rolling numbers (countdown and homepage day counts)
ODO = """
// Rolling numbers: each digit is a strip 0-9 (three times over) that slides up and stops on its digit, like an odometer
window.meOdoRoll = function (el, v, pad, delay) {
  const s = String(v).padStart(pad || 1, '0');
  el.classList.add('odo'); el.setAttribute('aria-label', s);
  el.innerHTML = [...s].map(() => '<span class="odo-d" aria-hidden="true"><span class="odo-s">' + Array.from({ length: 30 }, (_, i) => '<span>' + (i % 10) + '</span>').join('') + '</span></span>').join('');
  const strips = el.querySelectorAll('.odo-s'); el.offsetHeight;
  strips.forEach((st, i) => { st.style.transitionDelay = ((delay || 0) + i * .08) + 's'; st.style.transform = 'translateY(-' + (20 + +s[i]) + 'em)'; });
};
"""
js = ODO + js
# countdown (Days / Hrs / Min): each number counts quickly down into place the first time the countdown comes into view
old_tick = """    document.querySelectorAll('[data-cd]').forEach(el => {
      el.innerHTML = [[d, 'Days'], [h, 'Hrs'], [m, 'Min']].map(([v, l]) => `<div><b>${String(v).padStart(2, '0')}</b><small>${l}</small></div>`).join('');
    });
  }
  tick(); setInterval(tick, 30000);"""
assert old_tick in js
js = js.replace(old_tick, """    document.querySelectorAll('[data-cd]').forEach(el => {
      if (el.dataset.rolling) return;
      el.innerHTML = [[d, 'Days'], [h, 'Hrs'], [m, 'Min']].map(([v, l]) => `<div><b data-v="${v}">${String(v).padStart(2, '0')}</b><small>${l}</small></div>`).join('');
    });
  }
  tick(); setInterval(tick, 30000);
  // roll into place on view: each digit spins up like an odometer and lands on the real number
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(x => { if (!x.isIntersecting) return; io.unobserve(x.target); const el = x.target; el.dataset.rolling = 1;
      el.querySelectorAll('b').forEach((b, i) => window.meOdoRoll(b, +b.dataset.v, 2, i * .15));
      setTimeout(() => { delete el.dataset.rolling; tick(); }, 2200); }), { threshold: .5 });
    document.querySelectorAll('[data-cd]').forEach(el => io.observe(el));
  }""")
js = js.replace('aria-label="Mobile Europe home" tabindex="-1">ME</a>', 'aria-label="Mobile Europe home" tabindex="-1"><span class="mh-sq" aria-hidden="true"><b>MOBILE</b><b>EUROPE</b></span></a>', 1)
assert 'tabindex="-1">ME</a>' not in js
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
.d4 .cv-minds-hd .kicker{font-weight:700}
/* Briefing heading a bit smaller (15 Dec) */
.d4 .mh-logo.mh-built .mh-sq{width:36px;height:36px;font-size:8.1px;padding:0 0 3px 4px}
.d4 .mh-logo img.mh-word{display:block;width:auto;height:26px}
@media (max-width:760px){.d4 .mh-logo.mh-built .mh-sq{width:28px;height:28px;font-size:6.3px;padding:0 0 3px 3px}.d4 .mh-logo img.mh-word{height:19px}}
/* speakers still to be confirmed: no empty circle, just the line of text */
.d4 .spk2.tbc .ph{display:none}
.d4 [data-cd] b{font-variant-numeric:tabular-nums}
/* rolling numbers (odometer) */
.d4 .odo{display:inline-flex;vertical-align:top;line-height:1}
.d4 .odo-d{display:inline-block;height:1em;overflow:hidden;line-height:1}
.d4 .odo-s{display:flex;flex-direction:column;transform:translateY(0);transition:transform 1.5s cubic-bezier(.15,.75,.25,1)}
.d4 .odo-s span{display:block;height:1em;line-height:1;text-align:center}
.d4 .count b.odo{display:flex;justify-content:center}
/* Trending today: square box, top edge touching the black line under the nav */
.d4.cv2 .cv-also{top:0;border-radius:0}
.d4.cv2 .cv-also{padding-bottom:48px;-webkit-mask-image:linear-gradient(#000 calc(100% - 90px),transparent);mask-image:linear-gradient(#000 calc(100% - 90px),transparent)}
/* article mockup note: link to the Pulsant interview */
.d4 .ac-note a{color:var(--me);text-decoration:underline;text-underline-offset:2px}
/* the red square wherever "ME" used to be */
.d4 .res-word .mh-sq{width:30px;height:30px;font-size:6.8px;padding:0 0 3px 3px;letter-spacing:0}
.d4 .nc-band .nc-res .mh-sq{width:30px;height:30px;font-size:6.8px;padding:0 0 3px 3px}
.d4 .eb-lockup .mh-sq{width:64px;height:64px;font-size:14.5px;padding:0 0 6px 6px;letter-spacing:0}
.d4 .nav .nav-me{background:none}
.d4 .nav .nav-me .mh-sq{width:30px;height:30px;font-size:6.8px;padding:0 0 3px 3px}
/* Independent Research page: serif intro like The Briefing page; no red text anywhere on the page */
.d4[data-page="res"] .r-introrow p{font:400 22px/1.45 var(--slab);max-width:820px}
@media (max-width:760px){.d4[data-page="res"] .r-introrow p{font-size:19px}}
.d4[data-page="res"] .r-introrow p em{color:inherit;font-style:normal;font-weight:700}
.d4[data-page="res"] :is(.rl-card .kick,.res-item .cta,.an a,.an a:hover){color:var(--ink)!important}
.d4[data-page="res"] .an a:hover{text-decoration:underline}
/* Homepage Briefing panel (rough of 15 Dec): topic colour --tc, text on it --tc-ink (black for light topic shades) */
.d4 .mh-row{align-items:center}
.d4 .mh-row h2.mh-sub{display:flex;align-items:center;gap:0;padding-left:0;border-left:0;font:700 22px/1 var(--body);letter-spacing:.06em;text-transform:uppercase}
.d4 .mh-sub > span{padding:0 16px;border-left:1.5px solid var(--ink)}
.d4 .mh-sub > span:empty{display:none}
.d4 .sn.sn2{--tc:var(--brief-pink);--tc-ink:#fff;position:relative;display:grid;grid-template-columns:168px 1fr;gap:26px;padding:34px 26px 26px 30px;min-height:0;border-radius:16px 0 16px 16px;color:#fff;text-decoration:none;background:linear-gradient(90deg,var(--tc) 0,var(--brief-navy) 34%) !important}
.d4 .sn.sn2.t-security{--tc:#919aa2}
.d4 .sn2-days{position:absolute;top:14px;right:22px;font:700 12px/1 var(--body);letter-spacing:.1em;text-transform:uppercase}
.d4 .sn2-topic{padding-right:10px;margin-right:10px;border-right:1.5px solid rgba(255,255,255,.6)}
.d4 .sn2-d{font-weight:inherit;font-variant-numeric:tabular-nums}
.d4 .sn2 .sn-lead{aspect-ratio:auto;min-height:150px;align-self:stretch;border-radius:12px;overflow:hidden}
.d4 .sn2 .sn-lead img{position:absolute;inset:0}
.d4 .sn2 .sn-new{top:auto;bottom:0;left:0;border-radius:0 8px 0 0;padding:7px 12px 6px;font-size:12px}
.d4 .sn2-body{display:flex;flex-direction:column;min-width:0}
.d4 .sn2-tag{font:700 11px/1 var(--body);letter-spacing:.12em;text-transform:uppercase;color:var(--tc);margin-bottom:6px}
.d4 .sn2-name{font:700 33px/1.05 var(--body);letter-spacing:-.01em}
.d4 .sn2-name span{display:block}
.d4 .sn2-role{font:500 17px/1.3 var(--body);color:#e3e1f4;margin:10px 0 18px}
.d4 .sn2-loz{margin-top:auto;background:var(--tc);color:var(--tc-ink);border-radius:10px 0 10px 10px;padding:11px 16px 10px}
.d4 .sn2-evt{font:700 17px/1.2 var(--body)}
.d4 .sn2-when{display:block;margin-top:5px;font:700 11.5px/1.2 var(--body);letter-spacing:.06em;text-transform:uppercase}
.d4 .sn2:hover .sn2-name span:last-child,.d4 .sn2:hover .sn2-name span:first-child{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
/* card lifts slightly on rollover */
.d4 .sn.sn2{transition:transform .2s ease,box-shadow .2s ease}
.d4 .sn-grid{padding:8px 0 22px;margin-top:12px;margin-bottom:-22px}
.d4 .sn.sn2:hover,.d4 .sn.sn2:focus-visible{transform:translateY(-5px);box-shadow:0 12px 26px rgba(14,17,64,.28)}
@media (prefers-reduced-motion:reduce){.d4 .sn.sn2{transition:none}.d4 .sn.sn2:hover{transform:none}}
/* 17 Dec: homepage hero shows only "This just in" (no section tag, no date); articles show only the red section label (no category trail);
   section filter tags (News, Insights...) have no red button for the selected one - bold white with an underline instead */
.d4[data-page="home"] .cv-head .cv-meta em,.d4[data-page="home"] .cv-head .cv-date{display:none!important}
.d4 .ac-head .cv-meta .ac-trail{display:none!important}
.d4 .cats a.on,.d4 .cats a.on:hover{background:none!important;color:#fff!important;font-weight:700;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:6px}
/* 17 Dec: no underlines on rollover anywhere - headlines and links go red instead (user may revert).
   The selected filter tag keeps its underline (it marks the current page, not a hover). Briefing cards just lift. */
.d4 :is(a,button,.cv-slide,.bm-art,.rl-card,.txt,.sn2):hover,.d4 :is(a,button,.cv-slide,.bm-art,.rl-card,.txt,.sn2):hover *{text-decoration:none!important}
.d4 .cats a.on{text-decoration:underline!important}
.d4 .bm-art:hover .bm-txt,.d4[data-page="res"] .an a:hover,.d4 .art .crumb a:hover,.d4 .tri-login:hover{color:var(--me)!important}
/* 17 Dec: article tag row drops its first tag - it is the section (News, Insights...) already shown in red above the headline */
.d4 .art-tags a:first-child{display:none}
/* 17 Dec: red rollover on the remaining headlines on light backgrounds; lighter red on the black video hero */
.d4 :is(.res-item:hover h3,.side-rep:hover b,a.ev:hover h3,.ev-card:hover h3,.bm-ev h3 a:hover,.btn-blue :is(.hx-lead,.lead-big) .txt:hover :is(h2,h3)){color:var(--ink)!important}
/* 17 Dec: thin black arrow slides in after the last word of a headline on rollover - homepage hero and every headline on a light background */
.d4 .cv-slide .cv-head b span::after,.d4 :is(.card h3,.rows a h3,.vid-card h3,.wp-card h3,.res-item h3,.ev-card h3,a.ev h3,.top-story h2,.lead-main h1,.hx-lead h3,.side-rep b,.lead-big h2,.is-lead b,.is-more b,.latest-box a b,.rec b,.read b,.q-item > span > b,.evx-card h3,.rl-card h1,.wp3 a h3)::after{content:"";display:inline-block;width:.8em;height:.5em;margin:0 -1.05em 0 .25em;vertical-align:.06em;opacity:0;transform:translateX(-.35em);
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 26 16' fill='none' stroke='%23141414' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M1 8h23M17 1l7 7-7 7'/%3E%3C/svg%3E") left center/contain no-repeat;
  transition:opacity .2s ease,transform .2s ease}
.d4 .cv-slide:is(:hover,:focus-visible) .cv-head b span::after,.d4 :is(.card,.rows a,.vid-card,.wp-card,.res-item,.ev-card,a.ev,.top-story,.lead-main,.hx-lead,.side-rep,.lead-big,.is-lead,.is-more,.latest-box a,.rec,.read,.q-item,.evx-card,.rl-card,.wp3 a):is(:hover,:focus-visible) :is(.card h3,.rows a h3,.vid-card h3,.wp-card h3,.res-item h3,.ev-card h3,a.ev h3,.top-story h2,.lead-main h1,.hx-lead h3,.side-rep b,.lead-big h2,.is-lead b,.is-more b,.latest-box a b,.rec b,.read b,.q-item > span > b,.evx-card h3,.rl-card h1,.wp3 a h3)::after{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.d4 .cv-slide .cv-head b span::after,.d4 :is(.card h3,.rows a h3,.vid-card h3,.wp-card h3,.res-item h3,.ev-card h3,a.ev h3,.top-story h2,.lead-main h1,.hx-lead h3,.side-rep b,.lead-big h2,.is-lead b,.is-more b,.latest-box a b,.rec b,.read b,.q-item > span > b,.evx-card h3,.rl-card h1,.wp3 a h3)::after{transition:none}}
/* 17 Dec: The Briefing page - circle arrow in the main Briefing's white sponsor bar, same as the rows below; fills black on rollover */
.d4 .bl-next .sp .go{margin-left:auto;width:44px;height:44px;border-radius:50%;border:1.5px solid #dcdcd8;display:grid;place-items:center;font:400 18px/1 var(--body);letter-spacing:0;color:var(--ink);transition:background .2s,color .2s,border-color .2s}
.d4 .bl-next:is(:hover,:focus-visible) .sp .go{background:var(--ink);border-color:var(--ink);color:#fff}
@media (max-width:760px){.d4 .bl-next .sp .go{display:none}}
/* 17 Dec: headlines stay black on rollover site-wide (no red) - the arrow and the image zoom are the change */
.d4 .cv-slide:hover .cv-head b,.d4 .cv-slide:hover .cv-head b span,.d4 :is(.card h3,.rows a h3,.vid-card h3,.wp-card h3,.res-item h3,.ev-card h3,a.ev h3,.top-story h2,.lead-main h1,.hx-lead h3,.side-rep b,.lead-big h2,.is-lead b,.is-more b,.latest-box a b,.rec b,.read b,.q-item > span > b,.evx-card h3,.rl-card h1,.wp3 a h3){color:var(--ink)!important}
/* 17 Dec: site-wide - every linked headline on a light background stays black and gets the arrow; not the dark Briefing cards */
.d4 a:not(.sn,.nb-card,.bl-next,.xsell) h3{color:var(--ink)!important}
.d4 a:not(.sn,.nb-card,.bl-next,.xsell) h3::after{content:"";display:inline-block;width:.8em;height:.5em;margin:0 -1.05em 0 .25em;vertical-align:.06em;opacity:0;transform:translateX(-.35em);
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 26 16' fill='none' stroke='%23141414' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M1 8h23M17 1l7 7-7 7'/%3E%3C/svg%3E") left center/contain no-repeat;
  transition:opacity .2s ease,transform .2s ease}
.d4 a:not(.sn,.nb-card,.bl-next,.xsell):is(:hover,:focus-visible) h3::after{opacity:1;transform:none}
/* 17 Dec: homepage hero - the arrow sits inside the white headline box (takes its own space, no overhang) */
.d4 .cv-slide .cv-head b span::after{margin-right:0}
/* 17 Dec: Research page latest report - cover sits straight, grows slightly on rollover */
.d4 .rl-card .cover{transform:none!important;transition:transform .25s ease,box-shadow .25s ease}
.d4 .rl-card:is(:hover,:focus-visible) .cover{transform:scale(1.04)!important;box-shadow:0 2px 4px rgba(0,0,0,.08),0 14px 32px rgba(0,0,0,.14)}
@media (prefers-reduced-motion:reduce){.d4 .rl-card .cover{transition:none}}
/* 17 Dec: Briefing blue header with only the intro line (Previous Briefings etc.) - less blue under the text */
.d4 .bl-top:not(:has(.bl-next)){padding-bottom:24px}
/* Briefing card v2 (17 Dec): days label on the photo, rule + event title + grey caps line, no lozenge */
.d4 .sn.sn2{grid-template-columns:165px 1fr;gap:26px;padding:22px 28px 22px 22px;border-radius:14px 0 14px 14px;background:linear-gradient(90deg,var(--tc) 0,var(--tc) 110px,var(--brief-navy) 260px) !important}
.d4 .sn2 .sn-lead{min-height:190px;border-radius:10px}
.d4 .sn2 .sn-new{top:0;bottom:auto;left:0;border-radius:0;padding:6px 10px 5px;font-size:11px;letter-spacing:.1em}
.d4 .sn2-days{position:absolute;top:auto;right:auto;left:0;bottom:0;z-index:2;background:var(--tc);color:var(--tc-ink);padding:6px 10px 5px;font:700 11.5px/1 var(--body);letter-spacing:.02em;text-transform:none}
.d4 .sn2-d{font-size:17px;vertical-align:-1px;margin:0 2px}
.d4 .sn2-days .odo{vertical-align:-3px}
.d4 .sn2-name{font-size:26px;line-height:1.08}
.d4 .sn2-role{font-weight:400;font-size:14.5px;color:#e3e1f4;margin:9px 0 16px}
.d4 .sn2-role b{font-weight:700}
.d4 .sn2-loz{background:none;color:#fff;border-radius:0;padding:13px 0 0;border-top:1px solid rgba(255,255,255,.35)}
.d4 .sn2-evt{font-size:16px;line-height:1.25}
.d4 .sn2-when{margin-top:7px;font-size:10.5px;color:var(--tc);letter-spacing:.07em}
@media (max-width:700px){
  .d4 .sn.sn2{grid-template-columns:110px 1fr;gap:14px;padding:14px;background:linear-gradient(90deg,var(--tc) 0,var(--brief-navy) 45%) !important}
  .d4 .sn2 .sn-lead{min-height:140px}
  .d4 .sn2 .sn-new{font-size:10px;padding:5px 8px 4px}
  .d4 .sn2-days{font-size:9.5px;padding:5px 6px 4px;white-space:nowrap;letter-spacing:0}
  .d4 .sn2-d{font-size:13px;margin:0 1px}
  .d4 .sn2-name{font-size:22px}
  .d4 .sn2-evt{font-size:15px}
  .d4 .sn2-when{font-size:10.5px}
}
@media (max-width:760px){
  .d4 .mh-row h2.mh-sub{font-size:15px;flex-basis:100%}
  .d4 .mh-sub > span:first-child{padding-left:0;border-left:0}
  .d4 .mh-sub > span{white-space:nowrap;padding:0 12px}
  .d4 .mh-sub > span:first-child{padding-left:0}
  .d4 .mh-name{white-space:nowrap;font-size:24px}
  .d4 .sn.sn2{grid-template-columns:110px 1fr;gap:14px;padding:14px}
  .d4 .sn2-name{font-size:22px}
  .d4 .sn2-role{font-size:14px;margin:6px 0 12px}
  .d4 .sn2-evt{font-size:15px}
  .d4 .sn2 .sn-new{font-size:10px;padding:5px 8px 4px}
}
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
