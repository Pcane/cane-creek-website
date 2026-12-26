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
