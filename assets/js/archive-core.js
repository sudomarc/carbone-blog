(function (root) {
  'use strict';

  function normalize(value) {
    return String(value || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  }

  function filterAndSort(articles, options = {}) {
    const query = normalize(options.query);
    const category = options.category || 'all';
    const direction = options.sort === 'oldest' ? 1 : -1;

    return articles
      .filter((article) => category === 'all' || article.category === category)
      .filter((article) => !query || normalize(`${article.title} ${article.summary}`).includes(query))
      .slice()
      .sort((a, b) => direction * (Date.parse(a.published_at) - Date.parse(b.published_at)));
  }

  const api = { filterAndSort };
  root.CarboneArchive = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(globalThis);
