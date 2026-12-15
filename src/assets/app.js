(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  document.documentElement.classList.add("js");

  /* ---------- mobile menu ---------- */
  const menuBtn = $(".menu-btn"), nav = $("#nav");
  const setMenu = (open) => { nav.classList.toggle("open", open); menuBtn.setAttribute("aria-expanded", open); };
  menuBtn?.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
  $$("#nav a").forEach((a) => a.addEventListener("click", () => setMenu(false)));
  addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });

  /* ---------- header shadow + floating WhatsApp after the hero ---------- */
  const top = $(".top"), fab = $(".fab"), hero = $(".hero");
  const onScroll = () => {
    top.classList.toggle("scrolled", scrollY > 8);
    fab?.classList.toggle("show", scrollY > (hero ? hero.offsetHeight * .6 : 200));
  };
  addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------- gentle reveal ---------- */
  const rv = new IntersectionObserver((en) => en.forEach((x) => {
    if (x.isIntersecting) { x.target.classList.add("on"); rv.unobserve(x.target); }
  }), { threshold: .1, rootMargin: "0px 0px -40px 0px" });
  $$(".rv").forEach((el) => rv.observe(el));

  /* ---------- project filter ---------- */
  const chips = $$(".chip");
  const filter = (g) => {
    chips.forEach((c) => c.setAttribute("aria-pressed", c.dataset.g === g));
    $$("[data-g]:not(.chip):not(a)").forEach((el) => {
      el.classList.toggle("hide", g !== "all" && el.dataset.g !== g);
      el.classList.add("on");
    });
    const h = $(".more__h"), anyMore = $$(".more__it:not(.hide)").length;
    if (h) h.classList.toggle("hide", !anyMore);
  };
  chips.forEach((c) => c.addEventListener("click", () => filter(c.dataset.g)));
  $$("a[data-go]").forEach((a) => a.addEventListener("click", () => filter(a.dataset.go)));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- rotating word in the hero ---------- */
  const rot = $(".rot");
  if (rot && !reduce) {
    const words = JSON.parse(rot.dataset.words);
    let i = 0;
    setInterval(() => {
      const cur = rot.querySelector("b:not(.out)");
      const nx = document.createElement("b");
      nx.className = "in"; nx.textContent = words[(i = (i + 1) % words.length)];
      rot.append(nx);
      requestAnimationFrame(() => requestAnimationFrame(() => { nx.className = ""; cur.className = "out"; }));
      setTimeout(() => cur.remove(), 600);
    }, 2400);
  }

  /* ---------- count-up numbers ---------- */
  const cnt = new IntersectionObserver((en) => en.forEach((x) => {
    if (!x.isIntersecting) return;
    cnt.unobserve(x.target);
    const el = x.target, end = +el.dataset.count, tpl = el.dataset.tpl, t0 = performance.now();
    const step = (t) => {
      const k = Math.min(1, (t - t0) / 1300), v = Math.round(end * (1 - Math.pow(1 - k, 3)));
      el.textContent = tpl.replace("#", v);
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }), { threshold: .6 });
  if (!reduce) $$("[data-count]").forEach((el) => cnt.observe(el));

  /* ---------- try your app ---------- */
  const mk = $("#mock");
  if (mk) {
    const types = JSON.parse(mk.dataset.types), groups = JSON.parse(mk.dataset.groups);
    const input = $("#tryName"), cta = $("#tryCta"), sec = $("#try");
    let type = "teachers";
    const typed = () => input.value.trim();
    const name = () => typed() || types[type].name || mk.dataset.default;
    // logo letter: skip titles like "Mr.", "Dr.", "مستر", "عيادة" so the initial is the actual name
    const initial = (n) => {
      const words = n.split(/\s+/).filter((w) => !/^(mr|mrs|ms|dr|eng|مستر|مس|د|دكتور|م|أ|عيادة|معرض|شركة|مكتب|صيدلية)[.\/]?$/i.test(w));
      const w = (words[0] || n).replace(/^ال(?=..)/, ""); // "الشفاء" → ش
      return [...w][0] || "★";
    };
    const svg = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
    const txt = (sel, v) => { const el = $(sel); if (el) el.textContent = v ?? ""; };
    const screen = $("#mkScreen");
    const render = (full) => {
      const n = name();
      $("#mkName").textContent = n;
      $("#mkLogo").textContent = initial(n);
      if (full) {
        const t = types[type];
        // fade the screen content out, swap it, fade it back in
        screen.classList.add("swap");
        setTimeout(() => {
          txt("#mkHi", t.hi); txt("#mkCard", t.card); txt("#mkVal", t.value); txt("#mkChip", t.chip);
          $("#mkBar").style.width = t.bar + "%";
          $("#mkTiles").innerHTML = t.tiles.map((x, i) => `<span class="mk__tile"><i>${svg(t.icons[i] || "")}</i>${x.replace(/[<&]/g, "")}</span>`).join("");
          const r = t.row || [];
          txt("#mkRowT", r[0]); txt("#mkRowS", r[1]); txt("#mkRowB", r[2]);
          $("#mkRowIc").innerHTML = svg(t.row_icon || "");
          screen.classList.remove("swap");
        }, 160);
      }
      const msg = (typed() ? cta.dataset.msg : cta.dataset.msg0).replace("{name}", typed()).replace("{type}", groups[type]);
      cta.href = `https://wa.me/${cta.dataset.num}?text=${encodeURIComponent(msg)}`;
    };
    input.addEventListener("input", () => render(false));
    $$(".seg").forEach((b) => b.addEventListener("click", () => {
      $$(".seg").forEach((x) => x.setAttribute("aria-pressed", x === b));
      type = b.dataset.type;
      if (types[type].name) input.placeholder = (document.documentElement.lang === "ar" ? "مثلاً: " : "e.g. ") + types[type].name;
      render(true);
    }));
    $$(".sw").forEach((b) => b.addEventListener("click", () => {
      $$(".sw").forEach((x) => x.setAttribute("aria-pressed", x === b));
      mk.style.setProperty("--mc", b.dataset.color); sec.style.setProperty("--mc", b.dataset.color);
    }));
    render(false);
  }

  /* ---------- article video: load the YouTube player only on click ---------- */
  $$(".vid[data-yt]").forEach((a) => a.addEventListener("click", (ev) => {
    ev.preventDefault();
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${a.dataset.yt}?autoplay=1&rel=0`;
    f.title = a.getAttribute("aria-label") || "YouTube";
    f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    f.allowFullscreen = true;
    const box = Object.assign(document.createElement("div"), { className: "vid" });
    box.appendChild(f);
    a.replaceWith(box);
  }));
})();
