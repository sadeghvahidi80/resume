import io
import json
import os
import re

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def read(name):
    return io.open(os.path.join(S, name.replace("\\", "/")), encoding="utf-8").read()


def h1_ok(text):
    """Exactly one h1 per document; each language is its own document."""
    return text.count("<h1") == 1


def read_en(name):
    """The generated English page that belongs to a Persian root page."""
    return read("en/" + name)


def ld_blocks(text):
    """Parsed JSON-LD blocks in document order."""
    return [
        json.loads(m.group(1))
        for m in re.finditer(
            r'<script type="application/ld\+json">(.*?)</script>', text, re.S
        )
    ]


pages = [
    f for f in sorted(os.listdir(S)) if f.endswith(".html") and f != "projects.html"
]  # projects.html = redirect stub to works.html
for name in pages:
    t = read(name)
    check(h1_ok(t), "%s: exactly one h1 (%d total)" % (name, t.count("<h1")))
    check("پروۚه" not in t, "%s: no broken glyph" % name)
    nav_blk = re.search(r'<div class="nav-menu-panel"[^>]*>(.*?)</div>', t, re.S)
    check(
        nav_blk is not None
        and "gallery.html" in nav_blk.group(1)
        and "shop.html" not in nav_blk.group(1),
        "%s: menu carries gallery but not shop links" % name,
    )
    for m in re.finditer(
        r'<script type="application/ld\+json">(.*?)</script>', t, re.S
    ):
        try:
            json.loads(m.group(1))
        except Exception as e:
            fails.append("%s: JSON-LD invalid: %s" % (name, e))
    print("PASS %s: JSON-LD parsed" % name)

pr = read("works.html")
pr_en = read_en("works.html")
check(pr.count("پنج‌ایجنتی") == 0, "projects: no پنج‌ایجنتی")
check("۲ پلتفرم" not in pr, "projects: no ۲ پلتفرم")
check("لینک‌های قابل بررسی" not in pr, "projects: no checkable-links claim (fa)")
check("checkable links" not in pr_en, "projects: no checkable-links claim (en)")
check("پروجه" not in pr, "projects: breadcrumb fixed")
check(pr.count("۵ ایجنتی") == 0, "projects: no ۵ ایجنتی jargon")
check("ربات‌های کمکی" in pr, "projects: plain-language assistants (fa)")
check("software assistants" in pr_en, "projects: plain-language assistants (en)")
check(
    pr.count('href="/demos/karabi/"') == 0
    and pr_en.count('href="/demos/karabi/"') == 0,
    "projects: no Karabi demo (live site linked)",
)
check(
    pr.count('href="/demos/ravanyar/"') == 0
    and pr_en.count('href="/demos/ravanyar/"') == 0,
    "projects: no Ravan Yar demo (live site linked)",
)

ix = read("index.html")
ix_en = read_en("index.html")
check(
    "محصولات و سامانه‌های توسعه‌یافته: ماتن · روان‌یار · کرابی" in ix
    or "سامانهٔ طراحی و توسعه‌یافته: کرابی · روان‌یار · ماتن" in ix,
    "index: products named (fa)",
)
check(
    "Products and systems built: MATEN · Ravan Yar · Karabi" in ix_en,
    "index: products named (en)",
)
check("نسخهٔ منتشرشده در ravanyarnetwork.com" in ix, "index: Ravan Yar published (fa)")
check(
    "published website is live at ravanyarnetwork.com" in ix_en,
    "index: Ravan Yar published (en)",
)
check("در حال توسعه" not in ix, "index: old in-development chip gone (fa)")
check("in development" not in ix_en, "index: old in-development chip gone (en)")

sv = read("services.html")
sv_en = read_en("services.html")
check(sv.count("شش حوزهٔ مشخص") == 1, "services: six areas hero (fa)")
check(sv.count("شش <em>حوزه</em>") == 1, "services: six areas title (fa)")
check(sv_en.count("Six defined areas") == 1, "services: six areas hero (en)")
check(sv_en.count("Six <em>areas</em>") == 1, "services: six areas title (en)")
fa_sec = sv[sv.find('<section id="services">') : sv.find('<section id="modes">')]
en_sec = sv_en[
    sv_en.find('<section id="en-services">') : sv_en.find('<section id="en-modes">')
]
check(
    fa_sec.count('class="case-card"') == 6,
    "services: 6 cards (fa) got %d" % fa_sec.count('class="case-card"'),
)
check(
    en_sec.count('class="case-card"') == 6,
    "services: 6 cards (en) got %d" % en_sec.count('class="case-card"'),
)
check("طراحی و ساخت وب‌سایت" in fa_sec, "services: web design card (fa)")
check("Website Design &amp; Build" in en_sec, "services: web design card (en)")
check("مدیریت و تولید محتوا" in fa_sec, "services: content production card (fa)")
check(
    "Content Management &amp; Production" in en_sec,
    "services: content production card (en)",
)

rfa = read("resume/fa/index.html")
ren = read("resume/en/index.html")

# --- audit 2026-11-15: Ravan Yar status unified, unaudited security claims gone
check(
    "CSRF" not in pr and "HttpOnly" not in pr,
    "projects: no unaudited security claims (fa)",
)
check(
    "CSRF" not in pr_en and "HttpOnly" not in pr_en,
    "projects: no unaudited security claims (en)",
)
check(
    "محدودیت نرخ" not in pr and "rate limiting" not in pr_en,
    "projects: no rate-limit claim",
)
check(
    pr.count("نسخهٔ ۲٫۰ منتشر شده است") == 2,
    "projects: Ravan Yar 2.0 published (fa)",
)
check(
    pr_en.count("Version 2.0 has been published") == 2,
    "projects: Ravan Yar 2.0 published (en)",
)
check(
    pr.count("هنوز منتشر نشده") == 0,
    "projects: Ravan Yar public build published (fa)",
)
check(
    pr_en.count("not been published") == 0 and pr_en.count("not out yet") == 0,
    "projects: Ravan Yar public build published (en)",
)
check(
    "https://sabzevartamir.ir" in pr and "https://ravanyarnetwork.com" in pr,
    "projects: live sites linked (fa)",
)
check(
    "https://sabzevartamir.ir" in pr_en and "https://ravanyarnetwork.com" in pr_en,
    "projects: live sites linked (en)",
)
check(
    "هنوز منتشر نشده" not in rfa and "آمادهٔ انتشار" not in rfa,
    "resume fa: Ravan Yar published wording synced",
)
check(
    "ready for release" not in ren and "not been published" not in ren,
    "resume en: Ravan Yar published wording synced",
)
check("روان‌یار — بهبود دسترسی" in rfa, "resume fa: Ravan Yar named")
check("Ravan Yar — improving" in ren, "resume en: Ravan Yar named")

