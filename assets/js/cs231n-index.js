// Keep the regular cover list available when scripting is off.
(() => {
  const book = document.querySelector('.cs-notebook');
  const covers = document.querySelector('.category-library');
  const links = [...book.querySelectorAll('.cs-lessons a')];
  if (!links.length) return;

  const pages = book.querySelectorAll('[data-lecture]');
  const menu = book.querySelector('select');
  const back = covers.querySelector('.cs-view-link');
  const arrows = book.querySelectorAll('[data-move]');
  back.href = links[0].hash;

  function select() {
    const found = links.findIndex(link => link.hash === location.hash);
    book.hidden = location.hash === '#covers';
    covers.hidden = !book.hidden;
    if (book.hidden) return;
    const index = found < 0 ? 0 : found;
    back.href = links[index].hash;
    menu.selectedIndex = index;
    links.forEach((link, i) => {
      if (i === index) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
      pages[i].hidden = i !== index;
    });
    for (const button of arrows)
      button.disabled = !links[index + Number(button.dataset.move)];
  }

  menu.addEventListener('change', () => { location.hash = menu.value; });
  for (const button of arrows) button.addEventListener('click', () => {
    location.hash = links[menu.selectedIndex + Number(button.dataset.move)].hash;
  });
  window.addEventListener('hashchange', select);
  select();
})();
