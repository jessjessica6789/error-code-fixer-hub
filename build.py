#!/usr/bin/env python3
"""Compile data.csv into a static tech-support site in ./dist (standard library only)."""
import csv, datetime, hashlib, html, json, math, os, urllib.parse

BASE_URL = "https://error-code-fixer-hub.onrender.com"  # change for a custom domain
ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
CURRENT_YEAR = datetime.date.today().year
TODAY_ISO = datetime.date.today().isoformat()

CONFIG = dict(brand="Error Code Fixer Hub", tagline="Find the error. Fix it step by step.",
    domain=BASE_URL, affiliate="", partner="", support="", ad="",
    promo=f"FIX{CURRENT_YEAR}", accent="#3563e9", theme="light")

# Accepted CSV column names (first non-empty one wins)
ALIASES = {
    "slug": ["slug"], "software": ["software", "software_name", "software_or_os", "platform", "os"],
    "code": ["error_code", "code"], "title": ["title", "error_title", "error_name"],
    "category": ["tech_category", "category"], "desc": ["description", "summary", "meta_description"],
    "cause": ["cause", "root_cause", "causes"], "steps": ["fix_steps", "steps", "solution"],
    "cmd": ["terminal_or_command_fix", "command"], "verified": ["verified_date", "last_verified"],
}
DEFAULT_STEPS = [
    "Write down the exact error message and what you were doing when it appeared.",
    "Restart the application and the device, then try the same action again.",
    "Install pending updates for the software, operating system and drivers.",
    "If the error remains, back up your data and contact the vendor's support.",
]

esc = lambda s: html.escape(str(s), quote=True)
url = lambda slug: "/p/" + urllib.parse.quote(slug) + ".html"

def slugify(text):
    out = "".join(c if c.isascii() and c.isalnum() else "-" for c in text.lower())
    return "-".join(p for p in out.split("-") if p)[:90]

def load():
    rows, seen = [], set()
    with open(os.path.join(ROOT, "data.csv"), encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            raw = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items() if k}
            r = {key: next((raw[n] for n in names if raw.get(n)), "") for key, names in ALIASES.items()}
            if not (r["code"] or r["title"]):
                continue
            r["software"] = r["software"] or "General"
            r["category"] = r["category"] or "General"
            r["title"] = r["title"] or f'{r["software"]} error {r["code"]}'
            r["code"] = r["code"] or r["title"]
            r["desc"] = r["desc"] or f'How to troubleshoot {r["code"]} in {r["software"]}.'
            steps = [raw[f"step_{i}"] for i in range(1, 9) if raw.get(f"step_{i}")]
            r["steps"] = steps or [s.strip() for s in r["steps"].split("|") if s.strip()] or DEFAULT_STEPS
            slug = slugify(r["slug"] or f'{r["software"]}-{r["code"]}') or "error"
            if slug in seen:
                slug += "-" + hashlib.sha1((r["title"] + str(len(rows))).encode()).hexdigest()[:8]
            seen.add(slug)
            r["slug"] = slug
            rows.append(r)
    if not rows:
        raise SystemExit("data.csv has no usable rows (need error_code or title).")
    return rows