# --- audit 2026-11-15: Ensaf title and topic unified
check("روایت روزنامه انصاف نیوز" not in pr, "projects: old Ensaf summary gone (fa)")
check("روایت روزنامه انصاف نیوز" not in rfa, "resume fa: old Ensaf summary gone")
check(
    "Ensaf News feature (narrative)" not in pr_en,
    "projects: old Ensaf summary gone (en)",
)
check("Ensaf News feature (narrative)" not in ren, "resume en: old Ensaf summary gone")
check("تحلیل مسئله عاملیت اجتماعی" not in pr, "projects: old Ensaf topic gone (fa)")
check("تحلیل مسئله عاملیت اجتماعی" not in rfa, "resume fa: old Ensaf topic gone")
check(
    "An analysis of social agency with historical examples" not in pr_en,
    "projects: old Ensaf topic gone (en)",
)
check("مسئله عاملیت، روایتی مه‌آلود از مغول" in pr, "projects: Ensaf title unified (fa)")
check(
    "The Problem of Agency: A Hazy Narrative of the Mongols" in pr_en,
    "projects: Ensaf title unified (en)",
)

# --- audit 2026-11-15: no false direct-link claim, founder wording, typos
check("همه با لینک مستقیم" not in pr, "projects: no 'all direct links' claim (fa)")
check(
    "direct, verifiable links" not in pr_en,
    "projects: no 'all direct links' claim (en)",
)
check("مؤسس و مدیرعامل" not in pr, "projects: founder wording aligned (fa)")
check("Founder &amp; CEO" not in pr_en, "projects: founder wording aligned (en)")
check(
    "تفویض" not in pr and "تفویض" not in rfa,
    "projects/resume: Tafrihat typo fixed (fa)",
)
check("Tafviz" not in ren, "resume en: Tafrihat typo fixed (en)")
check(
    "روای به خطیب" not in pr and "روای به خطیب" not in rfa,
    "projects/resume: ravi typo fixed",
)

# --- audit 2026-11-15: one response-time sentence, real links on home evidence
REPLY_FA = "پاسخ در اولین فرصت کاری — تلگرام سریع‌ترین مسیر است."
REPLY_EN = "A reply at the first working opportunity — Telegram is the fastest route."
for name in ("about.html", "services.html", "works.html"):
    body = read(name)
    check(body.count(REPLY_FA) == 1, "%s: unified reply line (fa)" % name)
    check(read_en(name).count(REPLY_EN) == 1, "%s: unified reply line (en)" % name)
check(
    "چند روز کاری" not in sv and "business day" not in sv_en,
    "services: no stray reply wording",
)
ct_early = read("contact.html")
check(
    "چند ساعت" not in ct_early and "within hours" not in ct_early,
    "contact: no stray reply wording",
)
check(
    "first opportunity — Telegram is faster" not in pr,
    "projects: old reply wording gone",
)
check(
    'href="https://www.ronix.ir/mag/"' in ix,
    "index: Ronix evidence linked to the live magazine",
)
check('href="https://ronix.ir"' not in ix, "index: no dead Ronix apex link")

# --- 2026-11-25: retire dead publishers --------------------------------------
# lediamont.shop has no NS record (SERVFAIL at Cloudflare + Google) and
# virgool.io answers NXDOMAIN, confirmed from 5 Iranian and 4 global nodes.
# ronix.ir's apex returned 504 while www.ronix.ir/mag/ returns 200.
_dead = ("lediamont.shop", "virgool.io")
_offenders = []
for _dir, _dirs, _files in os.walk(S):
    _dirs[:] = [
        d
        for d in _dirs
        if d not in {"demos", "qa", "node_modules", ".git", "shop-worker"}
    ]
    for _name in _files:
        if not _name.endswith(".html"):
            continue
        _path = os.path.join(_dir, _name)
        _text = io.open(_path, encoding="utf-8", errors="replace").read()
        for _domain in _dead:
            if 'href="https://%s' % _domain in _text:
                _offenders.append(os.path.relpath(_path, S) + " -> " + _domain)
check(not _offenders, "no link to a dead publisher (got %s)" % (_offenders,))

check('href="https://poolaki.app"' in ix, "index: Poolaki evidence linked")
check('href="https://sabzevartamir.ir"' in ix, "index: Karabi live site linked")
check('href="https://ravanyarnetwork.com"' in ix, "index: Ravan Yar live site linked")
check(".evi-label a{" in read("assets/style.css"), "style: evidence links styled")

# --- audit 2026-11-22: internal home links point at / (canonical), not /index.html
for name in (
    "404.html",
    "about.html",
    "contact.html",
    "gallery.html",
    "index.html",
    "magazine.html",
    "projects.html",
    "resume.html",
    "services.html",
    "works.html",
    "magazine/anthropic-risk-update-2026.html",
    "magazine/content-system-customers.html",
    "magazine/agency-mongol-narrative.html",
):
    check('href="index.html"' not in read(name), "%s: no /index.html links" % name)

# --- audit 2026-11-15: meta keywords removed
for name in (
    "index.html",
    "about.html",
    "projects.html",
    "services.html",
    "contact.html",
    "gallery.html",
    "resume.html",
    "resume/fa/index.html",
    "resume/en/index.html",
):
    check('name="keywords"' not in read(name), "%s: no meta keywords" % name)

ct = read("contact.html")
ct_en = read_en("contact.html")
check("تلگرام صاحب سایت" not in ct, "contact: privacy no Telegram (fa)")
check("email and Telegram" not in ct_en, "contact: privacy no Telegram (en)")
check(
    ct.count('href="mailto:contact@sadeghvahidi.ir"') >= 2,
    "contact: real mailto fallbacks",
)
check("<option>طراحی سایت</option>" in ct, "contact: web design option (fa)")
check("<option>Web design</option>" in ct_en, "contact: web design option (en)")

