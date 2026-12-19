/* home-v2.js — role switch and the local site assistant.
   No dependencies, no network calls: every answer is a fixed card that
   points at an existing page. Loaded on the home page only. */
(function () {
  "use strict";

  /* ---------- role switch ---------- */
  var lede = document.getElementById("hvLede");
  var hats = document.querySelectorAll(".hv-hat");
  if (lede && hats.length) {
    var variants = {
      design: lede.getAttribute("data-design"),
      dev: lede.getAttribute("data-dev")
    };
    Array.prototype.forEach.call(hats, function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-hat");
        if (!variants[key]) return;
        if (btn.getAttribute("aria-pressed") === "true") return;
        lede.classList.remove("swap");
        void lede.offsetWidth;
        lede.textContent = variants[key];
        lede.classList.add("swap");
        Array.prototype.forEach.call(hats, function (other) {
          other.setAttribute("aria-pressed", other === btn ? "true" : "false");
        });
      });
    });
  }

  /* ---------- fact counters: count up once, on first view ---------- */
  var counters = document.querySelectorAll(".hv-facts b[data-count]");
  if (counters.length && "IntersectionObserver" in window) {
    var reducedMotions = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var faDigits = document.documentElement.lang !== "en";
    function fmtCount(n, suffix) {
      return (faDigits ? n.toLocaleString("fa-IR") : String(n)) + suffix;
    }
    if (reducedMotions) {
      Array.prototype.forEach.call(counters, function (el) {
        el.textContent = fmtCount(parseInt(el.getAttribute("data-count"), 10) || 0,
          el.getAttribute("data-suffix") || "");
      });
    } else {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var el = entry.target;
          cio.unobserve(el);
          var target = parseInt(el.getAttribute("data-count"), 10) || 0;
          var suffix = el.getAttribute("data-suffix") || "";
          el.textContent = fmtCount(0, suffix);
          var t0 = null;
          function step(ts) {
            if (!t0) t0 = ts;
            var p = Math.min((ts - t0) / 900, 1);
            var eased = 1 - Math.pow(1 - p, 3);
            el.textContent = fmtCount(Math.round(target * eased), suffix);
            if (p < 1) requestAnimationFrame(step);
          }
          requestAnimationFrame(step);
        });
      }, { threshold: 0.4 });
      Array.prototype.forEach.call(counters, function (el) { cio.observe(el); });
    }
  }

  /* ---------- pointer motion: hero parallax + card tilt (fine pointers) ---------- */
  if (window.matchMedia("(hover: hover) and (pointer: fine)").matches &&
      !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var heroEl = document.getElementById("hero");
    if (heroEl) {
      heroEl.addEventListener("mousemove", function (e) {
        var r = heroEl.getBoundingClientRect();
        var mx = ((e.clientX - r.left) / r.width - 0.5) * 10;
        var my = ((e.clientY - r.top) / r.height - 0.5) * 6;
        heroEl.style.setProperty("--hmx", mx.toFixed(1) + "px");
        heroEl.style.setProperty("--hmy", my.toFixed(1) + "px");
      });
      heroEl.addEventListener("mouseleave", function () {
        heroEl.style.setProperty("--hmx", "0px");
        heroEl.style.setProperty("--hmy", "0px");
      });
    }
    Array.prototype.forEach.call(document.querySelectorAll(".hv-card"), function (card) {
      card.addEventListener("mousemove", function (e) {
        var r = card.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width - 0.5;
        var py = (e.clientY - r.top) / r.height - 0.5;
        card.style.transition = "transform .08s linear";
        card.style.transform = "perspective(950px) rotateX(" + (-py * 5).toFixed(2) +
          "deg) rotateY(" + (px * 5).toFixed(2) + "deg)";
      });
      card.addEventListener("mouseleave", function () {
        card.style.transition = "transform .35s ease-out";
        card.style.transform = "";
        window.setTimeout(function () { card.style.transition = ""; }, 400);
      });
    });
  }

  /* ---------- ticker pause control ---------- */
  var tickerBtn = document.querySelector(".hv-ticker-btn");
  var tickerTrack = document.querySelector(".hv-ticker-track");
  if (tickerBtn && tickerTrack) {
    var tickerFa = document.documentElement.lang !== "en";
    tickerBtn.addEventListener("click", function () {
      var paused = tickerTrack.classList.toggle("is-paused");
      tickerBtn.setAttribute("aria-pressed", paused ? "true" : "false");
      tickerBtn.textContent = paused ? (tickerFa ? "ادامه" : "Play") : (tickerFa ? "توقف" : "Pause");
    });
  }

  /* ---------- site assistant ---------- */
  var root = document.getElementById("hvChat");
  if (!root) return;

  var openBtn = document.getElementById("hvChatOpen");
  var panel = document.getElementById("hvChatPanel");
  var closeBtn = document.getElementById("hvChatClose");
  var log = document.getElementById("hvChatLog");
  var form = document.getElementById("hvChatForm");
  var input = document.getElementById("hvChatInput");
  var quick = document.getElementById("hvChatQuick");
  var mail = "mailto:contact@sadeghvahidi.ir";

  var replies = [
    {
      keys: ["خدمات", "خدمت", "چه کاری", "همکاری", "سرویس"],
      html: "<strong>خدمات:</strong> مدیریت پروژهٔ دیجیتال؛ طراحی و مستندسازی سیستم عملیاتی؛ پژوهش بازار و مدل کسب‌وکار؛ طراحی پلتفرم و راه‌اندازی توسعه؛ طراحی و ساخت وب‌سایت؛ مدیریت و تولید محتوا. <a href=\"services.html\">جزئیات خدمات</a>"
    },
    {
      keys: ["پروژه", "نمونه کار", "نمونه‌کار", "کرابی", "روان‌یار", "روانیار", "سبزوار", "رونیکس", "پولکی"],
      html: "<strong>کار منتخب:</strong> کرابی (سامانهٔ تعمیرات سبزوار)، محتوای چندبرند (رونیکس و پولکی)، پژوهش‌های ادبی و روان‌یار. <a href=\"projects.html\">همهٔ پروژه‌ها</a>"
    },
    {
      keys: ["رزومه", "سابقه", "تحصیل", "دانشگاه", "cv"],
      html: "<strong>رزومه:</strong> کارشناسی مدیریت مالی، دانشگاه تهران؛ مدیریت پروژه و تولید محتوا. <a href=\"resume/fa/\">نسخهٔ کامل رزومه</a>"
    },
    {
      keys: ["تماس", "ایمیل", "تلگرام", "شماره", "تلفن", "ارتباط"],
      html: "<strong>تماس:</strong> contact@sadeghvahidi.ir · تلگرام <span dir=\"ltr\">@SadeghVahidi</span> · ۰۹۱۵۳۷۵۳۸۵۹. پاسخ حداکثر ۱ روز کاری. <a href=\"contact.html#form\">فرم تماس</a>"
    },
    {
      keys: ["هزینه", "قیمت", "بودجه", "تعرفه", "چقدر"],
      html: "<strong>هزینه:</strong> حداقل بودجه از قبل اعلام نمی‌شود؛ دامنه، خروجی و بازه پس از بررسی اولیه در پیشنهاد مکتوب می‌آید. <a href=\"contact.html#form\">درخواست بررسی</a>"
    },
    {
      keys: ["زمان", "مدت", "چند وقت", "تحویل", "بازه"],
      html: "<strong>زمان:</strong> بازه به دامنه بستگی دارد و در پیشنهاد مکتوب مشخص می‌شود. پاسخ اولیه: حداکثر ۱ روز کاری."
    },
    {
      keys: ["مجله", "مقاله", "محتوا", "بلاگ"],
      html: "<strong>مجله:</strong> ۳۰+ مقاله برای رونیکس، ۱۲+ مقاله برای پولکی و یادداشت‌های سیستم و محتوا. <a href=\"magazine.html\">مجله</a>"
    },
    {
      keys: ["nda", "محرمانه", "محرمانگی"],
      html: "<strong>محرمانگی:</strong> در صورت نیاز NDA امضا می‌کنیم و جزئیات پروژه محرمانه می‌ماند."
    },
    {
      keys: ["درباره", "کی هستی", "کی هستید", "معرفی"],
      html: "<strong>معرفی:</strong> مدیر پروژهٔ دیجیتال و طراح سیستم‌های عملیاتی. <a href=\"about.html\">دربارهٔ من</a>"
    },
    {
      keys: ["سلام", "درود", "وقت بخیر"],
      html: "سلام. دربارهٔ خدمات، پروژه‌ها، رزومه، هزینه یا راه تماس بپرسید."
    }
  ];

  var isEn = document.documentElement.lang === "en";
  if (isEn) {
    replies = [
      {
        keys: ["services", "service", "what do you do", "offer", "consulting"],
        html: "<strong>Services:</strong> digital project management; operational-system design and documentation; market & business-model research; platform design and dev lead-in; website design and build; content management and production. <a href=\"services.html\">Service details</a>"
      },
      {
        keys: ["projects", "work", "portfolio", "karabi", "ravan yar", "ravanyar", "sabzevar", "ronix", "poolaki"],
        html: "<strong>Selected work:</strong> Karabi (Sabzevar repair system), multi-brand content (Ronix, Poolaki), literary research and Ravan Yar. <a href=\"projects.html\">All projects</a>"
      },
      {
        keys: ["resume", "cv", "experience", "education", "university", "background"],
        html: "<strong>Resume:</strong> BSc Financial Management, University of Tehran; project management and content production. <a href=\"/resume/en/\">Full resume</a>"
      },
      {
        keys: ["contact", "email", "telegram", "phone", "reach", "call"],
        html: "<strong>Contact:</strong> contact@sadeghvahidi.ir · Telegram <span dir=\"ltr\">@SadeghVahidi</span> · +98 915 375 3859. Reply within 1 business day. <a href=\"contact.html#form\">Contact form</a>"
      },
      {
        keys: ["cost", "price", "budget", "rate", "charge"],
        html: "<strong>Cost:</strong> no minimum budget is published; scope, deliverables and timeline come in a written proposal after a first look. <a href=\"contact.html#form\">Request a review</a>"
      },
      {
        keys: ["time", "timeline", "how long", "deadline", "duration"],
        html: "<strong>Timeline:</strong> depends on scope and is fixed in the written proposal. First reply: within 1 business day."
      },
      {
        keys: ["magazine", "article", "articles", "blog", "content"],
        html: "<strong>Magazine:</strong> 30+ articles for Ronix, 12+ for Poolaki, plus notes on systems and content. <a href=\"magazine.html\">Magazine</a>"
      },
      {
        keys: ["nda", "confidential", "privacy"],
        html: "<strong>Confidentiality:</strong> we sign an NDA when needed and project details stay private."
      },
      {
        keys: ["about", "who are you", "intro"],
        html: "<strong>About:</strong> digital project manager and operational-systems designer. <a href=\"about.html\">About me</a>"
      },
      {
        keys: ["hello", "hi", "hey"],
        html: "Hello. Ask about services, projects, resume, cost or how to get in touch."
      }
    ];
  }

  function normalize(text) {
    return text
      .replace(/[يى]/g, "ی")
      .replace(/ك/g, "ک")
      .replace(/[أإآ]/g, "ا")
      .replace(/\u200c/g, " ")
      .replace(/\s+/g, " ")
      .toLowerCase()
      .trim();
  }

  /* Invariant: replies[].html are fixed literals — never interpolate user input into them. */
  function keyHit(n, key) {
    var k = normalize(key);
    if (/^[a-z0-9 ]+$/.test(k)) {
      var pat = "(?:^|[^a-z])" + k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?:[^a-z]|$)";
      return new RegExp(pat).test(n);
    }
    return n.indexOf(k) !== -1;
  }

  function addMessage(html, kind) {
    var p = document.createElement("p");
    p.className = "hv-chat-msg hv-chat-msg--" + kind;
    p.innerHTML = html;
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }

  function addUser(text) {
    var p = document.createElement("p");
    p.className = "hv-chat-msg hv-chat-msg--user";
    p.textContent = text;
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }

  function addFallback(question) {
    var p = document.createElement("p");
    p.className = "hv-chat-msg hv-chat-msg--bot";
    p.appendChild(document.createTextNode(isEn ? "I don't have a canned answer for that. " : "پاسخ آمادهٔ این مورد را ندارم. "));
    var a = document.createElement("a");
    a.href = mail + "?subject=" + encodeURIComponent(isEn ? "Question from the site" : "پرسش از سایت") +
      "&body=" + encodeURIComponent(question);
    a.textContent = isEn ? "Send this question by email instead" : "همین پرسش را با ایمیل بفرستید";
    p.appendChild(a);
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }

  function answer(question) {
    var clean = question.trim();
    if (!clean) return;
    var n = normalize(clean);
    var hit = null;
    for (var i = 0; i < replies.length; i += 1) {
      for (var k = 0; k < replies[i].keys.length; k += 1) {
        if (keyHit(n, replies[i].keys[k])) {
          hit = replies[i];
          break;
        }
      }
      if (hit) break;
    }
    addUser(clean);
    if (hit) addMessage(hit.html, "bot");
    else addFallback(clean);
  }

  function openPanel() {
    panel.hidden = false;
    openBtn.setAttribute("aria-expanded", "true");
    input.focus();
  }

  function closePanel() {
    panel.hidden = true;
    openBtn.setAttribute("aria-expanded", "false");
    openBtn.focus();
  }

  openBtn.addEventListener("click", function () {
    if (panel.hidden) openPanel();
    else closePanel();
  });
  closeBtn.addEventListener("click", closePanel);

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !panel.hidden) closePanel();
  });

  quick.addEventListener("click", function (event) {
    var btn = event.target.closest("button[data-q]");
    if (!btn) return;
    answer(btn.getAttribute("data-q"));
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var question = input.value;
    input.value = "";
    answer(question);
  });
})();

