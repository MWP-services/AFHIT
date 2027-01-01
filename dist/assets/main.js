"use strict";

// Mobiele navigatie; zonder JavaScript blijven alle links zichtbaar.
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('.main-nav');
if (menu && nav) {
  menu.hidden = false;
  document.documentElement.classList.add('js-menu');
  const closeMenu = (restoreFocus = false) => {
    menu.setAttribute('aria-expanded', 'false');
    nav.classList.remove('is-open');
    if (restoreFocus) menu.focus();
  };
  menu.addEventListener('click', () => {
    const open = menu.getAttribute('aria-expanded') !== 'true';
    menu.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('is-open', open);
  });
  nav.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') closeMenu(true);
  });
  document.addEventListener('click', event => { if (!event.target.closest('.header-inner')) closeMenu(); });
  document.addEventListener('focusin', event => { if (!event.target.closest('.header-inner')) closeMenu(); });
  matchMedia('(min-width: 961px)').addEventListener('change', () => closeMenu());
}

// Fotogalerij: een native dialoog met Escape en focusherstel. Geen externe dienst.
const galleryDialog = document.querySelector('.gallery-dialog');
if (galleryDialog && typeof galleryDialog.showModal === 'function') {
  const fullImage = galleryDialog.querySelector('.gallery-full-image');
  const title = galleryDialog.querySelector('#gallery-title');
  const caption = galleryDialog.querySelector('.gallery-dialog-caption');
  let opener;
  document.querySelectorAll('[data-gallery-open]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || galleryDialog.open) return;
      event.preventDefault();
      opener = link;
      const image = link.querySelector('img');
      fullImage.src = link.getAttribute('href');
      fullImage.alt = image.alt;
      title.textContent = link.dataset.galleryTitle;
      caption.textContent = link.closest('figure').querySelector('figcaption span')?.textContent || '';
      galleryDialog.showModal();
      galleryDialog.querySelector('.dialog-close').focus();
    });
  });
  galleryDialog.querySelector('.dialog-close').addEventListener('click', () => galleryDialog.close());
  galleryDialog.addEventListener('click', event => {
    if (event.target !== galleryDialog) return;
    const box = galleryDialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) galleryDialog.close();
  });
  galleryDialog.addEventListener('close', () => opener?.focus());
}

// Gekozen subtiele animaties; minder-bewegenvoorkeur wordt gerespecteerd.
const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
if ('IntersectionObserver' in window && !motionPreference.matches) {
  const items = [...document.querySelectorAll('[data-reveal]')];
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, {threshold: 0.06});
  items.forEach(item => { item.classList.add('reveal-ready'); observer.observe(item); });
  motionPreference.addEventListener('change', event => {
    if (!event.matches) return;
    items.forEach(item => item.classList.add('is-visible'));
    observer.disconnect();
  });
}
