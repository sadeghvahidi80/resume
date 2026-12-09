# CHANGELOG — محتوای سایت

قالب: `WPn — عنوان` / تاریخ / فایل‌ها / خلاصه / شاهد.

## WP0 — زیرساخت مستندسازی
- تاریخ: ۹ دسامبر ۲۰۲۶
- فایل‌ها: `FACTS.md`, `DECISIONS.md`, `CHANGELOG-CONTENT.md`, `REDIRECTS.md`
- خلاصه: دفتر واقعیت‌ها، تصمیم‌ها، تغییرها و نقشهٔ ریدایرکت ایجاد شد.
- شاهد: همین فایل‌ها؛ هیچ صفحهٔ عمومی تغییر نکرد.

<!-- WP1 به بعد زیر اضافه می‌شود -->

## WP1 — صفحهٔ اصلی: وعده، نتیجه، تناسب، گام بعدی
- تاریخ: ۹ دسامبر ۲۰۲۶
- فایل‌ها: `index.html`
- خلاصه:
  - وعدهٔ هیرو اول‌شخص و کوتاه شد؛ CTAهای هیرو به دو مورد رسید (بررسی پروژه / پروژه‌های شاخص) و «مشاهده رزومه» از هیرو حذف شد (در منو باقی است).
  - شش چیپ «نتیجه» به چهار کارت نتیجه تبدیل شد: کار از چت بیرون می‌آید، دانش می‌ماند، کیفیت تکرارشدنی، تصمیم با شاخص.
  - نشان‌های سلسله‌مراتبی «تمرکز اصلی/پشتیبان/مکمل» از چهار حوزه حذف شد؛ حوزه‌ها برابر شدند.
  - برچسب شواهد اصلاح شد؛ «۵+ کتاب» به «عنوان آموزشی در همکاری تألیف و ویراستاری (خیلی سبز/ماز)» و «۳ محصولات» به «سامانهٔ طراحی و توسعه‌یافته» تغییر کرد.
  - بخش «مناسب است اگر / مناسب نیست اگر» اضافه شد.
  - SLA پاسخ و سه گام بعد از تماس به بخش تماس اضافه شد.
  - عنوان، توضیح متا، OG و توییتر با وعدهٔ جدید هم‌راستا شد.
- شاهد: `C:\Users\pro\AppData\Local\Temp\opencode\sv-content\wp1-{before,after}-{1440,390}.png`؛ `scrollWidth === innerWidth` در ۳۹۰/۷۶۸/۱۴۴۰؛ `qa/tag_balance.py` سبز.

## WP10 — ارقام فارسی و یکدستی اصطلاح‌ها
- تاریخ: ۹ دسامبر ۲۰۲۶
- فایل‌ها: `contact.html`, `index.html`, `about.html`, `projects.html`, `works.html`, `services.html`, `shop.html`, `gallery.html`, `magazine.html`, `lead-harvest.html`, `resume/fa/index.html`
- خلاصه:
  - شماره‌های نمایشی تماس و «مسیرهای جایگزین» با ارقام فارسی؛ `tel:` لاتین ماند.
  - سال کاپی‌رایت در همهٔ صفحه‌های فارسی ۲۰۲۶؛ نام برند در فوتر صفحه‌های ناهمگون به «صادق وحیدی» یکدست شد؛ «تمام حقوق» به «تمامی حقوق».
  - «responsive» → «واکنش‌گرا» و «SEO فنی» → «سئوی فنی» در پروژه‌ها و رزومهٔ فارسی.
  - شماره‌های نمونه‌کار رزومه (۰۱–۰۴) و «آنالیتیکس ۴» فارسی شد.
  - نام برند «نسیبه‌گل» به «نسیبا گل» در صفحهٔ اصلی و آثار اصلاح شد.
  - موارد لاتین باقی‌مانده عمدی‌اند: URL، ایمیل، مدل/کد فنی (A54، 4013، Muller 1418، APA 6th) و نام ابزارها.
- شاهد: `C:\Users\pro\AppData\Local\Temp\opencode\sv-content\wp10-{before,after}-{1440,390}.png`؛ `scrollWidth === innerWidth`؛ `qa/tag_balance.py` سبز.

