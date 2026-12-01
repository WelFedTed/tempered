// Light / dark toggle. Loaded in <head> so a saved choice applies before the page is drawn.
// With no saved choice the site follows the device; picking the device's own theme goes back to following it.
(() => {
  const KEY = 'tempered-theme', root = document.documentElement, dark = matchMedia('(prefers-color-scheme: dark)');
  const saved = () => { try { const t = localStorage.getItem(KEY); return t === 'light' || t === 'dark' ? t : ''; } catch { return ''; } };
  const device = () => dark.matches ? 'dark' : 'light';
  let pick = saved();
  const theme = () => pick || device();

  function apply() {
    if (pick) root.dataset.theme = pick; else delete root.dataset.theme;
    const b = document.getElementById('theme');
    if (!b) return;
    b.hidden = false;
    b.title = `Switch to ${theme() === 'dark' ? 'light' : 'dark'} mode`;
    b.setAttribute('aria-label', b.title);
  }

  apply();
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.getElementById('theme').addEventListener('click', () => {
      const t = theme() === 'dark' ? 'light' : 'dark';
      pick = t === device() ? '' : t;
      try { pick ? localStorage.setItem(KEY, pick) : localStorage.removeItem(KEY); } catch {}
      apply();
    });
  });
  // Keep up with the device's setting, other open tabs, and pages restored by the back button
  dark.addEventListener('change', apply);
  addEventListener('storage', e => { if (e.key === KEY || e.key === null) { pick = saved(); apply(); } });
  addEventListener('pageshow', e => { if (e.persisted) { pick = saved(); apply(); } });
})();