wk = read("works.html")
wk_en = read_en("works.html")
check("آثار و شواهد" in wk, "works: page title present (fa)")
check(
    "Works &amp; evidence" in wk_en or "Works & evidence" in wk_en,
    "works: page title present (en)",
)
check(
    wk.count('href="works.html"') == 2 and wk.count('href="/works.html"') == 2,
    "works: nav + footer self links",
)
check('href="https://ensafnews.com/647785/"' in wk, "works: Ensaf article linked")
check('href="https://ravanyarnetwork.com"' in wk, "works: Ravan Yar live site linked")
check('href="https://sabzevartamir.ir"' in wk, "works: Karabi live site linked (fa)")
check('href="https://sabzevartamir.ir"' in wk_en, "works: Karabi live site linked (en)")
check('href="https://nasibagol.ir"' in wk, "works: Nasibeh Gol live site linked (fa)")
check(
    'href="https://nasibagol.ir"' in wk_en, "works: Nasibeh Gol live site linked (en)"
)
check(
    "assets/shots/sabzevartamir-1280.webp" in wk
    and "assets/shots/nasibagol-1280.webp" in wk,
    "works: live-site screenshots present (fa)",
)
check(
    "/assets/shots/sabzevartamir-1280.webp" in wk_en
    and "/assets/shots/nasibagol-1280.webp" in wk_en,
    "works: live-site screenshots present (en)",
)
check("نسخهٔ ۲٫۰ منتشر شده است" in wk, "works: Ravan Yar 2.0 status (fa)")
check("Version 2.0 has been published" in wk_en, "works: Ravan Yar 2.0 status (en)")
check("۴۰ اثر" in wk, "works: archive count reference (fa)")
check("40 works" in wk_en, "works: archive count reference (en)")
check(
    "آنچه مدرک ندارد، اینجا نیست" not in wk,
    "works: absolute no-evidence claim removed (fa)",
)
check(
    "Anything without evidence is not listed here" not in wk_en,
    "works: absolute no-evidence claim removed (en)",
)
check(
    "هر مدخل یا لینک عمومی دارد یا در آرشیو رزومه به آن ارجاع شده است" in wk,
    "works: inclusion rule matches note (fa)",
)
check(
    "each entry either carries a public link or is referenced in the resume archive"
    in wk_en,
    "works: inclusion rule matches note (en)",
)
check(
    wk.count('href="index.html"') == 0,
    "works: home links use / not index.html",
)
check(h1_ok(wk), "works: exactly one h1 (%d total)" % wk.count("<h1"))
check(
    wk.count('src="assets/maten-console.webp"') == 1
    and wk_en.count('src="/assets/maten-console.webp"') == 1,
    "works: MATEN console image in both languages",
)
check(
    wk.count("نام داخلی محصول و شناسه‌های مشتری برای حفظ محرمانگی محو شده‌اند.") == 1
    and wk_en.count("customer identifiers are masked for confidentiality") == 1,
    "works: console redaction disclosed in both captions",
)
_console = os.path.join(S, "assets", "maten-console.webp")
check(
    os.path.isfile(_console) and os.path.getsize(_console) > 20000,
    "assets: MATEN console webp present (>20KB)",
)
check("Sabzevar24" not in wk, "works: internal product name not in HTML")

for name in pages:
    t = read(name)
    nav = re.search(r'<div class="nav-menu-panel"[^>]*>(.*?)</div>', t, re.S)
    check(
        nav is not None
        and nav.group(1).count('href="works.html"')
        + nav.group(1).count('href="/works.html"')
        == 1,
        "%s: works link in the menu" % name,
    )
for name in sorted(os.listdir(os.path.join(S, "en"))):
    if not name.endswith(".html"):
        continue
    if name == "projects.html":  # redirect stub
        continue
    t = read("en/" + name)
    nav = re.search(r'<div class="nav-menu-panel"[^>]*>(.*?)</div>', t, re.S)
    check(
        nav is not None and nav.group(1).count('href="/en/works.html"') == 1,
        "en/%s: works link in the menu" % name,
    )

ga = read("gallery.html")
check("noindex" not in ga, "gallery: indexable")
check(
    ga.count('href="gallery.html"') == 1
    and ga.count('href="/gallery.html" aria-current="page"') == 2,
    "gallery: nav + footer self links",
)
check("data-gallery" in ga, "gallery: grid container present")
for _n in (
    "index.html",
    "about.html",
    "works.html",
    "services.html",
    "magazine.html",
    "contact.html",
):
    check('href="gallery.html"' in read(_n), "%s: gallery footer link" % _n)

rb = read("robots.txt")
check("Disallow: /demos/" in rb, "robots: demos disallowed")

sm = read("sitemap.xml")
urls = re.findall(r"<loc>([^<]+)</loc>", sm)
check(len(urls) == 22, "sitemap: 22 urls (got %d)" % len(urls))
check(any(u.endswith("/gallery.html") for u in urls), "sitemap: gallery listed")
# 93f7655 turned shop into a noindex coming-soon preview and dropped it here.
check(
    "https://sadeghvahidi.ir/shop.html" not in urls
    and "https://sadeghvahidi.ir/en/shop.html" not in urls,
    "sitemap: noindex shop preview kept out",
)
check(
    "https://sadeghvahidi.ir/lead-harvest.html" in urls,
    "sitemap: standalone data page listed",
)
check(not any("/demos/" in u for u in urls), "sitemap: no demos")
check(
    "https://sadeghvahidi.ir/magazine.html" in urls,
    "sitemap: magazine listed",
)
check(
    "https://sadeghvahidi.ir/magazine/anthropic-risk-update-2026.html" in urls,
    "sitemap: Anthropic risk update listed",
)
check(
    "https://sadeghvahidi.ir/magazine/content-system-customers.html" in urls,
    "sitemap: article listed",
)
check(
    "https://sadeghvahidi.ir/magazine/agency-mongol-narrative.html" in urls,
    "sitemap: ensaf essay listed",
)
lastmods = re.findall(r"<lastmod>([^<]+)</lastmod>", sm)
check(len(lastmods) == 22, "sitemap: 22 lastmod values (got %d)" % len(lastmods))
check(
    all(len(d) == 10 and d[4] == "-" for d in lastmods),
    "sitemap: lastmod is ISO date",
)
check(
    set(lastmods) == {"2026-12-12", "2026-12-13"},
    "sitemap: release dates are 2026-12-12 and the new 2026-12-13 article (got %s)"
    % sorted(set(lastmods)),
)

