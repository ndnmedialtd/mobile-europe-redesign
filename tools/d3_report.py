"""D3: report download page for the latest Independent Research report (research-report.html).

Copy from https://www.mobileeurope.co.uk/research/oss-why-trusted-data-matters-as-a-catalyst-for-ai-modernisation-research-report/
Layout: Research page header/band + the white paper download layout (cover, facts, summary, sticky form).
"""
import re

U = 'https://www.mobileeurope.co.uk/wp-content/uploads/'
TITLE = 'OSS: Why trusted data matters as a catalyst for AI modernisation'

BODY = f'''<section class="nc-band wpd-band rpt-band">
  <div class="wrap">
    <a class="wpd-back" href="research.html">← All reports</a>
    <div class="wpd-kick">Independent Research · Research report</div>
    <h1>{TITLE}</h1>
    <p>As operators look to make greater use of AI, modernising their OSS is more important than ever. This report explains why it matters, and what operators need to do to make AI-native operations a reality.</p>
  </div>
</section>

<main class="wrap wpd-layout rpt">
  <div class="wpd-main">
    <div class="wpd-intro">
      <div class="wpd-cover rpt-cover"><img src="{U}2026/10/ME-Report-BLUEPLANET-COVER-v1-1024x724.jpg" alt="Cover of the report {TITLE}"></div>
      <dl class="wpd-facts">
        <div><dt>Author</dt><dd class="rpt-author"><img src="{U}2026/10/Dawn.jpg" alt="">Dawn Bushaus, Telecoms Analyst</dd></div>
        <div><dt>Format</dt><dd>PDF report</dd></div>
        <div><dt>Published</dt><dd>October 2026</dd></div>
        <div><dt>With thanks to</dt><dd>Blue Planet</dd></div>
        <div><dt>Topics</dt><dd><a href="category-bss-oss-cx.html">BSS/OSS/CX</a>, <a href="category-automation-ai.html">Automation/AI</a></dd></div>
      </dl>
    </div>

    <div class="wpd-copy">
      <p>Moving away from complex legacy systems towards <b>AI-native operations</b> can be a bit of a puzzle. Written by telecoms analyst Dawn Bushaus, this report explores the challenges of bringing together data from different systems, building a <b>shared understanding of network operations</b>, and putting the right <b>orchestration and governance</b> in place so that AI agents can act reliably and securely.</p>
      <p>It explains how operators are tackling these challenges, with examples from <b>AT&amp;T, Orange Business and Telefónica Deutschland</b>, and how they are using AI to simplify older systems, improve services and move towards more autonomous operations.</p>

      <h2>Key facts from the report</h2>
      <div class="rpt-facts">
        <div class="rpt-stat"><b>75%</b><span>of telco CEOs say outdated IT systems are holding back innovation in their businesses</span></div>
        <div class="rpt-stat"><b>70–80%</b><span>of the data being collected is not being used for anything meaningful</span></div>
      </div>
      <blockquote class="rpt-quote"><p>“AI is only as effective as the operational knowledge it can access. That requires much more than collecting data.”</p><cite>Eva Ulicevic, Director of Architecture, Strategy and Technology Enablement, Telefónica Deutschland</cite></blockquote>

      <h2>What’s inside</h2>
      <ul class="wpd-list">
        <li>Why <b>OSS modernisation</b> matters for AI-native operations</li>
        <li>Bringing together <b>data from different systems</b> you can trust</li>
        <li>The <b>orchestration and governance</b> AI agents need to act safely</li>
        <li>How <b>AT&amp;T, Orange Business and Telefónica Deutschland</b> are doing it</li>
        <li><b>Five practical recommendations</b>: where to start, how to set priorities and move towards AI-native networks</li>
      </ul>
    </div>

    <section class="wpd-more">
      <div class="sh res"><h2>More reports</h2><a href="research.html">All reports</a></div>
      <div class="wpd-grid rpt-grid">
        <a class="wp-card" href="research.html"><div class="cover-p"><img src="{U}2026/03/ME-Report-Celfocus26-COVER.jpg" alt=""></div><h3>Agentic AI: Achieving autonomous network operations</h3><div class="wp-meta">Sue Tabbitt · With thanks to Celfocus</div></a>
        <a class="wp-card" href="research.html"><div class="cover-p"><img src="{U}2026/03/ME-Report-Druid-COVER-v1.jpg" alt=""></div><h3>Solving the profit puzzle of P5G networks</h3><div class="wp-meta">Dawn Bushaus · With thanks to Druid</div></a>
        <a class="wp-card" href="research.html"><div class="cover-p"><img src="{U}2025/09/ME-Report-Anristu-cover-tint-1-1024x724.jpg" alt=""></div><h3>Network assurance: Action insights with automation</h3><div class="wp-meta">Dawn Bushaus · With thanks to Anritsu</div></a>
      </div>
    </section>
  </div>

  <aside class="wpd-aside">
    <div class="wpd-sticky">
      <form class="reg wpd-form" id="wp-download" onsubmit="this.hidden=true;this.nextElementSibling.hidden=false;return false">
        <h3>Get the report free</h3>
        <a class="reg-login" href="#" data-login>Already have an account? <b>Log in to download in one click</b></a>
        <div class="two"><input required placeholder="First name*" autocomplete="given-name"><input required placeholder="Last name*" autocomplete="family-name"></div>
        <input required type="email" placeholder="Business email*" autocomplete="email">
        <div class="two"><input required placeholder="Job title*" autocomplete="organization-title"><input required placeholder="Company*" autocomplete="organization"></div>
        <select required><option value="">Your organisation is…*</option><option>Operator / service provider</option><option>Vendor</option><option>Analyst / consultant</option><option>Other</option></select>
        <select required><option value="">Country*</option><option>United Kingdom</option><option>Germany</option><option>France</option><option>Spain</option><option>Italy</option><option>Netherlands</option><option>United Arab Emirates</option><option>South Africa</option><option>Other</option></select>
        <label class="consent"><input type="checkbox" required> Your information will be processed by NDN Media Ltd (publisher of Mobile Europe) and shared with the sponsor, Blue Planet, who may contact you about this content and their services, in accordance with UK GDPR.*</label>
        <label class="consent"><input type="checkbox"> Also send me the free Mobile Europe newsletter.</label>
        <button class="btn rpt-btn" type="submit">Download the report</button>
        <small class="wpd-note">Mockup only: this form doesn’t send anything.</small>
      </form>
      <div class="reg wpd-thanks" hidden>
        <h3>Thanks, it’s yours</h3>
        <p>Your copy of <b>{TITLE}</b> is ready. We’ve also emailed you a link (mockup only).</p>
        <a class="btn rpt-btn" href="#">Download PDF</a>
      </div>
    </div>
  </aside>
</main>

'''

