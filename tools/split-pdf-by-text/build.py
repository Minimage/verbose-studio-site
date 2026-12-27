import re, json, os

# Builds public/split-pdf-by-text/ from tool-src.html. Run: python3 build.py
# The site chrome (header, footer, contact form, shared CSS) follows tools/dust-jacket-maker/build.py so the tools look the same.

HERE = os.path.dirname(os.path.abspath(__file__))
tool = open(os.path.join(HERE, 'tool-src.html')).read()

def css_of(src):
    return re.search(r'<style>\n(.*?)</style>', src, re.S).group(1)

def drop_rule(css, sel):
    return re.sub(r'(?m)^' + re.escape(sel) + r' \{[^}]*\}\n', '', css, count=1)

# ---------- tokens and tool CSS ----------
tool_css = css_of(tool)
cut = tool_css.index('\n* { box-sizing')
tokens = tool_css[:cut]
tool_rest = tool_css[cut:]
tool_rest = drop_rule(tool_rest, 'body')          # the site sets the body
tool_rest = drop_rule(tool_rest, '[hidden]')
tool_rest = drop_rule(tool_rest, '*')

EXTRA_TOKENS = """
:root { --accent-soft: rgba(14, 116, 144, 0.1); --cut-ink: #ffffff; --shadow: 0 1px 2px rgba(20, 30, 50, 0.08), 0 12px 32px rgba(20, 30, 50, 0.1); }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) { --accent-soft: rgba(76, 195, 220, 0.13); --cut-ink: #2a0715; --shadow: 0 1px 2px rgba(0, 0, 0, 0.5), 0 12px 32px rgba(0, 0, 0, 0.45); }
}
:root[data-theme="dark"] { --accent-soft: rgba(76, 195, 220, 0.13); --cut-ink: #2a0715; --shadow: 0 1px 2px rgba(0, 0, 0, 0.5), 0 12px 32px rgba(0, 0, 0, 0.45); }
"""

BASE_CSS = """
* { box-sizing: border-box; }
[hidden] { display: none !important; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font-ui);
  font-size: 17px;
  line-height: 1.55;
  padding-inline: 16px;
  padding-block: 0 48px;
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
a { color: var(--accent); }
.wrap { max-width: 1120px; margin: 0 auto; }
.wrap.narrow { max-width: 46rem; }

.site-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 24px; padding-block: 18px; }
.brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 700; font-size: 18px; letter-spacing: -0.01em; color: var(--ink); text-decoration: none; }
.brand svg { flex: none; }
.site-nav { display: flex; flex-wrap: wrap; gap: 4px 6px; }
.site-nav a {
  padding: 7px 12px; border-radius: 8px; color: var(--ink-2); text-decoration: none; font-size: 15px; font-weight: 500;
}
.site-nav a:hover { background: var(--surface); color: var(--ink); }
.site-nav a[aria-current="page"] { color: var(--ink); background: var(--surface); box-shadow: inset 0 -2px 0 var(--accent); border-radius: 8px 8px 4px 4px; }

.site-foot { margin-top: 56px; padding-top: 24px; border-top: 1px solid var(--line); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px 24px; color: var(--ink-2); font-size: 14px; }
.site-foot nav { display: flex; flex-wrap: wrap; gap: 6px 18px; }
.site-foot a { color: var(--ink-2); }
.site-foot a:hover { color: var(--ink); }

.page-hero { display: grid; gap: 12px; padding-block: 20px 20px; max-width: 46rem; }
.page-hero h1 { margin: 0; font-size: clamp(30px, 5vw, 44px); line-height: 1.1; font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }
.page-hero p { margin: 0; font-size: 19px; color: var(--ink-2); max-width: 38rem; }
.page-hero .newhere { font-size: 15px; }
.page-hero .newhere a { font-weight: 600; }

.sec { padding-top: 56px; display: grid; grid-template-columns: minmax(0, 1fr); gap: 18px; }
.sec h2 { margin: 0; font-size: clamp(24px, 3.4vw, 32px); line-height: 1.15; letter-spacing: -0.02em; text-wrap: balance; }
.sec > p { margin: 0; color: var(--ink-2); max-width: 44rem; }
.cards { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
.card { display: grid; align-content: start; gap: 8px; padding: 20px; background: var(--surface); border: 1px solid var(--line); border-radius: 14px; }
.card h3 { margin: 0; font-size: 18px; letter-spacing: -0.01em; }
.card p { margin: 0; color: var(--ink-2); font-size: 15.5px; }
.card .ico { width: 44px; height: 30px; }
.uses { margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 240px), 1fr)); gap: 10px; max-width: 46rem; }
.uses li { padding: 12px 16px; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; font-weight: 600; }
.uses li span { display: block; font-weight: 400; font-size: 15px; color: var(--ink-2); }
.steps { margin: 0; padding-left: 22px; display: grid; gap: 8px; max-width: 44rem; color: var(--ink-2); }
.steps b { color: var(--ink); font-weight: 600; }
.faq { display: grid; gap: 10px; max-width: 46rem; }
.faq details { background: var(--surface); border: 1px solid var(--line); border-radius: 12px; }
.faq summary { cursor: pointer; padding: 14px 18px; font-weight: 600; list-style: none; display: flex; justify-content: space-between; gap: 16px; align-items: center; }
.faq summary::-webkit-details-marker { display: none; }
.faq summary::after { content: "+"; font-family: var(--font-mono); font-size: 18px; color: var(--accent); }
.faq details[open] summary::after { content: "\\2212"; }
.faq details p { margin: 0; padding: 0 18px 16px; color: var(--ink-2); }
.band-cta { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px 24px; padding: 26px clamp(20px, 4vw, 34px); border-radius: 16px; background: var(--surface); border: 1px solid var(--line); }
.band-cta h2 { margin: 0; font-size: 24px; letter-spacing: -0.015em; }
.band-cta p { margin: 4px 0 0; color: var(--ink-2); font-size: 16px; }
.pbtn { display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: 9px 20px; border-radius: 9px; background: var(--accent); color: var(--accent-ink); font-weight: 600; font-size: 15px; text-decoration: none; }
.pbtn:hover { background: var(--accent-hover); }

.prose { display: grid; gap: 14px; padding-bottom: 8px; }
.prose h2 { margin: 26px 0 0; font-size: 24px; letter-spacing: -0.015em; }
.prose p, .prose li { color: var(--ink-2); margin: 0; }
.prose ul, .prose ol { margin: 0; padding-left: 22px; display: grid; gap: 8px; }
.prose b { color: var(--ink); font-weight: 600; }
.prose .meta { font-family: var(--font-mono); font-size: 13px; color: var(--ink-2); }

@media (max-width: 860px) { .cards { grid-template-columns: minmax(0, 1fr); } }
"""

