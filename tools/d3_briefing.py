"""D3 Briefing pages.

- Upcoming Briefings: cards with a big date panel (day, full month, year), "THE BRIEFING | TOPIC",
  big title, bigger sponsor logos; square top-right corner, others rounded; whole card clickable,
  lifts a little on rollover. Filters work.
- Main (pink) next-Briefing card: same corner shape, no buttons, whole card is the link.
- New page briefing-previous.html: the past Briefings from the live site
  (https://www.mobileeurope.co.uk/thebriefing/previous-briefings/), same card style.
"""
import html
import re

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
          'September', 'October', 'November', 'December']
U = 'https://www.mobileeurope.co.uk/wp-content/uploads/'
REDHAT = U + '2024/05/Logo-Red_Hat-A-Standard-RGB-horizontal-png.png'
OPENWAVE = U + '2025/06/Openwave-Logo_Colour.svg'
WINDRIVER = U + '2026/02/Wind_River_logo_wndrvr-2.png'
CELFOCUS = U + '2025/11/celfocus-logo.png'
ANRITSU = U + '2025/06/anritsu-logo.jpg'
B = 'https://www.mobileeurope.co.uk/thebriefing/'

# (year, month, day, topic, title, link, sponsor label, logos) — as listed on the live site, newest first
PREVIOUS = [
    (2026, 12, 10, 'Live event', 'Telecoms in Focus', 'https://www.mobileeurope.co.uk/thebriefing/telecoms-in-focus/', '', []),
    (2026, 11, 24, 'AI', 'AI in Network Optimisation: Finding Forgotten Revenue', 'briefing-event.html', 'Exclusive sponsor', [ANRITSU]),
    (2026, 11, 12, 'Cloud', 'Can a cloud- and AI-native operator exist?', B + 'can-a-cloud-and-ai-native-operator-exist/', 'Sponsored by', [REDHAT, U + '2026/10/Tallence-logo-1.png']),
    (2026, 10, 27, '5G', 'Does 5G Standalone stand up – is the support role of digital twins key?', B + 'does-standalone-stand-up/', 'Exclusive sponsor', [ANRITSU]),
    (2026, 10, 1, 'Security & Cloud', 'Digital sovereignty in telecoms', B + 'digital-sovereignty-in-telecoms/', 'Sponsors', [REDHAT, U + '2026/08/Intersec_Logo_Couleur_RGB-cropped-1024x242.png']),
    (2026, 9, 24, 'Security', 'How telcos can close the cybersecurity gap for small businesses', B + 'how-telcos-can-close-the-cybersecurity-gap-for-small-businesses/', 'Exclusive sponsor', [U + '2026/09/light-mode_logo_RGB-1024x336.png']),
    (2026, 7, 9, 'Telco to Techco', 'Separating telco AI milestones from moonshots', B + 'separating-telco-ai-milestones-from-moonshots/', 'Sponsors', [OPENWAVE, REDHAT]),
    (2026, 7, 2, 'Telco to Techco', 'How has the techco destination changed?', B + 'how-has-the-techo-destination-changed/', 'Sponsors', [WINDRIVER, REDHAT]),
    (2026, 6, 4, '5G', 'Transforming enterprises with Private 5G', B + 'transforming-enterprises-with-private-5g/', 'Sponsors', [OPENWAVE, REDHAT]),
    (2026, 5, 28, '5G', 'Adventures in 5G Standalone', B + 'adventures-in-5g-standalone/', 'Sponsors', [WINDRIVER, REDHAT]),
    (2026, 4, 30, 'Cloud', 'What telcos need to achieve with cloud', B + 'what-telcos-need-to-achieve-with-cloud/', 'Sponsors', [REDHAT, U + '2026/04/Logo-Software-Mind.png']),
    (2026, 4, 23, 'Cloud', 'Overcoming cloudification challenges', B + 'overcoming-cloudification-challenges/', 'Sponsors', [WINDRIVER, REDHAT]),
    (2026, 2, 5, 'AI', 'AI, efficiency and profit', B + 'ai-efficiency-and-profit', 'Sponsors', [CELFOCUS, REDHAT]),
    (2026, 1, 29, 'AI', 'Becoming an AI-native telco', 'https://www.mobileeurope.co.uk/becoming-an-ai-native-telco/', 'Sponsors', [CELFOCUS, REDHAT]),
    (2025, 11, 27, 'Automation', 'From autonomous networks to autonomous ops', B + 'from-autonomous-networks-to-autonomous-ops/', 'Sponsors', [OPENWAVE, REDHAT]),
    (2025, 10, 23, 'Automation', 'Achieving end-to-end automation', B + 'achieving-end-to-end-automation/', 'Sponsors', [OPENWAVE, REDHAT]),
]

