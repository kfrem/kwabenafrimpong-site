#!/usr/bin/env python3
"""Builds kwabenafrimpong.com from src/content/*.md.

Only articles whose front matter says `status: published` are built.
Every article stays a draft until Onyameadamfo has reviewed and approved it.

Usage:
  python src/build.py            # build the live site into the repository root
  python src/build.py --preview  # same, but links end in index.html (for local preview)
"""
import html, os, re, sys, datetime
from email.utils import format_datetime
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "src", "content")
PREVIEW = "--preview" in sys.argv

SITE = {
    "name": "Kwabena Frimpong",
    "signature": "O. K. Frimpong",
    "signline": "A labourer in the harvest",
    "url": "https://kwabenafrimpong.com",
    "tagline": "Christian writing on God, work and food.",
}
SECTIONS = [
    ("god", "Heaven", "God", "Faith, Scripture, prayer, suffering, sacrifice and the Cross."),
    ("work", "Hands", "Work", "Labour, discipline, usefulness, vocation, leadership and technology."),
    ("food", "Harvest", "Food", "Agriculture, food security and sovereignty, the table and the Eucharist."),
]
SEC = {k: (t, d) for k, t, _, d in SECTIONS}
FONTS = "https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital,wght@0,400;0,700;1,400&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap"
esc = html.escape


# ---------- content ----------
def load_articles():
    out = []
    if not os.path.isdir(CONTENT):
        return out
    for fn in sorted(os.listdir(CONTENT)):
        if not fn.endswith(".md"):
            continue
        raw = open(os.path.join(CONTENT, fn), encoding="utf-8").read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m:
            continue
        meta = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        if meta.get("status", "draft").lower() != "published":
            continue  # drafts are never built
        meta.setdefault("slug", fn[:-3])
        meta.setdefault("lang", "en")
        meta["body"] = markdown.markdown(m.group(2), extensions=["tables", "sane_lists"])
        meta["words"] = len(re.sub(r"<[^>]+>", " ", meta["body"]).split())
        out.append(meta)
    out.sort(key=lambda a: a.get("date", ""), reverse=True)
    return out


def nice_date(d, lang="en"):
    try:
        dt = datetime.date.fromisoformat(d)
    except ValueError:
        return d
    if lang == "fr":
        months = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
        return f"{dt.day} {months[dt.month-1]} {dt.year}"
    return f"{dt.day} {dt.strftime('%B')} {dt.year}"


def count_label(n):
    return "Coming soon" if n == 0 else f"{n} article{'s' if n != 1 else ''}"


# ---------- links ----------
def link(depth, path):
    """Relative link from a page `depth` folders deep to a site path like 'god/' or ''."""
    up = "../" * depth
    if PREVIEW and (path == "" or path.endswith("/")):
        path += "index.html"
    return (up + path) or "./"


# ---------- templates ----------
def page(depth, title, desc, body, current="", lang="en", canonical=""):
    full = f"{title} | {SITE['name']}" if title != SITE["name"] else title
    navl = [("", "Home")] + [(k + "/", t) for k, t, _, _ in SECTIONS] + [("about/", "About")]
    nav = "".join(
        f'<a href="{link(depth, p)}"{" aria-current=\"page\"" if p.rstrip("/") == current else ""}>{t}</a>'
        for p, t in navl
    )
    foot = "".join(f'<a href="{link(depth, k + "/")}">{t}</a>' for k, t, _, _ in SECTIONS)
    can = f'<link rel="canonical" href="{SITE["url"]}/{canonical}">' if not PREVIEW else ""
    return f"""<!DOCTYPE html>
<html lang="{'fr' if lang == 'fr' else 'en-GB'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
{can}
<link rel="icon" href="{link(depth, 'assets/favicon.svg')}" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])}" href="{link(depth, 'feed.xml')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{link(depth, 'assets/style.css')}">
</head>
<body>
<header class="top"><div class="wrap">
<a class="name" href="{link(depth, '')}">{esc(SITE['name'])}</a>
<nav aria-label="Main">{nav}</nav>
</div></header>
<main>
{body}
</main>
<footer class="band"><div class="wrap">
<p>&copy; {datetime.date.today().year} {esc(SITE['name'])}. All rights reserved.</p>
<nav aria-label="Sections">{foot}<a href="{link(depth, 'about/')}">About</a><a href="{link(depth, 'feed.xml')}">RSS</a></nav>
</div></footer>
</body>
</html>
"""


