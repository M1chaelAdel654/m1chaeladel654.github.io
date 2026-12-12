(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* ---------- language wipe (enter) ---------- */
  const wipe = $(".wipe");
  if (sessionStorage.getItem("wipe")) {
    sessionStorage.removeItem("wipe");
    wipe.classList.add("closed");
    requestAnimationFrame(() => requestAnimationFrame(() => wipe.classList.remove("closed")));
  }
  /* ---------- language wipe (leave) ---------- */
  $$("[data-lang-switch]").forEach((a) =>
    a.addEventListener("click", (e) => {
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      e.preventDefault();
      wipe.classList.add("closed");
      sessionStorage.setItem("wipe", "1");
      setTimeout(() => (location.href = a.href), 520);
    })
  );

  /* ---------- mobile menu ---------- */
  const menuBtn = $(".menu-btn"), nav = $(".nav");
  menuBtn?.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    menuBtn.setAttribute("aria-expanded", open);
  });
  $$(".nav a").forEach((a) => a.addEventListener("click", () => nav.classList.remove("open")));

  /* ---------- debugPaint toggle ---------- */
  const dbg = $("#debugBtn");
  dbg?.addEventListener("click", () => {
    const on = document.body.classList.toggle("debug");
    dbg.setAttribute("aria-pressed", on);
  });

  /* ---------- phone builds itself when visible ---------- */
  const dev = $(".device-wrap");
  if (dev) new IntersectionObserver((en, o) => {
    if (en[0].isIntersecting) { dev.classList.add("built"); o.disconnect(); }
  }, { threshold: .35 }).observe(dev);

  /* ---------- reveal + inspector active state ---------- */
  const rv = new IntersectionObserver((en) => en.forEach((x) => {
    if (x.isIntersecting) { x.target.classList.add("on"); rv.unobserve(x.target); }
  }), { threshold: .12 });
  $$(".rv").forEach((el) => rv.observe(el));

  const links = new Map($$(".tree a").map((a) => [a.getAttribute("href").slice(1), a]));
  const secs = $$(".w[id]");
  const spy = new IntersectionObserver((en) => en.forEach((x) => {
    if (!x.isIntersecting) return;
    x.target.classList.add("in-view");
    links.forEach((a) => a.classList.remove("active"));
    links.get(x.target.id)?.classList.add("active");
    const p = $("#propW"); if (p) p.textContent = x.target.dataset.widget || x.target.id;
  }), { rootMargin: "-45% 0px -50% 0px" });
  secs.forEach((s) => spy.observe(s));

  /* ---------- project filter (ChoiceChip) ---------- */
  const chips = $$(".chip");
  chips.forEach((c) => c.addEventListener("click", () => {
    chips.forEach((x) => x.setAttribute("aria-pressed", x === c));
    const cat = c.dataset.cat;
    $$(".card").forEach((card) => card.classList.toggle("hide", cat !== "all" && card.dataset.cat !== cat));
  }));

  /* ---------- count-up stats ---------- */
  const cnt = new IntersectionObserver((en, o) => en.forEach((x) => {
    if (!x.isIntersecting) return;
    o.unobserve(x.target);
    const el = x.target, end = parseFloat(el.dataset.to), dec = (el.dataset.to.split(".")[1] || "").length;
    const suf = el.dataset.suffix || "", t0 = performance.now();
    const step = (t) => {
      const k = Math.min(1, (t - t0) / 1400), e = 1 - Math.pow(1 - k, 3);
      el.textContent = (end * e).toFixed(dec) + suf;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }), { threshold: .6 });
  $$("[data-to]").forEach((el) => cnt.observe(el));

  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fine = matchMedia("(pointer: fine)").matches;
  const rtl = document.documentElement.dir === "rtl";

  /* ---------- hero name: split into letters (words for Arabic, to keep letters joined) ---------- */
  const nm = $("[data-split]");
  if (nm && !reduce) {
    const txt = nm.firstChild, label = txt.textContent.trim();
    let d = 0;
    const frag = document.createDocumentFragment();
    label.split(" ").forEach((w, wi) => {
      if (wi) frag.append(" ");
      const wd = document.createElement("span");
      wd.className = "wd";
      if (rtl) { wd.className += " ch"; wd.style.setProperty("--d", (d += 3)); wd.textContent = w; }
      else [...w].forEach((c) => { const s = document.createElement("span"); s.className = "ch"; s.style.setProperty("--d", d++); s.textContent = c; wd.append(s); });
      frag.append(wd);
    });
    nm.replaceChild(frag, txt); nm.classList.add("split");
  }

  /* ---------- scroll progress along the tree line ---------- */
  const main = $("main");
  const onScroll = () => {
    const r = main.getBoundingClientRect();
    const p = Math.min(1, Math.max(0, (innerHeight - r.top) / (r.height + innerHeight * .2)));
    main.style.setProperty("--p", p.toFixed(3));
  };
  addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------- cards: tilt + spotlight ---------- */
  if (fine && !reduce) $$(".card").forEach((c) => {
    c.addEventListener("pointermove", (ev) => {
      const r = c.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height;
      c.classList.add("live");
      c.style.setProperty("--mx", x * 100 + "%"); c.style.setProperty("--my", y * 100 + "%");
      c.style.setProperty("--ry", (x - .5) * 7 + "deg"); c.style.setProperty("--rx", (.5 - y) * 6 + "deg");
    });
    c.addEventListener("pointerleave", () => { c.style.setProperty("--rx", "0deg"); c.style.setProperty("--ry", "0deg"); });
  });

  /* ---------- magnetic buttons ---------- */
  if (fine && !reduce) $$(".btn").forEach((b) => {
    b.addEventListener("pointermove", (ev) => {
      const r = b.getBoundingClientRect();
      b.style.setProperty("--bx", (ev.clientX - r.left - r.width / 2) * .18 + "px");
      b.style.setProperty("--by", (ev.clientY - r.top - r.height / 2) * .3 + "px");
    });
    b.addEventListener("pointerleave", () => { b.style.setProperty("--bx", 0); b.style.setProperty("--by", 0); });
  });

  /* ---------- hero phone follows the cursor ---------- */
  const device = $(".device");
  if (device && fine && !reduce) addEventListener("pointermove", (ev) => {
    if (scrollY > innerHeight) return;
    device.style.setProperty("--pry", ((ev.clientX / innerWidth) - .5) * 14 + "deg");
    device.style.setProperty("--prx", (.5 - (ev.clientY / innerHeight)) * 10 + "deg");
  }, { passive: true });

  /* ---------- hot reload toast when a new section enters ---------- */
  const toast = $(".toast"), seen = new Set();
  let tt;
  if (toast) {
    const io = new IntersectionObserver((en) => en.forEach((x) => {
      if (!x.isIntersecting || seen.has(x.target.id)) return;
      seen.add(x.target.id);
      if (x.target.id === "home") return;
      $("#toastW").textContent = x.target.dataset.widget;
      $("#toastMs").textContent = 8 + Math.floor(Math.random() * 30);
      toast.classList.add("show"); clearTimeout(tt);
      tt = setTimeout(() => toast.classList.remove("show"), 2200);
    }), { rootMargin: "-40% 0px -55% 0px" });
    secs.forEach((s) => io.observe(s));
  }
})();
