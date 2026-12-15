"""D3: the next Briefing is now 4 Feb 2027, 'The critical role of telcos in defence' (Security, Red Hat).

The 24 Nov 2026 AI Briefing has happened: it stays as its own page (briefing-event.html) and on the
Previous briefings page, but every 'next Briefing' teaser, the ticker, menus and the countdown move on.
Details from https://www.mobileeurope.co.uk/thebriefing/the-critical-role-of-telcos-in-defence/
"""
import re

OLD_T = 'AI in Network Optimisation: Finding Forgotten Revenue'
NEW_T = 'The critical role of telcos in defence'
LIVE = 'https://www.mobileeurope.co.uk/thebriefing/the-critical-role-of-telcos-in-defence/'
U = 'https://www.mobileeurope.co.uk/wp-content/uploads/'
REDHAT = U + '2026/07/Logo-Red_Hat-A-Standard-RGB-horizontal.svg'
IMG = U + '2025/07/thebriefing-logo-hodling-thumb.jpg'
SKIP = {'briefing-event.html', 'briefing-previous.html', 'briefing-defence.html'}

PAIRS = [
    ('Tuesday 24 November 2026 · 09:30–11:30 GMT', 'Thursday 4 February 2027 · 09:30–11:30 GMT'),
    ('<div class="when">Tuesday 24 November</div>', '<div class="when">Thursday 4 February</div>'),
    ('<span>The Briefing · Next live event</span><span>AI</span>', '<span>The Briefing · Next live event</span><span>Security</span>'),
    ('<span>Our next Briefing · Live online</span><span>AI</span>', '<span>Our next Briefing · Live online</span><span>Security</span>'),
    ('<b>24</b><small>Nov 2026</small>', '<b>4</b><small>Feb 2027</small>'),
    ('The Briefing <em>| AI</em>', 'The Briefing <em>| Security</em>'),
    ('<div class="edate">24 Nov 2026</div>', '<div class="edate">4 Feb 2027</div>'),
    ('<b>24 November 2026</b>', '<b>4 February 2027</b>'),
    (U + '2026/10/ME-BRIEFING-AI3-ADS-2-v1--600x350.jpg', IMG),
    ('Exclusive sponsor<br><img src="https://www.mobileeurope.co.uk/wp-content/uploads/2026/07/anritsu-logo.svg" alt="Anritsu">',
     'Sponsored by<br><img src="' + REDHAT + '" alt="Red Hat">'),
    # speaker cards on article pages
    ("when: 'Tue 24 Nov · 09:30 GMT', date: '2026-11-24'", "when: 'Thu 4 Feb · 09:30 GMT', date: '2027-02-04'"),
    ("href: 'briefing-event.html', cta: 'Register free'", "href: 'briefing-defence.html', cta: 'Register free'"),
    (OLD_T, NEW_T),
]

JS_PAIRS = [
    ('<em>Tue 24 Nov</em> AI in Network Optimisation: Finding Forgotten Revenue · Live online, 09:30 GMT',
     '<em>Thu 4 Feb</em> The critical role of telcos in defence · Live online, 09:30 GMT'),
    ('Next: 24 Nov · AI &amp; Revenue', 'Next: 4 Feb · Telcos in defence'),
    ('<span>AI &amp; Revenue</span><u>24 November</u>', '<span>Telcos in defence</span><u>4 February</u>'),
    ('<small>Next Briefing · Tue 24 Nov</small>', '<small>Next Briefing · Thu 4 Feb</small>'),
    ('// Countdown to next Briefing (24 Nov 2026 09:30 GMT)\n  const target = Date.UTC(2026, 10, 24, 9, 30);',
     '// Countdown to next Briefing (4 Feb 2027 09:30 GMT)\n  const target = Date.UTC(2027, 1, 4, 9, 30);'),
    ('<a class="tk-label" href="briefing-event.html">', '<a class="tk-label" href="briefing-defence.html">'),
    ("['briefing-event.html', 'brief-event', 'Briefing sign-up']", "['briefing-defence.html', 'brief-event', 'Briefing sign-up']"),
    (OLD_T, NEW_T),
]


