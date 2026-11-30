#!/usr/bin/env python3
"""Tarcza Sieci – generator statycznej strony.

Użycie:  python3 build.py            -> buduje stronę do ./public/
         python3 build.py --serve    -> buduje i uruchamia podgląd http://localhost:8000
"""
import datetime as dt
import html
import json
import math
import os
import re
import shutil
import sys
import tomllib
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

from covers import make_cover, make_hero

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "public"
PLACEHOLDER = "AFFILIATE_URL"
FALLBACK_PARTNER_URL = "https://nordvpn.com/pl/"

THEME_CSS = ["theme-settings.css", "base.css", "custom.css", "component-list-menu.css", "component-menu-drawer.css",
             "component-image-with-text.css", "section-multicolumn.css", "component-slider.css", "component-card.css",
             "component-article-card.css", "section-featured-blog.css", "section-main-blog.css",
             "section-blog-post.css", "collapsible-content.css", "component-accordion.css", "section-footer.css",
             "component-list-social.css", "section-rich-text.css", "tarcza-sections.css", "tarcza.css", "tarcza-palette.css"]
THEME_JS = ["constants.js", "pubsub.js", "global.js", "details-disclosure.js", "sticky-header.js", "animations.js",
            "tarcza.js"]

MONTHS = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
          "sierpnia", "września", "października", "listopada", "grudnia"]