CSS = """
:root{--accent:#3563e9;--bg:#f5f7fa;--card:#fff;--ink:#152033;--mute:#5b687c;--line:#dbe1ea}
:root[data-theme=dark]{--bg:#0f1724;--card:#172235;--ink:#e8edf5;--mute:#9aa8bd;--line:#2a374d;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}header{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--card) 82%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.bar,main,footer{max-width:1040px;margin:auto;padding:12px 18px}.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.brand{font-weight:750;text-decoration:none;color:var(--ink);margin-right:auto}
h1{font-size:clamp(1.7rem,5vw,2.8rem);line-height:1.15;letter-spacing:-.025em}h2{font-size:1.3rem;margin:36px 0 12px}
.code{font:700 clamp(1.4rem,6vw,3rem)/1.2 ui-monospace,Consolas,monospace;color:var(--accent);overflow-wrap:anywhere}
input,select,textarea,button,.btn{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;max-width:100%}
button,.btn{cursor:pointer;text-decoration:none;display:inline-block}.primary{background:var(--accent);border-color:var(--accent);color:#fff}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:18px 0}
.grid{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));padding:0;list-style:none}
.grid a{display:block;height:100%;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;text-decoration:none;color:var(--ink)}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.mute{color:var(--mute);font-size:.9rem}
#q{width:min(320px,100%)}#hits{width:100%;margin:0;padding:0;list-style:none;max-height:50vh;overflow:auto}#hits a{display:block;padding:7px}
pre{overflow:auto;background:#0b1220;color:#dce7fa;padding:16px;border-radius:10px;white-space:pre-wrap;overflow-wrap:anywhere}
progress{width:100%;accent-color:var(--accent)}label.step{display:flex;gap:10px;padding:10px 0;border-bottom:1px solid var(--line)}
input:checked+span{color:var(--mute);text-decoration:line-through}summary{cursor:pointer;padding:10px 0;font-weight:600}
input[type=range]{width:100%;accent-color:var(--accent);padding:0}
dialog{color:var(--ink);background:var(--bg);border:0;padding:20px;margin:0 0 0 auto;height:100%;max-height:100%;width:min(520px,100%);max-width:100%;overflow:auto}
#studio{width:100%}#studio form{max-width:640px;margin:auto}#studio label{display:block;margin:10px 0}#studio input:not([type=color]),#studio select,#studio textarea{display:block;width:100%}
@media print{header,footer,dialog,.noprint{display:none!important}body{background:#fff;color:#000}pre{background:#fff;color:#000;border:1px solid #999}.panel{border:0;padding:0}}
"""

