#!/usr/bin/env python3
"""Fetch the latest stories from mobileeurope.co.uk (public WordPress API) into tools/d3_live_stories.json.

Run this when you want fresher stories, then run tools/build_d3_site.py. The D3 build only reads the saved file,
so building never depends on the live site being up.
"""
import html
import json
import re
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'd3_live_stories.json'
URL = ('https://www.mobileeurope.co.uk/wp-json/wp/v2/posts?per_page=30'
       '&_embed=wp:featuredmedia,wp:term&_fields=id,date,link,title,excerpt,_links,_embedded')
GENERIC = {'News', 'UK & Europe', 'Insights', 'Security', 'White Paper Hub'}


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def short(s, words=32):
    s = re.sub(r'\s*\[(…|&hellip;|\.\.\.)\]\s*$', '', s).strip()
    w = s.split()
    return s if len(w) <= words else ' '.join(w[:words]).rstrip(',.;:') + '…'


req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (design mockup preview)'})
posts = json.load(urllib.request.urlopen(req, timeout=30))
stories = []
for p in posts:
    cats = [html.unescape(x['name']) for grp in p.get('_embedded', {}).get('wp:term', []) for x in grp if x.get('taxonomy') == 'category']
    if 'White Paper Hub' in cats:
        continue
    img = ''
    try:
        m = p['_embedded']['wp:featuredmedia'][0]
        sizes = m.get('media_details', {}).get('sizes', {})
        img = (sizes.get('medium_large') or sizes.get('large') or {}).get('source_url') or m['source_url']
    except (KeyError, IndexError):
        pass
    if not img:
        continue
    tag = 'Middle East & Africa' if 'Middle East & Africa' in cats else next((c for c in cats if c not in GENERIC), 'News')
    if tag == 'CXO':
        tag = 'CxO'
    slug = p['link'].rstrip('/').split('/')[-1]
    stories.append(dict(key='live-' + str(p['id']), slug=slug, date=p['date'][:10], title=clean(p['title']['rendered']),
                        excerpt=short(clean(p['excerpt']['rendered'])), img=img, tag=tag,
                        insight='Insights' in cats, link=p['link']))
OUT.write_text(json.dumps(stories, ensure_ascii=False, indent=1))
print('saved', len(stories), 'stories to', OUT.name, '- newest', stories[0]['date'])