# ---------- brand mark: a page with highlighted text, cut in two by a dashed line ----------
MARK = ('<svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">'
        '<rect x="5" y="1" width="20" height="28" rx="2.5" fill="#fff" stroke="var(--line)" stroke-width="1.4"/>'
        '<rect x="8.5" y="5" width="10" height="3" rx="1" fill="#ffd34d"/><rect x="8.5" y="10" width="13" height="2" rx="1" fill="#c8cfda"/>'
        '<line x1="1" y1="15.5" x2="29" y2="15.5" stroke="var(--cut)" stroke-width="1.8" stroke-dasharray="3 2"/>'
        '<rect x="8.5" y="19" width="10" height="3" rx="1" fill="#ffd34d"/><rect x="8.5" y="24" width="13" height="2" rx="1" fill="#c8cfda"/></svg>')
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 30 30'%3E"
           "%3Crect x='5' y='1' width='20' height='28' rx='2.5' fill='white' stroke='%230e7490' stroke-width='1.4'/%3E"
           "%3Crect x='8.5' y='5' width='10' height='3' rx='1' fill='%23f2b400'/%3E%3Crect x='8.5' y='19' width='10' height='3' rx='1' fill='%23f2b400'/%3E"
           "%3Cline x1='1' y1='15.5' x2='29' y2='15.5' stroke='%23d6246e' stroke-width='2' stroke-dasharray='3 2'/%3E%3C/svg%3E")

NAME = 'Split PDF by Text'
SLUG = 'split-pdf-by-text'
PAGES = [('index.html', 'Tool'), ('how-to.html', 'How to use'), ('about.html', 'About'), ('privacy.html', 'Privacy')]

def header(current):
    links = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == current else '', n) for h, n in PAGES)
    return ('<header class="site-head"><a class="brand" href="index.html">%s<span>%s</span></a>'
            '<nav class="site-nav" aria-label="Main">%s<button type="button" class="navbtn" data-contact>Contact</button></nav></header>' % (MARK, NAME, links))

