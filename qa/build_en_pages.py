# -*- coding: utf-8 -*-
"""Build the real English pages under /en/ from the .lang-en blocks (ISS-08).

The bilingual root pages carry both languages in one document, so a shared
``?lang=en`` link still previews as Persian: the server sends the Persian
head and only JavaScript swaps the title. These pages are the static English
counterpart — same body, English head, self-canonical and a real hreflang
pair — so a link sent from Telegram or LinkedIn previews in English.

Run from the repository root::

    python qa/build_en_pages.py           # write the pages
    python qa/build_en_pages.py --check   # fail if a page is stale
"""

import argparse
import html as htmllib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EN_SRC = os.path.join(HERE, "en_src")

# source page, output page, Persian path, English path
PAGES = [
    ("index.html", "en/index.html", "/", "/en/"),
    ("about.html", "en/about.html", "/about.html", "/en/about.html"),
    ("works.html", "en/works.html", "/works.html", "/en/works.html"),
    ("services.html", "en/services.html", "/services.html", "/en/services.html"),
    ("shop.html", "en/shop.html", "/shop.html", "/en/shop.html"),
    ("magazine.html", "en/magazine.html", "/magazine.html", "/en/magazine.html"),
    ("gallery.html", "en/gallery.html", "/gallery.html", "/en/gallery.html"),
    ("contact.html", "en/contact.html", "/contact.html", "/en/contact.html"),
    (
        "lead-harvest.html",
        "en/lead-harvest.html",
        "/lead-harvest.html",
        "/en/lead-harvest.html",
    ),
]

# The homepage LCP element is the hero portrait, and style.css blocks rendering,
# so the browser discovers the image only after CSS. A matching preload lets the
# fetch start immediately. Kept here (not hand-added) so the generated /en/ page
# stays identical to qa/build_en_pages.py output.
PRELOAD = {
    "en/index.html": (
        '<link as="image" fetchpriority="high" href="/assets/resume-img-600.webp" '
        'imagesizes="(max-width: 768px) 100vw, 60vw" '
        'imagesrcset="/assets/resume-img-600.webp 600w, '
        '/assets/resume-img-e499f4171516.webp 1254w" rel="preload"/>'
    ),
}

# Pages that intentionally stay out of search results. The shop is a
# coming-soon preview until the payment gateway is live.
NOINDEX = {"en/shop.html"}

ATTR = re.compile(r'([a-zA-Z:_-]+)="([^"]*)"')
PAGE_FILE = r"(index|about|contact|gallery|lead-harvest|magazine|projects|services|shop|works|resume)\.html"

# The gallery lightbox sits outside <main> and carries Persian-only labels.
LIGHTBOX_LABELS = {
    "بستن": "Close",
    "تصویر قبلی": "Previous image",
    "تصویر بعدی": "Next image",
}