## WP6 — تماس: تعهد پاسخ، NDA و رضایت
- تاریخ: ۹ دسامبر ۲۰۲۶
- فایل‌ها: `contact.html`, `assets/contact.css`, `assets/contact.js`
- خلاصه:
  - SLA در هیرو: «حداکثر ۱ روز کاری، شنبه–چهارشنبه ۹–۱۸ تهران» + جملهٔ NDA.
  - «بعد از ارسال» در سه گام بالای فرم.
  - چک‌باکس رضایت اجباری با اعتبارسنجی JS؛ فیلد `consent` به Payload اضافه شد.
  - `contact.css` فقط برای اندازهٔ ۲۰×۲۰ چک‌باکس سه قاعدهٔ محدود گرفت (D10).
  - Endpoint، Honeypot، Timestamp و ساختار بقیهٔ فیلدها دست‌نخورده.
- شاهد: تست Playwright: پیام خطای فیلد، پیام «کادر رضایت»، ارسال موفق با Payload شامل `consent:'yes'`، ریست شدن چک‌باکس؛ `scrollWidth === innerWidth`؛ `node --check` سبز؛ `qa/tag_balance.py` سبز. اسکرین‌شات: `wp6-{before,after}-{1440,390}.png`.

## WP4 — فروشگاه: پیش‌نمایش «به‌زودی» بدون پرداخت
- تاریخ: ۹ دسامبر ۲۰۲۶
- فایل‌ها: `shop.html`, `services.html`, `sitemap.xml`, `index.html`, `about.html`, `contact.html`, `gallery.html`, `lead-harvest.html`, `magazine.html`, `projects.html`, `works.html`, `404.html`, `resume.html`, `magazine/agency-mongol-narrative.html`, `magazine/content-system-customers.html`, `resume/fa/index.html`, `resume/en/index.html`, `qa/en_src/shop.html`, `qa/build_en_pages.py`, `en/shop.html`
- خلاصه:
  - لینک «فروشگاه» از منو و فوتر همهٔ صفحه‌های فارسی حذف شد؛ در `shop.html` هم لینک منو/فوتر با `aria-current` برداشته شد.
  - «خدمات» در `resume/fa` به `/services.html` و «Services» در `resume/en` به `/en/services.html` وصل شد (قبلاً هر دو به فروشگاه می‌رفتند).
  - `shop.html`: عنوان/توضیح/OG/توییتر «به‌زودی»؛ `robots` به `noindex, nofollow`؛ اسکیمای `CollectionPage` حذف؛ هیرو «فروشگاه در حال آماده‌سازی» با CTA «درخواست خدمت».
  - پنج دکمهٔ «خرید و پرداخت» به «درخواست این خدمت» (لینک فرم تماس) تبدیل شد؛ دیالوگ پرداخت، نوار وضعیت sandbox، `noscript` خرید و اسکریپت `assets/shop.js` از صفحه حذف شدند. تعرفه به «تعرفهٔ راهنما» تغییر کرد.
  - «روند خرید» → «روند درخواست»؛ FAQ از «پیش از پرداخت» به «پیش از درخواست» با پاسخ «خرید آنلاین فعال نیست».
  - `services.html`: ادعای «خرید آنلاین» و ارجاع به درگاه زرین‌پال از متن مرئی و JSON-LD حذف شد.
  - `sitemap.xml`: هر دو ورودی `shop.html` و `en/shop.html` حذف شد.
  - EN: `qa/en_src/shop.html` به نسخهٔ coming-soon بازنویسی و `en/shop.html` فقط از همان منبع بازتولید شد؛ `qa/build_en_pages.py` مجموعهٔ `NOINDEX` گرفت. منوی EN عمداً دست‌نخورده ماند (D8).
- شاهد: `wp4-{before,after}-{1440,390}.png`؛ `scrollWidth === innerWidth` در ۱۴۴۰/۳۹۰؛ `qa/tag_balance.py` سبز؛ فروشگاه: ۰ `[data-buy]`، ۰ دیالوگ، `robots=noindex, nofollow`، `lang=fa dir=rtl`؛ ۹ لینک منو و ۸ لینک فوتر بدون فروشگاه.