def footer():
    return ('<footer class="site-foot"><span>A free tool by <a href="../">Verbose Studio</a>. Your files stay in your browser.</span>'
            '<nav aria-label="Footer"><a href="index.html">Tool</a><a href="how-to.html">How to use</a>'
            '<a href="about.html">About</a><a href="privacy.html">Privacy</a><button type="button" class="linkbtn" data-contact>Contact</button></nav></footer>')

SITE = 'https://verbosestudio.com'
def share_meta(page, title, desc):
    url = SITE + '/' + SLUG + '/' + page
    img = SITE + '/' + SLUG + '/og.png'
    return ('<link rel="canonical" href="%s"><meta name="theme-color" content="#0e7490"><meta property="og:url" content="%s"><meta property="og:site_name" content="Verbose Studio">'
            '<meta property="og:image" content="%s"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">'
            % (url, url, img, title, desc, img))

def doc(title, desc, css, body, scripts, page):
    css = css + CONTACT_CSS
    body = body + CONTACT_HTML
    scripts = scripts + CONTACT_JS
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<title>%s</title>\n<meta name="description" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="website">\n'
            '%s\n<link rel="icon" href="%s"><link rel="stylesheet" href="../vendor/fonts.css">\n<style>\n%s</style>\n</head>\n<body>\n%s\n%s\n</body>\n</html>\n'
            % (title, desc, title, desc, share_meta(page, title, desc), FAVICON, css, body, scripts))


FORM_ENDPOINT = 'https://api.web3forms.com/submit'
FORM_KEY = '00640895-65d1-4e34-b1c1-8dc6575510a4'   # public Web3Forms key, same form as the other tools
TOOL_TAG = NAME

CONTACT_CSS = """
.navbtn, .linkbtn { font: inherit; cursor: pointer; border: 0; background: none; }
.navbtn { padding: 7px 12px; border-radius: 8px; color: var(--ink-2); font-size: 15px; font-weight: 500; }
.navbtn:hover { background: var(--surface); color: var(--ink); }
.linkbtn { padding: 0; color: var(--ink-2); font-size: 14px; text-decoration: underline; }
.linkbtn:hover { color: var(--ink); }
dialog.contact { width: min(30rem, calc(100vw - 32px)); max-height: calc(100vh - 32px); padding: 0; border: 1px solid var(--line); border-radius: 16px; background: var(--surface); color: var(--ink); box-shadow: var(--shadow); overflow: auto; }
dialog.contact::backdrop { background: rgba(10, 14, 22, 0.55); }
.contact form, .contact .done { display: grid; gap: 14px; padding: 24px; }
.contact h2 { margin: 0; font-size: 22px; letter-spacing: -0.015em; }
.contact .lead { margin: -6px 0 0; color: var(--ink-2); font-size: 15px; }
.contact label { display: grid; gap: 6px; font-size: 14px; font-weight: 600; }
.contact label small { font-weight: 400; color: var(--ink-2); }
.contact select, .contact textarea, .contact input[type=email] { font: inherit; font-weight: 400; font-size: 16px; padding: 10px 12px; border-radius: 9px; border: 1px solid var(--line); background: var(--bg); color: var(--ink); width: 100%; }
.contact textarea { min-height: 130px; resize: vertical; }
.contact .row { display: flex; flex-wrap: wrap; gap: 10px; justify-content: flex-end; align-items: center; }
.contact .ghost { font: inherit; font-size: 15px; font-weight: 600; min-height: 44px; padding: 9px 16px; border-radius: 9px; border: 1px solid var(--line); background: none; color: var(--ink); cursor: pointer; }
.contact .pbtn { border: 0; font: inherit; font-size: 15px; font-weight: 600; cursor: pointer; }
.contact .pbtn[disabled] { opacity: .6; cursor: default; }
.contact .msg { margin: 0; font-size: 14px; color: var(--ink-2); }
.contact .msg.err { color: var(--cut); }
.contact .trap { position: absolute; left: -9999px; width: 1px; height: 1px; overflow: hidden; }
"""

