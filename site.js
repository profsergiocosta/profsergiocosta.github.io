(() => {
  const root = document.documentElement;
  const button = document.getElementById('theme-toggle');
  const media = matchMedia('(prefers-color-scheme: dark)');
  const theme = () => root.dataset.theme || (media.matches ? 'dark' : 'light');
  const label = () => {
    const next = theme() === 'dark' ? 'Light mode' : 'Dark mode';
    button.textContent = next;
    button.setAttribute('aria-label', 'Switch to ' + next.toLowerCase());
  };
  if (button) {
    button.hidden = false; label();
    button.addEventListener('click', () => {
      root.dataset.theme = theme() === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('sc-theme', root.dataset.theme); } catch (_) {}
      label();
    });
    if (media.addEventListener) media.addEventListener('change', label);
  }
  const dialog = document.getElementById('art-dialog');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  let trigger;
  const picture = dialog.querySelector('img');
  const frame = dialog.querySelector('.dialog-image');
  const caption = dialog.querySelector('#dialog-caption');
  document.querySelectorAll('.art-image').forEach(a => {
    a.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      trigger = a;
      picture.src = a.href;
      picture.alt = a.querySelector('img').alt;
      caption.textContent = a.closest('figure').querySelector('figcaption').textContent.trim();
      frame.classList.toggle('rotated', a.classList.contains('rotated'));
      dialog.showModal();
    });
  });
  dialog.querySelector('button').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { if (trigger) trigger.focus(); });
})();
