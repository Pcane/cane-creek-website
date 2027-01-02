// Header: solid once scrolled past the hero (pages without a hero start solid)
(function () {
  var header = document.querySelector('.site-header');
  var hero = document.querySelector('.hero');
  var btn = document.querySelector('.menu-btn');
  var nav = document.querySelector('.nav');
  function update() {
    if (!hero) { header.classList.add('solid'); return; }
    header.classList.toggle('solid', window.scrollY > hero.offsetHeight - 120);
  }
  // Hold the hero at its first height, so the page doesn't jump when a phone's toolbars slide away
  if (hero) {
    var lastWidth = 0;
    var fixHero = function () {
      if (window.innerWidth === lastWidth) return;
      lastWidth = window.innerWidth;
      hero.style.height = '';
      hero.style.height = hero.offsetHeight + 'px';
    };
    fixHero();
    window.addEventListener('resize', fixHero);
    // Rest the hero video while it is off screen
    var video = hero.querySelector('video');
    if (video && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (e) {
        if (!video.getAttribute('src')) return;
        if (e[0].isIntersecting) { var p = video.play(); if (p) p.catch(function () {}); } else video.pause();
      }).observe(hero);
    }
  }
  window.addEventListener('scroll', update, { passive: true });
  update();
  if (btn) btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
    btn.textContent = open ? 'Close' : 'Menu';
  });
  nav.querySelectorAll('a').forEach(function (a) {
    a.addEventListener('click', function () { nav.classList.remove('open'); if (btn) btn.textContent = 'Menu'; });
  });
  // Product gallery thumbnails
  var main = document.querySelector('.gallery .main');
  document.querySelectorAll('.thumbs button').forEach(function (b) {
    b.addEventListener('click', function () {
      main.src = b.dataset.src; main.alt = b.querySelector('img').alt;
      // A picture that needs words, such as an old catalog page, carries its own caption
      var cap = document.querySelector('.gallery .caption');
      if (!cap) { cap = document.createElement('p'); cap.className = 'caption'; main.after(cap); }
      cap.textContent = b.dataset.caption || ''; cap.hidden = !b.dataset.caption;
      document.querySelectorAll('.thumbs button').forEach(function (x) { x.classList.remove('on'); });
      b.classList.add('on');
    });
  });
})();
// Open the gallery on a color named in the address (e.g. geometric.html#green)
(function () {
  var t = location.hash && document.querySelector('.thumbs button[data-color="' + location.hash.slice(1) + '"]');
  if (t) t.click();
})();