def post_list(depth, items, empty_title, empty_text):
    if not items:
        return f'<p class="empty"><strong>{esc(empty_title)}</strong>{esc(empty_text)}</p>'
    rows = "".join(
        f'<a class="post" href="{link(depth, "articles/" + a["slug"] + "/")}" lang="{a["lang"]}">'
        f'<time datetime="{esc(a.get("date",""))}">{esc(nice_date(a.get("date",""), a["lang"]))}</time>'
        f'<div><h3>{esc(a["title"])}</h3><p>{esc(a.get("summary",""))}</p></div></a>'
        for a in items
    )
    return f'<div class="posts">{rows}</div>'


def hero_svg():
    stalks = []
    for i in range(150):
        x = (i * 8.3 + (i * 37 % 11)) % 1210 - 5
        h = 90 + (i * 53 % 70)
        top = 520 - h
        lean = ((i * 29 % 9) - 4) * 2
        c = "#d9a441" if i % 3 else "#f0c86a"
        s = f'<path d="M{x:.1f} 520 Q{x+lean/2:.1f} {top+h/2:.1f} {x+lean:.1f} {top}" stroke="#8a6224" stroke-width="2" fill="none"/>'
        for k in range(4):
            yy = top + k * 7
            s += (f'<ellipse cx="{x+lean-3:.1f}" cy="{yy}" rx="3" ry="6" fill="{c}" transform="rotate(-20 {x+lean-3:.1f} {yy})"/>'
                  f'<ellipse cx="{x+lean+3:.1f}" cy="{yy+3}" rx="3" ry="6" fill="{c}" transform="rotate(20 {x+lean+3:.1f} {yy+3})"/>')
        stalks.append(s)
    return f"""<svg viewBox="0 0 1200 520" preserveAspectRatio="xMidYMax slice" role="img" aria-label="A wheat field at dawn with a cross on a distant hill">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e3b39"/><stop offset="1" stop-color="#c98f3a"/></linearGradient>
<linearGradient id="field" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b78630"/><stop offset="1" stop-color="#5b3f14"/></linearGradient></defs>
<rect width="1200" height="520" fill="url(#sky)"/>
<circle cx="880" cy="330" r="150" fill="#f6d68c" opacity=".12"/><circle cx="880" cy="330" r="92" fill="#f6d68c" opacity=".9"/>
<path d="M0 330 C180 290 320 300 470 320 S760 300 900 318 1100 296 1200 306 V520 H0Z" fill="#6f8c7a" opacity=".55"/>
<path d="M0 360 C150 330 300 336 430 352 S700 322 820 312 C900 304 960 318 1040 336 S1150 350 1200 344 V520 H0Z" fill="#3d5a4c"/>
<g fill="#1d2a24"><rect x="836" y="244" width="7" height="70" rx="1"/><rect x="820" y="262" width="39" height="7" rx="1"/></g>
<path d="M0 392 C200 376 420 384 620 394 S1000 380 1200 388 V520 H0Z" fill="url(#field)"/>
{''.join(stalks)}
</svg>"""


