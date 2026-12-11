/* Shared article reading controls for both legacy and current CARBONE Notes pages. */
(function () {
  "use strict";

  const articleBody = document.querySelector(".article-body");
  if (!articleBody) return;

  const articleRoot = articleBody.closest(".article-shell, .article-wrap, article") || articleBody;

  function ensureProgress() {
    let progress = document.querySelector(".reading-progress");
    if (!progress) {
      progress = document.createElement("div");
      progress.className = "reading-progress";
      document.body.insertBefore(progress, document.body.firstChild);
    }

    progress.setAttribute("role", "progressbar");
    progress.setAttribute("aria-label", "Reading progress");
    progress.setAttribute("aria-valuemin", "0");
    progress.setAttribute("aria-valuemax", "100");
    progress.setAttribute("aria-valuenow", "0");

    let bar = progress.querySelector(".reading-progress__bar");
    if (!bar) {
      bar = document.createElement("span");
      bar.className = "reading-progress__bar";
      progress.appendChild(bar);
    }

    return { progress, bar };
  }

  function slugify(value) {
    return value.toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "") || "section";
  }

  function ensureToc(headings) {
    let toc = document.getElementById("article-toc");

    if (headings.length < 3) {
      if (toc) toc.hidden = true;
      return;
    }

    if (!toc) {
      toc = document.createElement("nav");
      toc.className = "article-toc";
      toc.id = "article-toc";
      toc.setAttribute("aria-label", "On this page");

      const label = document.createElement("p");
      label.className = "article-toc__label";
      label.textContent = "On this page";

      const list = document.createElement("ol");
      toc.appendChild(label);
      toc.appendChild(list);

      const layout = articleBody.closest(".article-layout");
      const insertionPoint = layout || articleBody;
      insertionPoint.parentNode.insertBefore(toc, insertionPoint);
    }

    let list = toc.querySelector("ol");
    if (!list) {
      list = document.createElement("ol");
      toc.appendChild(list);
    }
    while (list.firstChild) list.removeChild(list.firstChild);

    const idOwners = new Map();
    document.querySelectorAll("[id]").forEach(function (element) {
      if (!idOwners.has(element.id)) idOwners.set(element.id, element);
    });
    const used = new Set();

    headings.forEach(function (heading) {
      const headingText = (heading.textContent || "").trim();
      if (!headingText) return;

      const originalId = (heading.id || "").trim();
      let id = originalId;
      if (!id || used.has(id) || (idOwners.has(id) && idOwners.get(id) !== heading)) {
        const base = slugify(headingText);
        id = base;
        let suffix = 2;
        while (idOwners.has(id) || used.has(id)) {
          id = base + "-" + suffix++;
        }
        heading.id = id;
      }

      if (!idOwners.has(id)) idOwners.set(id, heading);
      used.add(id);

      const item = document.createElement("li");
      const link = document.createElement("a");
      link.setAttribute("href", "#" + encodeURIComponent(id));
      link.textContent = headingText;
      item.appendChild(link);
      list.appendChild(item);
    });

    toc.hidden = list.children.length === 0;
  }

  const controls = ensureProgress();
  const headings = Array.from(articleBody.querySelectorAll("h2"));
  ensureToc(headings);

  let framePending = false;
  function updateProgress() {
    const rect = articleRoot.getBoundingClientRect();
    const start = rect.top + window.scrollY;
    const scrollRange = rect.height - window.innerHeight;
    let value = 0;

    if (scrollRange <= 0) {
      value = window.scrollY >= start ? 100 : 0;
    } else {
      const travelled = Math.max(0, window.scrollY - start);
      value = Math.min(100, Math.round((travelled / scrollRange) * 100));
    }

    controls.bar.style.transform = "scaleX(" + value / 100 + ")";
    controls.progress.setAttribute("aria-valuenow", String(value));
    framePending = false;
  }

  function scheduleProgress() {
    if (framePending) return;
    framePending = true;
    window.requestAnimationFrame(updateProgress);
  }

  window.addEventListener("scroll", scheduleProgress, { passive: true });
  window.addEventListener("resize", scheduleProgress);
  window.addEventListener("load", scheduleProgress, { once: true });
  updateProgress();
})();
