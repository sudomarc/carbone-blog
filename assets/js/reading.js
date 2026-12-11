(() => {
  const article = document.querySelector('[data-article-reading]');
  const progress = document.querySelector('[data-reading-progress]');
  if (!article || !progress) return;

  let scheduled = false;
  const update = () => {
    const top = article.getBoundingClientRect().top + window.scrollY;
    const available = Math.max(1, article.offsetHeight - window.innerHeight);
    const amount = Math.min(100, Math.max(0, ((window.scrollY - top) / available) * 100));
    progress.style.width = `${amount}%`;
    scheduled = false;
  };
  const requestUpdate = () => {
    if (!scheduled) {
      scheduled = true;
      window.requestAnimationFrame(update);
    }
  };
  window.addEventListener('scroll', requestUpdate, { passive: true });
  window.addEventListener('resize', requestUpdate);
  update();
})();