def apply(out):
    build_event_page(out)
    n = 0
    for f in sorted(out.glob('*.html')):
        if f.name in SKIP:
            continue
        t = f.read_text()
        if OLD_T not in t:
            continue
        for a, b in PAIRS:
            t = t.replace(a, b)
        # teasers pointed at the (now past) AI event page: send them to the Briefing page
        t = t.replace('href="briefing-event.html"', 'href="briefing-defence.html"')
        t = t.replace('<a class="nb-card" href=', '<a class="nb-card t-security" href=')
        n += 1
        f.write_text(t)

    # main pink card on the Briefing page: new copy, sponsor, link to the live event page
    p = out / 'the-briefing.html'
    t = p.read_text()
    t = t.replace('<a class="bl-next" href="briefing-defence.html">', '<a class="bl-next t-security" href="briefing-defence.html">')
    t = re.sub(r'(<a class="bl-next[^"]*".*?<h1>[^<]*</h1>\s*)<p>.*?</p>',
               r'\1<p>What defence now needs from telecoms, what operators can realistically provide, and how governments, defence organisations and the industry can keep critical communications running when they matter most. With speakers from Telekom Srbija and Allot.</p>',
               t, count=1, flags=re.S)
    t = re.sub(r'<div class="sp">Exclusive sponsor <img[^>]*></div>',
               f'<div class="sp">Sponsored by <img src="{REDHAT}" alt="Red Hat"></div>', t, count=1)
    assert 'Telekom Srbija' in t and 'Sponsored by <img' in t
    p.write_text(t)

    # the AI event page itself is now a past event: no countdown
    e = out / 'briefing-event.html'
    et = e.read_text()
    et = et.replace('<div class="count" data-cd></div>', '', 1)
    e.write_text(et)

    # homepage Speakers: the 4 Feb Briefing's speakers replace the 24 Nov line-up
    h = out / 'index.html'
    ht = h.read_text()
    ht, k = re.subn(r"\['brief', 'Nektaria Efthymiou'.*?'Moderator'\]",
        "['brief', 'Djordje S. Radovic', 'Core Network and Services Director', 'Telekom Srbija', '2026/09/Djordje-S.-Radovic-1024x1024.jpg', 'Gives the operator keynote on how telcos support defence.'], "
        "['brief', 'Eva Apesteguia', 'Senior Director, Cyber Marketing', 'Allot', '2026/08/Eva-Apesteguia-150x150.jpg', 'Joins the vendor conversation on critical communications for defence.'], "
        "['brief', 'Annie Turner', 'Contributing Editor', 'Mobile Europe', '2025/12/annie-square.jpg', 'Opens the Briefing and hosts the discussion.', 'Host']",
        ht, count=1, flags=re.S)
    assert k == 1
    h.write_text(ht)

    s = out / 'shared.js'
    js = s.read_text()
    for a, b in JS_PAIRS:
        assert a in js, a[:60]
        js = js.replace(a, b)
    js = js.replace('href="briefing-event.html"><em>Thu 4 Feb', 'href="briefing-defence.html"><em>Thu 4 Feb')
    js = js.replace('<a class="np-slide cur" href="briefing-event.html">', '<a class="np-slide cur" href="briefing-defence.html">')
    js = js.replace('<a class="mm-next" href="briefing-event.html">', '<a class="mm-next t-security" href="briefing-defence.html">')
    js = js.replace("href: 'briefing-event.html', cta: 'Register free'", "href: 'briefing-defence.html', cta: 'Register free'")
    tif = '    `<a href="events.html"><em>10 Dec</em> Telecoms in Focus</a>`,\n'
    assert tif in js
    js = js.replace(tif, '')  # happened today: off the ticker
    dup = '    `<a href="the-briefing.html"><em>4 Feb</em> The Briefing: The critical role of telcos in defence</a>`,\n'
    assert dup in js
    js = js.replace(dup, '')  # already the first ticker item
    s.write_text(js)
    print('next briefing -> 4 Feb 2027 on', n, 'pages + shared.js')


# ---------------------------------------------------------------------------
# Dummy event page for the 4 Feb Briefing (green = Security), made from the 24 Nov page
def spk(img, name, role, org, small=''):
    sm = f'<small>{small}</small>' if small else ''
    pic = f'<img src="{U}{img}" alt="">' if img else '<span class="ph">?</span>'
    cls = 'spk2' if img else 'spk2 tbc'
    return f'<div class="{cls}">{pic}<div>{sm}<b>{name}</b><span>{role}</span><em>{org}</em></div></div>'


def ag(time, kind, title='', bullets=(), speakers=(), grid=False, ss=False, para=''):
    ssh = f'<span class="ss">Session sponsor <img src="{REDHAT}" alt="Red Hat"></span>' if ss else ''
    h = f'<h3>{title}</h3>' if title else ''
    ul = '<ul>' + ''.join(f'<li>{b}</li>' for b in bullets) + '</ul>' if bullets else ''
    p = f'<p>{para}</p>' if para else ''
    row = f'<div class="spk-row{" grid" if grid else ""}">' + ''.join(speakers) + '</div>' if speakers else ''
    return f'''
        <article class="ag">
          <div class="ag-time">{time} | <b>{kind}</b>{ssh}</div>
          {h}{ul}{p}
          {row}
        </article>'''


