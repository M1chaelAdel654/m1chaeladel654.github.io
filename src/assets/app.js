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
    fab?.classList.toggle("show", scrollY > hero.offsetHeight * .6);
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
})();
