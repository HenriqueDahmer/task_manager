/* static/js/app.js */

/** Abre o modal de confirmação de deleção. */
function confirmDelete(id, title) {
  const modal     = document.getElementById('delete-modal');
  const modalTitle= document.getElementById('modal-title');
  const form      = document.getElementById('delete-form');
  if (!modal) return;

  modalTitle.textContent = title;
  form.action = `/tasks/${id}/delete`;
  modal.classList.remove('hidden');
}

/** Fecha o modal. */
function closeModal() {
  const modal = document.getElementById('delete-modal');
  if (modal) modal.classList.add('hidden');
}

/* Fecha ao clicar fora da caixa */
document.addEventListener('DOMContentLoaded', () => {
  const modal = document.getElementById('delete-modal');
  if (modal) {
    modal.addEventListener('click', e => {
      if (e.target === modal) closeModal();
    });
  }

  /* Marca link ativo no nav */
  const path = window.location.pathname;
  document.querySelectorAll('nav a').forEach(a => {
    if (a.getAttribute('href') === path ||
        (path.startsWith('/tasks') && a.getAttribute('href') === '/tasks')) {
      a.style.color = 'var(--accent)';
    }
  });
});