/* live location clock + date beside the hero label (2026-12-19):
   FA = Asia/Tehran + Jalali date (fa-IR), EN = Europe/London + Gregorian (en-GB) */
(function () {
  var clock = document.querySelector(".hv-clock");
  var dateEl = document.querySelector(".hv-date");
  if (!clock) return;
  var en = (document.documentElement.lang || "").toLowerCase().indexOf("en") === 0;
  var tz = en ? "Europe/London" : "Asia/Tehran";
  var locale = en ? "en-GB" : "fa-IR";
  var timeFmt = new Intl.DateTimeFormat(locale, {
    timeZone: tz, hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false
  });
  var dateFmt = new Intl.DateTimeFormat(locale, {
    timeZone: tz, weekday: "long", day: "numeric", month: "long", year: "numeric"
  });
  function tick() {
    var now = new Date();
    try {
      clock.textContent = timeFmt.format(now);
      if (dateEl) {
        var parts = {};
        dateFmt.formatToParts(now).forEach(function (p) { parts[p.type] = p.value; });
        dateEl.textContent = en
          ? parts.weekday + ", " + parts.day + " " + parts.month + " " + parts.year
          : parts.weekday + " " + parts.day + " " + parts.month + " " + parts.year;
      }
    } catch (e) { /* keep placeholders */ }
  }
  tick();
  window.setInterval(tick, 1000);
})();
