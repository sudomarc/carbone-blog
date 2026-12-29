(() => {
  const root = document.documentElement;
  const toggle = document.querySelector('[data-theme-toggle]');
  if (!toggle) return;

  const getPreference = () => {
    try {
      const saved = localStorage.getItem('carbone-notes-theme');
      if (saved === 'light' || saved === 'dark') return saved;
    } catch (_) {}
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  };

  const update = (theme, persist = false) => {
    root.dataset.theme = theme;
    toggle.setAttribute('aria-pressed', String(theme === 'dark'));
    toggle.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`);
    toggle.querySelector('.theme-toggle__label')?.replaceChildren(document.createTextNode(theme === 'dark' ? 'Dark' : 'Light'));
    if (persist) {
      try { localStorage.setItem('carbone-notes-theme', theme); } catch (_) {}
    }
  };

  update(getPreference());
  let hasSavedChoice = false;
  try { hasSavedChoice = ['light', 'dark'].includes(localStorage.getItem('carbone-notes-theme')); } catch (_) {}
  if (!hasSavedChoice) {
    const system = window.matchMedia('(prefers-color-scheme: dark)');
    const followSystem = (event) => update(event.matches ? 'dark' : 'light');
    if (system.addEventListener) system.addEventListener('change', followSystem);
    else system.addListener(followSystem);
  }
  toggle.addEventListener('click', () => update(root.dataset.theme === 'dark' ? 'light' : 'dark', true));
})();
