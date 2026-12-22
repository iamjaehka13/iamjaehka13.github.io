// Lecture figures. Leave the original <img> usable without JavaScript.
(() => {
  'use strict';
  const content = document.querySelector('article .content');
  if (!content || !window.createImageBitmap || !window.IntersectionObserver ||
      !window.HTMLDialogElement) return;

  // Split the GIF container, leaving palette and LZW decoding to the browser.
  // This also works for the transparent, cropped updates in the lecture videos.
  function readGif(bytes) {
    const word = i => bytes[i] + 256 * bytes[i + 1];
    const palette = flags => (flags & 128) ? 6 << (flags & 7) : 0;
    const width = word(6), height = word(8);
    const header = bytes.subarray(0, 13 + palette(bytes[10]));
    const frames = [];
    let cursor = header.length, control = new Uint8Array();
    function skipBlocks() {
      while (cursor < bytes.length) {
        const n = bytes[cursor++];
        if (!n) return;
        cursor += n;
      }
      throw Error('Incomplete GIF block');
    }
    if (String.fromCharCode(...bytes.subarray(0, 3)) !== 'GIF' ||
        !width || !height || width * height > 16000000) throw Error('Invalid GIF');
    while (cursor < bytes.length) {
      const start = cursor, id = bytes[cursor++];
      if (id === 59) break; // trailer
      if (id === 33) {
        const extension = bytes[cursor++];
        skipBlocks();
        if (extension === 249) control = bytes.subarray(start, cursor);
        continue;
      }
      if (id !== 44) throw Error('Unknown GIF block');
      const x = word(start + 1), y = word(start + 3);
      const w = word(start + 5), h = word(start + 7);
      const disposal = (control[3] >> 2) & 7;
      // All current figures use keep or clear. Use native playback for others.
      if (disposal > 2 || !w || !h || x + w > width || y + h > height)
        throw Error('Unsupported GIF frame');
      const local = header.slice(), descriptor = bytes.slice(start, start + 10);
      local.set(descriptor.subarray(5, 9), 6);
      descriptor.fill(0, 1, 5);
      cursor = start + 11 + palette(descriptor[9]);
      skipBlocks();
      const blob = new Blob([local, control, descriptor, bytes.subarray(start + 10, cursor), ';'],
        { type: 'image/gif' });
      const ms = Math.max(20, (control[4] + 256 * control[5]) * 10 || 100);
      const full = w === width && h === height;
      const reset = full && !(control[3] & 1);
      frames.push({ blob, ms, x, y, w, h, reset, clear: disposal === 2 });
      control = new Uint8Array();
    }
    if (frames.length < 2) throw Error('Not an animation');
    return { width, height, frames };
  }

  const players = [];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dialog = document.createElement('dialog');
  dialog.className = 'cs-gif-zoom';
  dialog.setAttribute('aria-label', 'GIF 확대');
  dialog.innerHTML = '<div class="cs-gif-tools"><button type="button" data-fit>원본 크기</button>' +
    '<button type="button" data-close>닫기</button></div><div class="cs-gif-stage"></div>';
  document.body.append(dialog);
  const stage = dialog.querySelector('.cs-gif-stage');
  const fit = dialog.querySelector('[data-fit]');
  const closeButton = dialog.querySelector('[data-close]');
  const space = document.createElement('span');
  space.className = 'cs-gif-controls';
  space.setAttribute('aria-hidden', 'true');
  let active = null;
  let opener = null;

  const globalButton = document.querySelector('[data-cs-motion]') || document.createElement('button');
  globalButton.type = 'button';
  globalButton.classList.add('cs-gif-motion');
  function updateGlobal() {
    globalButton.textContent = players.some(p => p.playing) ? 'GIF 전체 정지' : 'GIF 전체 재생';
  }
  function schedule() { players.forEach(p => p.schedule()); }

  const icons = {
    prev: 'M15 5l-7 7 7 7',
    next: 'M9 5l7 7-7 7',
    pause: 'M8 5v14M16 5v14',
    play: 'M6 4l13 8-13 8z',
    zoom: 'M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6'
  };

  function iconButton(action, title) {
    return '<button type="button" data-op="' + action + '" title="' + title + '" aria-label="' +
      title + '"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="' + icons[action] +
      '"></path></svg><span class="cs-gif-label">' + title + '</span></button>';
  }

  class Player {
    constructor(img) {
      this.img = img;
      this.link = img.closest('a.img-link');
      this.original = img.getAttribute('src');
      this.steps = img.dataset.steps;
      this.title = img.dataset.noteTitle || content.dataset.noteTitle;
      this.paired = img.dataset.stops === 'paired';
      this.pages = img.dataset.pages?.split(',');
      this.article = img.closest('[data-lecture]')?.querySelector('[data-read-note]');
      this.playing = !reduced;
      this.version = 0;
      this.link.classList.remove('popup', 'shimmer');
      this.link.classList.add('cs-gif-frame');
      if (this.steps && !this.link.id) {
        // Keep the plain image addressable before the player takes over.
        this.link.id = img.id || 'lecture-note-' + (players.length + 1);
        img.removeAttribute('id');
      }
      this.canvas = document.createElement('canvas');
      this.canvas.setAttribute('role', 'img');
      this.ctx = this.canvas.getContext('2d');
      this.bar = document.createElement('span');
      this.bar.className = 'cs-gif-controls';
      this.bar.setAttribute('role', 'group');
      this.bar.setAttribute('aria-label', 'GIF 재생 조절');
      this.bar.innerHTML = (this.steps ? '<span class="cs-gif-tabs">' +
        '<button type="button" data-op="steps">필기</button>' +
        '<button type="button" data-op="source">원본</button></span>' : '') +
        '<span class="cs-gif-nav">' + iconButton('prev', '이전 장면') +
        iconButton('play', '자동 재생') + iconButton('next', '다음 장면') +
        '<span class="cs-gif-count"></span>' + iconButton('zoom', '확대') + '</span>';
      // Reserve the controls' height before lazy loading shifts the article.
      this.bar.style.visibility = 'hidden';
      this.link.after(this.bar);
      this.bar.addEventListener('click', event => {
        const button = event.target.closest('button');
        if (button) this.action(button.dataset.op);
      });
      this.link.addEventListener('click', event => {
        if (!this.gif || event.ctrlKey || event.metaKey || event.shiftKey) return;
        event.preventDefault();
        this.action('zoom');
      });
    }

    start() {
      // The link carries the paused step or slide from the lecture index.
      if (this.steps && location.hash === '#' + this.link.id) {
        const query = new URLSearchParams(location.search);
        const step = Number(query.get('note') || query.get('slide'));
        if (Number.isSafeInteger(step) && step > 0) {
          this.playing = false;
          updateGlobal();
          return this.load(query.has('note'), step - 1);
        }
      }
      return this.load(Boolean(this.steps));
    }

    async load(steps, first) {
      // A paired source has the same sequence of holds as its handwritten version.
      if (first === undefined && this.paired && this.gif) first = this.stepIndex(this.position);
      this.loading = true;
      const version = ++this.version;
      clearTimeout(this.timer);
      try {
        const response = await fetch(steps ? this.steps : this.original);
        if (!response.ok) throw Error('GIF request failed');
        const gif = readGif(new Uint8Array(await response.arrayBuffer()));
        if (this.version !== version) return;
        this.gif = gif;
        this.showSteps = steps;
        this.position = -1;
        this.loading = false;
        // Keep intermediary strokes in playback but skip them during manual steps.
        const holds = steps || this.paired;
        this.stops = gif.frames.flatMap((f, i) => !holds || f.ms >= 800 ? [i] : []);
        if (!this.stops.length) throw Error('Missing GIF stops');
        this.canvas.width = gif.width;
        this.canvas.height = gif.height;
        this.link.style.aspectRatio = gif.width + ' / ' + gif.height;
        const alt = steps ? this.img.dataset.stepsAlt : this.img.alt;
        this.canvas.setAttribute('aria-label', alt);
        this.link.setAttribute('aria-label', '확대 · ' + alt);
        if (!this.canvas.isConnected) {
          // Chirpy's lazy loader still reads the image parent on a late load.
          this.img.hidden = true;
          this.link.append(this.canvas);
          this.bar.style.removeProperty('visibility');
        }
        this.refresh();
        this.draw(this.stops[first] ?? (this.playing ? 0 : this.stops[0]));
      } catch (error) {
        if (this.version === version) this.fallback(error, steps);
      }
    }

    fallback(error, steps) {
      console.warn('Lecture GIF:', error.message);
      if (steps) {
        this.bar.querySelector('.cs-gif-tabs')?.remove();
        this.load(false);
        return;
      }
      if (active === this) dialog.close();
      this.failed = true;
      this.gif = null;
      this.loading = false;
      this.playing = false;
      this.bar.remove();
      this.canvas.remove();
      this.link.style.removeProperty('aspect-ratio');
      this.link.removeAttribute('aria-label');
      this.img.hidden = false;
      updateGlobal();
    }

    async draw(index) {
      const version = ++this.version;
      const { width, height, frames } = this.gif;
      clearTimeout(this.timer);
      this.requested = index;
      try {
        // Rebuild an earlier delta frame from the last complete image.
        let start = this.position + 1;
        if (index <= this.position || frames[index].reset) {
          start = index;
          while (start && !frames[start].reset) --start;
        }
        let target = this.ctx;
        if (start !== index) {
          const buffer = document.createElement('canvas');
          buffer.width = width;
          buffer.height = height;
          target = buffer.getContext('2d');
          if (start && !frames[start].reset) target.drawImage(this.canvas, 0, 0);
        }
        for (let i = start; i <= index; i++) {
          const frame = frames[i], before = frames[i - 1];
          const bitmap = await createImageBitmap(frame.blob);
          if (version !== this.version) { bitmap.close(); return; }
          if (!i) target.clearRect(0, 0, width, height);
          else if (before.clear) target.clearRect(before.x, before.y, before.w, before.h);
          target.drawImage(bitmap, frame.x, frame.y);
          bitmap.close();
        }
        if (target !== this.ctx) {
          this.ctx.clearRect(0, 0, width, height);
          this.ctx.drawImage(target.canvas, 0, 0);
        }
        this.position = index;
        this.refresh();
        this.schedule();
      } catch (error) {
        if (version === this.version) this.fallback(error, this.showSteps);
      }
    }

    schedule() {
      clearTimeout(this.timer);
      if (!this.gif || this.loading || !this.playing || document.hidden ||
          this.position !== this.requested || (active ? active !== this : !this.visible)) return;
      const frames = this.gif.frames;
      this.timer = setTimeout(() => this.draw((this.position + 1) % frames.length),
        frames[this.position].ms);
    }

    // The opening pen stroke already belongs to step one on the counter.
    stepIndex(frame) {
      return Math.max(0, this.stops.findLastIndex(stop => stop <= frame));
    }

    refresh() {
      const button = this.bar.querySelector('[data-op=play]');
      const title = this.playing ? '일시 정지' : '자동 재생';
      if (button.title !== title) {
        button.title = title;
        button.setAttribute('aria-label', title);
        button.querySelector('.cs-gif-label').textContent = title;
        button.querySelector('path').setAttribute('d', this.playing ? icons.pause : icons.play);
      }
      const step = this.stepIndex(this.position) + 1;
      const page = this.pages?.[step - 1];
      this.bar.querySelector('.cs-gif-count').textContent =
        (page ? 'p. ' + page + ' · ' : '') + step + ' / ' + this.stops.length;
      if (this.article) {
        const search = this.playing ? '' : '?' + (this.showSteps ? 'note' : 'slide') + '=' + step;
        if (this.article.search !== search) this.article.search = search;
      }
      for (const b of this.bar.querySelectorAll('.cs-gif-tabs button'))
        b.setAttribute('aria-pressed', String((b.dataset.op === 'steps') === this.showSteps));
    }

    action(op, trigger = null) {
      if (this.failed) return;
      if (op === 'zoom') {
        if (active || !this.gif) return;
        active = this;
        opener = trigger || this.link;
        closeButton.textContent = trigger ? '읽던 곳으로' : '닫기';
        fit.textContent = '원본 크기';
        dialog.classList.remove('cs-actual');
        // Moving the controls out of an earlier paragraph must not shift the text.
        space.style.height = this.bar.getBoundingClientRect().height + 'px';
        this.bar.before(space);
        stage.append(this.canvas);
        dialog.append(this.bar);
        dialog.showModal();
        schedule();
        return;
      }
      if (op === 'steps' || op === 'source') {
        const steps = op === 'steps';
        if (this.showSteps !== steps || this.loading) this.load(steps);
        return;
      }
      this.playing = op === 'play' && !this.playing;
      updateGlobal();
      if (!this.gif || this.loading) return;
      if (op === 'prev' || op === 'next') {
        const count = this.stops.length;
        const index = this.stepIndex(this.requested) + (op === 'next' ? 1 : -1);
        this.draw(this.stops[(index + count) % count]);
      } else this.schedule();
      this.refresh();
    }
  }

  const byLink = new Map();
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      const player = byLink.get(entry.target);
      player.visible = entry.isIntersecting;
      if (player.visible && !player.version) player.start();
      else player.schedule();
    }
  });
  for (const img of content.querySelectorAll('a.img-link img')) {
    if (!/\.gif($|[?#])|^data:image\/gif;/i.test(img.getAttribute('src'))) continue;
    const player = new Player(img);
    players.push(player);
    byLink.set(player.link, player);
    observer.observe(player.link);
  }
  if (!players.length) return;
  const notes = players.filter(player => player.steps && !player.article);

  function notePicker(label, prompt, choose) {
    const menu = document.createElement('select');
    menu.setAttribute('aria-label', label);
    menu.add(new Option(prompt, ''));
    menu.options[0].disabled = true;
    for (const note of notes) menu.add(new Option(note.title, note.link.id));
    menu.addEventListener('change', () => {
      const note = notes[menu.selectedIndex - 1];
      menu.selectedIndex = 0;
      if (note) choose(note, menu);
    });
    return menu;
  }

  async function peek(note, trigger) {
    if (active || trigger.hasAttribute('aria-busy')) return;
    trigger.setAttribute('aria-busy', 'true');
    try {
      if (!note.failed && !note.showSteps) await note.load(true);
      if (note.failed || !note.showSteps) {
        note.link.scrollIntoView({ block: 'center' });
        return;
      }
      note.action('zoom', trigger);
    } finally {
      trigger.removeAttribute('aria-busy');
    }
  }

  if (notes.length) {
    for (const slot of document.querySelectorAll('#toc-bar .label, #toc-wrapper > h2, [data-note-tools]')) {
      const button = notes.length > 1 ? notePicker('필기 펼쳐 보기', '필기', peek) :
        document.createElement('button');
      button.className = 'cs-note-peek';
      if (notes.length === 1) {
        button.type = 'button';
        button.textContent = '필기';
        button.title = notes[0].title + ' 필기 보기';
        button.setAttribute('aria-label', button.title);
        button.setAttribute('aria-haspopup', 'dialog');
        button.addEventListener('click', () => peek(notes[0], button));
      }
      if (slot.matches('#toc-bar .label')) slot.after(button);
      else slot.append(button);
    }

    // The initial fragment scroll happens before MathJax finishes typesetting.
    const targeted = () => notes.find(note => location.hash === '#' + note.link.id);
    const centerNote = () => targeted()?.link.scrollIntoView({ block: 'center', behavior: 'instant' });
    window.addEventListener('hashchange', centerNote);
    if (targeted()) {
      const cancel = new AbortController();
      for (const type of ['wheel', 'touchstart', 'keydown', 'pointerdown'])
        window.addEventListener(type, () => cancel.abort(), { signal: cancel.signal, passive: true });
      window.addEventListener('load', async () => {
        try {
          await window.MathJax?.startup?.promise;
          await document.fonts.ready;
        } finally {
          requestAnimationFrame(() => {
            if (!cancel.signal.aborted) centerNote();
            cancel.abort();
          });
        }
      }, { once: true });
    }
  }
  if (!globalButton.isConnected && !content.closest('.cs-notebook')) {
    const row = document.createElement('div');
    row.className = 'cs-gif-tools';
    if (notes.length > 1) {
      const jump = notePicker('본문 필기 바로가기', '필기 바로가기', note => {
        if (location.hash !== '#' + note.link.id) location.hash = note.link.id;
        else note.link.scrollIntoView({ block: 'center', behavior: 'instant' });
        note.link.focus({ preventScroll: true });
      });
      jump.className = 'cs-note-jump';
      row.append(jump);
    } else if (notes.length) {
      const jump = document.createElement('a');
      jump.href = '#' + notes[0].link.id;
      jump.textContent = (notes[0].title || '예제') + ' 필기 ↓';
      row.append(jump);
    }
    row.append(globalButton);
    content.before(row);
  }
  updateGlobal();
  globalButton.onclick = () => {
    const stop = players.some(p => p.playing);
    for (const player of players) if (player.playing === stop) player.action('play');
  };
  document.addEventListener('visibilitychange', schedule);
  fit.onclick = () => {
    const actual = dialog.classList.toggle('cs-actual');
    fit.textContent = actual ? '화면 맞춤' : '원본 크기';
    stage.scrollTo({ top: 0, left: (stage.scrollWidth - stage.clientWidth) / 2 });
  };
  closeButton.onclick = () => dialog.close();
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      active.action(event.key === 'ArrowRight' ? 'next' : 'prev');
    }
  });
  dialog.addEventListener('close', () => {
    if (active.gif) {
      active.link.append(active.canvas);
      space.replaceWith(active.bar);
    } else space.remove();
    opener.focus({ preventScroll: true });
    opener = null;
    active = null;
    schedule();
  });
})();
