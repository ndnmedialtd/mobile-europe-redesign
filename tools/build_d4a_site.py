#!/usr/bin/env python3
"""Build D4A: D4 with a narrower page (1068px content column, as on the live site) so a wraparound advert
(a "skin") can show down both sides and across the top. Includes a dummy skin with a Skin On / Off switch
in the mockup bar.

Built from me-redesign-d4/ (run tools/build_d4_site.py first); D4 is not changed.
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'me-redesign-d4'
OUT = ROOT / 'me-redesign-d4a'
VER = 'd4aa60'
OLD_W, NEW_W = 1240, 1108          # .wrap max-width including its 20px side padding: 1068px of content

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)

EARLY_ADD = ("var sk=new URLSearchParams(location.search).get('skin');if(sk)localStorage.setItem('me-skin',sk);"
             "if((localStorage.getItem('me-skin')||'on')==='on')document.documentElement.classList.add('skin');")
# client (sponsor) pages never carry a wraparound: Briefing registration, report and white paper download pages
NO_SKIN = {'briefing-defence.html', 'briefing-event.html', 'research-report.html', 'white-paper.html'}
for f in sorted(OUT.glob('*.html')):
    t = f.read_text()
    t = re.sub(r'(<body[^>]*class=")', r'\1d4a ' + ('no-skin ' if f.name in NO_SKIN else ''), t, count=1)
    t = t.replace('Mobile Europe D4 mockup', 'Mobile Europe D4A mockup').replace('Mobile Europe – D4 homepage mockup', 'Mobile Europe – D4A homepage mockup')
    t = re.sub(r'(styles\.css|shared\.js)\?v=d4a\d+', r'\1?v=' + VER, t)
    # skin on/off is read before the page draws
    early = EARLY_ADD.replace("document.documentElement.classList.add('skin')", "0") if f.name in NO_SKIN else EARLY_ADD
    if '<script>try{var q=new URLSearchParams(location.search).get(\'hdr\');' in t:
        t = t.replace("<script>try{var q=new URLSearchParams(location.search).get('hdr');", "<script>try{" + early + "var q=new URLSearchParams(location.search).get('hdr');", 1)
    else:
        t = t.replace('<body', '<script>try{' + early + '}catch(e){}</script>\n<body', 1)
    t = t.replace(f'{OLD_W}px', f'{NEW_W}px')
    f.write_text(t)

# narrower page: every 1240px container becomes 1108px; full-bleed positions use --pw (the page width)
css = (OUT / 'styles.css').read_text()
css = css.replace(f'calc((100vw - {OLD_W}px)/2', f'calc((var(--pw) - {NEW_W}px)/2')
css = css.replace(f'{OLD_W}px', f'{NEW_W}px')

js = (OUT / 'shared.js').read_text()
js = js.replace(f'{OLD_W}px', f'{NEW_W}px')
# mockup bar: Skin switch after Buttons
old_btn = '<option value="red">Red</option><option value="blue">Blue</option></select><span class="div"></span>'
assert old_btn in js
js = js.replace(old_btn, old_btn + '<label class="lbl" for="skin-style">Skin</label><select id="skin-style" aria-label="Wraparound advert"><option value="on">On</option><option value="off">Off</option></select><span class="div"></span>', 1)
js += r"""

// D4A: wraparound advert (skin) switch (mockup only), remembered in this browser; clicks on the skin open the advertiser
(function () {
  const sel = document.getElementById('skin-style');
  let v = 'on'; try { v = localStorage.getItem('me-skin') || 'on'; } catch (e) {}
  if (sel) { sel.value = v; sel.addEventListener('change', () => { if (!document.body.classList.contains('no-skin')) document.documentElement.classList.toggle('skin', sel.value === 'on'); try { localStorage.setItem('me-skin', sel.value); } catch (e) {} }); }
  document.addEventListener('click', e => {
    if (e.target === document.documentElement && document.documentElement.classList.contains('skin')) alert('Wraparound advert: this click would open the advertiser’s page (mockup).');
  });
})();
"""
js = js.replace('<option value="me-redesign-d4">D4</option></select>', '<option value="me-redesign-d4">D4</option><option value="me-redesign-d4a">D4A</option></select>', 1)
js = js.replace('(?:-d2[a-g]|-d3|-d4)?', '(?:-d2[a-g]|-d3|-d4a?)?', 1)
js = js.replace("/(d2[defg]|d3|d4)$/", "/(d2[defg]|d3|d4a?)$/", 1)
assert 'me-redesign-d4a' in js
(OUT / 'shared.js').write_text(js)

SKIN_SVG = ("data:image/svg+xml;utf8," +
            "<svg xmlns='http://www.w3.org/2000/svg' width='80' height='80'><path d='M0 80 L80 0' stroke='%23ffffff' stroke-opacity='.06' stroke-width='18'/></svg>")
CSS = f"""

/* ===================== D4A: narrow page + wraparound advert (skin) ===================== */
:root{{--pw:100vw}}
/* narrower page: section tabs a little tighter so the row still fits; billboard fills the column */
@media (min-width:1200px){{.d4a .cv-sections a{{padding-left:10px!important;padding-right:10px!important;letter-spacing:.03em!important}}.d4a .cats a{{padding-left:6px!important;padding-right:6px!important;font-size:12.5px!important}}}}
.d4a .gsma-bb{{width:100%!important;max-width:none!important}}
/* the skin shows only where there is room for it at the sides */
@media (min-width:1260px){{
  html.skin{{--pw:{NEW_W}px;background:linear-gradient(90deg,#0b4f6c,#0f7c8c 50%,#0b4f6c) fixed;cursor:pointer;overflow-x:hidden}}
  html.skin::before{{content:"";position:fixed;inset:0;background:url("{SKIN_SVG}");pointer-events:none}}
  html.skin body{{max-width:{NEW_W}px;margin:110px auto 0;background:#fff;cursor:auto;position:relative;z-index:1;overflow-x:clip;box-shadow:0 0 30px rgba(0,0,0,.35)}}
  /* the advertiser's artwork: brand line across the top, message down each side */
  html.skin::after{{content:"YOUR BRAND HERE \\2022  Wraparound advert \\2022  clickable \\2022  artwork 1920\\00D7 1200, centre {NEW_W}px kept clear";
    position:absolute;top:0;left:0;right:0;height:110px;display:flex;align-items:center;justify-content:center;
    color:#fff;font:700 15px/1 'Roboto Condensed',sans-serif;letter-spacing:.18em;text-transform:uppercase;pointer-events:none}}
  html.skin body::before,html.skin body::after{{content:"WRAPAROUND ADVERT";position:fixed;top:50%;width:calc((100vw - {NEW_W}px)/2);
    text-align:center;color:rgba(255,255,255,.9);font:900 clamp(18px,2vw,30px)/1.1 'Roboto Condensed',sans-serif;letter-spacing:.12em;
    writing-mode:vertical-rl;display:flex;align-items:center;justify-content:center;transform:translateY(-50%);pointer-events:none;z-index:-1}}
  html.skin .stk{{left:calc((100vw - {NEW_W}px)/2);right:calc((100vw - {NEW_W}px)/2)}}
  html.skin .to-top{{right:calc((100vw - {NEW_W}px)/2 + 20px)}}
  html.skin body::before{{left:0}}
  html.skin body::after{{right:0}}
}}
"""
(OUT / 'styles.css').write_text(css + CSS)
print('built', len(list(OUT.glob('*.html'))), 'pages in', OUT.name)
