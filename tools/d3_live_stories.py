"""D3: put the latest live stories (saved by tools/fetch_live_stories.py) into the built pages.
Called by tools/build_d3_site.py after it copies D2G; the build never fetches from the live site."""
import html
import json
import re
from datetime import date


def apply(root, out):
    live = json.loads((root / 'tools' / 'd3_live_stories.json').read_text())
    esc = lambda x: html.escape(x, quote=False)
    full = lambda u: re.sub(r'-\d+x\d+(?=\.\w+$)', '', u)            # full-size picture for big images
    d = lambda s: date.fromisoformat(s['date'])
    dshort = lambda s: f"{d(s).day} {d(s):%b %Y}"
    dlong = lambda s: f"{d(s).day} {d(s):%B %Y}"
    dtiny = lambda s: f"{d(s).day} {d(s):%b}"
    href = lambda s: 'article.html?s=' + s['key']
    news = [s for s in live if not s['insight']]

    # homepage: the three newest stories on the cover, the next seven news stories in Trending today, then five Latest news cards
    hp = out / 'index.html'
    t = hp.read_text()
    cover, rest = live[:3], [s for s in live[3:] if not s['insight']]
    slides = re.findall(r'  <a class="cv-slide[^"]*" href="[^"]*" style="--img:url\([^)]*\)"[^>]*>\n    <span class="cv-head">.*?</span>\n  </a>\n', t, re.S)
    assert len(slides) == 3, len(slides)
    for i, (old, s) in enumerate(zip(slides, cover)):
        extra = '' if i == 0 else ' aria-hidden="true" tabindex="-1"'
        t = t.replace(old, (f'  <a class="cv-slide{" cur" if i == 0 else ""}" href="{href(s)}" style="--img:url({full(s["img"])})"{extra}>\n'
                            f'    <span class="cv-head"><span class="cv-meta"><i>This just in</i><em>{esc(s["tag"])}</em></span>'
                            f'<b><span>{esc(s["title"])}</span></b><time class="cv-date">{dshort(s)}</time></span>\n  </a>\n'), 1)
    tr = re.search(r'<div class="tr-list">\n(.*?)\n    </div></div>', t, re.S)
    t = t.replace(tr.group(1), '\n'.join(f'    <a href="{href(s)}"><time>{dtiny(s)}</time>{esc(s["title"])}</a>' for s in rest[:7]), 1)
    i0 = t.index('<h2>Latest news</h2>')
    i1 = t.index('<div class="pin-slot">', i0)
    block = t[i0:i1]
    cards = re.findall(r'        <a class="card" href="[^"]*"><div class="pic">.*?</a>\n', block, re.S)
    assert len(cards) == 5, len(cards)
    for old, s in zip(cards, rest[7:12]):
        block = block.replace(old, f'        <a class="card" href="{href(s)}"><div class="pic"><img src="{s["img"]}" alt=""><span class="tag">{esc(s["tag"])}</span></div>'
                                   f'<h3>{esc(s["title"])}</h3><div class="date">{dshort(s)}</div></a>\n', 1)
    hp.write_text(t[:i0] + block + t[i1:])

    # News page: newest news story as the lead, then the cards in order (the pinned partner card stays where it is)
    np_ = out / 'news.html'
    t = np_.read_text()
    lead = re.search(r'  <a class="top-story" href="[^"]*">.*?</a>\n', t, re.S).group(0)
    s = news[0]
    t = t.replace(lead, (f'  <a class="top-story" href="{href(s)}">\n'
                         f'    <div class="pic"><img src="{full(s["img"])}" alt=""><span class="tag">{esc(s["tag"])}</span></div>\n'
                         f'    <div class="txt">\n      <div class="kick">Latest</div>\n      <h2>{esc(s["title"])}</h2>\n'
                         f'      <p>{esc(s["excerpt"])}</p>\n      <div class="date">{dlong(s)}</div>\n    </div>\n  </a>\n'), 1)
    cms = re.findall(r'<a class="card cm" href="[^"]*"><div class="pic">.*?</a>', t, re.S)
    for old, s in zip(cms, news[1:]):
        t = t.replace(old, (f'<a class="card cm" href="{href(s)}"><div class="pic"><img src="{s["img"]}" alt=""></div><h3>{esc(s["title"])}</h3>'
                            f'<div class="cm-row"><span class="tag">{esc(s["tag"])}</span><span class="date">{dshort(s)}</span></div>'
                            f'<p>{esc(s["excerpt"])}</p></a>'), 1)
    np_.write_text(t)

    # article page: each new story opens with its own picture, headline and standfirst (the body text stays the mockup's)
    ap = out / 'article.html'
    t = ap.read_text()
    m = re.search(r'window\.ME_STORIES = (\{.*?\});\n', t)
    st = json.loads(m.group(1))
    for s in live:
        st[s['key']] = dict(img=full(s['img']), chip='Insights' if s['insight'] else 'This just in',
                            label='Comment' if s['insight'] else 'News', date=dshort(s),
                            tab='insights.html' if s['insight'] else 'news.html', title=s['title'], stand=s['excerpt'])
    t = t.replace(m.group(1), json.dumps(st, ensure_ascii=False), 1)
    # the article script's label and topic for each new story, and the new stories first in the read-next chain
    page = {'5G & Beyond': 'category-5g.html', 'Access': 'category-access.html', 'Automation/AI': 'category-automation-ai.html',
            'BSS/OSS/CX': 'category-bss-oss-cx.html', 'Cloud/NFV': 'category-cloud-nfv.html', 'Digital Platforms & APIs': 'category-digital-platforms-apis.html',
            'Edge': 'category-edge.html', 'Financial/Regulation': 'category-financial-regulation.html', 'Optical/IP': 'category-optical-ip.html',
            'RAN': 'category-ran.html', 'Satellite': 'category-satellite.html', 'Security': 'category-security.html',
            'Sustainability': 'category-sustainability.html', 'CxO': 'cxo.html', 'Middle East & Africa': 'news.html?f=mea'}
    pairs = ''.join(f"\n    '{s['key']}': {json.dumps([s['tag'], page.get(s['tag'], 'news.html')], ensure_ascii=False)}," for s in live)
    for name in ('const SECOND = {', 'const TOPIC = {'):
        assert name in t, name
        t = t.replace(name, name + pairs, 1)
    o = re.search(r"const ORDER = \[", t)
    t = t.replace(o.group(0), o.group(0) + ''.join(f"'{s['key']}', " for s in live[:12]), 1)
    t = t.replace(".replace('Nov', 'November').replace('Oct', 'October')", ".replace('Nov', 'November').replace('Oct', 'October').replace('Dec', 'December')")
    ap.write_text(t)
    print('live stories in:', len(cover), 'cover,', len(rest[:7]), 'trending,', len(rest[7:12]), 'latest,', 1 + len(cms), 'on News')