CONTACT_HTML = """
<dialog class="contact" id="contactDlg" aria-labelledby="contactTitle">
  <form id="contactForm" method="dialog" novalidate>
    <h2 id="contactTitle">Contact us</h2>
    <p class="lead">Found a problem, or want a feature? Tell us. We read everything.</p>
    <label>What is it about?
      <select name="topic">
        <option>Suggestion</option><option>Something is not working</option><option>Question</option><option>Other</option>
      </select>
    </label>
    <label>Your message
      <textarea name="message" required maxlength="4000" placeholder="What happened, or what would you like to see?"></textarea>
    </label>
    <label>Your email <small>(optional, only if you would like a reply)</small>
      <input type="email" name="email" autocomplete="email" maxlength="200">
    </label>
    <div class="trap" aria-hidden="true"><label>Leave this empty <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label></div>
    <p class="msg" id="contactMsg" role="status" aria-live="polite"></p>
    <div class="row"><button type="button" class="ghost" id="contactCancel">Cancel</button><button type="submit" class="pbtn" id="contactSend">Send</button></div>
  </form>
  <div class="done" id="contactDone" hidden>
    <h2>Thank you</h2>
    <p class="lead" style="margin:0">Your message was sent.</p>
    <div class="row"><button type="button" class="pbtn" id="contactClose">Close</button></div>
  </div>
</dialog>
"""

CONTACT_JS = """<script>
(function () {
  var dlg = document.getElementById('contactDlg'); if (!dlg) return;
  var form = document.getElementById('contactForm'), done = document.getElementById('contactDone');
  var msg = document.getElementById('contactMsg'), send = document.getElementById('contactSend');
  var ENDPOINT = '__ENDPOINT__', KEY = '__KEY__', TOOL = '__TOOL__';
  function open() {
    form.hidden = false; done.hidden = true; msg.textContent = ''; msg.className = 'msg'; send.disabled = false;
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    var t = form.querySelector('textarea'); if (t) t.focus();
  }
  function close() { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
  document.querySelectorAll('[data-contact]').forEach(function (b) { b.addEventListener('click', open); });
  document.getElementById('contactCancel').addEventListener('click', close);
  document.getElementById('contactClose').addEventListener('click', close);
  dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var f = form.elements;
    if (!f.message.value.trim()) { msg.className = 'msg err'; msg.textContent = 'Please write a short message first.'; f.message.focus(); return; }
    if (f.email.value && !f.email.checkValidity()) { msg.className = 'msg err'; msg.textContent = 'That email does not look right. You can also leave it blank.'; return; }
    if (f.botcheck.checked) { form.hidden = true; done.hidden = false; return; }
    if (KEY.indexOf('YOUR_') === 0) { msg.className = 'msg err'; msg.textContent = 'The contact form is not switched on yet. Please try again soon.'; return; }
    send.disabled = true; msg.className = 'msg'; msg.textContent = 'Sending...';
    var body = { access_key: KEY, subject: TOOL + ': ' + f.topic.value, from_name: TOOL + ' contact form', topic: f.topic.value, message: f.message.value, page: location.pathname };
    if (f.email.value) { body.email = f.email.value; body.replyto = f.email.value; }
    fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); })
      .then(function (j) { if (j && j.success) { form.reset(); form.hidden = true; done.hidden = false; } else { throw new Error(); } })
      .catch(function () { send.disabled = false; msg.className = 'msg err'; msg.textContent = 'Sorry, that did not send. Please try again in a moment.'; });
  });
})();
</script>""".replace('__ENDPOINT__', FORM_ENDPOINT).replace('__KEY__', FORM_KEY).replace('__TOOL__', TOOL_TAG)



# ---------- FAQ ----------
FAQ = [
    ('Is my PDF uploaded anywhere?',
     'No. The whole job runs inside your browser. Your PDF is read on your own device, the text is searched there and the new files are made there too. Nothing is sent to a server, so it is safe for invoices, payslips and other private papers.'),
    ('How do I split a PDF by invoice number?',
     'Open the PDF, choose When this text appears, and type the label printed just before the number on the first page of each invoice, such as Invoice # or Invoice number. A new file starts on every page with that label, and each file is named from the number after it, like INV-10482.pdf. Pages without the label, such as page 2 of an invoice, stay with the invoice before them.'),
    ('Why does it say my PDF has no text?',
     'Some PDFs are only pictures of pages, usually because they came from a scanner. There are no real words in them, so there is nothing to search. Run the PDF through OCR (text recognition) first. Many scanner apps and PDF readers have an option called make text searchable or recognize text. Then open the new PDF here. You can still split a scanned PDF every N pages.'),
    ('Can I choose the file names myself?',
     'Yes. Every file gets a name from the text found for it, cleaned of characters that are not allowed in file names, with a number added if two names are the same. Click any name in the list to change it. In Advanced options you can also set a pattern for all the names, for example Invoice-{match} or {n}-{match}.'),
    ('What if the documents have no label in common, only a different name?',
     'Choose When the text in a spot changes and mark the spot where the name or number sits, for example the employee name on a payslip. A new file starts every time the text in that spot changes, and each file is named from it. For harder cases, Advanced options has regular expressions, which can match patterns like any number that starts with INV-.'),
]

