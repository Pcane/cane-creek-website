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
