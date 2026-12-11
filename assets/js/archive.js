(() => {
  const container = document.querySelector('[data-archive]');
  if (!container || !window.CarboneArchive) return;

  const search = container.querySelector('#archive-search');
  const category = container.querySelector('#archive-category');
  const sort = container.querySelector('#archive-sort');
  const results = container.querySelector('[data-archive-results]');
  const count = container.querySelector('[data-archive-count]');
  const empty = container.querySelector('[data-archive-empty]');
  const originalList = results.innerHTML;
  let articles = [];

  const makeNode = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  const render = () => {
    const filtered = window.CarboneArchive.filterAndSort(articles, {
      query: search.value,
      category: category.value,
      sort: sort.value,
    });
    count.textContent = `${filtered.length} ${filtered.length === 1 ? 'article' : 'articles'}`;
    if (articles.length === 0) {
      results.innerHTML = originalList;
      empty.hidden = true;
      return;
    }

    results.replaceChildren();
    empty.hidden = filtered.length !== 0;
    if (filtered.length === 0) return;
    const list = makeNode('div', 'article-list');
    filtered.forEach((article) => {
      const row = makeNode('article', 'article-row');
      const meta = makeNode('div', 'article-row__meta');
      const categoryLink = makeNode('a', 'category-label', article.category_label);
      categoryLink.href = `/${article.category}/`;
      const date = makeNode('time', '', article.date_label);
      date.dateTime = article.published_at;
      meta.append(categoryLink, date);

      const copy = makeNode('div', 'article-row__copy');
      const heading = makeNode('h3');
      const title = makeNode('a', '', article.title);
      title.href = article.url_path;
      heading.append(title);
      copy.append(heading, makeNode('p', '', article.summary));

      const reading = makeNode('div', 'article-row__reading', `${article.reading_time} min read`);
      row.append(meta, copy, reading);
      list.append(row);
    });
    results.append(list);
  };

  [search, category, sort].forEach((control) => control.addEventListener(control === search ? 'input' : 'change', render));

  fetch('/articles.json', { headers: { Accept: 'application/json' } })
    .then((response) => {
      if (!response.ok) throw new Error(`Archive data request failed (${response.status})`);
      return response.json();
    })
    .then((data) => {
      if (!Array.isArray(data)) throw new Error('Archive data is not a list');
      articles = data;
      render();
    })
    .catch(() => {
      // Leave the server-rendered article list visible if enhancement cannot load.
      results.innerHTML = originalList;
    });
})();
