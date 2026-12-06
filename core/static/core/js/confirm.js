(function () {
    const modalEl = document.getElementById('confirm-modal');
    if (!modalEl) return;

    const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
    const title = document.getElementById('confirm-title');
    const text = document.getElementById('confirm-text');
    const form = document.getElementById('confirm-form');
    const ok = document.getElementById('confirm-ok');

    document.addEventListener('click', function (e) {
        const trigger = e.target.closest('[data-confirm-action]');
        if (!trigger) return;
        e.preventDefault();

        title.textContent = trigger.dataset.confirmTitle || 'Вы уверены?';
        text.textContent = trigger.dataset.confirmText || '';
        ok.textContent = trigger.dataset.confirmButton || 'Да, удалить';
        ok.disabled = false;
        form.action = trigger.dataset.confirmAction;
        modal.show();
    });

    form.addEventListener('submit', function () {
        ok.disabled = true;
    });
})();