def read(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def attrs(tag):
    return dict(ATTR.findall(tag))


def head_values(src):
    head = src[: src.find("</head>")]
    title = re.search(r"<title\b([^>]*)>(.*?)</title>", head, re.S)
    ta = attrs(title.group(1)) if title else {}
    desc = {}
    og_type = "website"
    for meta in re.finditer(r"<meta\b[^>]*>", head):
        a = attrs(meta.group(0))
        if a.get("name") == "description":
            desc = a
        if a.get("property") == "og:type" and a.get("content"):
            og_type = a["content"]
    title_en = ta.get("data-en") or (title.group(2).strip() if title else "")
    desc_en = desc.get("data-en") or desc.get("content") or ""
    return title_en, desc_en, og_type


def wrapper_span(src):
    """(start, end) of the .lang-en block, end pointing at its closing </div>."""
    start = src.find('<div class="lang-en">')
    if start == -1:
        raise SystemExit("no .lang-en block")
    depth = 0
    for m in re.finditer(r"<div\b|</div>", src[start:]):
        if m.group(0) == "</div>":
            depth -= 1
            if depth == 0:
                return start, start + m.start()
        else:
            depth += 1
    raise SystemExit("unbalanced .lang-en block")


def rewrite(html):
    """Make every URL in an extracted block absolute for the /en/ location."""
    html = re.sub(
        r'srcset="[^"]*"',
        lambda m: re.sub(r"(?<![\w./-])assets/", "/assets/", m.group(0)),
        html,
    )
    html = re.sub(r'\b(src|poster)="assets/', r'\1="/assets/', html)
    html = html.replace('href="assets/', 'href="/assets/')
    # The two magazine essays have no English edition: keep them on the
    # Persian path instead of pointing at a 404 under /en/.
    html = re.sub(r'href="/en/magazine/([^"]+)"', r'href="/magazine/\1"', html)
    html = re.sub(r'href="magazine/([^"]+)"', r'href="/magazine/\1"', html)
    html = re.sub(r'href="/' + PAGE_FILE, r'href="/en/\1.html', html)
    html = re.sub(r'href="' + PAGE_FILE, r'href="/en/\1.html', html)
    html = html.replace('href="/"', 'href="/en/"')
    for fa, en in LIGHTBOX_LABELS.items():
        html = html.replace('aria-label="%s"' % fa, 'aria-label="%s"' % en)
    html = html.replace("درخواست بررسی پروژه", "Request a project review")
    return html


NAV_ITEMS = [
    ("/en/", "Home"),
    ("/en/about.html", "About"),
    ("/en/works.html", "Works"),
    ("/en/services.html", "Services"),
    ("/en/magazine.html", "Magazine"),
    ("/en/gallery.html", "Gallery"),
    ("/en/contact.html", "Contact"),
    ("/resume/en/", "Resume"),
]

EN_FOOTER = """
<footer class="site-footer">
<div class="ft-main">
<div class="ft-brand">
<a class="ft-wordmark" href="/en/">Sadegh Vahidi</a>
<a class="ft-mail" href="mailto:contact@sadeghvahidi.ir">contact@sadeghvahidi.ir</a><a class="ft-phone" href="tel:+989153753859">09153753859</a><a class="ft-phone" href="tel:+989333769859">09333769859</a><nav class="ft-socials" aria-label="Social links"><a href="https://www.linkedin.com/in/sadegh-vahidi-88a738150/" target="_blank" rel="noopener">LinkedIn</a><a href="https://t.me/SadeghVahidi" target="_blank" rel="noopener">Telegram</a><a href="https://instagram.com/m.sadegh.vahidi" target="_blank" rel="noopener">Instagram</a></nav><a class="btn-primary ft-cta" href="/en/contact.html#form">Start a conversation</a>
</div>
<p class="ft-line">Digital project manager and operational systems designer. Tehran, Iran.</p>
<nav class="ft-cols" aria-label="Footer links">
<div class="ft-col">
<h2 class="ft-col-h">Pages</h2>
<a href="/en/">Home</a>
<a href="/en/about.html">About</a>

<a href="/en/works.html">Works</a><a href="/en/contact.html">Contact</a>
</div>
<div class="ft-col">
<h2 class="ft-col-h">More</h2>
<a href="/en/services.html">Services</a>
<a href="/en/magazine.html">Magazine</a>
<a href="/en/gallery.html">Gallery</a>
<a href="/resume/en/">Resume</a>
</div>
</nav>
</div>
<div class="ft-seal">
<a class="ft-seal-link" aria-label="eNamad electronic trust seal — view the licence" href="https://trustseal.enamad.ir/?id=8855672&amp;Code=lAvtIN9YCYWivizXXxqzlW9K8AyqSF9m" target="_blank" rel="noopener" referrerpolicy="origin">
<img referrerpolicy="origin" alt="eNamad electronic trust certificate" decoding="async" height="136" loading="lazy" src="https://trustseal.enamad.ir/logo.aspx?id=8855672&amp;Code=lAvtIN9YCYWivizXXxqzlW9K8AyqSF9m" width="125" code="lAvtIN9YCYWivizXXxqzlW9K8AyqSF9m"/>
</a>
<div class="ft-seal-cap"><b>Electronic trust seal</b><span>eNamad licence — click the seal to verify</span></div>
</div>
<div class="ft-bottom">
<span class="ft-copy">© 2026 Sadegh Vahidi — All rights reserved</span>
<span class="ft-id">sadeghvahidi.ir</span>
</div>
<figure class="ft-signature"><img alt="Signature seal of Sadegh Vahidi — MATEN" decoding="async" height="480" loading="lazy" src="/assets/signature-seal.webp" width="480"/></figure>
</footer>
"""


def read_en_block(source):
    """English body for a page: qa/en_src first, old .lang-en block second."""
    path = os.path.join(EN_SRC, source)
    if os.path.exists(path):
        with io.open(path, encoding="utf-8") as fh:
            body = fh.read()
    else:
        src = read(source)
        start, end = wrapper_span(src)
        body = src[start:end]
    marker = '<div class="lang-en">'
    if body.startswith(marker):
        body = body[len(marker) :]
    return body


DESK_NAV = [
    ("/en/works.html", "Works"),
    ("/en/services.html", "Services"),
    ("/resume/en/", "Resume"),
    ("/en/magazine.html", "Magazine"),
    ("/en/about.html", "About"),
    ("/en/gallery.html", "Gallery"),
    ("/en/contact.html", "Contact"),
]


def build_nav(en_path, fa_path):
    """English hv2 pill navigation for every page (mirrors the Persian nav)."""
    desk = []
    for href, label in DESK_NAV:
        current = ' aria-current="page"' if href == en_path else ""
        desk.append('<a href="%s"%s>%s</a>' % (href, current, label))
    panel = []
    for href, label in NAV_ITEMS:
        current = ' aria-current="page"' if href == en_path else ""
        extra = ' class="nav-menu-extra"' if href == "/resume/en/" else ""
        panel.append('<a href="%s"%s%s>%s</a>' % (href, current, extra, label))
    return (
        '<nav id="nav" aria-label="Main navigation">\n'
        '<div class="nav-logo"><a class="wordmark" href="/en/">Sadegh Vahidi</a></div>\n'
        '<div class="nav-links">\n' + "".join(desk) + "\n</div>\n"
        '<div class="nav-actions">\n'
        '<details class="nav-menu" id="navMenu">\n'
        '<summary class="nav-menu-toggle"><span class="nav-menu-icon" aria-hidden="true">'
        "<span></span><span></span><span></span></span>"
        '<span class="nav-menu-label">Menu</span></summary>\n'
        '<div class="nav-menu-panel" id="navMenuPanel">\n'
        + "".join(panel)
        + "\n</div>\n</details>\n"
        '<a class="lang-switch" href="%s" hreflang="fa" lang="fa" '
        'aria-label="فا — نسخهٔ فارسی" title="فارسی">فا</a>\n'
        '<a class="hv-nav-cta" href="/en/contact.html#form">Start a conversation</a>\n'
        "</div>\n</nav>" % fa_path
    )


# Article titles for the English ItemList. The cards deliberately show the
# Persian headline with an "Article in Persian" label; the structured data is
# read by machines, so it names each article in English and records the
# language of the linked document.
ARTICLE_NAMES_EN = {
    "anthropic-risk-update-2026": "When Anthropic Calls the Risk “Uncertain”: A Project Manager’s Reading",
    "content-system-customers": "How Content Systems Bring Real Customers",
    "agency-mongol-narrative": "The Agency Problem: A Hazy Mongol Narrative, the Sad Multiplication of Grandfathers, and a Few Other Things",
}

FA_TO_EN_LABELS = {
    "خانه": "Home",
    "درباره": "About",
    "پروژه‌ها": "Projects",
    "آثار": "Works",
    "خدمات": "Services",
    "فروشگاه": "Shop",
    "مجله": "Magazine",
    "گالری": "Gallery",
    "تماس": "Contact",
    "رزومه": "Resume",
}


def localized_blocks(source, head, en_url, plain, plain_desc):
    """Carry the source page's JSON-LD into its English edition.

    One language per document: the Persian FAQ block stays on the Persian
    page, while the English FAQ block moves here. Breadcrumb labels and
    entity URLs are rewritten to the /en/ location.
    """
    blocks = []
    for body in re.findall(
        r'<script type="application/ld\+json">\s*(.*?)\s*</script>', head, re.S
    ):
        try:
            data = json.loads(body)
        except ValueError:
            continue
        kind = data.get("@type")
        if kind == "FAQPage":
            if data.get("inLanguage") != "en":
                continue
        elif kind == "BreadcrumbList":
            for item in data.get("itemListElement", []):
                item["name"] = FA_TO_EN_LABELS.get(item.get("name"), item.get("name"))
                item["item"] = item.get("item", "").replace(
                    "https://sadeghvahidi.ir/", "https://sadeghvahidi.ir/en/", 1
                )
        elif kind in ("CollectionPage", "ContactPage", "WebPage"):
            data["name"] = plain
            data["description"] = plain_desc
            data["url"] = en_url
            data["inLanguage"] = "en"
            # An English page must not hand search engines Persian titles as
            # if they were English: name the article in English and mark the
            # linked document as Persian inside a real Article node.
            for item in (data.get("mainEntity") or {}).get("itemListElement", []):
                slug = os.path.splitext(
                    item.get("url", "").rstrip("/").rsplit("/", 1)[-1]
                )[0]
                title = ARTICLE_NAMES_EN.get(slug)
                if not title:
                    continue
                item.pop("name", None)
                item["item"] = {
                    "@type": "Article",
                    "url": item["url"],
                    "name": title,
                    "inLanguage": "fa",
                }
        elif kind == "Service":
            data["url"] = en_url
        elif kind == "Person" and data.get("url", "").startswith(
            "https://sadeghvahidi.ir/"
        ):
            data["url"] = en_url
        blocks.append(data)
    # Blocks that only exist in English live next to the extracted body, so
    # the Persian document never carries a second language's schema.
    extra = os.path.join(EN_SRC, source + ".jsonld")
    if os.path.exists(extra):
        with io.open(extra, encoding="utf-8") as fh:
            payload = json.load(fh)
        blocks.extend(payload if isinstance(payload, list) else [payload])
    return blocks


def build_page(source, out, fa_path, en_path):
    src = read(source)
    head = src[: src.find("</head>")]
    title, desc, og_type = head_values(src)
    block = rewrite(read_en_block(source))

    main_close = src.find("</main>")
    tail = rewrite(src[main_close + len("</main>") : src.find("</body>")])

    # Inner pages carry the hv2 footer in English: strip any legacy footer
    # from block/tail and inject the shared English footer. The home block
    # already carries its own hv2 footer (ft-main) and is left untouched.
    if "ft-main" not in block:
        block = re.sub(
            r'<footer class="site-footer">.*?</footer>', "", block, count=1, flags=re.S
        )
        tail = re.sub(
            r'<footer class="site-footer">.*?</footer>', "", tail, count=1, flags=re.S
        )
        block += EN_FOOTER

    nav = build_nav(en_path, fa_path)
    # Carry every real icon link (favicon.ico / favicon.svg / apple-touch-icon).
    # These used to be a single inline data: SVG; the files are served now so
    # browsers and search engines can fetch them.
    icon = "\n".join(
        re.findall(r'<link\b[^>]*rel="(?:icon|apple-touch-icon)"[^>]*>', head)
    )
    styles = "\n".join(re.findall(r"<style>.*?</style>", head, re.S))
    # Page-specific stylesheets (contact.css, shop.css) live in the source
    # head next to style.css; carry them over in order instead of guessing.
    sheets = "\n".join(
        re.sub(r'href="assets/', 'href="/assets/', tag)
        for tag in re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*>', head)
    )

    fa_url = "https://sadeghvahidi.ir" + fa_path
    en_url = "https://sadeghvahidi.ir" + en_path
    plain = htmllib.unescape(re.sub(r"<[^>]+>", "", title))
    plain_desc = htmllib.unescape(desc)

    blocks = localized_blocks(source, head, en_url, plain, plain_desc)
    if not any(b.get("@type") == "WebPage" for b in blocks):
        blocks.append(
            {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "name": plain,
                "url": en_url,
                "description": plain_desc,
                "inLanguage": "en",
                "isPartOf": {
                    "@type": "WebSite",
                    "name": "Sadegh Vahidi",
                    "url": "https://sadeghvahidi.ir/",
                },
            }
        )
    jsonld = "\n".join(
        '<script type="application/ld+json">\n%s\n</script>'
        % json.dumps(b, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        for b in blocks
    )

    return """<!DOCTYPE html>
<html data-default-locale="en" data-lang-locked="en" dir="ltr" lang="en">
<head>
<meta charset="utf-8"/>
<link href="/assets/fonts/vazirmatn-latin.woff2" rel="preload" as="font" type="font/woff2" crossorigin/>{preload}
<meta content="width=device-width, initial-scale=1.0, maximum-scale=5.0" name="viewport"/>
<meta content="#060a11" name="theme-color"/>
<link href="/site.webmanifest" rel="manifest"/>
<title>{title}</title>
<meta content="{desc}" name="description"/>
<meta content="Sadegh Vahidi" name="author"/>
<meta content="{robots}" name="robots"/>
<link href="{en_url}" rel="canonical"/>
<link href="{fa_url}" hreflang="fa" rel="alternate"/>
<link href="{en_url}" hreflang="en" rel="alternate"/>
<link href="{fa_url}" hreflang="x-default" rel="alternate"/>
<meta content="{og_type}" property="og:type"/>
<meta content="en_US" property="og:locale"/>
<meta content="fa_IR" property="og:locale:alternate"/>
<meta content="Sadegh Vahidi" property="og:site_name"/>
<meta content="{en_url}" property="og:url"/>
<meta content="{title}" property="og:title"/>
<meta content="{desc}" property="og:description"/>
<meta content="https://sadeghvahidi.ir/assets/og-1200x630.jpg" property="og:image"/>
<meta content="1200" property="og:image:width"/>
<meta content="630" property="og:image:height"/>
<meta content="summary_large_image" name="twitter:card"/>
<meta content="{title}" name="twitter:title"/>
<meta content="{desc}" name="twitter:description"/>
<meta content="https://sadeghvahidi.ir/assets/og-1200x630.jpg" name="twitter:image"/>
{icon}
{sheets}
{jsonld}
{styles}
</head>
<body{body_class}><a class="skip-link" href="#main">Skip to main content</a>
<header>
{nav}
</header>
<main id="main">{block}</main>{tail}
</body>
</html>
""".format(
        # Escape only for HTML positions: the JSON-LD above is built from
        # `plain` / `plain_desc`, where a raw & must stay raw because entities
        # are not decoded inside application/ld+json.
        title=htmllib.escape(htmllib.unescape(title), quote=False).replace(
            '"', "&quot;"
        ),
        desc=htmllib.escape(htmllib.unescape(desc), quote=False).replace('"', "&quot;"),
        preload=("\n" + PRELOAD[out]) if out in PRELOAD else "",
        body_class=' class="hv2"',
        en_url=en_url,
        fa_url=fa_url,
        robots=(
            "noindex, nofollow"
            if out in NOINDEX
            else "index, follow, max-image-preview:large"
        ),
        og_type=htmllib.escape(og_type, quote=True),
        icon=icon,
        sheets=sheets,
        jsonld=jsonld,
        styles=styles,
        nav=nav,
        block=block,
        tail=tail,
    )


def build():
    return {out: build_page(src, out, fa, en) for src, out, fa, en in PAGES}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    stale = []
    for rel, text in build().items():
        if 'href="assets/' in text or 'src="assets/' in text:
            raise SystemExit("relative asset URL leaked into " + rel)
        path = os.path.join(ROOT, rel.replace("/", os.sep))
        current = read(rel) if os.path.exists(path) else None
        if args.check:
            if current != text:
                stale.append(rel)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print("wrote", rel)
    if args.check:
        for rel in stale:
            print("STALE", rel)
        print("checked %d English pages, %d stale" % (len(PAGES), len(stale)))
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