JS = r"""
(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}};
const put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const cfg={...window.DEFAULTS,...(window.SITE_CONFIG||{}),...get('preview',{})};
const safe=u=>/^https?:\/\//i.test(u||'')?u:'';
const theme=t=>document.documentElement.dataset.theme=t;
function apply(){
  $$('[data-brand]').forEach(e=>e.textContent=cfg.brand);
  $$('[data-tagline]').forEach(e=>e.textContent=cfg.tagline);
  $$('[data-promo]').forEach(e=>e.textContent=cfg.promo);
  $$('[data-link]').forEach(a=>{const u=safe(cfg[a.dataset.link]);a.hidden=!u;if(u)a.href=u});
  document.documentElement.style.setProperty('--accent',cfg.accent);
  theme(get('theme',cfg.theme));
  $$('.ad').forEach(e=>{e.textContent='';if(cfg.ad)e.append(document.createRange().createContextualFragment(cfg.ad))});
  document.title=document.title.split(' | ')[0]+' | '+cfg.brand;
}
apply();
$$('.year').forEach(e=>e.textContent=new Date().getFullYear());
$('#mode').onclick=()=>{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';put('theme',t);theme(t)};

async function copy(text,btn){const old=btn.textContent;try{await navigator.clipboard.writeText(text);btn.textContent='Copied'}catch(e){btn.textContent='Select and copy manually'}setTimeout(()=>btn.textContent=old,1800)}
$('#copycmd')?.addEventListener('click',e=>copy($('#cmd').textContent,e.target));
$('#copypromo')?.addEventListener('click',e=>copy(cfg.promo,e.target));

let data;const load=()=>data||=fetch('/search-index.json').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(e=>{data=null;return[]});
const href=s=>'/p/'+encodeURIComponent(s)+'.html';
function link(title,slug){const li=document.createElement('li'),a=document.createElement('a');a.href=href(slug);a.textContent=title;li.append(a);return li}
$('#q').oninput=async e=>{const words=e.target.value.toLowerCase().trim().split(/\s+/).filter(Boolean),all=await load();
  const found=words.length?all.filter(r=>words.every(w=>(r[0]+' '+r[1]+' '+r[2]).toLowerCase().includes(w))).slice(0,12):[];
  $('#hits').replaceChildren(...found.map(r=>link(r[0],r[3])));
  if(words.length&&!found.length)$('#hits').textContent='No matches. Try the error code or software name.'};
const sw=$('#sw'),ec=$('#ec');
if(sw)load().then(all=>{
  [...new Set(all.map(r=>r[2]))].sort().forEach(s=>sw.add(new Option(s,s)));
  sw.onchange=()=>{ec.length=1;all.filter(r=>r[2]===sw.value).forEach(r=>ec.add(new Option(r[1],r[3])));ec.disabled=!sw.value};
  ec.onchange=()=>{if(ec.value)location.href=href(ec.value)}});

// Estimate only. Exchange factors are rough and fixed.
const FX={USD:[1,'$'],EUR:[.92,'€'],GBP:[.79,'£'],INR:[85,'₹'],AED:[3.67,'AED ']};
function calc(){const n=+$('#users').value,r=+$('#rate').value,[f,s]=FX[$('#cur').value],h=n*(1.5-.25);
  $('#un').textContent=n;$('#rn').textContent=s+Math.round(r*f).toLocaleString();
  $('#saved').textContent=s+Math.round(h*r*f).toLocaleString()+' and '+h.toFixed(1)+' hours'}
if($('#users')){['#users','#rate','#cur'].forEach(i=>$(i).oninput=calc);calc()}

const boxes=$$('.step input'),key='steps:'+location.pathname;
if(boxes.length){const done=get(key,[]);const show=()=>{const p=Math.round(boxes.filter(b=>b.checked).length/boxes.length*100);$('#prog').value=p;$('#pct').textContent=p+'% of steps checked'};
  boxes.forEach((b,i)=>{b.checked=!!done[i];b.onchange=()=>{put(key,boxes.map(x=>x.checked));show()}});show()}
$('#print')?.addEventListener('click',()=>print());

const drawSaved=()=>{const s=get('saved',[]);$('#savedlist').replaceChildren(...s.map(x=>link(x[0],x[1])));if(!s.length)$('#savedlist').textContent='Nothing saved yet. Use “Save this fix” on a guide.'};
$('#opensaved').onclick=()=>{drawSaved();$('#drawer').showModal()};
$('#save')?.addEventListener('click',e=>{const b=e.target,s=get('saved',[]).filter(x=>x[1]!==b.dataset.slug);s.unshift([b.dataset.title,b.dataset.slug]);put('saved',s);b.textContent='Saved'});

const form=$('#studio form');
const read=()=>Object.fromEntries(new FormData(form));
function studio(){for(const k in window.DEFAULTS)if(form.elements[k])form.elements[k].value=cfg[k];$('#studio').showModal()}
$$('.owner').forEach(b=>b.onclick=studio);
$('#preview').onclick=()=>{Object.assign(cfg,read());put('preview',read());try{localStorage.removeItem('theme')}catch(e){}apply()};
$('#reset').onclick=()=>{try{localStorage.removeItem('preview')}catch(e){}location.reload()};
$('#download').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['window.SITE_CONFIG='+JSON.stringify(read(),null,2)+';\n'],{type:'text/javascript'}));a.download='config.js';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
if(new URLSearchParams(location.search).get('admin')==='1')studio();
})();
"""

def field(name, label, kind="text"):
    return f'<label>{label}<input name="{name}" type="{kind}"></label>'

STUDIO = ('<dialog id="studio"><form method="dialog"><button>Close</button><h2>Owner Studio</h2>'
    '<p class="mute">Preview changes this browser only. To publish, download config.js, put it next to build.py and redeploy.</p>'
    + field("brand", "Brand name") + field("tagline", "Tagline") + field("domain", "Custom domain URL", "url")
    + field("affiliate", "Repair or software affiliate link", "url") + field("partner", "VPN or cloud partner link", "url")
    + field("support", "IT support or WhatsApp URL", "url")
    + '<label>Ad or banner HTML<textarea name="ad" rows="4"></textarea></label>'
    + field("promo", "Promo code") + field("accent", "Accent color", "color")
    + '<label>Default theme<select name="theme"><option value="light">Light</option><option value="dark">Dark</option></select></label>'
    + '<div class="row"><button type="button" class="primary" id="preview">Apply live preview</button>'
    '<button type="button" id="download">Download config.js</button><button type="button" id="reset">Reset preview</button></div></form></dialog>')