FILTERS = ['All', 'Automation', 'AI', 'Security', 'Cloud', '5G', 'Telco to Techco']


def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')


def card(*, href, topic, title, day=None, month, year, logos=(), sp_label='Sponsored by', date=None, tif=False, ext=False, past=False):
    topics = ' '.join(slug(x) for x in re.split(r'\s*&\s*', topic)) if not tif else 'live-event'
    attrs = f' data-topic="{topics}"' + (f' data-date="{date}"' if date else '')
    attrs += ' target="_blank" rel="noopener"' if ext else ''
    d = (f'<b>{day}</b>' if day else '') + f'<em>{MONTHS[month - 1]}</em><i>{year}</i>'
    kick = '<strong>Live event</strong>' if tif else f'<strong>The Briefing</strong><span class="bx-sep">|</span><span class="bx-tp">{html.escape(topic)}</span>'
    sp = ''
    if logos:
        imgs = ''.join(f'<img src="{l}" alt="" loading="lazy">' for l in logos)
        sp = f'<span class="bx-s"><small>{sp_label}</small><span class="bx-logos">{imgs}</span></span>'
    tc = '' if tif else ' t-' + topics.split()[0]
    return (f'<a class="bx{tc}{" tif" if tif else ""}{" past" if past else ""}" href="{href}"{attrs}>'
            f'<span class="bx-d">{d}</span>'
            f'<span class="bx-b"><span class="bx-k">{kick}<span class="bx-days"></span></span>'
            f'<span class="bx-t">{html.escape(title)}</span>{sp}</span>'
            f'<span class="go" aria-hidden="true">→</span></a>')


FILTER_JS = """<script>
// D3 Briefing: topic filters + "in N days" on upcoming cards
(function () {
  const today = new Date(); today.setHours(0, 0, 0, 0);
  document.querySelectorAll('.bx[data-date]').forEach(c => {
    const [y, m, d] = c.dataset.date.split('-').map(Number);
    const n = Math.round((new Date(y, m - 1, d) - today) / 86400000);
    if (n >= 0) c.querySelector('.bx-days').textContent = n === 0 ? 'Today' : n === 1 ? 'Tomorrow' : 'In ' + n + ' days';
  });
  const bar = document.querySelector('.bx-filters'); if (!bar) return;
  bar.addEventListener('click', e => {
    const a = e.target.closest('a'); if (!a) return;
    bar.querySelectorAll('a').forEach(x => x.classList.toggle('on', x === a));
    const f = a.dataset.f, list = document.querySelectorAll('.bx-list .bx');
    let shown = 0;
    list.forEach(c => { const ok = !f || c.dataset.topic.split(' ').includes(f); c.hidden = !ok; if (ok) shown++; });
    const none = document.querySelector('.bx-none'); if (none) none.hidden = shown > 0;
  });
})();
</script>"""


def filters_html():
    out = []
    for f in FILTERS:
        out.append('<a class="on">All</a>' if f == 'All' else f'<a data-f="{slug(f)}">{f}</a>')
    return '<div class="filters bx-filters">' + ''.join(out) + '</div>'