# --- 2026-12-12: the accessibility + footer release touched every public page,
# including the two live resume editions, so they all share the release date. --
_edited = re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>2026-12-12</lastmod>", sm)
check(
    sorted(_edited)
    == [
        "https://sadeghvahidi.ir/",
        "https://sadeghvahidi.ir/about.html",
        "https://sadeghvahidi.ir/contact.html",
        "https://sadeghvahidi.ir/en/",
        "https://sadeghvahidi.ir/en/about.html",
        "https://sadeghvahidi.ir/en/contact.html",
        "https://sadeghvahidi.ir/en/gallery.html",
        "https://sadeghvahidi.ir/en/lead-harvest.html",
        "https://sadeghvahidi.ir/en/magazine.html",
        "https://sadeghvahidi.ir/en/services.html",
        "https://sadeghvahidi.ir/en/works.html",
        "https://sadeghvahidi.ir/gallery.html",
        "https://sadeghvahidi.ir/lead-harvest.html",
        "https://sadeghvahidi.ir/magazine.html",
        "https://sadeghvahidi.ir/magazine/agency-mongol-narrative.html",
        "https://sadeghvahidi.ir/magazine/content-system-customers.html",
        "https://sadeghvahidi.ir/resume.html",
        "https://sadeghvahidi.ir/resume/en/",
        "https://sadeghvahidi.ir/resume/fa/",
        "https://sadeghvahidi.ir/services.html",
        "https://sadeghvahidi.ir/works.html",
    ],
    "sitemap: every page carries the current lastmod (got %s)" % (_edited,),
)

_new_dates = dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", sm))
check(
    _new_dates.get("https://sadeghvahidi.ir/magazine/anthropic-risk-update-2026.html")
    == "2026-12-13",
    "sitemap: Anthropic risk update carries its own 2026-12-13 date",
)

# --- audit 2026-12-13 (P2-8): the English ItemList names Persian articles ----
_en_mag_ld = re.findall(
    r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
    read("en/magazine.html"),
    re.S,
)
_en_mag_items = [b for b in _en_mag_ld if '"ItemList"' in b]
check(
    len(_en_mag_items) == 1
    and _en_mag_items[0].count('"inLanguage":"fa"') == 3
    and not re.search(r'"name":"[\u0600-\u06FF]', _en_mag_items[0]),
    "en/magazine: ItemList names are English and mark each article as Persian",
)

# --- ISS-13: the two live resume editions stay the English/Persian entry ----
_resume_dates = dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", sm))
check(
    _resume_dates.get("https://sadeghvahidi.ir/resume/fa/") == "2026-12-12"
    and _resume_dates.get("https://sadeghvahidi.ir/resume/en/") == "2026-12-12",
    "sitemap: live resume editions carry the 2026-12-12 release date",
)

for _lang in ("ar", "de", "es", "fr", "it", "ru", "zh"):
    _stub = read("resume/%s/index.html" % _lang)
    check(
        'http-equiv="refresh"' in _stub
        and 'rel="canonical" href="https://sadeghvahidi.ir/resume/en/"' in _stub
        and 'content="noindex, follow"' in _stub,
        "resume/%s: retired edition redirects to English" % _lang,
    )
    check(
        _stub.count("<h1") == 1,
        "resume/%s: stub keeps one h1" % _lang,
    )

_rl = read("resume.html")
check(
    not re.search(r'href="resume/(?:ar|de|es|fr|it|ru|zh)/"', _rl),
    "resume.html: retired editions unlinked",
)
check(
    _rl.count('href="resume/fa/"') == 2 and _rl.count('href="resume/en/"') == 2,
    "resume.html: two links per live edition",
)

# --- ISS-08: the real English pages, generated from the .lang-en blocks ---
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "build_en_pages",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_en_pages.py"),
)
_builder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_builder)

_generated = _builder.build()
check(
    len(_generated) == 9, "en: nine English pages generated (got %d)" % len(_generated)
)
for _rel, _html in sorted(_generated.items()):
    _disk = read(_rel)
    check(_disk == _html, "%s: current with its qa/en_src source" % _rel)
    check(_disk.count("<h1") == 1, "%s: one h1" % _rel)
    check(
        '<html data-default-locale="en" data-lang-locked="en" dir="ltr" lang="en">'
        in _disk,
        "%s: English document, no JS required" % _rel,
    )
    check(
        'content="en_US" property="og:locale"' in _disk,
        "%s: English share locale" % _rel,
    )

for _src, _out, _fa, _en in _builder.PAGES:
    _fa_page = read(_src)
    check(
        '<link href="https://sadeghvahidi.ir%s" hreflang="en" rel="alternate"/>' % _en
        in _fa_page,
        "%s: hreflang points at the real English page" % _src,
    )
    check(
        '<a class="lang-switch" href="%s"' % _en in _fa_page,
        "%s: EN control is a real link" % _src,
    )
    _canon = re.search(r'<link href="([^"]+)" rel="canonical"/>', read(_out))
    check(
        _canon is not None and _canon.group(1) == "https://sadeghvahidi.ir" + _en,
        "%s: self-canonical" % _out,
    )
check(
    '<a class="lang-switch" href="/resume/en/"' in read("resume.html"),
    "resume.html: EN control opens the English resume",
)
check(
    "data-lang-locked"
    in io.open(os.path.join(S, "assets", "site.js"), encoding="utf-8").read(),
    "site.js: locked locale respected",
)

# ISS-02: contact-list sales moved out of the shop to a standalone page.
_lh = read("lead-harvest.html")
_lh_en = read_en("lead-harvest.html")
_sh = read("shop.html")
_sh_en = read_en("shop.html")
check(
    'class="lang-fa"' not in _lh and 'class="lang-en"' not in _lh,
    "lead-harvest: single-language document",
)
check(
    "https://sadeghvahidi.ir/lead-harvest.html" in _lh,
    "lead-harvest: canonical url",
)
check(
    _sh.count('href="lead-harvest.html"') == 1
    and _sh_en.count('href="/en/lead-harvest.html"') == 1,
    "shop: standalone data page linked once per language",
)
check(
    _sh.count('data-product="lead-harvest"') == 0
    and _sh.count('data-buy="lead-harvest"') == 0,
    "shop: contact-list product card and buy button removed",
)
check(
    len(re.findall(r'<article class="case-card shop-card" data-product="', _sh)) == 5
    and len(re.findall(r'<article class="case-card shop-card" data-product="', _sh_en))
    == 5,
    "shop: five buyable services per language",
)
check("فقط منبع عمومی" in _lh, "lead-harvest: public-source boundary stated (fa)")
check(
    "Public sources only" in _lh_en,
    "lead-harvest: public-source boundary stated (en)",
)
check("بدون خرید لیست" in _lh, "lead-harvest: purchased lists refused (fa)")
check("No purchased lists" in _lh_en, "lead-harvest: purchased lists refused (en)")
check("بررسی پیش از شروع" in _lh, "lead-harvest: pre-project review stated (fa)")
check("Review before work" in _lh_en, "lead-harvest: pre-project review stated (en)")

_fa = read("resume/fa/index.html")
check(
    _fa.count("پایان خدمت سربازی") == 2
    and not re.search(r"پایان خدمت(?![ ]سربازی)", _fa),
    "resume/fa: both military tags clarified",
)
check(
    "Jen-zedegi" not in read("resume/en/index.html")
    and "Jenzadegi" in read("resume/en/index.html"),
    "resume/en: Jenzadegi transliteration matches projects",
)


