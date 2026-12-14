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
        lede.textContent = variants[key];
        Array.prototype.forEach.call(hats, function (other) {
          other.setAttribute("aria-pressed", other === btn ? "true" : "false");
        });
      });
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
    p.appendChild(document.createTextNode("پاسخ آمادهٔ این مورد را ندارم. "));
    var a = document.createElement("a");
    a.href = mail + "?subject=" + encodeURIComponent("پرسش از سایت") +
      "&body=" + encodeURIComponent(question);
    a.textContent = "همین پرسش را با ایمیل بفرستید";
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
        if (n.indexOf(normalize(replies[i].keys[k])) !== -1) {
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
