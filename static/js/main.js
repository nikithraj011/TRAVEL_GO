/* TravelGo – site-wide behaviour: mobile nav, header shadow, flash close, confirm dialogs, reveal-on-scroll */
(function () {
  "use strict";

  // Mobile navigation (public site)
  var toggle = document.getElementById("navToggle");
  var nav = document.getElementById("mainNav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); }
    });
  }

  // Admin sidebar toggle
  var sideToggle = document.getElementById("sidebarToggle");
  var sidebar = document.getElementById("sidebar");
  var backdrop = document.getElementById("sidebarBackdrop");
  function setSidebar(open) {
    if (!sidebar) return;
    sidebar.classList.toggle("open", open);
    if (backdrop) backdrop.classList.toggle("show", open);
    if (sideToggle) sideToggle.setAttribute("aria-expanded", open ? "true" : "false");
  }
  if (sideToggle) sideToggle.addEventListener("click", function () { setSidebar(!sidebar.classList.contains("open")); });
  if (backdrop) backdrop.addEventListener("click", function () { setSidebar(false); });

  // Header shadow after scrolling
  var header = document.getElementById("siteHeader");
  if (header) {
    var onScroll = function () { header.classList.toggle("scrolled", window.scrollY > 8); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Dismiss flash messages (success messages fade out by themselves)
  document.querySelectorAll(".flash").forEach(function (box) {
    var close = box.querySelector(".flash-close");
    if (close) close.addEventListener("click", function () { box.remove(); });
    if (box.classList.contains("flash-success")) setTimeout(function () { box.remove(); }, 7000);
  });

  // Ask before destructive actions: <form data-confirm="Are you sure?">
  document.addEventListener("submit", function (e) {
    var message = e.target.getAttribute && e.target.getAttribute("data-confirm");
    if (message && !window.confirm(message)) e.preventDefault();
  });

  // Gentle reveal for cards and section headings
  var items = document.querySelectorAll(".section-head, .card, .feature, .testimonial");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("visible"); io.unobserve(en.target); } });
    }, { threshold: 0.08 });
    items.forEach(function (el) { el.classList.add("reveal"); io.observe(el); });
  }
})();
