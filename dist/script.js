(function () {
  'use strict';

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hasGsap = typeof window.gsap !== 'undefined';

  /* ---------- Preloader: fades out over 600ms ---------- */
  const preloader = document.getElementById('preloader');
  // Hides on page load, or after 1.2s at most, so slow embeds (map, form) never hold the page back
  let preloaderDone = false;
  const hidePreloader = () => {
    if (preloaderDone || !preloader) return;
    preloaderDone = true;
    preloader.style.transition = 'opacity .6s';
    preloader.style.opacity = '0';
    setTimeout(() => preloader.remove(), 600);
  };
  window.addEventListener('load', hidePreloader);
  setTimeout(hidePreloader, 1200);

  /* ---------- Smooth scrolling (Lenis, wheel/touch multiplier 1.5) ---------- */
  let lenis = null;
  if (typeof window.Lenis !== 'undefined' && !reduceMotion) {
    lenis = new Lenis({ autoRaf: true, wheelMultiplier: 1.5, touchMultiplier: 1.5 });
    if (hasGsap && window.ScrollTrigger) lenis.on('scroll', ScrollTrigger.update);
  }

  /* ---------- Mobile menu ---------- */
  const toggle = document.getElementById('navToggle');
  const nav = document.getElementById('mainNav');
  toggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', open);
  });

  /* In-page links scroll smoothly */
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const id = a.getAttribute('href');
      if (id.length < 2) return;
      const target = document.querySelector(id);
      if (!target) return;
      e.preventDefault();
      nav.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
      if (lenis) lenis.scrollTo(target, { offset: -20 });
      else target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' });
    });
  });

  /* ---------- Counters: count up over 2s when they come into view ---------- */
  function runCounter(el) {
    if (el.dataset.done) return;
    el.dataset.done = '1';
    const target = parseFloat(el.dataset.count);
    const decimals = parseInt(el.dataset.decimals || '0', 10);
    if (reduceMotion) { el.textContent = target.toFixed(decimals); return; }
    const duration = 2000;
    const start = performance.now();
    const swing = p => 0.5 - Math.cos(p * Math.PI) / 2;
    (function tick(now) {
      const p = Math.min((now - start) / duration, 1);
      el.textContent = (target * swing(p)).toFixed(decimals);
      if (p < 1) requestAnimationFrame(tick);
    })(start);
  }
  const counterIO = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) { runCounter(entry.target); counterIO.unobserve(entry.target); }
    });
  });
  document.querySelectorAll('[data-count]').forEach(el => counterIO.observe(el));

  /* ---------- Fade-in-up: 1.25s, triggered as soon as an element enters the screen ---------- */
  const fadeIO = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      const delay = parseInt(el.dataset.delay || '0', 10);
      setTimeout(() => el.classList.add('animated'), delay);
      fadeIO.unobserve(el);
    });
  });
  document.querySelectorAll('.fade-up').forEach(el => fadeIO.observe(el));

  /* ---------- GSAP: heading letter animation + image slide reveal ---------- */
  if (hasGsap && !reduceMotion) {
    gsap.registerPlugin(ScrollTrigger, SplitText);

    // Hero scroll scene: the hero holds in place while the gradient rises,
    // the photo dims and the text climbs up over the picture
    const heroWrap = document.querySelector('.hero-wrap');
    if (heroWrap && document.querySelector('.hero-full')) {
      const mm = gsap.matchMedia();
      const innerHero = document.querySelector('.inner-hero');
      // Inner pages: shorter hero, so it scrolls away normally (no pin, no empty gap below it)
      // while the gradient rises and the photo darkens and zooms
      if (innerHero) mm.add('(min-width: 992px)', () => {
        gsap.timeline({
          defaults: { ease: 'none' },
          scrollTrigger: { trigger: innerHero, start: 'top top', end: 'bottom top', scrub: 0.6, invalidateOnRefresh: true }
        })
          .to('.hero-shade', { scaleY: 2.6 }, 0)
          .to('.hero-bg', { scale: 1.08, yPercent: 12 }, 0)
          .to('.hero-cover', { opacity: 0.55 }, 0)
          .to('.hero-bottom', { y: 90, autoAlpha: 0.35 }, 0);
      });
      else mm.add('(min-width: 992px)', () => {
        const tl = gsap.timeline({
          defaults: { ease: 'none' },
          scrollTrigger: { trigger: heroWrap, start: 'top top', end: '+=85%', scrub: 0.6, pin: true, anticipatePin: 1, invalidateOnRefresh: true }
        });
        tl.to('.hero-shade', { scaleY: 2.6 }, 0)
          .to('.hero-bg', { scale: 1.08 }, 0)
          .to('.hero-cover', { opacity: 0.45 }, 0)
          .to('.hero-bottom', { y: () => -window.innerHeight * 0.34 }, 0);
      });
      mm.add('(max-width: 991px)', () => {
        gsap.to('.hero-cover', { opacity: 0.6, ease: 'none', scrollTrigger: { trigger: '.hero-full', start: 'top top', end: 'bottom top', scrub: true } });
        gsap.to('.hero-bg', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero-full', start: 'top top', end: 'bottom top', scrub: true } });
      });
    }

    // Inner page banners: the photo drifts slower than the page and the shade deepens
    if (document.querySelector('.page-hero')) {
      const st = { trigger: '.page-hero', start: 'top top', end: 'bottom top', scrub: true };
      gsap.to('.page-hero .ph-bg', { yPercent: 18, ease: 'none', scrollTrigger: st });
      gsap.to('.page-hero .ph-inner', { y: 60, autoAlpha: 0.2, ease: 'none', scrollTrigger: st });
    }

    // Headings: letters slide in from the right (x:20) and fade in, 0.03s apart
    const startHeadings = () => {
      document.querySelectorAll('.split-chars').forEach(el => {
        const split = new SplitText(el, { type: 'chars, words' });
        gsap.from(split.chars, {
          duration: 1,
          delay: 0.1,
          x: 20,
          autoAlpha: 0,
          stagger: 0.03,
          ease: 'power2.out',
          // the hero title plays on load; other headings wait until they scroll into view
          scrollTrigger: el.closest('.hero') ? undefined : { trigger: el, start: 'top 85%' }
        });
      });
    };
    // Split after the web font loads so letters keep their final widths
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(startHeadings);

    // Images: the frame slides in from the left while the photo slides the opposite way
    document.querySelectorAll('.img-reveal').forEach(container => {
      const image = container.querySelector('img');
      const tl = gsap.timeline({ scrollTrigger: { trigger: container, toggleActions: 'play none none none' } });
      tl.set(container, { autoAlpha: 1 });
      tl.from(container, { duration: 1, xPercent: -100, ease: 'power2.out' });
      tl.from(image, { duration: 1, xPercent: 100, scale: 1, delay: -1, ease: 'power2.out' });
    });

    window.addEventListener('load', () => ScrollTrigger.refresh());
  } else {
    document.querySelectorAll('.img-reveal').forEach(el => { el.style.visibility = 'visible'; });
  }

  /* ---------- Cursor dot: 10px dot that trails the mouse (desktop only) ---------- */
  const ball = document.getElementById('ball');
  if (hasGsap && ball && window.matchMedia('(hover: hover) and (min-width: 1025px)').matches) {
    const mouse = { x: 0, y: 0 }, pos = { x: 0, y: 0 }, ratio = 0.15;
    gsap.set(ball, { xPercent: -50, yPercent: -50 });
    document.addEventListener('mousemove', e => {
      mouse.x = e.clientX; mouse.y = e.clientY;
      if (ball.style.opacity !== '1') { pos.x = mouse.x; pos.y = mouse.y; ball.style.opacity = '1'; }
    });
    document.addEventListener('mouseleave', () => { ball.style.opacity = '0'; });
    gsap.ticker.add(() => {
      pos.x += (mouse.x - pos.x) * ratio;
      pos.y += (mouse.y - pos.y) * ratio;
      gsap.set(ball, { x: pos.x, y: pos.y });
    });
  }

  /* ---------- Accordion (one open at a time) ---------- */
  document.querySelectorAll('.acc-head').forEach(btn => {
    btn.addEventListener('click', () => {
      const item = btn.parentElement;
      const wasOpen = item.classList.contains('open');
      (item.closest('.accordion') || document).querySelectorAll('.acc-item').forEach(i => {
        i.classList.remove('open');
        i.querySelector('.acc-head').setAttribute('aria-expanded', 'false');
      });
      if (!wasOpen) { item.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); }
    });
  });

  /* ---------- Testimonial slider: slides sideways over 1s, loops, no autoplay ---------- */
  const track = document.getElementById('slidesTrack');
  if (track) {
  const originals = [...track.children];
  const count = originals.length;
  track.appendChild(originals[0].cloneNode(true));                 // clone of first at the end
  track.insertBefore(originals[count - 1].cloneNode(true), originals[0]); // clone of last at the start
  [...track.children].forEach((s, i) => { if (i === 0 || i === count + 1) s.setAttribute('aria-hidden', 'true'); });
  let index = 1, busy = false;
  const SPEED = reduceMotion ? 0 : 1000;
  function moveTo(i, animate) {
    track.style.transitionDuration = animate ? SPEED + 'ms' : '0ms';
    track.style.transform = `translate3d(${-i * 100}%, 0, 0)`;
  }
  moveTo(index, false);
  function go(dir) {
    if (busy) return;
    busy = SPEED > 0;
    index += dir;
    moveTo(index, true);
    if (!SPEED) settle();
  }
  function settle() {
    busy = false;
    if (index === 0) { index = count; moveTo(index, false); }
    if (index === count + 1) { index = 1; moveTo(index, false); }
  }
  track.addEventListener('transitionend', settle);
  document.getElementById('prevSlide').addEventListener('click', () => go(-1));
  document.getElementById('nextSlide').addEventListener('click', () => go(1));
  }

  /* ---------- Video modal (set VIDEO_URL to a YouTube/Vimeo embed link) ---------- */
  const VIDEO_URL = 'https://drive.google.com/file/d/1VXAW-xvFhpVR7pMsf156CKj2ccg9X7RC/preview';
  const videoTriggers = document.querySelectorAll('#playVideo, [data-play-video]');
  if (videoTriggers.length && document.getElementById('videoModal')) {
  const modal = document.getElementById('videoModal');
  const modalVideo = document.getElementById('modalVideo');
  const placeholder = modalVideo.innerHTML;
  videoTriggers.forEach(trigger => trigger.addEventListener('click', () => {
    if (VIDEO_URL) modalVideo.innerHTML = `<iframe src="${VIDEO_URL}?autoplay=1" allow="autoplay; fullscreen" allowfullscreen title="Clinic video"></iframe>`;
    modal.classList.add('open');
    modal.setAttribute('aria-hidden', 'false');
    if (lenis) lenis.stop();
  }));
  function closeModal() {
    modal.classList.remove('open');
    modal.setAttribute('aria-hidden', 'true');
    modalVideo.innerHTML = placeholder;
    if (lenis) lenis.start();
  }
  document.getElementById('closeVideo').addEventListener('click', closeModal);
  modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && modal.classList.contains('open')) closeModal(); });
  }

  /* ---------- Contact form (front end only; connect to a GHL form/webhook to go live) ---------- */
  /* ---------- Dropdown menus: tap the arrow to open on mobile ---------- */
  document.querySelectorAll('.sub-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const item = btn.closest('.has-sub');
      const open = item.classList.toggle('sub-open');
      btn.setAttribute('aria-expanded', open);
    });
  });

  const yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = new Date().getFullYear();
})();
