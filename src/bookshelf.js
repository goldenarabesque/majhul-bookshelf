/* majhul-bookshelf — a 3D bookshelf in plain CSS and JavaScript, no dependency. MIT licence.
   Bookshelf.mount(element, { books, shelves, labels }) ; see README.md */
(function (global) {
  'use strict';

  var LABELS = { close: 'Close', turn: 'Turn it over', turnBack: 'Front again', pages: 'pages', books: 'books', book: 'book' };

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* the average colour of a cover, for its back when the data gives none (null if the image cannot be read) */
  function averageColour(img) {
    try {
      var c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true });
      c.width = 12; c.height = 18; x.drawImage(img, 0, 0, 12, 18);
      var d = x.getImageData(0, 0, 12, 18).data, r = 0, g = 0, b = 0, n = 0;
      for (var i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
      return 'rgb(' + Math.round(r / n * .85) + ',' + Math.round(g / n * .85) + ',' + Math.round(b / n * .85) + ')';
    } catch (e) { return null; }
  }

  function Bookshelf(root, opts) {
    this.root = root;
    this.books = (opts && opts.books) || [];
    this.shelves = (opts && opts.shelves) || [{ id: '', label: '' }];
    this.labels = Object.assign({}, LABELS, (opts && opts.labels) || {});
    this.onOpen = opts && opts.onOpen; this.onClose = opts && opts.onClose;
    this.current = null;
    this.render();
  }

  Bookshelf.prototype.render = function () {
    var self = this, L = this.labels;
    this.root.classList.add('bs');
    this.root.textContent = '';
    this.buttons = {};
    this.shelves.forEach(function (sh) {
      var list = self.books.filter(function (b) { return !sh.id || b.shelf === sh.id; });
      if (!list.length) return;
      var shelf = el('section', 'bs-shelf');
      if (sh.label) {
        var h = el('h2', 'bs-label', sh.label);
        h.appendChild(el('span', null, list.length + ' ' + (list.length > 1 ? L.books : L.book)));
        shelf.appendChild(h);
      }
      var row = el('div', 'bs-row');
      if (sh.label) row.setAttribute('aria-label', sh.label);
      list.forEach(function (b) { row.appendChild(self.bookEl(b)); });
      shelf.appendChild(row);
      shelf.appendChild(el('div', 'bs-plank'));
      self.root.appendChild(shelf);
    });
    this.card = this.cardEl();
    this.root.appendChild(this.card);
  };

  Bookshelf.prototype.bookEl = function (b) {
    var self = this;
    var btn = el('button', 'bs-book');
    btn.type = 'button';
    btn.setAttribute('aria-label', b.title + (b.author ? ', ' + b.author : ''));
    btn.setAttribute('aria-expanded', 'false');
    var d = Math.max(16, Math.min(46, Math.round((b.pages || 300) / 22)));
    btn.style.setProperty('--d', d + 'px');
    btn.style.setProperty('--back', b.color || '#2a2a31');
    var box = el('span', 'bs-box');
    var front = el('span', 'bs-face bs-front');
    var img = new Image();
    img.alt = ''; img.decoding = 'async'; img.loading = 'lazy'; img.draggable = false;
    if (!b.color) img.addEventListener('load', function () { var c = averageColour(img); if (c) btn.style.setProperty('--back', c); });
    img.src = b.cover;
    front.appendChild(img);
    ['bs-back', 'bs-spine', 'bs-pages', 'bs-top', 'bs-bottom'].forEach(function (c) { box.appendChild(el('span', 'bs-face ' + c)); });
    box.insertBefore(front, box.firstChild);
    btn.appendChild(box);
    btn.addEventListener('click', function () { self.current === b ? self.close() : self.open(b.id); });
    btn.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      var sib = e.key === 'ArrowRight' ? btn.nextElementSibling : btn.previousElementSibling;
      if (sib) { e.preventDefault(); sib.focus(); sib.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' }); }
    });
    this.buttons[b.id] = btn;
    return btn;
  };

  Bookshelf.prototype.cardEl = function () {
    var self = this, L = this.labels;
    var card = el('aside', 'bs-card');
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-labelledby', 'bs-card-title');
    card.setAttribute('aria-hidden', 'true');
    var x = el('button', 'bs-x', '×'); x.type = 'button'; x.setAttribute('aria-label', L.close);
    x.addEventListener('click', function () { self.close(); });
    this.cTitle = el('h3'); this.cTitle.id = 'bs-card-title';
    this.cMeta = el('p', 'bs-meta');
    this.cSummary = el('p', 'bs-summary');
    var actions = el('div', 'bs-actions');
    this.cTurn = el('button', 'bs-btn bs-btn-main', L.turn); this.cTurn.type = 'button';
    this.cTurn.addEventListener('click', function () { self.turn(); });
    var close = el('button', 'bs-btn', L.close); close.type = 'button';
    close.addEventListener('click', function () { self.close(); });
    actions.appendChild(this.cTurn); actions.appendChild(close);
    [x, this.cTitle, this.cMeta, this.cSummary, actions].forEach(function (n) { card.appendChild(n); });
    card.addEventListener('keydown', function (e) { if (e.key === 'Escape') self.close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && self.current) self.close(); });
    document.addEventListener('pointerdown', function (e) {
      if (self.current && !card.contains(e.target) && !e.target.closest('.bs-book')) self.close();
    });
    return card;
  };

  Bookshelf.prototype.open = function (id) {
    var b = this.books.filter(function (x) { return x.id === id; })[0];
    if (!b) return;
    if (this.current) this.release(this.current);
    this.current = b;
    var btn = this.buttons[id], L = this.labels;
    btn.classList.add('bs-out'); btn.classList.remove('bs-turned'); btn.setAttribute('aria-expanded', 'true');
    this.root.classList.add('bs-open');
    this.cTitle.textContent = b.title;
    this.cMeta.textContent = [b.author, b.year, b.pages ? b.pages + ' ' + L.pages : ''].filter(Boolean).join(' · ');
    this.cSummary.textContent = b.summary || '';
    this.cTurn.textContent = L.turn;
    this.card.setAttribute('aria-hidden', 'false');
    btn.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    if (this.onOpen) this.onOpen(b);
  };

  Bookshelf.prototype.turn = function () {
    if (!this.current) return;
    var btn = this.buttons[this.current.id], turned = btn.classList.toggle('bs-turned');
    this.cTurn.textContent = turned ? this.labels.turnBack : this.labels.turn;
  };

  Bookshelf.prototype.release = function (b) {
    var btn = this.buttons[b.id];
    btn.classList.remove('bs-out', 'bs-turned'); btn.setAttribute('aria-expanded', 'false');
  };

  Bookshelf.prototype.close = function () {
    if (!this.current) return;
    var b = this.current, btn = this.buttons[b.id];
    this.release(b);
    this.current = null;
    this.root.classList.remove('bs-open');
    this.card.setAttribute('aria-hidden', 'true');
    if (this.card.contains(document.activeElement)) btn.focus({ preventScroll: true });
    if (this.onClose) this.onClose(b);
  };

  global.Bookshelf = { mount: function (root, opts) { return new Bookshelf(root, opts); }, labels: LABELS };
})(window);