for loc in ("fa", "en"):
    t = read("resume/%s/index.html" % loc)
    check("Shara Ghasemi" not in t, "resume/%s: name removed" % loc)
    check("شارا" not in t, "resume/%s: fa name removed" % loc)
    check("usp=sharing" not in t, "resume/%s: no sharing query" % loc)
    check(
        t.count("/preview") == 10,
        "resume/%s: 10 preview links (got %d)" % (loc, t.count("/preview")),
    )

# magazine + first article
mg = read("magazine.html")
check("noindex" not in mg, "magazine: indexable")
check("magazine/content-system-customers.html" in mg, "magazine: article card linked")
check("magazine-empty-state" not in mg, "magazine: empty state removed")
check("پۚوهش" not in mg, "magazine: no broken glyph")
_mg_ld = ld_blocks(mg)
check(
    len(_mg_ld) == 1 and _mg_ld[0].get("@type") == "CollectionPage",
    "magazine: one CollectionPage JSON-LD block",
)
check(
    bool(_mg_ld)
    and _mg_ld[0].get("mainEntity", {}).get("@type") == "ItemList"
    and [
        (i.get("position"), i.get("url"))
        for i in _mg_ld[0]["mainEntity"].get("itemListElement", [])
    ]
    == [
        (1, "https://sadeghvahidi.ir/magazine/anthropic-risk-update-2026.html"),
        (2, "https://sadeghvahidi.ir/magazine/content-system-customers.html"),
        (3, "https://sadeghvahidi.ir/magazine/agency-mongol-narrative.html"),
    ],
    "magazine: ItemList carries all three articles in date order",
)
check(
    mg.count('class="mag-card"') == 3
    and read_en("magazine.html").count('class="mag-card"') == 3,
    "magazine: 3 cards per language (got %d fa / %d en)"
    % (
        mg.count('class="mag-card"'),
        read_en("magazine.html").count('class="mag-card"'),
    ),
)

art_path = os.path.join(S, "magazine", "content-system-customers.html")
check(os.path.exists(art_path), "article: file exists")
if os.path.exists(art_path):
    art = io.open(art_path, encoding="utf-8").read()
    check(art.count("<h1") == 1, "article: one h1")
    check('content="index, follow"' in art, "article: indexable")
    check(
        "https://sadeghvahidi.ir/magazine/content-system-customers.html" in art,
        "article: canonical/og url present",
    )
    check(art.count("application/ld+json") == 1, "article: one JSON-LD block")
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', art, re.S)
    try:
        data = json.loads(m.group(1)) if m else {}
        check(data.get("@type") == "Article", "article: JSON-LD is Article")
        check(data.get("datePublished") == "2026-11-15", "article: datePublished")
        check(data.get("dateModified") == "2026-11-22", "article: dateModified bumped")
        check(
            data.get("publisher", {}).get("@type") == "Person"
            and data.get("publisher", {}).get("url") == "https://sadeghvahidi.ir/",
            "article: publisher present",
        )
        check(data.get("inLanguage") == "fa-IR", "article: language fa-IR")
    except Exception as e:
        check(False, "article: JSON-LD parses (%s)" % e)
    check("og-content-system-customers.png" in art, "article: OG image referenced")
    check(
        'property="article:modified_time"' in art
        and 'content="2026-11-22" property="og:updated_time"' in art,
        "article: modified-time meta present",
    )
    for href in ("/magazine.html", "/projects.html", "/contact.html", "/services.html"):
        check(
            os.path.exists(os.path.join(S, href.lstrip("/"))),
            "article: link target %s" % href,
        )
    _sig = os.path.join(S, "assets", "signature-sadegh-vahidi.webp")
    check(
        os.path.exists(_sig) and os.path.getsize(_sig) > 5000,
        "article: signature webp exists (>5KB)",
    )
    check(
        "signature-sadegh-vahidi.webp" in art
        and "signature-sadegh-vahidi.jpg" not in art,
        "article: signature references the webp only",
    )
    check(
        'decoding="async" height="541" loading="lazy"' in art,
        "article: signature keeps dimensions and lazy loading",
    )
    check("09153753859" in art, "article: phone number present")

og = os.path.join(S, "assets", "og-content-system-customers.png")
check(os.path.exists(og), "article: OG image file exists")
if os.path.exists(og):
    with open(og, "rb") as f:
        head = f.read(24)
    w = int.from_bytes(head[16:20], "big")
    h = int.from_bytes(head[20:24], "big")
    check((w, h) == (1200, 630), "article: OG image is 1200x630 (got %dx%d)" % (w, h))

# --- 2026-11-22: the Ensaf News essay republished as the second magazine piece
ENS = os.path.join(S, "magazine", "agency-mongol-narrative.html")
check(os.path.exists(ENS), "ensaf essay: file exists")
if os.path.exists(ENS):
    ens = io.open(ENS, encoding="utf-8").read()
    check(ens.count("<h1") == 1, "ensaf essay: one h1")
    check(
        ens.count(
            '<link href="https://sadeghvahidi.ir/magazine/agency-mongol-narrative.html" rel="canonical"/>'
        )
        == 1,
        "ensaf essay: canonical is the local page",
    )
    check('content="index, follow"' in ens, "ensaf essay: indexable")
    check(ens.count("application/ld+json") == 1, "ensaf essay: one JSON-LD block")
    _e = ld_blocks(ens)
    try:
        _ed = _e[0] if _e else {}
        check(_ed.get("@type") == "Article", "ensaf essay: JSON-LD is Article")
        check(_ed.get("datePublished") == "2026-06-16", "ensaf essay: publisher date")
        check(
            _ed.get("dateModified") == "2026-11-22", "ensaf essay: dateModified bumped"
        )
        check(
            _ed.get("isBasedOn") == "https://ensafnews.com/647785/",
            "ensaf essay: isBasedOn points at Ensaf",
        )
        check(
            _ed.get("author", {}).get("@type") == "Person"
            and _ed.get("author", {}).get("name") == "صادق وحیدی",
            "ensaf essay: author is Sadegh",
        )
        check(_ed.get("inLanguage") == "fa-IR", "ensaf essay: language fa-IR")
    except Exception as e:
        check(False, "ensaf essay: JSON-LD parses (%s)" % e)
    check(
        '<time datetime="2026-06-16">۲۶ خرداد ۱۴۰۵</time>' in ens,
        "ensaf essay: visible Persian date matches datePublished",
    )
    check(
        ens.count("ensafnews.com/647785/") >= 2,
        "ensaf essay: attribution link to the publisher",
    )
    check("نخست در" in ens and "انصاف‌نیوز" in ens, "ensaf essay: first-published note")
    check(
        ens.count("wp-content") == 0 and "ensafnews.com/wp-content" not in ens,
        "ensaf essay: no publisher assets copied",
    )
    check(
        ens.count("<h2>") == 6,
        "ensaf essay: 6 section headings (%d)" % ens.count("<h2>"),
    )
    check(
        ens.count("<p>") == 24,
        "ensaf essay: 24 body paragraphs (%d)" % ens.count("<p>"),
    )
    check(
        ens.count("signature-sadegh-vahidi.webp") == 1
        and "signature-sadegh-vahidi.jpg" not in ens,
        "ensaf essay: signature webp only",
    )
    check(
        'class="article-sign"' in ens and "09153753859" in ens,
        "ensaf essay: signature block with phone",
    )
    check(
        ens.count('class="article"') == 1 and 'dir="rtl" lang="fa"' in ens,
        "ensaf essay: RTL article container",
    )
    check(".article .note{" in read("assets/style.css"), "style: article note styled")
    # the shared chrome must be absolute and complete on a nested page
    check(
        ens.count('href="/works.html"') == 3,
        "ensaf essay: works link in desktop nav + menu + footer",
    )
    check(
        ens.count('href="gallery.html"') == 0
        and ens.count('href="/gallery.html"') == 3,
        "ensaf essay: gallery link absolute (nav + menu + footer)",
    )
    check(
        ens.count('href="http://sadeghvahidi.ir') == 0,
        "ensaf essay: no http:// absolute URLs",
    )