def apply(root, out):
    p = out / 'the-briefing.html'
    t = p.read_text()

    # --- main pink card: whole card is the link, no buttons ---
    old_open = '<div class="bl-next">'
    assert old_open in t
    i = t.index(old_open)
    j = t.index('</section>', i)
    block = t[i:j]
    block = block.replace(old_open, '<a class="bl-next" href="briefing-event.html">', 1)
    block = re.sub(r'<h1><a href="[^"]*">(.*?)</a></h1>', r'<h1>\1</h1>', block)
    block = re.sub(r'\s*<a class="btn white"[^>]*>.*?</a>\s*<a class="btn ghost"[^>]*>.*?</a>', '', block, flags=re.S)
    assert 'btn white' not in block
    # last closing div of the card becomes </a>
    k = block.rstrip().rfind('</div>')
    k = block[:k].rfind('</div>')  # the card's own closing tag is the second-last (last closes .wrap)
    block = block[:k] + '</a>' + block[k + 6:]
    t = t[:i] + block + t[j:]

    # --- upcoming list: rebuild cards from the existing ones ---
    m = re.search(r'<div class="filters">.*?</div>\s*<div class="lozenges">(.*?)</div>\s*(?=<div class="bl-strip">)', t, re.S)
    assert m
    cards = []
    for a in re.finditer(r'<a data-date="(\d+)-(\d+)-(\d+)" class="loz( tif)?" href="([^"]*)">(.*?)</a>', m.group(1), re.S):
        y, mo, d, tif, href, inner = a.groups()
        if f'{y}-{mo}-{d}' in ('2027-02-04', '2026-12-10'):
            continue  # 4 Feb is the main next-Briefing card; Telecoms in Focus (10 Dec) has happened
        topic = html.unescape(re.search(r'class="topic">(.*?)</span>', inner).group(1))
        title = html.unescape(re.search(r'class="tt">(.*?)</span>', inner).group(1))
        logos = re.findall(r'<img src="([^"]+)"', inner)
        cards.append(card(href=href, topic=topic, title=title, day=int(d), month=int(mo), year=y,
                          logos=logos, date=f'{y}-{mo}-{d}', tif=bool(tif)))
    assert len(cards) == 4, len(cards)
    t = t[:m.start()] + filters_html() + '\n  <div class="bx-list">\n    ' + '\n    '.join(cards) + \
        '\n  </div>\n  <p class="bx-none" hidden>No upcoming Briefings on this topic yet. <a href="briefing-previous.html">See previous Briefings</a></p>\n\n  ' + t[m.end():]
    t = t.replace('<a href="#">Previous briefings</a>', '<a href="briefing-previous.html">Previous briefings</a>')
    t = t.replace('</body>', FILTER_JS + '\n</body>')
    p.write_text(t)

    # --- previous briefings page, made from the upcoming page ---
    prev = t
    prev = prev.replace('<a class="on" href="the-briefing.html">Upcoming Briefings</a><a href="briefing-previous.html">Previous briefings</a>',
                        '<a href="the-briefing.html">Upcoming Briefings</a><a class="on" href="briefing-previous.html" aria-current="page">Previous briefings</a>')
    prev = re.sub(r'<title>[^<]*</title>', '<title>Previous Briefings – Mobile Europe D2G mockup</title>', prev)
    s0 = prev.index('<section class="bl-top">')
    s1 = prev.index('<div id="site-footer"></div>')
    past = [card(href=h, topic=tp, title=ti, day=dd, month=mo, year=y, logos=lg, sp_label=sl, ext=h.startswith('http'),
                 past=True, tif=(tp == 'Live event'))
            for (y, mo, dd, tp, ti, h, sl, lg) in PREVIOUS]
    body = f'''<section class="bl-top">
  <div class="wrap">
    <div class="bl-introrow"><p class="bl-intro">Missed one? Every Briefing is available to watch on demand. Pick a topic, sign up free and catch up with the panel.</p><a class="btn pink" href="#" data-login>Event alerts</a></div>
  </div>
</section>

<main class="wrap">
  <div class="sh brief"><h2>Previous Briefings</h2><a href="the-briefing.html">Upcoming Briefings</a></div>
  {filters_html()}
  <div class="bx-list two">
    {chr(10).join('    ' + c for c in past).strip()}
  </div>
  <p class="bx-none" hidden>No previous Briefings on this topic.</p>

  <div class="bl-strip">
    <div><b>Never miss a Briefing</b><span>Get an email when registration opens for new Briefings.</span></div>
    <form onsubmit="return false"><input type="email" placeholder="Work email" aria-label="Work email"><button class="btn pink" type="button" data-login>Get event alerts</button></form>
  </div>
</main>

'''
    prev = prev[:s0] + body + prev[s1:]
    (out / 'briefing-previous.html').write_text(prev)

    # nav link on the event page too
    e = out / 'briefing-event.html'
    et = e.read_text()
    et = et.replace('<a href="#">Previous briefings</a>', '<a href="briefing-previous.html">Previous briefings</a>')
    e.write_text(et)
    print('briefing: 4 upcoming cards, main card linked, previous page with', len(past))


