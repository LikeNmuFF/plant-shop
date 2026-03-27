// Auto-hide flash messages
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.5s';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    }, 3500);
  });

  // Filter form auto-submit on radio change
  document.querySelectorAll('#filter-form input[type=radio]').forEach(radio => {
    radio.addEventListener('change', () => {
      document.getElementById('filter-form').submit();
    });
  });

  // Login modal handling
  const modal = document.getElementById('login-modal');
  if (modal) {
    const openers = document.querySelectorAll('[data-open-login]');
    const closeBtn = modal.querySelector('[data-close-login]');

    const openModal = () => modal.classList.add('is-open');
    const closeModal = () => modal.classList.remove('is-open');

    openers.forEach(btn => btn.addEventListener('click', (e) => {
      e.preventDefault();
      openModal();
    }));

    closeBtn?.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => {
      if (e.target === modal) closeModal();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closeModal();
    });
  }
});
