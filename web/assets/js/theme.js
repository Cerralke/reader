// Adapted from src/reader.ts preferences. Only the theme is stored.
(() => {
  const root = document.documentElement;
  const key = 'library-theme';
  let theme;
  try { theme = localStorage.getItem(key); } catch {}
  if (['light', 'dark'].includes(theme)) root.dataset.theme = theme;
  document.addEventListener('DOMContentLoaded', () => {
    const button = document.getElementById('theme-toggle');
    if (!button) return;
    function update() {
      const dark = root.dataset.theme === 'dark' ||
        (!root.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
      button.textContent = dark ? 'Włącz jasny motyw' : 'Włącz ciemny motyw';
    }
    button.hidden = false;
    update();
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', update);
    button.addEventListener('click', () => {
      const dark = root.dataset.theme === 'dark' ||
        (!root.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
      root.dataset.theme = dark ? 'light' : 'dark';
      try { localStorage.setItem(key, root.dataset.theme); } catch {}
      update();
    });
  });
})();
