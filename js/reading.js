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

  function enhanceSourceLists() {
    document.querySelectorAll(".article-sources").forEach(function (section) {
      section.classList.add("article-sources--curated");
      const list = section.querySelector("ul, ol");
      if (!list) return;
      list.classList.add("source-list");

      list.querySelectorAll("li").forEach(function (item) {
        item.classList.add("source-item");
        const link = item.querySelector("a");
        if (!link) return;
        link.classList.add("source-link");

        if (!item.querySelector(".source-publisher")) {
          const original = (link.textContent || "").trim();
          const separator = original.indexOf(" — ");
          if (separator > 0) {
            const publisher = document.createElement("span");
            publisher.className = "source-publisher";
            publisher.textContent = original.slice(0, separator).trim();
            link.textContent = original.slice(separator + 3).trim();
            item.insertBefore(publisher, link);
          }
        }

        if (!link.querySelector(".source-link-mark")) {
          const mark = document.createElement("span");
          mark.className = "source-link-mark";
          mark.setAttribute("aria-hidden", "true");
          mark.textContent = "↗";
          link.appendChild(mark);
        }
      });
    });
  }

  function ensureArchivedSourceNote(slug) {
    const sourceMissing = new Set(["post-01", "post-12", "post-14", "post-17"]);
    if (!sourceMissing.has(slug) || document.querySelector(".article-sources")) return;

    const note = document.createElement("section");
    note.className = "article-sources article-sources--unavailable";
    note.setAttribute("aria-labelledby", "sources-title");
    const heading = document.createElement("h2");
    heading.id = "sources-title";
    heading.textContent = "Source record";
    const paragraph = document.createElement("p");
    paragraph.textContent = "No source links were included in the archived version of this article.";
    note.appendChild(heading);
    note.appendChild(paragraph);

    const backLink = articleBody.querySelector(".back-link");
    if (backLink) articleBody.insertBefore(note, backLink);
    else articleBody.appendChild(note);
  }

  const RELATED_NOTES = {
    "post-01": ["post-17", "post-23"],
    "post-12": ["post-30", "post-35", "post-21"],
    "post-14": ["post-20", "post-33", "post-25"],
    "post-17": ["post-23", "post-31", "post-19"],
    "post-18": ["post-24", "post-32", "post-22"],
    "post-19": ["post-23", "post-17", "post-31"],
    "post-20": ["post-33", "post-34", "post-27"],
    "post-21": ["post-26", "post-35", "post-12"],
    "post-22": ["post-24", "post-32", "post-18"],
    "post-23": ["post-17", "post-19", "post-31"],
    "post-24": ["post-32", "post-18", "post-22"],
    "post-25": ["post-29", "post-20", "post-14"],
    "post-26": ["post-21", "post-35", "post-30"],
    "post-27": ["post-33", "post-34", "post-20"],
    "post-28": ["post-31", "post-23", "post-17"],
    "post-29": ["post-25", "post-20", "post-14"],
    "post-30": ["post-12", "post-35", "post-26"],
    "post-31": ["post-28", "post-23", "post-19"],
    "post-32": ["post-24", "post-18", "post-22"],
    "post-33": ["post-20", "post-34", "post-27"],
    "post-34": ["post-20", "post-33", "post-27"],
    "post-35": ["post-12", "post-30", "post-26"]
  };

  function addRelatedNotes(slug) {
    if (!slug || document.querySelector(".related-notes")) return;

    fetch(new URL("../posts/manifest.json", document.baseURI).href)
      .then(function (response) {
        if (!response.ok) throw new Error("Article manifest unavailable");
        return response.json();
      })
      .then(function (manifest) {
        if (!manifest || manifest.schema_version !== 1 || !Array.isArray(manifest.posts)) return;

        const posts = manifest.posts;
        const current = posts.find(function (post) { return post.slug === slug; });
        if (!current) return;

        const bySlug = new Map(posts.map(function (post) { return [post.slug, post]; }));
        const selected = (RELATED_NOTES[slug] || [])
          .map(function (relatedSlug) { return bySlug.get(relatedSlug); })
          .filter(Boolean);

        if (selected.length < 3) {
          const fallback = posts
            .filter(function (post) {
              return post.slug !== slug && post.category === current.category &&
                !selected.some(function (item) { return item.slug === post.slug; });
            })
            .sort(function (a, b) {
              return new Date(b.published_at).getTime() - new Date(a.published_at).getTime();
            });
          while (selected.length < 3 && fallback.length) selected.push(fallback.shift());
        }
        if (!selected.length) return;

        const section = document.createElement("section");
        section.className = "related-notes";
        section.setAttribute("aria-labelledby", "related-notes-title");

        const header = document.createElement("header");
        header.className = "related-notes__header";
        const kicker = document.createElement("p");
        kicker.className = "related-notes__kicker";
        kicker.textContent = "CARBONE NOTES / READING PATH";
        const title = document.createElement("h2");
        title.id = "related-notes-title";
        title.textContent = "Continue reading";
        header.appendChild(kicker);
        header.appendChild(title);

        const grid = document.createElement("div");
        grid.className = "related-notes__grid";

        selected.slice(0, 3).forEach(function (post) {
          const card = document.createElement("a");
          card.className = "related-note";
          card.href = post.slug + ".html";

          const meta = document.createElement("span");
          meta.className = "related-note__meta";
          meta.textContent = post.category + " / note " + String(post.id).padStart(2, "0");

          const cardTitle = document.createElement("h3");
          cardTitle.textContent = post.title;

          const excerpt = document.createElement("p");
          excerpt.className = "related-note__excerpt";
          excerpt.textContent = post.excerpt;

          const action = document.createElement("span");
          action.className = "related-note__action";
          action.textContent = "Read note";
          const arrow = document.createElement("span");
          arrow.setAttribute("aria-hidden", "true");
          arrow.textContent = " ↗";
          action.appendChild(arrow);

          card.appendChild(meta);
          card.appendChild(cardTitle);
          card.appendChild(excerpt);
          card.appendChild(action);
          grid.appendChild(card);
        });

        section.appendChild(header);
        section.appendChild(grid);
        const relatedAnchor = articleRoot.querySelector(".article-layout") || articleRoot;
        relatedAnchor.insertAdjacentElement("afterend", section);
      })
      .catch(function () {
        // Reading controls remain available even if the optional article index fails.
      });
  }

  enhanceSourceLists();
  const canonicalUrl = document.querySelector('link[rel="canonical"]');
  const pagePath = canonicalUrl ? new URL(canonicalUrl.href).pathname : window.location.pathname;
  const articleMatch = pagePath.match(/\/(post-\d+)\.html$/);
  const currentSlug = articleMatch ? articleMatch[1] : "";
  ensureArchivedSourceNote(currentSlug);
  addRelatedNotes(currentSlug);

})();