# --- 2026-12-13: Persian translation/reading of Anthropic's Dec 10 risk update
RISK = os.path.join(S, "magazine", "anthropic-risk-update-2026.html")
check(os.path.exists(RISK), "risk update: file exists")
if os.path.exists(RISK):
    risk = io.open(RISK, encoding="utf-8").read()
    check(risk.count("<h1") == 1, "risk update: one h1")
    check(
        risk.count(
            '<link href="https://sadeghvahidi.ir/magazine/anthropic-risk-update-2026.html" rel="canonical"/>'
        )
        == 1,
        "risk update: canonical is the local page",
    )
    check('content="index, follow"' in risk, "risk update: indexable")
    check(risk.count("application/ld+json") == 1, "risk update: one JSON-LD block")
    _r = ld_blocks(risk)
    try:
        _rd = _r[0] if _r else {}
        check(_rd.get("@type") == "Article", "risk update: JSON-LD is Article")
        check(_rd.get("datePublished") == "2026-12-13", "risk update: published date")
        check(_rd.get("inLanguage") == "fa-IR", "risk update: language fa-IR")
        check(
            _rd.get("author", {}).get("name") == "صادق وحیدی",
            "risk update: author is Sadegh",
        )
    except Exception as e:
        check(False, "risk update: JSON-LD parses (%s)" % e)
    check(
        '<time datetime="2026-12-13">۲۲ آذر ۱۴۰۵</time>' in risk,
        "risk update: visible Persian date matches datePublished",
    )
    for _src in (
        "https://www.anthropic.com/news/risk-report-updates",
        "https://www.anthropic.com/dec-2026-alignment-risk-update",
        "https://www.anthropic.com/dec-2026-aird-risk-update",
        "https://www.anthropic.com/aug-2026-risk-report",
    ):
        check(_src in risk, "risk update: source link %s" % _src)
    check(
        "ترجمهٔ رسمی" in risk and "۱۰ دسامبر ۲۰۲۶" in risk,
        "risk update: official-translation disclaimer + source date",
    )
    check("«نامعین»" in risk, "risk update: uncertain translated as نامعین")
    check(
        risk.count("signature-sadegh-vahidi.webp") == 1
        and "signature-sadegh-vahidi.jpg" not in risk,
        "risk update: signature webp only",
    )
    check("09153753859" in risk, "risk update: phone number present")
    check(
        risk.count('class="article"') == 1 and 'dir="rtl" lang="fa"' in risk,
        "risk update: RTL article container",
    )
    check(
        risk.count('href="http://sadeghvahidi.ir') == 0,
        "risk update: no http:// absolute URLs",
    )

# leadership truth: Delshad Music is the only people-leadership role
LEAD_BAD = (
    "مدیریت تیم ۳–۴ نفره",
    "هماهنگی تیم ۳–۴ نفره",
    "Led a 3–4 person team",
    "Led the 3–4 person team",
    "Coordinated a team of 3–4",
    # Ecell / Isell: production coordination only, no people leadership
    "هماهنگی تیم تولید محتوا و نظارت بر خروجی نهایی",
    "کنترل کیفیت و هماهنگی تیم.",
    "Coordinated the content-production team",
    "quality control, and team coordination.",
)
for name in (
    "about.html",
    "index.html",
    "projects.html",
    "resume/fa/index.html",
    "resume/en/index.html",
):
    body = read(name)
    hits = [p for p in LEAD_BAD if p in body]
    check(not hits, "%s: no unverified team-lead wording (%s)" % (name, hits))
check("سرپرست محتوا" in read("resume/fa/index.html"), "resume fa: Delshad lead kept")
check("Content Lead" in read("resume/en/index.html"), "resume en: Delshad lead kept")
check(
    "هماهنگی تولید محتوا و نظارت بر خروجی نهایی" in read("resume/fa/index.html"),
    "resume fa: Ecell production-only wording",
)
check(
    "Coordinated content production and reviewed final outputs"
    in read("resume/en/index.html"),
    "resume en: Ecell production-only wording",
)
check(
    "کنترل کیفیت و هماهنگی تولید محتوا" in read("about.html"),
    "about fa: Ecell production-only wording",
)
check(
    "quality control, and content production coordination" in read_en("about.html"),
    "about en: Ecell production-only wording",
)

# demos
for slug in ("karabi", "ravanyar"):
    p = os.path.join(S, "demos", slug, "index.html")
    t = io.open(p, encoding="utf-8").read()
    check("noindex" in t, "%s demo: noindex" % slug)
    has_ribbon = (
        'id="demo-chrome"' in t or "demo-chrome.js" in t or 'class="demo-ribbon"' in t
    )
    check(has_ribbon, "%s demo: ribbon wired" % slug)
    check("sabzevartamir" not in t, "%s demo: no real domain in index" % slug)

