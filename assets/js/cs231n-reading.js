// Remember one section ID per lecture on this device, never a scroll offset.
(() => {
  const content = document.querySelector('article .content[data-note-title]');
  if (!content) return;

  const sections = [...content.querySelectorAll('h2[id], h3[id]')];
  const key = (content.dataset.course || 'cs231n') + ':section:' + location.pathname;
  const link = document.createElement('a');
  link.className = 'cs-restore';
  link.textContent = '이어서 읽기';
  const label = document.createElement('span');
  link.append(label);

  function restore() {
    let saved;
    try {
      saved = localStorage.getItem(key);
    } catch (error) {
      if (error.name === 'SecurityError') return;
      throw error;
    }
    const section = sections.find(item => item.id === saved);
    if (!section) {
      link.remove();
      return;
    }
    label.textContent = (section.querySelector('strong') || section).textContent.trim();
    // Tocbot matches the literal href against the heading's Unicode ID.
    link.setAttribute('href', '#' + section.id);
    link.onclick = event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      section.scrollIntoView({ behavior: 'instant', block: 'start' });
      section.tabIndex = -1;
      section.focus({ preventScroll: true });
    };
    document.querySelector('article header h1').after(link);
  }

  function remember() {
    if (content.getBoundingClientRect().bottom < 0) return;
    const section = sections.findLast(item => item.getBoundingClientRect().top <= 120);
    if (!section) return;
    try {
      localStorage.setItem(key, section.id);
    } catch (error) {
      // Reading remains available with storage blocked or full.
      if (!['SecurityError', 'QuotaExceededError'].includes(error.name)) throw error;
    }
  }

  window.addEventListener('pagehide', remember);
  document.addEventListener('visibilitychange', () => { if (document.hidden) remember(); });
  window.addEventListener('pageshow', event => { if (event.persisted) restore(); });
  restore();
})();