// "Similar dados", "Similar kitchens" and "Similar tiles" on the design pages: three others, each a link, not repeating what the visitor has already seen.
// To add a design: add a line to each list, and small pictures named img/small-<picture>.jpg (dados and kitchens 720x630, tiles 700x700)
(function () {
  // design page, name, picture, link
  var lists = { dados: [
    ['poppy', 'Poppy panels', 'dado-poppy-panel', 'poppy.html#wall-panel'],
    ['thistle', 'Thistle', 'dado-thistle', 'thistle.html#wall-thistle'],
    ['dogwood', 'Dogwood, tall frames', 'dado-dogwood-frames', 'dogwood.html#wall-dogwood'],
    ['circle-rose', 'Circle Rose', 'dado-circle-rose', 'circle-rose.html#wall-circle-rose'],
    ['vienna-leaf', 'Vienna Leaf', 'dado-vienna-leaf', 'vienna-leaf.html#wall-vienna-leaf'],
    ['leaf-flower', 'Leaf & Flower', 'dado-leaf-flower', 'leaf-flower.html#dado'],
    ['three-flowers', 'Three Flowers', 'dado-three-flowers', 'three-flowers.html#wall-three-flowers'],
    ['geometric', 'Geometric', 'dado-geometric', 'geometric.html#wall-geometric'],
    ['jonquil', 'Jonquil', 'dado-jonquil', 'jonquil.html#wall-jonquil'],
    ['compass-flower', 'Compass Flower', 'dado-compass-flower', 'compass-flower.html#wall-compass-flower'],
    ['poppy', 'Poppy with cream field', 'dado-poppy-cream', 'poppy.html#wall-cream'],
    ['dogwood', 'Dogwood, checkerboard', 'dado-dogwood-checkerboard', 'dogwood.html#wall-dogwood-checkerboard'],
    ['geometric', 'Geometric with oatmeal', 'dado-geometric-oatmeal', 'geometric.html#wall-geometric-oatmeal'],
    ['poppy', 'Poppy with green field', 'dado-poppy-green', 'poppy.html#wall-green'],
    ['dogwood', 'Dogwood, flower and leaf', 'dado-dogwood-leaves', 'dogwood.html#wall-dogwood-leaves']
  ], kitchens: [
    ['leaf-flower', 'Leaf & Flower', 'kitchen-pond', 'leaf-flower.html#kitchen'],
    ['thistle', 'Thistle', 'kitchen-thistle', 'thistle.html#kitchen'],
    ['poppy', 'Poppy', 'kitchen-poppy', 'poppy.html#kitchen'],
    ['circle-rose', 'Circle Rose', 'kitchen-circle-rose', 'circle-rose.html#kitchen'],
    ['jonquil', 'Jonquil', 'kitchen-jonquil', 'jonquil.html#kitchen'],
    ['compass-flower', 'Compass Flower', 'kitchen-compass-flower', 'compass-flower.html#kitchen'],
    ['geometric', 'Geometric', 'kitchen-geometric', 'geometric.html#kitchen'],
    ['dogwood', 'Dogwood', 'kitchen-dogwood', 'dogwood.html#kitchen'],
    ['three-flowers', 'Three Flowers', 'kitchen-three-flowers', 'three-flowers.html#kitchen'],
    ['vienna-leaf', 'Vienna Leaf', 'kitchen-vienna-leaf', 'vienna-leaf.html#kitchen']
  ], tiles: [
    ['geometric', 'Geometric', 'geometric', 'geometric.html'],
    ['thistle', 'Thistle', 'thistle', 'thistle.html'],
    ['circle-rose', 'Circle Rose', 'circle-rose', 'circle-rose.html'],
    ['leaf-flower', 'Leaf & Flower', 'leaf-flower', 'leaf-flower.html'],
    ['poppy', 'Poppy', 'poppy', 'poppy.html'],
    ['three-flowers', 'Three Flowers', 'three-flowers', 'three-flowers.html'],
    ['dogwood', 'Dogwood', 'dogwood', 'dogwood.html'],
    ['vienna-leaf', 'Vienna Leaf', 'vienna-leaf', 'vienna-leaf.html'],
    ['jonquil', 'Jonquil', 'jonquil', 'jonquil.html'],
    ['compass-flower', 'Compass Flower', 'compass-flower', 'compass-flower.html']
  ] };
  // What this visitor has already been shown, oldest first, and the design pages they have opened (this visit only)
  var seen = { dados: [], kitchens: [], tiles: [], opened: [] };
  try { seen = Object.assign(seen, JSON.parse(sessionStorage.getItem('similar') || '{}')); } catch (e) {}
  function note(list, key) {
    seen[list] = seen[list].filter(function (k) { return k !== key; }).concat(key);
    try { sessionStorage.setItem('similar', JSON.stringify(seen)); } catch (e) {}
  }
  document.querySelectorAll('.similar').forEach(function (box) {
    var show = box.dataset.show, own = box.dataset.design, used = [own], row = box.querySelector('.similar-row');
    if (seen.opened.indexOf(own) < 0) note('opened', own);
    // New ones first, in a random order. When those run out, the ones seen longest ago. Pages already opened come last.
    lists[show].map(function (d) {
      return { d: d, rank: (seen.opened.indexOf(d[0]) + 1) * 1000 + (seen[show].indexOf(d[2]) + 1) + Math.random() };
    }).sort(function (x, y) { return x.rank - y.rank; }).forEach(function (o) {
      var d = o.d;
      if (used.length > 3 || used.indexOf(d[0]) > -1) return;
      used.push(d[0]);
      var a = document.createElement('a'), i = new Image(), s = document.createElement('span');
      i.loading = 'lazy'; i.width = 720; i.height = show === 'tiles' ? 720 : 630; i.alt = ''; i.src = '../img/small-' + d[2] + '.jpg';
      a.href = d[3]; a.dataset.key = d[2]; s.textContent = d[1];
      a.append(i, s); row.append(a);
    });
    // Count a picture as seen only once it has been on the screen
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); note(show, e.target.dataset.key); } });
      }, { threshold: 0.3 });
      [].forEach.call(row.children, function (a) { io.observe(a); });
    }
  });
})();

// Contact form: "Enquire" buttons put the tile or dado in the address (?about=...), and it starts the message
(function () {
  var box = document.getElementById('f-msg'), about = new URLSearchParams(location.search).get('about');
  if (box && about && !box.value) box.value = "I'm interested in " + about.slice(0, 80) + '.\n\n';
})();