def faq_html():
    return '<div class="faq">' + ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in FAQ) + '</div>'

def faq_ld():
    return ('<script type="application/ld+json">%s</script>' % json.dumps({
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}))

# ---------- HOME ----------
tool_main = re.search(r'<main class="app empty" id="app">.*?</main>', tool, re.S).group(0)
tool_main = re.sub(r'\s*<header class="top">.*?</header>', '', tool_main, count=1, flags=re.S)
tool_dock = re.search(r'<div class="dock off" id="dock">.*?</div>\n', tool, re.S).group(0)
tool_js = re.search(r'<script>\n\(function \(\) \{.*?\}\)\(\);\n</script>', tool, re.S).group(0)
tool_libs = ('<script src="../vendor/pdf.min.js"></script>\n'
             '<script src="../vendor/pdf-lib.min.js"></script>')

def ico_find():
    return ('<svg class="ico" viewBox="0 0 44 30" aria-hidden="true"><rect x="8" y="1" width="28" height="28" rx="2" fill="#fff" stroke="var(--line)" stroke-width="1.5"/>'
            '<rect x="12" y="6" width="14" height="5" rx="1" fill="#ffd34d" stroke="#e0a100" stroke-width="1"/><rect x="12" y="15" width="20" height="2.5" rx="1" fill="#c8cfda"/><rect x="12" y="21" width="16" height="2.5" rx="1" fill="#c8cfda"/></svg>')
def ico_spot():
    return ('<svg class="ico" viewBox="0 0 44 30" aria-hidden="true"><rect x="8" y="1" width="28" height="28" rx="2" fill="#fff" stroke="var(--line)" stroke-width="1.5"/>'
            '<rect x="20" y="4" width="13" height="7" fill="var(--cut-soft)" stroke="var(--cut)" stroke-width="1.3" stroke-dasharray="2 1.5"/><rect x="22" y="6.5" width="8" height="2" rx="1" fill="#39424f"/>'
            '<rect x="12" y="15" width="20" height="2.5" rx="1" fill="#c8cfda"/><rect x="12" y="21" width="16" height="2.5" rx="1" fill="#c8cfda"/></svg>')
def ico_zip():
    return ('<svg class="ico" viewBox="0 0 44 30" aria-hidden="true"><rect x="4" y="4" width="16" height="22" rx="1.5" fill="#fff" stroke="var(--line)" stroke-width="1.5"/>'
            '<rect x="24" y="4" width="16" height="22" rx="1.5" fill="#fff" stroke="var(--line)" stroke-width="1.5"/><rect x="7" y="8" width="10" height="3" rx="1" fill="#ffd34d"/><rect x="27" y="8" width="10" height="3" rx="1" fill="#ffd34d"/>'
            '<rect x="7" y="14" width="10" height="2" rx="1" fill="#c8cfda"/><rect x="27" y="14" width="10" height="2" rx="1" fill="#c8cfda"/><path d="M8 29 H36" stroke="var(--accent)" stroke-width="1.5"/></svg>')

HOME_ABOVE = ('<section class="page-hero"><h1>Split PDF by text</h1>'
              '<p>Drop in one big PDF and get a separate file for every invoice, payslip or letter. A new file starts wherever your chosen text appears, each file is named from that text, and everything comes back in one zip. Free, and your PDF never leaves your browser.</p>'
              '<noscript><p><strong>This tool needs JavaScript.</strong> Turn it on for this page to use it.</p></noscript>'
              '<span class="newhere">New here? Try a sample below, or read the <a href="how-to.html">step-by-step guide</a>.</span></section>')

