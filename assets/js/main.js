(() => {
  const root = document.documentElement;
  const theme = document.querySelector('.theme');
  const preference = matchMedia('(prefers-color-scheme: dark)');
  const menu = document.querySelector('.menu');
  const navigation = document.getElementById('navigation');

  function updateTheme() {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : preference.matches;
    theme.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    theme.dataset.dark = String(dark);
  }

  updateTheme();
  preference.addEventListener('change', updateTheme);
  theme.hidden = false;
  theme.addEventListener('click', () => {
    root.dataset.theme = theme.dataset.dark === 'true' ? 'light' : 'dark';
    updateTheme();
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });

  function setMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    navigation.classList.toggle('open', open);
    if (open) navigation.querySelector('a').focus();
  }

  menu.hidden = false;
  root.classList.add('js');
  menu.addEventListener('click', () => setMenu(!navigation.classList.contains('open')));
  navigation.addEventListener('click', () => setMenu(false));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && navigation.classList.contains('open')) {
      setMenu(false);
      menu.focus();
    }
  });
})();
