const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const themeScript = fs.readFileSync(path.join(__dirname, '../assets/js/theme.js'), 'utf8');

function bootTheme({ systemDark = false, stored = null } = {}) {
  const root = { dataset: {} };
  const label = { text: '' };
  const attributes = {};
  const listeners = {};
  const systemListeners = {};
  const store = new Map(stored === null ? [] : [['carbone-notes-theme', stored]]);
  const toggle = {
    setAttribute(name, value) { attributes[name] = value; },
    querySelector() { return { replaceChildren(node) { label.text = node.textContent; } }; },
    addEventListener(name, callback) { listeners[name] = callback; },
  };
  const context = {
    document: { documentElement: root, querySelector: () => toggle },
    localStorage: {
      getItem(key) { return store.has(key) ? store.get(key) : null; },
      setItem(key, value) { store.set(key, value); },
    },
    window: {
      matchMedia: () => ({
        matches: systemDark,
        addEventListener(name, callback) { systemListeners[name] = callback; },
        addListener(callback) { systemListeners.change = callback; },
      }),
    },
  };
  context.document.createTextNode = (text) => ({ textContent: text });
  vm.runInNewContext(themeScript, context);
  return { root, label, attributes, listeners, systemListeners, store };
}

test('theme follows the system preference until a reader chooses a theme', () => {
  const app = bootTheme({ systemDark: true });
  assert.equal(app.root.dataset.theme, 'dark');
  assert.equal(app.attributes['aria-pressed'], 'true');
  assert.equal(app.attributes['aria-label'], 'Switch to light theme');
  app.systemListeners.change({ matches: false });
  assert.equal(app.root.dataset.theme, 'light');
});

test('saved theme wins over system preference and toggle persists the choice', () => {
  const app = bootTheme({ systemDark: true, stored: 'light' });
  assert.equal(app.root.dataset.theme, 'light');
  app.listeners.click();
  assert.equal(app.root.dataset.theme, 'dark');
  assert.equal(app.store.get('carbone-notes-theme'), 'dark');
  assert.equal(app.attributes['aria-pressed'], 'true');
  assert.equal(app.attributes['aria-label'], 'Switch to light theme');
});