CSS = """
/* topic colours (from the live Briefing banners; Security is the live site's blue-grey #939AA1) */
.d3 .t-ai{--tc:#d4006e;--tc2:#9d0052}
.d3 .t-security{--tc:#939aa1;--tc2:#6b727a}
.d3 .t-5g{--tc:#5a8a2a;--tc2:#3f6420}
.d3 .t-cloud{--tc:#1e8fc4;--tc2:#136a93}
.d3 .t-telco-to-techco{--tc:#d96d14;--tc2:#a24f0b}
.d3 .t-automation{--tc:#6b3fc4;--tc2:#4a2a8c}
.d3 .bl-next[class*="t-"]{background:linear-gradient(120deg,var(--tc),var(--tc2))}
.d3 .nb-card[class*="t-"] .top,.d3 .mm-next[class*="t-"]{background:linear-gradient(135deg,var(--tc),var(--tc2))}
/* event colour is for backgrounds only: text stays black/grey (user: colour text is confusing) */
.d3 .mm-next[class*="t-"] .btn{color:var(--ink)}
/* main card: countdown up in the top-right, beside the date, so no empty row under the intro */
@media (min-width:761px){
  .d3 .bl-next .in{position:relative}
  .d3 .bl-next .acts{position:absolute;right:38px;top:58px;margin:0}
  .d3 .bl-next h1{max-width:calc(100% - 230px)}
}
/* ---- D3 Briefing cards ---- */
.d3 .bl-next{display:block;color:#fff;text-decoration:none;border-radius:22px 0 22px 22px!important;transition:transform .2s,box-shadow .2s}
.d3 .bl-next:hover{transform:scale(1.012);box-shadow:0 18px 40px rgba(0,0,0,.35)}
.d3 .bl-next .acts{justify-content:flex-end;margin-top:6px}
.d3 .bl-next .sp{padding:18px 38px;gap:20px;font-size:11.5px}
.d3 .bl-next .sp img{height:46px}
.d3 .bx-list{display:grid;gap:18px;margin-top:22px}
.d3 .bx-list.two{grid-template-columns:1fr 1fr}
.d3 .bx{display:grid;grid-template-columns:180px 1fr auto;background:#fff;color:var(--ink);text-decoration:none;border:1.5px solid #dcdcd8;border-radius:24px 0 24px 24px;overflow:hidden;transition:transform .2s,box-shadow .2s,border-color .2s}
.d3 .bx[hidden]{display:none}
.d3 .bx:hover{transform:scale(1.012);box-shadow:0 12px 30px rgba(14,17,64,.16);border-color:#c9c9c4}
.d3 .bx-d{background:#d9dade;color:#3d3e45;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:20px 10px;font-family:var(--slab);line-height:1}
.d3 .bx-d b{font-size:64px;font-weight:400;letter-spacing:-.02em}
.d3 .bx-d em{font-style:normal;font-size:30px;margin-top:6px}
.d3 .bx-d i{font-style:normal;font-size:28px;margin-top:8px}
.d3 .bx.past .bx-d b{font-size:50px}
.d3 .bx.past .bx-d em{font-size:24px}
.d3 .bx.past .bx-d i{font-size:22px}
.d3 .bx-b{display:flex;flex-direction:column;justify-content:center;gap:10px;padding:24px 30px;min-width:0}
.d3 .bx-k{font:400 17px/1 var(--slab);text-transform:uppercase;letter-spacing:.02em;color:var(--ink)}
.d3 .bx-k strong{font-weight:800}
.d3 .bx-k .bx-sep{margin:0 7px;opacity:.8}
.d3 .bx-days{font:700 11px/1 var(--body);letter-spacing:.12em;color:#6b6b70;margin-left:12px}
.d3 .bx-days:empty{display:none}
.d3 .bx-t{font:800 30px/1.1 var(--body);letter-spacing:-.015em}
.d3 .bx-s{display:flex;flex-direction:column;gap:8px;margin-top:6px}
.d3 .bx-s small{font:600 11px var(--body);letter-spacing:.12em;text-transform:uppercase;color:#6b6b70}
.d3 .bx-logos{display:flex;align-items:center;gap:26px;flex-wrap:wrap}
.d3 .bx-logos img{height:40px;width:auto;max-width:180px;object-fit:contain}
.d3 .bx .go{align-self:center;margin:0 26px;width:44px;height:44px;border-radius:50%;border:1.5px solid #dcdcd8;display:grid;place-items:center;font-size:18px;transition:background .2s,color .2s,border-color .2s}
.d3 .bx:hover .go{background:var(--ink);border-color:var(--ink);color:#fff}
.d3 .bx.tif{background:var(--brief-navy);color:#fff;border-color:var(--brief-navy)}
.d3 .bx.tif .bx-d{background:#f2c200;color:#15161c}
.d3 .bx.tif .bx-k{color:#fff}
.d3 .bx.tif .bx-days{color:rgba(255,255,255,.7)}
.d3 .bx.tif .go{border-color:rgba(255,255,255,.35)}
.d3 .bx-list.two .bx{grid-template-columns:150px 1fr}
.d3 .bx-list.two .go{display:none}
.d3 .bx-list.two .bx-t{font-size:23px}
.d3 .bx-list.two .bx-b{padding:22px 24px}
.d3 .bx-list.two .bx-logos img{height:34px;max-width:150px}
.d3 .bx-none{margin-top:20px;color:var(--muted)}
.d3 .bx-none a{color:var(--ink);text-decoration:underline}
@media (max-width:1000px){.d3 .bx-list.two{grid-template-columns:1fr}}
@media (max-width:760px){
  .d3 .bx,.d3 .bx-list.two .bx{grid-template-columns:96px 1fr;border-radius:18px 0 18px 18px}
  .d3 .bx .go{display:none}
  .d3 .bx-d{padding:14px 6px}
  .d3 .bx-d b{font-size:40px}
  .d3 .bx-d em,.d3 .bx.past .bx-d em{font-size:17px}
  .d3 .bx-d i{font-size:16px}
  .d3 .bx-b,.d3 .bx-list.two .bx-b{padding:16px 16px 18px;gap:8px}
  .d3 .bx-k{font-size:13px}
  .d3 .bx-days{display:block;margin:6px 0 0}
  .d3 .bx-t,.d3 .bx-list.two .bx-t{font-size:19px}
  .d3 .bx-logos{gap:16px}
  .d3 .bx-logos img,.d3 .bx-list.two .bx-logos img{height:28px;max-width:120px}
  .d3 .bl-next{border-radius:16px 0 16px 16px!important}
  .d3 .bl-next .sp{padding:14px 24px}
  .d3 .bl-next .sp img{height:36px}
}
"""