def build_event_page(out):
    t = (out / 'briefing-event.html').read_text()
    t = re.sub(r'<title>[^<]*</title>', f'<title>{NEW_T} – Mobile Europe D2G mockup</title>', t)
    t = re.sub(r'(<body[^>]*class=")', r'\1t-security ', t, count=1)
    head = f'''<header class="ev-head">
      <a class="back" href="the-briefing.html">← All Briefings</a>
      <div class="lbl">The Briefing · Security · Live online</div>
      <div class="when">Thursday 4 February 2027 · 09:30–11:30 GMT</div>
      <h1>{NEW_T}</h1>
      <div class="count" data-cd></div>
    </header>'''
    t = re.sub(r'<header class="ev-head">.*?</header>', head, t, count=1, flags=re.S)
    copy = f'''<div class="ev-copy">
      <p>Recent conflicts have shown just how important reliable communications are, and how quickly networks can become targets during a crisis.</p>
      <p>Governments and defence organisations <b>increasingly rely on commercial networks</b>, while operators face growing risks from cyberattacks, physical disruption and other threats.</p>
      <p>This Briefing looks at <b>what defence now needs from telecoms</b>, what operators can realistically provide, and how governments, defence organisations and the industry can work together to keep critical communications running when they matter most.</p>
      <div class="ev-spons"><small>Sponsored by</small><img src="{REDHAT}" alt="Red Hat"></div>
    </div>'''
    t = re.sub(r'<div class="ev-copy">.*?</div>\s*</div>', copy, t, count=1, flags=re.S)
    agenda = ''.join([
        ag('09:30', 'Opening remarks', speakers=[spk('2025/12/annie-square.jpg', 'Annie Turner', 'Contributing Editor', 'Mobile Europe')]),
        ag('09:35', 'Operator keynote', 'An operator’s point of view',
           ['Are telcos becoming part of the defence infrastructure?', 'How has the threat landscape changed?',
            'What have recent global conflicts taught operators about resilience?',
            'How are operators working with governments and defence organisations?',
            'What are the biggest challenges in preparing networks for a crisis?'],
           [spk('2026/09/Djordje-S.-Radovic-1024x1024.jpg', 'Djordje S. Radovic', 'Core Network and Services Director', 'Telekom Srbija'),
            spk('', 'Speaker to be confirmed', '', '')]),
        ag('10:05', 'Vendor in conversation', 'Supporting operators in fulfilling critical communications for defence',
           ['What are governments and defence organisations asking telecoms companies for, and how can vendors help?',
            'Where can 5G, private networks and satellite communications help?',
            'What are the biggest weaknesses in today’s networks?',
            'How can operators keep networks running when they come under attack or are badly disrupted?'],
           [spk('2026/08/Eva-Apesteguia-150x150.jpg', 'Eva Apesteguia', 'Senior Director, Cyber Marketing', 'Allot'),
            spk('', 'Speakers to be confirmed', '', '')]),
        ag('10:35', 'Panel discussion', 'Where we are today: successes, challenges and future opportunities',
           para='What do governments and defence organisations need from operators, in normal times and during a crisis? Where are the biggest gaps, what happens when a network is attacked or goes down, and how can defence organisations, operators and their vendor partners work together more effectively?',
           speakers=[spk('2026/08/Catherine-Hammond.webp', 'Catherine Hammond', 'Research Director', 'Analysys Mason', 'Moderator'),
                     spk('2026/07/Terje-Jensen-1-300x300.jpg', 'Terje Jensen', 'Global Business Security Officer', 'Telenor'),
                     spk('2026/08/Toni-Ann-Grant-300x300.jpg', 'Toni-Ann Grant', 'Principal Security Architect', 'BT'),
                     spk('2026/09/Chakshu-Arora-300x300.jpg', 'Chakshu Arora', 'Head of Service Provisioning and Activation', 'Tele2'),
                     spk('2026/08/Eva-Apesteguia-150x150.jpg', 'Eva Apesteguia', 'Senior Director, Cyber Marketing', 'Allot'),
                     spk('2025/10/Beatriz-Ortega.jpeg', 'Beatriz Ortega', 'EMEA Telco Business Development Manager', 'Red Hat')],
           grid=True, ss=True),
    ])
    agenda += '''
        <article class="ag short"><div class="ag-time">11:25 | <b>Audience Q&amp;A</b></div><p>A chance to put your questions to the speakers.</p></article>
        <article class="ag short"><div class="ag-time">11:30 | <b>Ends</b></div></article>
      '''
    t, k = re.subn(r'(<div class="ag-list">).*?(</div>\s*<div class="ev-after">)', lambda m: m.group(1) + agenda + m.group(2), t, count=1, flags=re.S)
    assert k == 1
    t = t.replace('shared with the sponsor, Anritsu,', 'shared with the sponsor, Red Hat,')
    t = t.replace('<a class="on" href="the-briefing.html">Upcoming Briefings</a>', '<a class="on" href="the-briefing.html">Upcoming Briefings</a>')
    assert 'Forgotten' not in t and 'Anritsu' not in t, [x for x in ('Forgotten', 'Anritsu') if x in t]
    (out / 'briefing-defence.html').write_text(t)


EVENT_CSS = """
/* 4 Feb Briefing page: event colour (Security #939AA1) on the top band only; text black/grey; buttons follow the Buttons switch */
.d3.t-security .ev-head{background:#939aa1;box-shadow:0 0 0 100vmax #939aa1}
.d3[data-page="brief-event"] :is(.ag-time b,.spk2 b){color:var(--ink)!important}
"""