HOME_BELOW = """
<section class="sec" aria-labelledby="what">
  <h2 id="what">What it does</h2>
  <p>It splits one PDF into many smaller PDFs, at the places your own words decide, instead of by page numbers you have to work out.</p>
  <div class="cards">
    <div class="card">%s<h3>Split where text appears</h3><p>Type a label like Invoice # and every match lights up on the pages. Each page with it starts a new file, and the number after it becomes the file name.</p></div>
    <div class="card">%s<h3>Or when a name changes</h3><p>Mark the spot where a name or number sits. A new file starts whenever the text in that spot changes, which suits payslips, statements and report cards.</p></div>
    <div class="card">%s<h3>Check, rename, download</h3><p>See every file before you download: pages, page count and name. Rename any of them, then take them all in one zip or one at a time.</p></div>
  </div>
</section>

<section class="sec" aria-labelledby="howto">
  <h2 id="howto">How to split a PDF by text</h2>
  <ol class="steps">
    <li><b>Drop your PDF</b> on the box above, or click Choose a PDF. The pages appear as pictures you can click to see big.</li>
    <li><b>Answer one question:</b> where should each new file start? Pick <b>When this text appears</b> and type the text, such as Invoice #. Or pick <b>When the text in a spot changes</b> and mark the spot, or <b>Every N pages</b>.</li>
    <li><b>Check the list</b> of files to be created. It updates as you type, with page ranges, page counts and names.</li>
    <li><b>Rename</b> any file by clicking its name, if you like.</li>
    <li><b>Click Download all (zip)</b>, or download single files from the list.</li>
  </ol>
  <p>The <a href="how-to.html">full guide</a> explains the advanced options, like regular expressions, separator pages and file name patterns.</p>
</section>

<section class="sec" aria-labelledby="useful">
  <h2 id="useful">What it is useful for</h2>
  <p>Any time one PDF holds many documents that should each be their own file.</p>
  <ul class="uses">
    <li>Invoices<span>Split a batch export into one PDF per invoice, named by invoice number.</span></li>
    <li>Payslips<span>One payslip per employee from the payroll PDF, named after each person.</span></li>
    <li>Statements and letters<span>A mail merge or account statement run, split per customer or account number.</span></li>
    <li>Report cards and certificates<span>One file per student or attendee, ready to send on.</span></li>
    <li>Scanned batches<span>Documents scanned in one go with separator sheets between them, once the scan has been through OCR.</span></li>
  </ul>
</section>

<section class="sec" aria-labelledby="faq">
  <h2 id="faq">Common questions</h2>
  %s
</section>

<section class="sec">
  <div class="band-cta">
    <div><h2>Splitting something tricky?</h2><p>The guide covers matching, naming and the advanced options.</p></div>
    <a class="pbtn" href="how-to.html">See how to use it</a>
  </div>
</section>
""" % (ico_find(), ico_spot(), ico_zip(), faq_html())

SEO_TITLE = {
    'index.html': 'Split PDF by Text: Free, by Invoice Number or Name, No Upload',
    'how-to.html': 'How to Split a PDF by Text, Invoice Number or Name',
    'about.html': 'About Split PDF by Text',
    'privacy.html': 'Privacy | Split PDF by Text',
}
DESC = {
    'index.html': 'Split PDF by text for free: start a new file wherever chosen text appears, like an invoice number or a name, name each file from it and download a zip. No upload.',
    'how-to.html': 'Step by step: split a PDF by text, by invoice number or by a name that changes, rename the files, and use regular expressions and name patterns.',
    'about.html': 'Why Split PDF by Text exists and how it works.',
    'privacy.html': 'How Split PDF by Text handles your PDF and what it stores. Your files are never uploaded.',
}

def home():
    css = tokens + EXTRA_TOKENS + BASE_CSS + tool_rest + "\n.app { font-size: 15px; line-height: 1.45; }\n#tool { scroll-margin-top: 12px; }\n"
    body = ('<div class="wrap">\n%s\n%s\n<section id="tool" aria-label="Split PDF by text">\n%s\n</section>\n%s\n%s\n</div>\n%s\n' %
            (header('index.html'), HOME_ABOVE, tool_main, HOME_BELOW, footer(), tool_dock))
    scripts = tool_libs + '\n' + tool_js + '\n' + faq_ld()
    return doc(SEO_TITLE['index.html'], DESC['index.html'], css, body, scripts, '')