# ---------- write ----------
def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def build():
    arts = load_articles()

    # remove article folders that are no longer published
    adir = os.path.join(ROOT, "articles")
    keep = {a["slug"] for a in arts}
    if os.path.isdir(adir):
        for d in os.listdir(adir):
            if d not in keep:
                for r, ds, fs in os.walk(os.path.join(adir, d), topdown=False):
                    for f in fs: os.remove(os.path.join(r, f))
                    os.rmdir(r)

    # home
    cards = "".join(
        f'<a class="card" href="{link(0, k + "/")}"><span class="kind">{g}</span><h3>{t}</h3><p>{d}</p>'
        f'<span class="count">{count_label(sum(1 for a in arts if a.get("section") == k))}</span></a>'
        for k, t, g, d in SECTIONS
    )
    home = f"""<section class="hero">{hero_svg()}<div class="text"><div>
<h1>{esc(SITE['name'])}</h1><p>{esc(SITE['tagline'])}</p></div></div></section>
<section class="sections band"><div class="wrap"><h2>Sections</h2><div class="cards">{cards}</div></div></section>
<section class="latest list band"><div class="wrap"><h2>Latest writings</h2>
{post_list(0, arts[:10], "The first articles are coming soon.", " New writing will appear here as soon as it is published.")}
</div></section>"""
    write("index.html", page(0, SITE["name"], SITE["tagline"], home, current="", canonical=""))

    # sections
    for k, t, g, d in SECTIONS:
        items = [a for a in arts if a.get("section") == k]
        body = f"""<section class="head band"><div class="wrap"><p class="meta">{g}</p><h1>{t}</h1><p>{d}</p></div></section>
<section class="list band"><div class="wrap">{post_list(1, items, "Nothing here yet.", f" Articles on {g if k == 'god' else g.lower()} will appear here once they are published.")}</div></section>"""
        write(f"{k}/index.html", page(1, t, f"{g}: {d}", body, current=k, canonical=f"{k}/"))

    # about (placeholder until the owner supplies the text)
    about = """<section class="head band"><div class="wrap"><h1>About</h1><p>Kwabena Frimpong, writing as Onyameadamfo.</p></div></section>
<section class="list band"><div class="wrap"><p class="empty"><strong>This page is being prepared.</strong> A full introduction will be added soon.</p></div></section>"""
    write("about/index.html", page(1, "About", "About Kwabena Frimpong.", about, current="about", canonical="about/"))

    # articles
    for a in arts:
        t, _ = SEC.get(a.get("section", ""), ("", ""))
        fr = a["lang"] == "fr"
        mins = max(1, round(a["words"] / 220))
        meta = f'{esc(nice_date(a.get("date",""), a["lang"]))} · {esc(t)} · {mins} min{"" if fr else " read"}'
        alt = (f'<p class="meta"><a href="{link(2, "articles/" + a["alt"] + "/")}">{esc(a.get("altlabel","Other language"))}</a></p>'
               if a.get("alt") else "")
        written = f'<p class="meta">{"Écrit le" if fr else "Written"} {esc(a["written"])}</p>' if a.get("written") else ""
        body = f"""<article>
<header class="head band"><div class="wrap">
<p class="meta"><a href="{link(2, a.get('section','') + '/')}">{esc(t)}</a></p>
<h1>{esc(a['title'])}</h1>{f"<p>{esc(a['subtitle'])}</p>" if a.get('subtitle') else ""}
<p class="meta">{meta}</p>{written}{alt}
</div></header>
<div class="body band"><div class="wrap">
{a['body']}
<p class="sign">{esc(SITE['signature'])}<span>{esc(SITE['signline'])}</span></p>
<div class="tools"><button class="btn" type="button" id="copy">{"Copier le lien" if fr else "Copy link to share"}</button><span id="copied" aria-live="polite"></span></div>
</div></div>
</article>
<script>{{const b=document.getElementById('copy'),s=document.getElementById('copied');b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(location.href);s.textContent='{"Lien copié." if fr else "Link copied."}'}}catch(e){{s.textContent=location.href}}}})}}</script>"""
        write(f"articles/{a['slug']}/index.html",
              page(2, a["title"], a.get("summary", ""), body, current=a.get("section", ""), lang=a["lang"], canonical=f"articles/{a['slug']}/"))

    # 404
    nf = f"""<section class="head band"><div class="wrap"><h1>Page not found</h1><p>The page you were looking for is not here.</p></div></section>
<section class="list band"><div class="wrap"><a class="btn" href="/">Go to the home page</a></div></section>"""
    write("404.html", page(0, "Page not found", "Page not found.", nf).replace('href="./"', 'href="/"').replace('href="assets/', 'href="/assets/').replace('href="feed.xml', 'href="/feed.xml'))

    # feed, sitemap, robots
    now = format_datetime(datetime.datetime.now(datetime.timezone.utc))
    items = ""
    for a in arts[:20]:
        u = f"{SITE['url']}/articles/{a['slug']}/"
        try:
            pd = format_datetime(datetime.datetime.fromisoformat(a["date"]).replace(tzinfo=datetime.timezone.utc))
        except Exception:
            pd = now
        items += (f"<item><title>{esc(a['title'])}</title><link>{u}</link><guid>{u}</guid><pubDate>{pd}</pubDate>"
                  f"<description>{esc(a.get('summary',''))}</description></item>\n")
    write("feed.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{esc(SITE['name'])}</title><link>{SITE['url']}/</link>
<description>{esc(SITE['tagline'])}</description><language>en-gb</language><lastBuildDate>{now}</lastBuildDate>
{items}</channel></rss>
""")
    urls = [""] + [k + "/" for k, _, _, _ in SECTIONS] + ["about/"] + [f"articles/{a['slug']}/" for a in arts]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{SITE['url']}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}/sitemap.xml\n")
    print(f"Built {len(arts)} published article(s); {'preview' if PREVIEW else 'live'} links.")


if __name__ == "__main__":
    build()
