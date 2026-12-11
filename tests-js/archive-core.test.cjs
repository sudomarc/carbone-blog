const test = require('node:test');
const assert = require('node:assert/strict');
const { filterAndSort } = require('../assets/js/archive-core.js');

const articles = [
  { title: 'A study of quantum sensors', summary: 'New methods in measurement', category: 'science', published_at: '2026-11-01T09:00:00Z' },
  { title: 'Security in connected systems', summary: 'A closer look at network risk', category: 'cybersecurity', published_at: '2026-12-01T09:00:00Z' },
  { title: 'The science of better diagnostics', summary: 'Research and health systems', category: 'health', published_at: '2026-10-01T09:00:00Z' },
];

test('search matches title and summary without case sensitivity', () => {
  assert.deepEqual(filterAndSort(articles, { query: 'NETWORK' }).map((item) => item.category), ['cybersecurity']);
  assert.deepEqual(filterAndSort(articles, { query: 'measurement' }).map((item) => item.category), ['science']);
});

test('category and text filters combine', () => {
  assert.deepEqual(filterAndSort(articles, { category: 'health', query: 'diagnostics' }).map((item) => item.category), ['health']);
  assert.deepEqual(filterAndSort(articles, { category: 'health', query: 'quantum' }), []);
});

test('chronological sorting supports newest and oldest first', () => {
  assert.deepEqual(filterAndSort(articles, { sort: 'newest' }).map((item) => item.category), ['cybersecurity', 'science', 'health']);
  assert.deepEqual(filterAndSort(articles, { sort: 'oldest' }).map((item) => item.category), ['health', 'science', 'cybersecurity']);
});