check(
    not os.path.exists(os.path.join(S, "demos", "karabi", "security.txt")),
    "karabi: security.txt removed",
)
check(
    not os.path.exists(os.path.join(S, "demos", "karabi", "llms.txt")),
    "karabi: llms.txt removed",
)
pay = io.open(
    os.path.join(S, "demos", "ravanyar", "assets", "payconfig.js"), encoding="utf-8"
).read()
check("5047-0610" not in pay and "IR160610" not in pay, "ravanyar: no card/IBAN")

# --- second audit 2026-11-15: selection labels, Karabi identity, MATEN parity
ct = read("contact.html")
ab = read("about.html")
check(
    "سه سایت منتشرشده در صدر فهرست" in ix,
    "index: selection criteria note (fa)",
)
check(
    "Three published client sites lead the list" in ix_en,
    "index: selection criteria note (en)",
)
check("سبزوار (کرابی)" in ix, "index: Karabi tied to Sabzevar (fa)")
check("سبزوار (کرابی)" in pr, "projects: Karabi tied to Sabzevar (fa)")
check("(Karabi)" in pr_en, "projects: Karabi tied to Sabzevar (en)")
check("پنل مدیریت امن" not in ix, "index: no unaudited 'secure panel' claim (fa)")
check(
    "secure admin panel" not in ix_en, "index: no unaudited 'secure panel' claim (en)"
)
check("شش نمونه‌کار <em>منتخب</em>" in pr, "projects: selected-case heading (fa)")
check(
    "Six <em>selected</em> case studies" in pr_en,
    "projects: selected-case heading (en)",
)
check("۲۲۴ مهارت ثبت‌شده" in pr, "projects: registry skills (fa)")
check("224 registered skills" in pr_en, "projects: registry skills (en)")
check(
    "2 base platforms" not in pr and "2 base platforms" not in pr_en,
    "projects: MATEN EN parity",
)
check(
    "نمونهٔ عمومی این سامانه منتشر نشده است." in pr,
    "projects: MATEN no public release (fa)",
)
check(
    "This system has no public release." in pr_en,
    "projects: MATEN no public release (en)",
)
check(
    "بدون وابستگی به APIهای تجاری شخص ثالث" in pr,
    "projects: Ravan dependency wording (fa)",
)
check(
    "does not depend on third-party commercial APIs" in pr_en,
    "projects: Ravan dependency wording (en)",
)
check(
    "همان ابتکار مستقل و غیرانتفاعی" in pr,
    "projects: Ravan linked to resume initiative (fa)",
)
check(
    "ronix.ir</a>" not in pr
    and "poolaki.app</a>" not in pr
    and "ronix.ir</a>" not in pr_en
    and "poolaki.app</a>" not in pr_en,
    "projects: no brand homepage links",
)
check("Tafviz" not in pr_en, "projects: Tafrihat typo fixed (en)")
check("Jen-zedegi" not in pr_en, "projects: Jenzadegi transliteration fixed (en)")
check(
    "difference-between-tig-and-mma-welding-machine" in pr,
    "projects: direct Ronix article link",
)
check(
    pr.count("poolaki.app/blog/") == 5 and pr_en.count("poolaki.app/blog/") == 5,
    "projects: five direct Poolaki article links per language (2 evidence + 3 complete list)",
)
check(
    "۳ تا ۶ ماه، یا همراهی ماهانه" in sv,
    "services: engagement model clarified (fa)",
)
check(
    "دو سطح: مشاوره و طراحی سیستم" in sv,
    "services: systems service two levels (fa)",
)
check(
    "Two levels: consulting and system design" in sv_en,
    "services: systems service two levels (en)",
)
check(
    "پنل اجرای dev" not in sv and "dev execution panel" not in sv_en,
    "services: dev panel renamed",
)
check(
    "داشبورد مدیریت و پیگیری توسعه" in sv and "development tracking dashboard" in sv_en,
    "services: new development dashboard label",
)
check("پژوهش ثانویه، تحلیل رقبا" in sv, "services: research methods (fa)")
check(
    "secondary research, competitor analysis" in sv_en,
    "services: research methods (en)",
)
check("تعداد صفحه‌ها، نسخهٔ فارسی/انگلیسی" in sv, "services: web scope options (fa)")
check("page count, Farsi/English versions" in sv_en, "services: web scope options (en)")
# --- 2026-11-22 SEO/GEO: Service + FAQPage schema, one language per document
_sv_ld = ld_blocks(sv)
check(
    [d.get("@type") for d in _sv_ld] == ["BreadcrumbList", "Service", "FAQPage"],
    "services: Persian JSON-LD blocks in order (got %s)"
    % [d.get("@type") for d in _sv_ld],
)
_service = next((d for d in _sv_ld if d.get("@type") == "Service"), {})
check(
    _service.get("url") == "https://sadeghvahidi.ir/services.html"
    and _service.get("provider", {}).get("@type") == "Person",
    "services: Service schema url/provider",
)
check(
    len(_service.get("hasOfferCatalog", {}).get("itemListElement", [])) == 6,
    "services: Service catalog lists 6 offers",
)
_faqs = [d for d in _sv_ld if d.get("@type") == "FAQPage"]
check(
    [d.get("inLanguage") for d in _faqs] == ["fa-IR"],
    "services: Persian FAQ schema only",
)
check(
    all(len(d.get("mainEntity", [])) == 4 for d in _faqs),
    "services: 4 Persian questions in schema",
)
_summ = re.findall(r'<details class="faq-item"[^>]*><summary>(.*?)</summary>', sv, re.S)
_schema_q = [q["name"] for d in _faqs for q in d["mainEntity"]]
check(
    len(_summ) == 4, "services: 4 visible Persian FAQ summaries (got %d)" % len(_summ)
)
check(_summ == _schema_q, "services: visible FAQ questions match the schema")
check(
    all(q["acceptedAnswer"]["text"] in sv for d in _faqs for q in d["mainEntity"]),
    "services: FAQ answers are visible, not schema-only",
)
check('<section id="faq">' in sv, "services: Persian FAQ section")
_sv_en_ld = ld_blocks(sv_en)
_en_faqs = [d for d in _sv_en_ld if d.get("@type") == "FAQPage"]
check(
    [d.get("inLanguage") for d in _en_faqs] == ["en"],
    "services en: English FAQ schema only",
)
check(
    any(
        d.get("@type") == "Service"
        and d.get("url") == "https://sadeghvahidi.ir/en/services.html"
        for d in _sv_en_ld
    ),
    "services en: Service schema localized",
)
_summ_en = re.findall(
    r'<details class="faq-item"[^>]*><summary>(.*?)</summary>', sv_en, re.S
)
check(
    len(_summ_en) == 4,
    "services en: 4 visible English FAQ summaries (got %d)" % len(_summ_en),
)
check(
    _summ_en == [q["name"] for d in _en_faqs for q in d["mainEntity"]],
    "services en: visible FAQ questions match the schema",
)
check(
    all(
        q["acceptedAnswer"]["text"] in sv_en for d in _en_faqs for q in d["mainEntity"]
    ),
    "services en: FAQ answers are visible, not schema-only",
)
check('<section id="en-faq">' in sv_en, "services en: English FAQ section")
check(".faq-item>summary" in read("assets/style.css"), "style: FAQ accordion styled")