def write(path, text):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj).replace("<", "\\u003c") + "</script>"

def crumbs(items):
    nav = " / ".join(f'<a href="{esc(u)}">{esc(n)}</a>' for n, u in items)
    schema = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": BASE_URL + u} for i, (n, u) in enumerate(items, 1)]}
    return f'<nav class="mute" aria-label="Breadcrumb">{nav}</nav>' + ld(schema)

def calculator():
    return ('<section class="panel noprint"><h2>Downtime savings estimate</h2>'
        '<label>Affected users: <b id="un"></b><input id="users" type="range" min="1" max="50" value="5"></label>'
        '<label>Hourly downtime cost: <b id="rn"></b><input id="rate" type="range" min="20" max="200" value="60"></label>'
        '<label>Currency <select id="cur"><option value="USD">USD $</option><option value="EUR">EUR €</option><option value="GBP">GBP £</option><option value="INR">INR ₹</option><option value="AED">AED</option></select></label>'
        '<p>Possible saving: <strong id="saved"></strong></p>'
        '<p class="mute">Illustration, not a guarantee: assumes 1.5 hours per user unaided and 0.25 with a guide, at approximate exchange rates.</p>'
        '<div class="row"><span>Promo code <b data-promo></b></span><button id="copypromo">Copy code</button>'
        '<a class="btn primary" data-link="affiliate" rel="sponsored nofollow noopener" target="_blank" hidden>View repair tool</a>'
        '<a class="btn" data-link="partner" rel="sponsored nofollow noopener" target="_blank" hidden>View VPN / cloud partner</a>'
        '<a class="btn" data-link="support" rel="noopener" target="_blank" hidden>Contact IT support</a></div>'
        '<p class="mute">Partner links may earn us a commission.</p></section><div class="ad noprint"></div>')