# ---------- HOW TO ----------
HOWTO = """
<section class="page-hero"><h1>How to split a PDF by text</h1><p>From one long PDF to a zip of neatly named files, in four steps.</p></section>
<div class="prose">
  <h2>1. Open your PDF</h2>
  <p>On the <a href="index.html#tool">tool page</a>, drop the PDF on the box or click <b>Choose a PDF</b>. The tool reads the text on every page; for a long PDF a progress bar shows how far it has got. Then the pages appear as pictures. Use Small, Medium or Large above them to change their size. No PDF to hand? Click one of the samples to see how it works.</p>
  <h2>2. Choose where each new file starts</h2>
  <ul>
    <li><b>When this text appears.</b> Type text that is on the first page of each document and nowhere else, such as <b>Invoice #</b>, <b>Order number</b> or <b>Dear</b>. Matches are highlighted in yellow on the pages as you type. Capital letters and spaces do not need to match exactly.</li>
    <li><b>When the text in a spot changes.</b> Click <b>Choose the spot</b>, then drag a box over the place where a name or number sits, like the employee name on a payslip. You can also click the text, or pick it from a list. Zoom in with the buttons, Ctrl or Cmd with the mouse wheel, or two fingers on a phone, and drag the box or its handles to adjust it. Make the box a little wider than the text, so longer names on other pages still fit. A new file starts on every page where the text in the box is different from the page before. Pages where the box is empty stay with the file before them.</li>
    <li><b>Every N pages.</b> Type how many pages go in each file. This works for any PDF, scanned or not.</li>
  </ul>
  <h2>3. Check the list and the names</h2>
  <p>The list above the pages shows every file that will be made: its name, which pages it holds and how many. It changes as soon as you change a setting. On the pages, a coloured edge marks the first page of each file, and the text under each page says what was found there. Click any page to open it big: the text that decided the split is boxed and labelled, for example <b>New file starts here: INV-10483</b>. Zoom with the + and − buttons, and use Prev and Next or the arrow keys to move between pages.</p>
  <p>Names come from the text: with <b>Invoice #</b> and a page that says <b>Invoice # INV-10482</b>, the file is called <b>INV-10482.pdf</b>. If you type the start of the number itself, like <b>INV-</b>, the whole number is used. Characters that are not allowed in file names, like / or :, are replaced with a dash, and if two files would get the same name, the second gets -2 on the end. Click a name to change it; clear it to go back to the automatic one.</p>
  <h2>4. Download</h2>
  <p>Click <b>Download all (zip)</b> to get every file in one zip, or use the <b>Download</b> button next to a file to get just that one. Open the zip with your computer's built-in tools: double-click it on a Mac, or right-click and choose Extract All on Windows.</p>
  <h2>Advanced options</h2>
  <ul>
    <li><b>Regular expression</b>: match a pattern instead of fixed text. <b>INV-\\d+</b> matches INV- followed by any number. Put brackets round the part you want as the file name: <b>Account no\\. (\\d+)</b> names each file from the number only.</li>
    <li><b>Match case</b>: capital and small letters must match exactly.</li>
    <li><b>Starts a new file / Ends the current file</b>: choose Ends when the text you can find is on the <i>last</i> page of each document, such as <b>Total due</b> or <b>Signature</b>.</li>
    <li><b>Leave out the pages with the text</b>: for blank separator or cover sheets placed between documents. The sheets are dropped and the documents between them become the files.</li>
    <li><b>Pages before the first match</b>: keep them as a file of their own, such as a cover letter, or leave them out.</li>
    <li><b>File names</b>: a pattern for every name. <b>{match}</b> is the text found, <b>{n}</b> the file number (01, 02…), <b>{page}</b> the page the file starts on and <b>{file}</b> the name of your PDF. For example <b>{n}-Invoice-{match}</b> gives 01-Invoice-INV-10482.pdf.</li>
  </ul>
  <h2>If something goes wrong</h2>
  <ul>
    <li><b>“This PDF has no text the tool can read”</b>: the PDF is pictures of pages, usually from a scanner. Run it through OCR (text recognition) first, for example with the make text searchable option in your scanner app or PDF reader, then open the new file here. Every N pages still works on scans.</li>
    <li><b>Nothing matches</b>: check the spelling and try a shorter piece of the text. The text you see might be split oddly inside the PDF; one word, like <b>Invoice</b>, is the safest test.</li>
    <li><b>Too many files</b>: the text also appears on pages in the middle of a document, like a page header. Type something more specific, or use the spot option instead.</li>
    <li><b>Locked PDF</b>: a PDF with a password or protected against changes cannot be split. Save or print it as a new PDF without the protection first.</li>
  </ul>
</div>
"""
def howto():
    css = tokens + EXTRA_TOKENS + BASE_CSS
    body = '<div class="wrap narrow">\n%s\n%s\n<p style="margin-top:28px"><a class="pbtn" href="index.html#tool">Split a PDF</a></p>\n%s\n</div>\n' % (header('how-to.html'), HOWTO, footer())
    return doc(SEO_TITLE['how-to.html'], DESC['how-to.html'], css, body, '', 'how-to.html')