ab_en = read_en("about.html")
check("مسیر حرفه‌ای <em>منتخب</em>" in ab, "about: selected career heading (fa)")
check("باور من به سیستم‌سازی" in ab, "about: quote labelled as personal view (fa)")
check("My belief about systems" in ab_en, "about: quote labelled as personal view (en)")
check(
    "همکاری با سازمان‌ها و برندهای متعدد" in ab and "بیش از ۷ سازمان" not in ab,
    "about: collaboration wording stays verified (no numeric claim) (fa)",
)
check(
    "Founder & CEO" not in ab
    and "founder & CEO" not in ab
    and "Founder & CEO" not in ab_en
    and "founder & CEO" not in ab_en,
    "about: no CEO title",
)
check("Formspree" in ct, "contact: form service named")
check("بودجه تقریبی (تومان، اختیاری)" in ct, "contact: budget unit (fa)")
check(
    "Approximate budget (USD or EUR, optional)" in ct_en,
    "contact: budget unit (en)",
)
ct_plain = ct.replace("&nbsp;", " ")
ct_en_plain = ct_en.replace("&nbsp;", " ")
check(
    "شمارهٔ اصلی" in ct_plain and "شمارهٔ دوم" in ct_plain, "contact: phone labels (fa)"
)
check(
    "— primary" in ct_en_plain and "— secondary" in ct_en_plain,
    "contact: phone labels (en)",
)
check("همه با لینک مستقیم" not in rfa, "resume fa: no direct-link claim")
check("all with direct, verifiable links" not in ren, "resume en: no direct-link claim")
check("مهر ۱۴۰۴ — شهریور ۱۴۰۵، بدون تأخیر" in rfa, "resume fa: Poolaki period bounded")
check("throughout Oct 2025 — Sep 2026" in ren, "resume en: Poolaki period bounded")
check(
    "مؤسس و مدیرعامل" not in rfa and "CEO" not in ren, "resumes: founder role unified"
)
check("پروژه‌های شاخص" in rfa, "resume fa: featured projects heading")
check("Selected <em>projects</em>" in ren, "resume en: selected projects heading")
check(
    "چهار حوزهٔ تمرکز، دسته‌بندی اصلی کار" in rfa,
    "resume fa: focus areas vs capabilities",
)
check(
    "The four focus areas are the main categories" in ren,
    "resume en: focus areas vs capabilities",
)


# shipped PDFs: present, valid header, right page count, small enough to email
def _pdf_pages(_raw):
    """Page count from the /Pages tree; Chromium writes /Count on each node."""
    return max([int(_n) for _n in re.findall(rb"/Count\s+(\d+)", _raw)] or [0])


for _pdf, _want in (
    ("assets/pdf/resume-fa.pdf", 13),
    ("assets/pdf/resume-en.pdf", 13),
    ("assets/pdf/portfolio-fa.pdf", 8),
    ("assets/pdf/portfolio-en.pdf", 8),
):
    _p = os.path.join(S, _pdf)
    _ok = os.path.exists(_p)
    _size = os.path.getsize(_p) if _ok else 0
    _raw = b""
    if _ok:
        with open(_p, "rb") as _f:
            _raw = _f.read()
    check(
        _ok and _raw[:5] == b"%PDF-" and 200000 < _size < 1258291,
        "%s: valid PDF and under 1.2 MB (got %.2f MB)" % (_pdf, _size / 1048576),
    )
    check(
        _pdf_pages(_raw) == _want,
        "%s: exactly %d pages (got %d)" % (_pdf, _want, _pdf_pages(_raw)),
    )

# two-page CV (ISS-10): a recruiter-facing file that has to stay emailable
for _pdf in ("assets/pdf/cv-fa.pdf", "assets/pdf/cv-en.pdf"):
    _p = os.path.join(S, _pdf)
    _ok = os.path.exists(_p)
    _size = os.path.getsize(_p) if _ok else 0
    _raw = b""
    if _ok:
        with open(_p, "rb") as _f:
            _raw = _f.read()
    check(
        _ok and _raw[:5] == b"%PDF-" and 10000 < _size < 307200,
        "%s: valid PDF and under 300 KB (got %.0f KB)" % (_pdf, _size / 1024),
    )
    check(
        _pdf_pages(_raw) == 2,
        "%s: exactly 2 pages (got %d)" % (_pdf, _pdf_pages(_raw)),
    )

# portfolio + CV print editions and the three-way print chooser
for _lang, _doc in (("fa", rfa), ("en", ren)):
    check(
        '<div class="print-portfolio" id="print-portfolio">' in _doc,
        "resume %s: portfolio print block present" % _lang,
    )
    check(
        '<div class="print-cv" id="print-cv">' in _doc,
        "resume %s: two-page CV print block present" % _lang,
    )
    check(
        _doc.count('data-print-locale="%s"' % _lang) == 23,
        "resume %s: 13 resume + 8 portfolio + 2 CV print pages" % _lang,
    )
    check(
        all('data-print-doc="%s"' % _d in _doc for _d in ("resume", "portfolio", "cv")),
        "resume %s: three-way print chooser present" % _lang,
    )
    check(
        'href="/assets/pdf/portfolio-%s.pdf"' % _lang in _doc,
        "resume %s: portfolio download linked" % _lang,
    )
    check(
        'href="/assets/pdf/cv-%s.pdf"' % _lang in _doc,
        "resume %s: CV download linked" % _lang,
    )
check(
    "print-doc-portfolio" in read("assets/resume.js")
    and "print-doc-cv" in read("assets/resume.js"),
    "resume.js: portfolio + CV print modes wired",
)

# the chooser page offers both editions per language, so a visitor picks by need
_chooser = read("resume.html")
for _lang in ("fa", "en"):
    check(
        _chooser.count('href="/assets/pdf/cv-%s.pdf"' % _lang) == 1
        and _chooser.count('href="/assets/pdf/resume-%s.pdf"' % _lang) == 1,
        "resume.html: CV + full edition offered for %s" % _lang,
    )

print("\nFAILURES:", len(fails))
for f in fails:
    print("  -", f)