def pl_date(d):
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def slugify(text):
    repl = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
    text = unicodedata.normalize("NFKD", text.translate(repl)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def read_md(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"Brak nagłówka front matter (---) w pliku {path}")
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, m.group(2)


def to_date(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    return dt.date.fromisoformat(str(v))


def render_md(body):
    md = markdown.Markdown(extensions=["extra", "toc", "sane_lists"],
                           extension_configs={"toc": {"slugify": lambda v, s: slugify(v), "toc_depth": "2"}})
    out = md.convert(body)
    # linki zewnętrzne: nowe okno + bezpieczne rel
    out = re.sub(r'<a href="(https?://(?!tarczasieci\.pl)[^"]+)"',
                 r'<a href="\1" target="_blank" rel="noopener"', out)
    # tabele w przewijanym kontenerze (mobile)
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    toc = [{"id": t["id"], "name": html.unescape(t["name"])} for t in md.toc_tokens]
    return out, toc


def word_count(text):
    return len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", text)))


def main():
    cfg = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
    site = cfg["site"]
    base = site["url"].rstrip("/")
    aff = dict(cfg["affiliate"])
    aff["is_placeholder"] = aff["url"].strip() in ("", PLACEHOLDER)
    aff["href"] = FALLBACK_PARTNER_URL if aff["is_placeholder"] else aff["url"].strip()
    if aff["is_placeholder"]:
        print("UWAGA: link partnerski nie jest ustawiony (site.toml -> [affiliate] url). "
              f"Przyciski CTA prowadzą tymczasowo do {FALLBACK_PARTNER_URL}")

    categories = yaml.safe_load((CONTENT / "categories.yml").read_text(encoding="utf-8"))
    cat_by_slug = {c["slug"]: c for c in categories}
    for c in categories:
        c["url"] = f"/blog/kategoria/{c['slug']}/"
        c["posts"] = []

    today = dt.date.today()
    posts = []
    for p in sorted((CONTENT / "posts").glob("*.md")):
        meta, body = read_md(p)
        if meta.get("draft"):
            continue
        meta["date"] = to_date(meta["date"])
        if meta["date"] > today and "--future" not in sys.argv:
            print(f"Pomijam (data w przyszłości): {p.name}")
            continue
        meta["updated"] = to_date(meta.get("updated", meta["date"]))
        meta["slug"] = meta.get("slug") or slugify(meta["title"])
        meta["url"] = f"/blog/{meta['slug']}/"
        meta["html"], meta["toc"] = render_md(body)
        meta["words"] = word_count(meta["html"])
        meta["reading"] = max(1, math.ceil(meta["words"] / 200))
        meta["date_pl"] = pl_date(meta["date"])
        meta["updated_pl"] = pl_date(meta["updated"])
        meta.setdefault("seo_title", meta["title"])
        meta.setdefault("excerpt", meta["description"])
        meta.setdefault("cta", "default")
        meta.setdefault("keywords", [])
        meta.setdefault("faq", [])
        cats = meta.get("categories") or ["porady-vpn"]
        for c in cats:
            if c not in cat_by_slug:
                raise SystemExit(f"{p.name}: nieznana kategoria '{c}'. Dostępne: {', '.join(cat_by_slug)}")
        meta["cats"] = [cat_by_slug[c] for c in cats]
        meta["cat"] = meta["cats"][0]
        meta["cover"] = f"/img/covers/{meta['slug']}.webp"
        meta["og_image"] = f"/img/covers/{meta['slug']}.jpg"
        meta["source"] = p
        posts.append(meta)
    posts.sort(key=lambda x: (x["date"], x["title"]), reverse=True)
    for post in posts:
        for c in post["cats"]:
            c["posts"].append(post)

    pages = []
    for p in sorted((CONTENT / "pages").glob("*.md")):
        meta, body = read_md(p)
        meta["slug"] = meta.get("slug") or p.stem
        meta["url"] = f"/{meta['slug']}/"
        meta["html"], _ = render_md(body)
        meta["updated"] = to_date(meta.get("updated", today))
        pages.append(meta)

    # ---------- przygotowanie katalogu wyjściowego ----------
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    (OUT / "img" / "covers").mkdir(parents=True, exist_ok=True)

    env = Environment(loader=FileSystemLoader(ROOT / "templates"),
                      autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)

    # ---------- zasoby motywu BleameX: jeden plik CSS i jeden JS ----------
    theme = ROOT / "theme"
    css = "\n".join((theme / "css" / f).read_text(encoding="utf-8") for f in THEME_CSS)
    (OUT / "css").mkdir(exist_ok=True)
    (OUT / "css" / "theme.css").write_text(css, encoding="utf-8")
    js = "\n;\n".join((theme / "js" / f).read_text(encoding="utf-8") for f in THEME_JS)
    (OUT / "js").mkdir(exist_ok=True)
    (OUT / "js" / "theme.js").write_text(js, encoding="utf-8")
    import hashlib
    asset_ver = hashlib.md5((css + js).encode() + b"".join(p.read_bytes() for p in sorted((ROOT / "brand").glob("*.png")))).hexdigest()[:8]
    icons = {p.stem: p.read_text(encoding="utf-8").strip() for p in (theme / "icons").glob("*.svg")}
    from markupsafe import Markup
    icon = lambda name: Markup(icons.get(name, ""))
    make_hero(OUT / "img" / "hero-tarcza")

    menu = [{"title": "Blog", "url": "/blog/", "handle": "blog",
             "children": [{"title": "Wszystkie wpisy", "url": "/blog/"}] +
                         [{"title": c["name"], "url": c["url"]} for c in categories]}] + \
           [{"title": c["name"], "url": c["url"], "handle": c["slug"]} for c in categories if c["slug"] in ("oszustwa", "seniorzy")] + \
           [{"title": "O nas", "url": "/o-nas/", "handle": "o-nas"},
            {"title": "Kontakt", "url": "/kontakt/", "handle": "kontakt"}]
    org = {
        "@type": "Organization", "@id": f"{base}/#organization", "name": site["name"],
        "url": base + "/", "slogan": site["slogan"],
        "logo": {"@type": "ImageObject", "url": f"{base}/img/logo-512.png", "width": 512, "height": 512},
        "sameAs": [cfg["social"]["tiktok"], cfg["social"]["x"], cfg["social"]["youtube"]],
    }
    website = {"@type": "WebSite", "@id": f"{base}/#website", "url": base + "/", "name": site["name"],
               "description": site["description"], "inLanguage": "pl-PL",
               "publisher": {"@id": f"{base}/#organization"}}
    env.globals.update(site=site, social=cfg["social"], aff=aff, categories=categories, base=base,
                       year=today.year, asset_ver=asset_ver, icon=icon, menu=menu)

    def crumbs_ld(items):
        return {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": base + u} for i, (n, u) in enumerate(items)]}

    def write(url_path, template, **ctx):
        ld = ctx.pop("ld", [])
        graph = [org, website] + ld
        ctx["jsonld"] = json.dumps({"@context": "https://schema.org", "@graph": graph},
                                   ensure_ascii=False, indent=1).replace("</", "<\\/")
        ctx.setdefault("canonical", base + url_path)
        ctx.setdefault("og_image", base + "/img/og-default.jpg?v=" + asset_ver)
        ctx.setdefault("current_url", url_path)
        ctx.setdefault("is_home", url_path == "/")
        for m in menu:
            m["active"] = any(ch["url"] == url_path for ch in m.get("children", []))
        target = OUT / url_path.lstrip("/")
        if url_path.endswith("/"):
            target = target / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(env.get_template(template).render(**ctx), encoding="utf-8")

    sitemap = []  # (url, lastmod)

    # ---------- strona główna ----------
    write("/", "home.html", title=f"{site['name']} – bezpieczny internet: oszustwa, phishing, porady",
          description=site["description"], posts=posts[:6], page_type="website", ld=[])
    sitemap.append(("/", posts[0]["updated"] if posts else today))

    # ---------- lista bloga (z paginacją) ----------
    per_page = 12

    def paginate(items, base_url, title, desc, heading, intro, crumbs, cat=None):
        n = max(1, math.ceil(len(items) / per_page))
        for i in range(n):
            url = base_url if i == 0 else f"{base_url}strona/{i + 1}/"
            chunk = items[i * per_page:(i + 1) * per_page]
            t = title if i == 0 else f"{title} – strona {i + 1}"
            write(url, "list.html", title=t, description=desc, heading=heading, intro=intro, posts=chunk,
                  current_cat=cat, page_no=i + 1, pages=n, base_url=base_url, crumbs=crumbs, page_type="website",
                  ld=[crumbs_ld(crumbs), {"@type": "CollectionPage", "@id": base + url, "url": base + url,
                                          "name": t, "description": desc, "inLanguage": "pl-PL",
                                          "isPartOf": {"@id": f"{base}/#website"}}])
            sitemap.append((url, chunk[0]["updated"] if chunk else today))

    paginate(posts, "/blog/", f"Blog o bezpieczeństwie w sieci – oszustwa, phishing, porady | {site['name']}",
             "Blog Tarczy Sieci: historie oszustw w internecie i przez telefon, phishing, oszustwo na BLIK, "
             "bezpieczeństwo seniorów i porady o VPN. Czytaj i chroń siebie oraz bliskich.",
             "Blog Tarczy Sieci", "Historie oparte na prawdziwych schematach oszustw – i konkretne sposoby, jak nie dać się oszukać.",
             [("Strona główna", "/"), ("Blog", "/blog/")])
    for c in categories:
        paginate(c["posts"], c["url"], f"{c['title']} | {site['name']}", c["description"], c["name"], c["intro"],
                 [("Strona główna", "/"), ("Blog", "/blog/"), (c["name"], c["url"])], cat=c)

    # ---------- wpisy ----------
    for post in posts:
        make_cover(post["title"], post.get("cover_label") or post["cat"]["name"],
                   OUT / "img" / "covers" / post["slug"], icon=post["cat"]["slug"])
        related = [x for x in posts if x is not post and set(map(id, x["cats"])) & set(map(id, post["cats"]))]
        related += [x for x in posts if x is not post and x not in related]
        crumbs = [("Strona główna", "/"), ("Blog", "/blog/"), (post["cat"]["name"], post["cat"]["url"]),
                  (post["title"], post["url"])]
        article = {
            "@type": "BlogPosting", "@id": base + post["url"] + "#article", "headline": post["title"][:110],
            "description": post["description"], "inLanguage": "pl-PL",
            "image": {"@type": "ImageObject", "url": base + post["og_image"], "width": 1200, "height": 630},
            "datePublished": post["date"].isoformat(), "dateModified": post["updated"].isoformat(),
            "author": {"@type": "Organization", "name": site["name"], "url": base + "/o-nas/"},
            "publisher": {"@id": f"{base}/#organization"},
            "mainEntityOfPage": {"@type": "WebPage", "@id": base + post["url"]},
            "articleSection": post["cat"]["name"], "keywords": ", ".join(post["keywords"]),
            "wordCount": post["words"],
        }
        ld = [crumbs_ld(crumbs), article]
        if post["faq"]:
            ld.append({"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in post["faq"]]})
        write(post["url"], "post.html", title=f"{post['seo_title']} | {site['name']}",
              description=post["description"], post=post, related=related[:3], crumbs=crumbs,
              og_image=base + post["og_image"] + "?v=" + asset_ver, page_type="article", ld=ld)
        sitemap.append((post["url"], post["updated"]))

    # ---------- strony statyczne ----------
    for pg in pages:
        crumbs = [("Strona główna", "/"), (pg["title"], pg["url"])]
        write(pg["url"], "page.html", title=f"{pg.get('seo_title', pg['title'])} | {site['name']}",
              description=pg["description"], page=pg, crumbs=crumbs, page_type="website",
              ld=[crumbs_ld(crumbs), {"@type": "WebPage", "@id": base + pg["url"], "url": base + pg["url"],
                                      "name": pg["title"], "inLanguage": "pl-PL",
                                      "isPartOf": {"@id": f"{base}/#website"}}])
        if not pg.get("noindex"):
            sitemap.append((pg["url"], pg["updated"]))

    # ---------- 404 ----------
    write("/404.html", "404.html", title=f"Nie znaleziono strony | {site['name']}",
          description="Ta strona nie istnieje. Sprawdź najnowsze poradniki Tarczy Sieci.", posts=posts[:3],
          page_type="website", noindex=True, canonical=base + "/404.html")

    # ---------- obrazy domyślne ----------
    make_cover(site["slogan"], site["name"], OUT / "img" / "og-default", kind="brand")

    # ---------- sitemap, robots, RSS ----------
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in sitemap:
        sm.append(f"  <url><loc>{xml_escape(base + u)}</loc><lastmod>{lm.isoformat()}</lastmod></url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /404.html\n\nSitemap: {base}/sitemap.xml\n",
                                    encoding="utf-8")
    items = []
    for p in posts[:20]:
        pub = dt.datetime.combine(p["date"], dt.time(8, 0)).strftime("%a, %d %b %Y %H:%M:%S +0100")
        items.append(f"<item><title>{xml_escape(p['title'])}</title><link>{base}{p['url']}</link>"
                     f"<guid>{base}{p['url']}</guid><pubDate>{pub}</pubDate>"
                     f"<description>{xml_escape(p['description'])}</description></item>")
    rss = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{xml_escape(site["name"])}'
           f'</title><link>{base}/</link><description>{xml_escape(site["description"])}</description>'
           f'<language>pl</language>{"".join(items)}</channel></rss>\n')
    (OUT / "feed.xml").write_text(rss, encoding="utf-8")

    # ---------- opcjonalny prefiks ścieżki (podgląd na github.io/<repo>/ bez własnej domeny) ----------
    bp = os.environ.get("BASE_PATH", "").rstrip("/")
    if bp:
        def fix(m):
            return m.group(1) + '="' + bp + "/"
        def fix_srcset(m):
            return 'srcset="' + ", ".join(bp + x.strip() if x.strip().startswith("/") else x.strip()
                                          for x in m.group(1).split(",")) + '"'
        for f in OUT.rglob("*.html"):
            s = f.read_text(encoding="utf-8")
            s = re.sub(r'(href|src)="/(?!/)', fix, s)
            s = re.sub(r'srcset="([^"]*)"', fix_srcset, s)
            f.write_text(s, encoding="utf-8")
        for f in [OUT / "css" / "theme.css", OUT / "site.webmanifest"]:
            s = f.read_text(encoding="utf-8")
            s = s.replace("url(/fonts/", f"url({bp}/fonts/").replace('"/img/', f'"{bp}/img/').replace('"start_url":"/"', f'"start_url":"{bp}/"')
            f.write_text(s, encoding="utf-8")
        print(f"BASE_PATH={bp} (linki wewnętrzne z prefiksem; canonical/sitemap nadal {base})")

    print(f"Gotowe: {len(posts)} wpisów, {len(pages)} stron, {len(sitemap)} adresów w sitemap -> {OUT}")


if __name__ == "__main__":
    main()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Podgląd: http://localhost:8000  (Ctrl+C kończy)")
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()
