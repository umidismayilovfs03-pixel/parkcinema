// Səhifə serverdən hansı dildə gəlibsə, JS mesajları da o dildə olsun
let currentStrings = window.I18N || {};

function toggleMenu() {
  const nav = document.getElementById("nav") || document.getElementById("navbar") || document.getElementById("nav-links");
  if (nav) {
    nav.classList.toggle("open");
    nav.classList.toggle("show");
  }
}

function filterFilms(type) {
  document.querySelectorAll(".movie").forEach(movie => {
    movie.style.display =
      type === "all" || movie.dataset.type === type
        ? ""
        : "none";
  });
}

function showSessions() {
  const cinemaEl = document.getElementById("cinema");
  const dateEl = document.getElementById("date");
  const msgEl = document.getElementById("message");
  if (!cinemaEl || !msgEl) return;

  const cinema = cinemaEl.value;
  const date = dateEl ? dateEl.value : "";
  const prefix = currentStrings.session_msg_prefix || "Seçiminiz:";
  const suffix = currentStrings.session_msg_suffix || "Nümunə layihədə real seans cədvəli yoxdur.";

  msgEl.textContent =
    prefix + " " + cinema +
    (date ? " — " + date : "") +
    ". " + suffix;
}

function buyTicket() {
  const msg = currentStrings.ticket_alert || "Bilet sifarişi üçün rəsmi Park Cinema saytına keçin: https://new.parkcinema.az/az";
  alert(msg);
}

// ========== 3-LANGUAGE SWITCHER (AZ, EN, RU) ==========
const switcher = document.getElementById("langSwitcher");
if (switcher) {
  const button = switcher.querySelector(".lang-current");

  function closeMenu() {
    switcher.classList.remove("open");
    if (button) button.setAttribute("aria-expanded", "false");
  }

  if (button) {
    button.addEventListener("click", (e) => {
      e.stopPropagation();
      const isOpen = switcher.classList.toggle("open");
      button.setAttribute("aria-expanded", String(isOpen));
    });
  }

  document.addEventListener("click", closeMenu);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeMenu();
  });

  async function setLanguage(lang) {
    try {
      const res = await fetch(`/api/translations/${lang}`);
      if (!res.ok) throw new Error("Translation not found");
      const payload = await res.json();

      // Səhifədə bazadan gələn mətn varsa (filmlər, FAQ...), onlar serverdə
      // tərcümə olunur — ona görə səhifəni yeniləmək lazımdır
      if (document.body.hasAttribute("data-db-content")) {
        location.reload();
        return;
      }
      const dict = payload.strings || {};
      currentStrings = dict;

      document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.dataset.i18n;
        if (dict[key] !== undefined) el.textContent = dict[key];
      });

      document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
        const key = el.dataset.i18nPlaceholder;
        if (dict[key] !== undefined) el.placeholder = dict[key];
      });

      const flagEl = document.getElementById("currentFlag");
      const labelEl = document.getElementById("currentLabel");
      if (flagEl && payload.flag) flagEl.src = payload.flag;
      if (labelEl && payload.label) labelEl.textContent = payload.label;
      document.documentElement.lang = lang;
    } catch (err) {
      console.error(err);
      window.location.href = `/set_language/${lang}`;
    }
  }

  switcher.querySelectorAll(".lang-menu a[data-lang]").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      setLanguage(link.dataset.lang);
      closeMenu();
    });
  });
}

// ========== PREMYERAYA GERİ SAYIM ==========
// İstifadə: <div class="countdown" data-countdown="2026-12-19T20:00:00+04:00"></div>
function updateCountdowns() {
  document.querySelectorAll("[data-countdown]").forEach((box) => {
    const left = new Date(box.dataset.countdown) - new Date();

    if (left <= 0) {
      box.textContent = currentStrings.cd_started || "Premyera başladı!";
      return;
    }

    const parts = [
      [Math.floor(left / 86400000), "cd_days", "gün"],
      [Math.floor(left / 3600000) % 24, "cd_hours", "saat"],
      [Math.floor(left / 60000) % 60, "cd_min", "dəq"],
      [Math.floor(left / 1000) % 60, "cd_sec", "san"],
    ];

    box.innerHTML = parts
      .map(([num, key, fallback]) =>
        `<div><b>${String(num).padStart(2, "0")}</b><small>${currentStrings[key] || fallback}</small></div>`)
      .join("");
  });
}

if (document.querySelector("[data-countdown]")) {
  updateCountdowns();
  setInterval(updateCountdowns, 1000);
}