# ---------- ABOUT ----------
ABOUT = """
<section class="page-hero"><h1>About Split PDF by Text</h1><p>A small free tool for one common job.</p></section>
<div class="prose">
  <h2>Why it exists</h2>
  <p>Accounting and payroll programs love to export one big PDF with hundreds of invoices or payslips in it. Splitting it by hand means scrolling, noting page numbers and typing file names, over and over. This tool finds the places to split from the text on the pages and names the files for you.</p>
  <h2>What it does</h2>
  <p>It reads the text layer of your PDF in the browser, finds every page with the text you choose (or every change of the text in one spot), and makes a new PDF for each document, named from the text it found. The pages are copied as they are, so text stays sharp and searchable. All the files come back in one zip.</p>
  <h2>What it does not do</h2>
  <ul>
    <li>It does not read scanned pages. A PDF that is only pictures needs OCR (text recognition) first.</li>
    <li>It does not change the pages themselves: no cropping, rotating or compressing.</li>
    <li>It does not split on bookmarks, blank pages or page size.</li>
    <li>It cannot open PDFs that are protected with a password or locked against changes.</li>
  </ul>
  <h2>Who makes it</h2>
  <p>One person makes and looks after this site. It is a small project, kept simple on purpose.</p>
  <h2>Your files</h2>
  <p>Your PDF is processed in your browser and is never uploaded. The <a href="privacy.html">privacy page</a> explains what the site does and does not store.</p>
  <h2>Get in touch</h2>
  <p>Questions, bug reports or ideas are welcome. Use the <button type="button" class="linkbtn" data-contact style="font-size:inherit;color:var(--accent)">Contact</button> button and your message goes straight to us.</p>
</div>
"""
def about():
    css = tokens + EXTRA_TOKENS + BASE_CSS
    body = '<div class="wrap narrow">\n%s\n%s\n%s\n</div>\n' % (header('about.html'), ABOUT, footer())
    return doc(SEO_TITLE['about.html'], DESC['about.html'], css, body, '', 'about.html')

# ---------- PRIVACY ----------
PRIV = """
<section class="page-hero"><h1>Privacy</h1><p>Short version: your PDF stays on your device.</p></section>
<div class="prose">
  <p class="meta">Last updated: December 27, 2026</p>
  <h2>Your files</h2>
  <p>Split PDF by Text reads your PDF, searches its text and makes the new files inside your browser. Your PDF is not uploaded, sent to a server or kept by this site. When you close or refresh the page, it is gone from the page.</p>
  <h2>What is saved on your device</h2>
  <p>The page remembers your settings in your browser so you do not have to enter them again: the number of pages for Every N pages, the advanced options and the preview size. The text you type to look for and the spot you mark are not saved, so each visit starts fresh. Your PDF, its text and your file names are not saved either. This stays on your device and is not sent anywhere. This site does not set cookies of its own.</p>
  <h2>Other services</h2>
  <p>The fonts and the open-source code libraries that read and build PDFs (pdf.js and pdf-lib) are served from this site itself, so your browser does not fetch them from anyone else. The only outside service the page talks to is the contact form, and only when you send a message.</p>
  <h2>Analytics and ads</h2>
  <p>This site is hosted on Cloudflare, which can count visits for us (page views, the country a visit came from, which page was opened) using its privacy-focused web analytics. It does not use cookies and does not follow you across other sites. We do not run any other analytics and the site shows no ads. If that changes, this page will be updated first to say what is used and how you can opt out.</p>
  <h2>If you contact us</h2>
  <p>The Contact form sends us your message, the topic you chose, and your email address only if you type one in. We use it to read and reply to you, and we do not share it or add it to any list. The message is delivered by a third-party form service. Please do not put anything private in it, and never include your files.</p>
</div>
"""
def privacy():
    css = tokens + EXTRA_TOKENS + BASE_CSS
    body = '<div class="wrap narrow">\n%s\n%s\n%s\n</div>\n' % (header('privacy.html'), PRIV, footer())
    return doc(SEO_TITLE['privacy.html'], DESC['privacy.html'], css, body, '', 'privacy.html')


OUT = os.path.join(HERE, '..', '..', 'public', SLUG)
os.makedirs(OUT, exist_ok=True)
BUILD = [('index.html', home), ('how-to.html', howto), ('about.html', about), ('privacy.html', privacy)]
for name, fn in BUILD:
    open(os.path.join(OUT, name), 'w').write(fn())
print('built %s into public/%s:' % (NAME, SLUG), [n for n, _ in BUILD])