CSS = """
/* ---- D3 report download page ---- */
.d3 .rpt-band{background:linear-gradient(120deg,#0d0f2b,#1b1f4d)}
.d3 .rpt-band :is(h1,p,.wpd-back,.wpd-kick){color:#fff!important}
.d3 .rpt-band .wpd-kick{color:#fff;opacity:.85;letter-spacing:.14em}
.d3 .rpt-cover img{aspect-ratio:1024/724;object-fit:cover;width:100%;height:auto;box-shadow:0 10px 30px rgba(0,0,0,.18)}
.d3 .rpt-author{display:flex;align-items:center;gap:10px}
.d3 .rpt-author img{width:34px;height:34px;border-radius:50%;object-fit:cover}
.d3 .rpt-facts{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:14px 0 18px}
.d3 .rpt-stat{border-top:4px solid var(--res);background:#f4f4f1;padding:18px 20px}
.d3 .rpt-stat b{display:block;font:800 44px/1 var(--body);color:var(--res);letter-spacing:-.02em}
.d3 .rpt-stat span{display:block;margin-top:8px;font-size:15px;line-height:1.45}
.d3 .rpt-quote{margin:6px 0 26px;padding:6px 0 6px 22px;border-left:4px solid var(--res)}
.d3 .rpt-quote p{font:600 21px/1.4 var(--slab)}
.d3 .rpt-quote cite{display:block;margin-top:10px;font:600 12px var(--body);letter-spacing:.04em;color:var(--muted);font-style:normal}
.d3 .rpt-grid .cover-p img{aspect-ratio:1024/724;object-fit:cover}
.d3 .rpt-btn{background:var(--res)!important;color:#fff!important;border-color:var(--res)!important}
@media (max-width:760px){.d3 .rpt-facts{grid-template-columns:1fr}.d3 .rpt-stat b{font-size:36px}.d3 .rpt-quote p{font-size:18px}}
"""


def apply(out):
    r = (out / 'research.html').read_text()
    a = r.index('<div class="r-intro">')
    b = r.index('<div id="site-footer"></div>')
    page = r[:a] + BODY + r[b:]
    page = re.sub(r'<title>[^<]*</title>', f'<title>{TITLE} – Mobile Europe D3 mockup</title>', page)
    page = page.replace('<nav><a class="on" href="#">All reports</a>', '<nav><a class="on" href="research.html">All reports</a>')
    # white-paper page's sticky-form script is not needed: the aside is sticky by CSS
    (out / 'research-report.html').write_text(page)

    # links in: Research page lead, menu promo, ticker, Briefing event pages' "read before" box stays as is
    r = r.replace('<a href="#"><div class="cover"><img src="https://www.mobileeurope.co.uk/wp-content/uploads/2026/10/ME-Report-BLUEPLANET-COVER-v1.jpg"',
                  '<a href="research-report.html"><div class="cover"><img src="https://www.mobileeurope.co.uk/wp-content/uploads/2026/10/ME-Report-BLUEPLANET-COVER-v1.jpg"')
    r = r.replace('<a class="btn" style="background:var(--res)" href="#">Download free report</a><a class="btn ghost" href="#">Read the summary</a>',
                  '<a class="btn" style="background:var(--res)" href="research-report.html">Download free report</a><a class="btn ghost" href="research-report.html">Read the summary</a>')
    assert r.count('research-report.html') == 3
    (out / 'research.html').write_text(r)

    s = out / 'shared.js'
    js = s.read_text()
    for a_, b_ in [
        ('<a class="np-slide" href="research.html"', '<a class="np-slide" href="research-report.html"'),
        ('<a href="research.html"><em>New report</em>', '<a href="research-report.html"><em>New report</em>'),
        ("['research.html', 'res', 'Research'],", "['research.html', 'res', 'Research'], ['research-report.html', 'res', 'Report download'],"),
    ]:
        assert a_ in js, a_
        js = js.replace(a_, b_)
    s.write_text(js)
    print('report page: research-report.html')