def page(path, title, desc, body):
    canon = BASE_URL + "/" + ("" if path == "index.html" else urllib.parse.quote(path))
    defaults = json.dumps(CONFIG).replace("<", "\\u003c")
    write(path, f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | {esc(CONFIG["brand"])}</title>
<meta name="description" content="{esc(desc[:155])}"><link rel="canonical" href="{esc(canon)}">
<meta property="og:title" content="{esc(title)}"><meta property="og:url" content="{esc(canon)}"><style>{CSS}</style></head><body>
<header><div class="bar"><a class="brand" href="/" data-brand>{esc(CONFIG["brand"])}</a>
<input id="q" type="search" placeholder="Search error code or software" aria-label="Search errors">
<a href="/all-pages.html">All fixes</a><button id="opensaved">Saved</button><button id="mode" aria-label="Toggle dark mode">◐</button>
<button class="owner">⚙️ Owner Studio</button><ul id="hits"></ul></div></header>
<main>{body}</main>
<footer class="mute">© <span class="year">{CURRENT_YEAR}</span> <span data-brand></span>. <span data-tagline></span>
<button class="owner">⚙️ Owner Studio</button></footer>
<dialog id="drawer"><form method="dialog"><button>Close</button></form><h2>Saved fixes</h2><ul id="savedlist"></ul></dialog>
{STUDIO}<script>window.DEFAULTS={defaults}</script><script src="/config.js"></script><script>{JS}</script></body></html>''')

def cards(rows):
    return '<ul class="grid">' + "".join(
        f'<li><a href="{url(r["slug"])}"><b>{esc(r["code"])}</b><br>{esc(r["title"])}<br><span class="mute">{esc(r["software"])}</span></a></li>'
        for r in rows) + "</ul>"

FINDER = ('<section class="panel"><h2>Find your error</h2><div class="row">'
    '<select id="sw" aria-label="Software or OS"><option value="">Select software or OS</option></select>'
    '<select id="ec" aria-label="Error code" disabled><option value="">Select error code</option></select></div></section>')

def article(r, cat_url, related, prev, nxt):
    code, soft, slug = r["code"], r["software"], r["slug"]
    faq = [
        (f"What does {code} mean?", r["desc"]),
        (f"What causes {code} in {soft}?", r["cause"] or "Causes vary. Check recent updates, settings, permissions and connectivity."),
        ("How do I fix it?", " ".join(r["steps"])),
        ("Should I back up first?", "Yes. Back up important data before changing system settings or running commands."),
        ("What if the error remains?", "Record the message and the steps you tried, then contact the vendor or your IT team."),
    ]
    trail = crumbs([("Home", "/"), (r["category"], cat_url), ("All fixes", "/all-pages.html"), (code, url(slug))])
    stamp = f'Fix verified: {esc(r["verified"])}' if r["verified"] else f"Page updated: {TODAY_ISO}"
    checks = "".join(f'<label class="step"><input type="checkbox"><span>{esc(s)}</span></label>' for s in r["steps"])
    cmd = (f'<h2>Terminal command</h2><p class="mute">Read it and confirm it applies to your system before running it.</p>'
           f'<pre id="cmd">{esc(r["cmd"])}</pre><button id="copycmd" class="noprint">Copy command</button>') if r["cmd"] else ""
    schema = ld({"@context": "https://schema.org", "@graph": [
        {"@type": "TechArticle", "headline": r["title"], "description": r["desc"], "dateModified": TODAY_ISO, "mainEntityOfPage": BASE_URL + url(slug)},
        {"@type": "HowTo", "name": f"How to fix {code} in {soft}", "step": [{"@type": "HowToStep", "position": i, "text": s} for i, s in enumerate(r["steps"], 1)]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]})
    pager = "".join(f'<a class="btn" href="{url(x["slug"])}">{label}: {esc(x["code"])}</a>' for label, x in (("Previous", prev), ("Next", nxt)) if x)
    body = (f'{trail}<p class="code">{esc(code)}</p><h1>{esc(r["title"])}</h1><p>{esc(r["desc"])}</p><p class="mute">{esc(soft)}. {stamp}</p>'
        f'<section class="panel"><h2>Troubleshooting checklist</h2><progress id="prog" max="100" value="0"></progress><p id="pct"></p>{checks}{cmd}'
        f'<div class="row noprint"><button id="print">Export incident report (PDF)</button><button id="save" data-slug="{esc(slug)}" data-title="{esc(r["title"])}">Save this fix</button></div></section>'
        + calculator() + '<h2>Common questions</h2>'
        + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
        + f'<div class="noprint"><h2>Related guides</h2>{cards(related)}<div class="row">{pager}</div></div>' + schema)
    page(f"p/{slug}.html", r["title"], r["desc"], body)

def main():
    rows = load()
    # Remove old output so deleted rows do not stay online
    for folder, dirs, files in os.walk(DIST, topdown=False):
        for name in files:
            os.remove(os.path.join(folder, name))
        for name in dirs:
            os.rmdir(os.path.join(folder, name))
    cats = {}
    for r in rows:
        cats.setdefault(r["category"], []).append(r)
    cat_slugs, used = {}, set()
    for name in sorted(cats):
        s = slugify(name) or "category"
        if s in used:
            s += "-" + hashlib.sha1(name.encode()).hexdigest()[:8]
        used.add(s)
        cat_slugs[name] = s
    cat_url = lambda c: f"/category/{cat_slugs[c]}.html"
    where = {r["slug"]: (group, i) for group in cats.values() for i, r in enumerate(group)}

    for i, r in enumerate(rows):
        group, j = where[r["slug"]]
        related = [group[(j + k) % len(group)] for k in range(1, min(7, len(group)))]
        article(r, cat_url(r["category"]), related, rows[i - 1] if i else None, rows[i + 1] if i + 1 < len(rows) else None)

    nav = '<div class="row">' + "".join(f'<a class="btn" href="{cat_url(c)}">{esc(c)} ({len(cats[c])})</a>' for c in cat_slugs) + "</div>"
    showcase = "".join(f'<h2><a href="{cat_url(c)}">{esc(c)}</a></h2>{cards(cats[c][:4])}' for c in cat_slugs)
    page("index.html", "Error code fixes and diagnostics", CONFIG["tagline"],
         f'<h1 data-tagline>{esc(CONFIG["tagline"])}</h1><p>{len(rows):,} troubleshooting guides.</p>' + FINDER + nav + showcase + calculator())
    for c, group in cats.items():
        page(cat_url(c)[1:], f"{c} error fixes", f"Troubleshooting guides for {c} errors.",
             crumbs([("Home", "/"), (c, cat_url(c))]) + f"<h1>{esc(c)} error fixes</h1>" + FINDER + cards(group)
             + '<p><a href="/all-pages.html">Browse all fixes</a></p>' + calculator())
    page("all-pages.html", "All error fixes", "Complete index of error code guides.",
         crumbs([("Home", "/"), ("All fixes", "/all-pages.html")]) + "<h1>All error fixes</h1>" + nav + cards(rows) + calculator())

    write("search-index.json", json.dumps([[r["title"], r["code"], r["software"], r["slug"]] for r in rows], separators=(",", ":")))
    custom = os.path.join(ROOT, "config.js")
    if os.path.exists(custom):
        with open(custom, encoding="utf-8") as f:
            write("config.js", f.read())
    else:
        write("config.js", "window.SITE_CONFIG={};\n")

    urls = [BASE_URL + "/", BASE_URL + "/all-pages.html"] + [BASE_URL + cat_url(c) for c in cats] + [BASE_URL + url(r["slug"]) for r in rows]
    head = '<?xml version="1.0" encoding="UTF-8"?>'
    ns = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
    index = []
    for n in range(math.ceil(len(urls) / 2000)):
        chunk = urls[n * 2000:(n + 1) * 2000]
        write(f"sitemap-{n + 1}.xml", f"{head}<urlset {ns}>" + "".join(f"<url><loc>{esc(u)}</loc><lastmod>{TODAY_ISO}</lastmod></url>" for u in chunk) + "</urlset>")
        index.append(f"<sitemap><loc>{BASE_URL}/sitemap-{n + 1}.xml</loc><lastmod>{TODAY_ISO}</lastmod></sitemap>")
    write("sitemap.xml", f"{head}<sitemapindex {ns}>{''.join(index)}</sitemapindex>")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")
    write("_redirects", "/home / 301\n/sitemap_index.xml /sitemap.xml 301\n")
    print(f"Built {len(rows):,} guides in {DIST}")

if __name__ == "__main__":
    main()


# GOOGLE_SEARCH_CONSOLE_POST_BUILD_INJECTION
from pathlib import Path as _GSCPath
import re as _GSCRe

_gsc_index = _GSCPath("dist/index.html")
if _gsc_index.exists():
    _gsc_html = _gsc_index.read_text(encoding="utf-8")
    _gsc_tag = '<meta name="google-site-verification" content="' + 'bNEd929pKWnv3eiyLRpK56n4W0SSEIggL_geAzB2jk4' + '" />'
    _gsc_html = _GSCRe.sub(
        r'<meta\s+name=["\']google-site-verification["\'][^>]*>\s*',
        '', _gsc_html, flags=_GSCRe.I
    )
    if not _GSCRe.search(r'</head>', _gsc_html, flags=_GSCRe.I):
        raise SystemExit("ERROR: Homepage closing </head> not found")
    _gsc_html = _GSCRe.sub(
        r'</head>', lambda m: _gsc_tag + '\n' + m.group(0),
        _gsc_html, count=1, flags=_GSCRe.I
    )
    _gsc_index.write_text(_gsc_html, encoding="utf-8")
    print("Google verification tag inserted into homepage.")
